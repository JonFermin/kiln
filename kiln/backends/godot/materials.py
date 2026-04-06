"""Godot material mapping reference.

Documents the mapping between Kiln PBRMaterial fields and Godot
StandardMaterial3D properties. This is used by the GDScript generator
and serves as documentation for manual Godot integration.

Mapping:
    PBRMaterial.base_color       -> StandardMaterial3D.albedo_color
    PBRMaterial.base_color_texture -> StandardMaterial3D.albedo_texture
    PBRMaterial.metallic         -> StandardMaterial3D.metallic
    PBRMaterial.roughness        -> StandardMaterial3D.roughness
    PBRMaterial.metallic_roughness_texture -> StandardMaterial3D.metallic_texture
                                              (channel: TEXTURE_CHANNEL_BLUE for metallic)
                                              + roughness_texture
                                              (channel: TEXTURE_CHANNEL_GREEN for roughness)
    PBRMaterial.normal_texture   -> StandardMaterial3D.normal_texture
    PBRMaterial.normal_scale     -> StandardMaterial3D.normal_scale
    PBRMaterial.emissive_color   -> StandardMaterial3D.emission (with emission_enabled=true)
    PBRMaterial.emissive_texture -> StandardMaterial3D.emission_texture
    PBRMaterial.occlusion_texture -> StandardMaterial3D.ao_texture
    PBRMaterial.alpha_mode       -> StandardMaterial3D.transparency
        OPAQUE -> TRANSPARENCY_DISABLED
        MASK   -> TRANSPARENCY_ALPHA_SCISSOR (alpha_scissor_threshold = alpha_cutoff)
        BLEND  -> TRANSPARENCY_ALPHA

Note on normal maps:
    glTF uses OpenGL-style normal maps (Y-up). Godot also uses OpenGL-style
    by default, so no Y-channel flip is needed when importing from GLB.
"""

# Material property mapping as structured data for programmatic use
MATERIAL_MAP = {
    "base_color": "albedo_color",
    "base_color_texture": "albedo_texture",
    "metallic": "metallic",
    "roughness": "roughness",
    "normal_texture": "normal_texture",
    "normal_scale": "normal_scale",
    "emissive_color": "emission",
    "emissive_texture": "emission_texture",
    "occlusion_texture": "ao_texture",
}

ALPHA_MODE_MAP = {
    "OPAQUE": "TRANSPARENCY_DISABLED",
    "MASK": "TRANSPARENCY_ALPHA_SCISSOR",
    "BLEND": "TRANSPARENCY_ALPHA",
}
