"""Example: A wooden barrel with metal bands."""

from kiln import (
    Color,
    Cylinder,
    PBRMaterial,
    Transform3D,
    Vec3,
    asset,
    export_glb,
    node,
)

barrel_wood = PBRMaterial(
    name="barrel_wood",
    base_color=Color(0.5, 0.35, 0.2),
    roughness=0.85,
    metallic=0.0,
)

barrel_metal = PBRMaterial(
    name="barrel_metal",
    base_color=Color(0.25, 0.25, 0.25),
    roughness=0.35,
    metallic=0.95,
)

barrel = asset("barrel")
barrel.root = node("barrel_root", children=[
    node("body",
         primitive=Cylinder(radius=0.4, height=1.2, segments=24),
         material=barrel_wood),
    node("band_top",
         primitive=Cylinder(radius=0.42, height=0.05, segments=24),
         material=barrel_metal,
         transform=Transform3D(position=Vec3(0, 0.45, 0))),
    node("band_mid",
         primitive=Cylinder(radius=0.42, height=0.05, segments=24),
         material=barrel_metal,
         transform=Transform3D(position=Vec3(0, 0.0, 0))),
    node("band_bottom",
         primitive=Cylinder(radius=0.42, height=0.05, segments=24),
         material=barrel_metal,
         transform=Transform3D(position=Vec3(0, -0.45, 0))),
])

if __name__ == "__main__":
    export_glb(barrel, "barrel.glb")
    print("Exported barrel.glb")
