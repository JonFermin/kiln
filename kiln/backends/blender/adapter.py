"""Blender adapter: converts a Kiln Asset into Blender objects.

This module requires bpy (Blender's Python API) to be available.
Import this module only from within Blender.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import bpy

from kiln.backends.blender.materials import create_material
from kiln.core.material import PBRMaterial
from kiln.core.tree import Asset, ResolvedMesh, resolve


def build(asset: Asset, collection_name: str | None = None) -> list[bpy.types.Object]:
    """Build a Kiln asset in the active Blender scene.

    Args:
        asset: The Kiln asset to build.
        collection_name: Optional collection name. If None, uses the asset name.

    Returns:
        List of created Blender objects.
    """
    import bpy

    resolved = resolve(asset)
    if not resolved:
        return []

    # Create or get collection
    col_name = collection_name or asset.name
    if col_name in bpy.data.collections:
        collection = bpy.data.collections[col_name]
    else:
        collection = bpy.data.collections.new(col_name)
        bpy.context.scene.collection.children.link(collection)

    # Cache materials to avoid duplicates
    material_cache: dict[str, bpy.types.Material] = {}
    objects: list[bpy.types.Object] = []

    for rm in resolved:
        obj = _create_object(rm, material_cache)
        collection.objects.link(obj)
        objects.append(obj)

    return objects


def _create_object(
    rm: ResolvedMesh,
    material_cache: dict[str, "bpy.types.Material"],
) -> "bpy.types.Object":
    """Create a Blender object from a ResolvedMesh."""
    import bpy

    mesh = bpy.data.meshes.new(rm.name)

    # Set geometry using from_pydata
    verts = rm.mesh.vertices.tolist()
    faces = rm.mesh.indices.tolist()
    mesh.from_pydata(verts, [], faces)

    # Set normals
    mesh.normals_split_custom_set_from_vertices(rm.mesh.normals.tolist())

    # Set UVs
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for loop_idx in poly.loop_indices:
            vert_idx = mesh.loops[loop_idx].vertex_index
            uv_layer.data[loop_idx].uv = rm.mesh.uvs[vert_idx].tolist()

    mesh.update()

    # Create object
    obj = bpy.data.objects.new(rm.name, mesh)

    # Assign material
    if rm.material is not None:
        mat_name = rm.material.name
        if mat_name not in material_cache:
            material_cache[mat_name] = create_material(rm.material)
        bl_mat = material_cache[mat_name]
        obj.data.materials.append(bl_mat)

    return obj
