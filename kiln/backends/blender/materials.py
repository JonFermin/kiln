"""Blender material builder: PBRMaterial -> Principled BSDF node tree.

This module requires bpy (Blender's Python API) to be available.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import bpy

from kiln.core.material import PBRMaterial


def create_material(mat: PBRMaterial) -> bpy.types.Material:
    """Create a Blender material from a Kiln PBRMaterial.

    Maps PBR properties to Principled BSDF inputs:
        base_color      -> Base Color
        metallic        -> Metallic
        roughness       -> Roughness
        emissive_color  -> Emission Color + Emission Strength
        normal_scale    -> Normal Map strength (if normal texture provided)
        alpha_mode      -> Blend Mode settings
    """
    import bpy

    bl_mat = bpy.data.materials.new(name=mat.name)
    bl_mat.use_nodes = True
    nodes = bl_mat.node_tree.nodes
    links = bl_mat.node_tree.links

    # Clear defaults
    nodes.clear()

    # Create output and Principled BSDF
    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (300, 0)

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

    # Base color
    bsdf.inputs["Base Color"].default_value = (
        mat.base_color.r,
        mat.base_color.g,
        mat.base_color.b,
        mat.base_color.a,
    )

    # Metallic / Roughness
    bsdf.inputs["Metallic"].default_value = mat.metallic
    bsdf.inputs["Roughness"].default_value = mat.roughness

    # Emission
    er, eg, eb = mat.emissive_color.r, mat.emissive_color.g, mat.emissive_color.b
    if er > 0 or eg > 0 or eb > 0:
        bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 1.0

    # Base color texture
    if mat.base_color_texture is not None:
        tex_node = nodes.new("ShaderNodeTexImage")
        tex_node.location = (-400, 0)
        img = bpy.data.images.load(mat.base_color_texture.path)
        tex_node.image = img
        links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])

    # Normal texture
    if mat.normal_texture is not None:
        normal_map = nodes.new("ShaderNodeNormalMap")
        normal_map.location = (-200, -300)
        normal_map.inputs["Strength"].default_value = mat.normal_scale

        tex_node = nodes.new("ShaderNodeTexImage")
        tex_node.location = (-500, -300)
        tex_node.image = bpy.data.images.load(mat.normal_texture.path)
        tex_node.image.colorspace_settings.name = "Non-Color"

        links.new(tex_node.outputs["Color"], normal_map.inputs["Color"])
        links.new(normal_map.outputs["Normal"], bsdf.inputs["Normal"])

    # Alpha mode
    if mat.alpha_mode == "BLEND":
        bl_mat.blend_method = "BLEND"
    elif mat.alpha_mode == "MASK":
        bl_mat.blend_method = "CLIP"
        bl_mat.alpha_threshold = mat.alpha_cutoff

    return bl_mat
