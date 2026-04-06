"""Primitive shape definitions and their mesh generation.

Each primitive is a frozen dataclass carrying parameters and a UV projection.
The `generate()` function produces MeshData from any primitive.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Union

import numpy as np

from kiln.core.mesh import MeshData
from kiln.core.uv import UVMethod, UVProjection


# ---------------------------------------------------------------------------
# Primitive dataclasses
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Box:
    width: float = 1.0
    height: float = 1.0
    depth: float = 1.0
    uv: UVProjection = UVProjection(UVMethod.BOX)


@dataclass(frozen=True)
class Cylinder:
    radius: float = 0.5
    height: float = 1.0
    segments: int = 16
    uv: UVProjection = UVProjection(UVMethod.CYLINDRICAL)


@dataclass(frozen=True)
class Sphere:
    radius: float = 0.5
    rings: int = 12
    segments: int = 16
    uv: UVProjection = UVProjection(UVMethod.SPHERICAL)


@dataclass(frozen=True)
class Plane:
    width: float = 1.0
    depth: float = 1.0
    subdivisions_w: int = 1
    subdivisions_d: int = 1
    uv: UVProjection = UVProjection(UVMethod.PLANAR_Y)


@dataclass(frozen=True)
class Wedge:
    width: float = 1.0
    height: float = 1.0
    depth: float = 1.0
    uv: UVProjection = UVProjection(UVMethod.BOX)


Primitive = Union[Box, Cylinder, Sphere, Plane, Wedge]


# ---------------------------------------------------------------------------
# Mesh generation
# ---------------------------------------------------------------------------


def generate(primitive: Primitive) -> MeshData:
    """Generate MeshData from a primitive definition."""
    generators = {
        Box: _generate_box,
        Cylinder: _generate_cylinder,
        Sphere: _generate_sphere,
        Plane: _generate_plane,
        Wedge: _generate_wedge,
    }
    gen = generators[type(primitive)]
    return gen(primitive)


def _generate_box(box: Box) -> MeshData:
    """Generate a box mesh with 24 vertices (4 per face, for sharp normals)."""
    hw, hh, hd = box.width / 2, box.height / 2, box.depth / 2

    # 6 faces, each with 4 vertices and 2 triangles
    # Face order: +X, -X, +Y, -Y, +Z, -Z
    face_data = [
        # (normal, vertices CCW from outside)
        ([1, 0, 0], [[hw, -hh, -hd], [hw, hh, -hd], [hw, hh, hd], [hw, -hh, hd]]),
        ([-1, 0, 0], [[-hw, -hh, hd], [-hw, hh, hd], [-hw, hh, -hd], [-hw, -hh, -hd]]),
        ([0, 1, 0], [[-hw, hh, -hd], [hw, hh, -hd], [hw, hh, hd], [-hw, hh, hd]]),  # top - fixed winding
        ([0, -1, 0], [[-hw, -hh, hd], [hw, -hh, hd], [hw, -hh, -hd], [-hw, -hh, -hd]]),  # bottom
        ([0, 0, 1], [[-hw, -hh, hd], [hw, -hh, hd], [hw, hh, hd], [-hw, hh, hd]]),  # front - fixed winding
        ([0, 0, -1], [[hw, -hh, -hd], [-hw, -hh, -hd], [-hw, hh, -hd], [hw, hh, -hd]]),
    ]

    vertices = []
    normals = []
    indices = []

    for i, (normal, verts) in enumerate(face_data):
        base = i * 4
        for v in verts:
            vertices.append(v)
            normals.append(normal)
        indices.append([base, base + 1, base + 2])
        indices.append([base, base + 2, base + 3])

    verts_arr = np.array(vertices, dtype=np.float32)
    norms_arr = np.array(normals, dtype=np.float32)
    idx_arr = np.array(indices, dtype=np.uint32)

    uvs = box.uv.project(verts_arr, norms_arr).astype(np.float32)

    return MeshData(vertices=verts_arr, normals=norms_arr, uvs=uvs, indices=idx_arr)


def _generate_cylinder(cyl: Cylinder) -> MeshData:
    """Generate a cylinder mesh with caps.

    Side vertices are duplicated at the seam for correct UVs.
    Cap vertices have flat normals pointing up/down.
    """
    segs = cyl.segments
    r = cyl.radius
    hh = cyl.height / 2

    vertices = []
    normals = []
    indices = []

    # --- Side ---
    # (segs + 1) columns to allow UV seam duplication
    for i in range(segs + 1):
        angle = (i / segs) * 2.0 * math.pi
        nx = math.cos(angle)
        nz = math.sin(angle)
        x = r * nx
        z = r * nz
        # Bottom vertex
        vertices.append([x, -hh, z])
        normals.append([nx, 0.0, nz])
        # Top vertex
        vertices.append([x, hh, z])
        normals.append([nx, 0.0, nz])

    for i in range(segs):
        bl = i * 2
        br = (i + 1) * 2
        tl = bl + 1
        tr = br + 1
        indices.append([bl, br, tr])
        indices.append([bl, tr, tl])

    # --- Top cap ---
    top_center_idx = len(vertices)
    vertices.append([0.0, hh, 0.0])
    normals.append([0.0, 1.0, 0.0])

    for i in range(segs):
        angle = (i / segs) * 2.0 * math.pi
        x = r * math.cos(angle)
        z = r * math.sin(angle)
        vertices.append([x, hh, z])
        normals.append([0.0, 1.0, 0.0])

    for i in range(segs):
        curr = top_center_idx + 1 + i
        next_ = top_center_idx + 1 + (i + 1) % segs
        indices.append([top_center_idx, curr, next_])

    # --- Bottom cap ---
    bot_center_idx = len(vertices)
    vertices.append([0.0, -hh, 0.0])
    normals.append([0.0, -1.0, 0.0])

    for i in range(segs):
        angle = (i / segs) * 2.0 * math.pi
        x = r * math.cos(angle)
        z = r * math.sin(angle)
        vertices.append([x, -hh, z])
        normals.append([0.0, -1.0, 0.0])

    for i in range(segs):
        curr = bot_center_idx + 1 + i
        next_ = bot_center_idx + 1 + (i + 1) % segs
        indices.append([bot_center_idx, next_, curr])

    verts_arr = np.array(vertices, dtype=np.float32)
    norms_arr = np.array(normals, dtype=np.float32)
    idx_arr = np.array(indices, dtype=np.uint32)

    uvs = cyl.uv.project(verts_arr, norms_arr).astype(np.float32)

    return MeshData(vertices=verts_arr, normals=norms_arr, uvs=uvs, indices=idx_arr)


def _generate_sphere(sphere: Sphere) -> MeshData:
    """Generate a UV sphere with duplicated seam vertices."""
    rings = sphere.rings
    segs = sphere.segments
    r = sphere.radius

    vertices = []
    normals = []
    indices = []

    # Generate vertices ring by ring (top pole to bottom pole)
    for ring in range(rings + 1):
        phi = math.pi * ring / rings  # 0 at top, pi at bottom
        y = r * math.cos(phi)
        ring_r = r * math.sin(phi)

        for seg in range(segs + 1):  # +1 for UV seam
            theta = 2.0 * math.pi * seg / segs
            x = ring_r * math.cos(theta)
            z = ring_r * math.sin(theta)

            vertices.append([x, y, z])
            # Normal = normalized position for unit sphere
            length = math.sqrt(x * x + y * y + z * z)
            if length > 1e-10:
                normals.append([x / length, y / length, z / length])
            else:
                normals.append([0.0, 1.0, 0.0])

    # Generate triangles
    for ring in range(rings):
        for seg in range(segs):
            curr = ring * (segs + 1) + seg
            next_ring = (ring + 1) * (segs + 1) + seg

            if ring > 0:  # Skip degenerate top-pole triangles
                indices.append([curr, next_ring, curr + 1])
            if ring < rings - 1:  # Skip degenerate bottom-pole triangles
                indices.append([curr + 1, next_ring, next_ring + 1])

    verts_arr = np.array(vertices, dtype=np.float32)
    norms_arr = np.array(normals, dtype=np.float32)
    idx_arr = np.array(indices, dtype=np.uint32)

    uvs = sphere.uv.project(verts_arr, norms_arr).astype(np.float32)

    return MeshData(vertices=verts_arr, normals=norms_arr, uvs=uvs, indices=idx_arr)


def _generate_plane(plane: Plane) -> MeshData:
    """Generate a subdivided plane on the XZ plane (Y-up normal)."""
    sw, sd = plane.subdivisions_w, plane.subdivisions_d
    hw, hd = plane.width / 2, plane.depth / 2

    vertices = []
    normals = []
    indices = []

    for iz in range(sd + 1):
        for ix in range(sw + 1):
            x = -hw + (ix / sw) * plane.width
            z = -hd + (iz / sd) * plane.depth
            vertices.append([x, 0.0, z])
            normals.append([0.0, 1.0, 0.0])

    cols = sw + 1
    for iz in range(sd):
        for ix in range(sw):
            bl = iz * cols + ix
            br = bl + 1
            tl = (iz + 1) * cols + ix
            tr = tl + 1
            indices.append([bl, tl, br])
            indices.append([br, tl, tr])

    verts_arr = np.array(vertices, dtype=np.float32)
    norms_arr = np.array(normals, dtype=np.float32)
    idx_arr = np.array(indices, dtype=np.uint32)

    uvs = plane.uv.project(verts_arr, norms_arr).astype(np.float32)

    return MeshData(vertices=verts_arr, normals=norms_arr, uvs=uvs, indices=idx_arr)


def _generate_wedge(wedge: Wedge) -> MeshData:
    """Generate a triangular prism (wedge) mesh.

    The wedge is a box with the top-right edge collapsed:
    - Bottom face is a full rectangle
    - Top edge runs along the left side
    - Two triangular side faces, one sloped face, one bottom face, two end faces
    """
    hw, hh, hd = wedge.width / 2, wedge.height / 2, wedge.depth / 2

    # 5 faces: bottom (rect), front (tri), back (tri), left (rect), slope (rect)
    # Vertices:
    #   Bottom: (-hw, -hh, -hd), (hw, -hh, -hd), (hw, -hh, hd), (-hw, -hh, hd)
    #   Top edge: (-hw, hh, -hd), (-hw, hh, hd)

    vertices = []
    normals = []
    indices = []

    # Bottom face (Y-down normal)
    base = len(vertices)
    vertices.extend([[-hw, -hh, -hd], [hw, -hh, -hd], [hw, -hh, hd], [-hw, -hh, hd]])
    normals.extend([[0, -1, 0]] * 4)
    indices.append([base, base + 2, base + 1])
    indices.append([base, base + 3, base + 2])

    # Left face (X-left normal)
    base = len(vertices)
    vertices.extend([[-hw, -hh, hd], [-hw, hh, hd], [-hw, hh, -hd], [-hw, -hh, -hd]])
    normals.extend([[-1, 0, 0]] * 4)
    indices.append([base, base + 1, base + 2])
    indices.append([base, base + 2, base + 3])

    # Slope face (angled normal pointing +X, +Y)
    slope_nx = hh
    slope_ny = hw
    slope_len = math.sqrt(slope_nx**2 + slope_ny**2)
    sn = [slope_nx / slope_len, slope_ny / slope_len, 0.0]
    base = len(vertices)
    vertices.extend([[hw, -hh, -hd], [hw, -hh, hd], [-hw, hh, hd], [-hw, hh, -hd]])
    normals.extend([sn] * 4)
    indices.append([base, base + 1, base + 2])
    indices.append([base, base + 2, base + 3])

    # Front face (Z-forward, triangle): -hd side
    base = len(vertices)
    vertices.extend([[-hw, -hh, -hd], [hw, -hh, -hd], [-hw, hh, -hd]])
    normals.extend([[0, 0, -1]] * 3)
    indices.append([base, base + 2, base + 1])

    # Back face (Z-back, triangle): +hd side
    base = len(vertices)
    vertices.extend([[-hw, -hh, hd], [hw, -hh, hd], [-hw, hh, hd]])
    normals.extend([[0, 0, 1]] * 3)
    indices.append([base, base + 1, base + 2])

    verts_arr = np.array(vertices, dtype=np.float32)
    norms_arr = np.array(normals, dtype=np.float32)
    idx_arr = np.array(indices, dtype=np.uint32)

    uvs = wedge.uv.project(verts_arr, norms_arr).astype(np.float32)

    return MeshData(vertices=verts_arr, normals=norms_arr, uvs=uvs, indices=idx_arr)
