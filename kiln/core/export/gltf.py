"""GLB/glTF export using trimesh."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import trimesh

from kiln.core.material import PBRMaterial
from kiln.core.tree import Asset, ResolvedMesh, resolve


def export_glb(asset: Asset, path: str | Path) -> None:
    """Export an asset to a GLB file.

    Each resolved leaf becomes a separate mesh in the glTF scene.
    Materials are translated to trimesh PBR materials.
    """
    resolved = resolve(asset)
    if not resolved:
        raise ValueError(f"Asset '{asset.name}' has no geometry to export.")

    scene = trimesh.Scene()

    for rm in resolved:
        tri_mesh = _resolved_to_trimesh(rm)
        scene.add_geometry(tri_mesh, node_name=rm.name, geom_name=rm.name)

    scene.export(str(path), file_type="glb")


def _resolved_to_trimesh(rm: ResolvedMesh) -> trimesh.Trimesh:
    """Convert a ResolvedMesh to a trimesh.Trimesh with PBR material."""
    mesh = trimesh.Trimesh(
        vertices=rm.mesh.vertices,
        faces=rm.mesh.indices,
        vertex_normals=rm.mesh.normals,
        process=False,  # Don't merge vertices or recompute normals
    )

    # Assign UVs as a visual property
    if rm.material is not None:
        material = _pbr_to_trimesh_material(rm.material)
    else:
        material = trimesh.visual.material.PBRMaterial()

    mesh.visual = trimesh.visual.TextureVisuals(
        uv=rm.mesh.uvs,
        material=material,
    )

    return mesh


def _pbr_to_trimesh_material(mat: PBRMaterial) -> trimesh.visual.material.PBRMaterial:
    """Convert a Kiln PBRMaterial to a trimesh PBRMaterial."""
    base_color_rgba = [
        int(mat.base_color.r * 255),
        int(mat.base_color.g * 255),
        int(mat.base_color.b * 255),
        int(mat.base_color.a * 255),
    ]

    emissive_rgb = [
        int(mat.emissive_color.r * 255),
        int(mat.emissive_color.g * 255),
        int(mat.emissive_color.b * 255),
    ]

    return trimesh.visual.material.PBRMaterial(
        name=mat.name,
        baseColorFactor=base_color_rgba,
        metallicFactor=mat.metallic,
        roughnessFactor=mat.roughness,
        emissiveFactor=emissive_rgb,
        alphaMode=mat.alpha_mode,
        alphaCutoff=mat.alpha_cutoff if mat.alpha_mode == "MASK" else None,
    )
