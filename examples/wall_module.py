"""Example: A modular wall piece with plaster and brick trim."""

from kiln import (
    Box,
    Color,
    PBRMaterial,
    Transform3D,
    Vec3,
    asset,
    export_glb,
    node,
)

wall_plaster = PBRMaterial(
    name="wall_plaster",
    base_color=Color(0.85, 0.82, 0.75),
    roughness=0.9,
    metallic=0.0,
)

wall_brick = PBRMaterial(
    name="wall_brick",
    base_color=Color(0.6, 0.3, 0.2),
    roughness=0.85,
    metallic=0.0,
)

wall = asset("wall_module")
wall.root = node("wall_root", children=[
    node("main_wall",
         primitive=Box(2.0, 3.0, 0.3),
         material=wall_plaster),
    node("base_trim",
         primitive=Box(2.0, 0.3, 0.35),
         material=wall_brick,
         transform=Transform3D(position=Vec3(0, -1.35, 0))),
    node("top_trim",
         primitive=Box(2.0, 0.15, 0.35),
         material=wall_brick,
         transform=Transform3D(position=Vec3(0, 1.5, 0))),
])

if __name__ == "__main__":
    export_glb(wall, "wall_module.glb")
    print("Exported wall_module.glb")
