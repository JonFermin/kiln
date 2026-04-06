"""Example: A wooden crate with metal reinforcements."""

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

wood = PBRMaterial(
    name="crate_wood",
    base_color=Color(0.45, 0.3, 0.15),
    roughness=0.8,
    metallic=0.0,
)

metal = PBRMaterial(
    name="crate_metal",
    base_color=Color(0.3, 0.3, 0.3),
    roughness=0.4,
    metallic=0.9,
)

crate = asset("crate")
crate.root = node("crate_root", children=[
    node("body", primitive=Box(1.0, 1.0, 1.0), material=wood),
    # Corner reinforcements
    node("corner_fl", primitive=Box(0.05, 1.02, 0.05), material=metal,
         transform=Transform3D(position=Vec3(0.5, 0, 0.5))),
    node("corner_fr", primitive=Box(0.05, 1.02, 0.05), material=metal,
         transform=Transform3D(position=Vec3(-0.5, 0, 0.5))),
    node("corner_bl", primitive=Box(0.05, 1.02, 0.05), material=metal,
         transform=Transform3D(position=Vec3(0.5, 0, -0.5))),
    node("corner_br", primitive=Box(0.05, 1.02, 0.05), material=metal,
         transform=Transform3D(position=Vec3(-0.5, 0, -0.5))),
    # Horizontal bands
    node("band_top", primitive=Box(1.02, 0.05, 1.02), material=metal,
         transform=Transform3D(position=Vec3(0, 0.5, 0))),
    node("band_bottom", primitive=Box(1.02, 0.05, 1.02), material=metal,
         transform=Transform3D(position=Vec3(0, -0.5, 0))),
])

if __name__ == "__main__":
    export_glb(crate, "crate.glb")
    print("Exported crate.glb")
