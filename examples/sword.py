"""Example: A simple stylized sword."""

from kiln import (
    Box,
    Color,
    Cylinder,
    PBRMaterial,
    Sphere,
    Transform3D,
    Vec3,
    asset,
    export_glb,
    node,
)

blade_mat = PBRMaterial(
    name="blade",
    base_color=Color(0.8, 0.8, 0.85),
    roughness=0.15,
    metallic=1.0,
)

guard_mat = PBRMaterial(
    name="guard",
    base_color=Color(0.6, 0.5, 0.1),
    roughness=0.3,
    metallic=0.9,
)

grip_mat = PBRMaterial(
    name="grip",
    base_color=Color(0.2, 0.1, 0.05),
    roughness=0.9,
    metallic=0.0,
)

pommel_mat = PBRMaterial(
    name="pommel",
    base_color=Color(0.6, 0.5, 0.1),
    roughness=0.3,
    metallic=0.9,
)

sword = asset("sword")
sword.root = node("sword_root", children=[
    node("blade",
         primitive=Box(0.06, 1.0, 0.01),
         material=blade_mat,
         transform=Transform3D(position=Vec3(0, 0.7, 0))),
    node("guard",
         primitive=Box(0.25, 0.04, 0.06),
         material=guard_mat,
         transform=Transform3D(position=Vec3(0, 0.15, 0))),
    node("grip",
         primitive=Cylinder(radius=0.02, height=0.25, segments=8),
         material=grip_mat,
         transform=Transform3D(position=Vec3(0, 0.0, 0))),
    node("pommel",
         primitive=Sphere(radius=0.03, segments=8, rings=6),
         material=pommel_mat,
         transform=Transform3D(position=Vec3(0, -0.15, 0))),
])

if __name__ == "__main__":
    export_glb(sword, "sword.glb")
    print("Exported sword.glb")
