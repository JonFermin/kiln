"""Tests for GLB export."""

import tempfile
from pathlib import Path

import trimesh

from kiln.core.export.gltf import export_glb
from kiln.core.material import Color, PBRMaterial
from kiln.core.primitives import Box, Cylinder
from kiln.core.transform import Transform3D, Vec3
from kiln.core.tree import Asset, AssetNode


class TestGLBExport:
    def test_export_creates_file(self):
        mat = PBRMaterial(name="test_mat", base_color=Color(1, 0, 0))
        root = AssetNode(name="box", primitive=Box(), material=mat)
        asset = Asset(name="test_export", root=root)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.glb"
            export_glb(asset, path)
            assert path.exists()
            assert path.stat().st_size > 0

    def test_exported_glb_is_valid(self):
        mat = PBRMaterial(name="test_mat")
        root = AssetNode(name="box", primitive=Box(), material=mat)
        asset = Asset(name="test_export", root=root)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.glb"
            export_glb(asset, path)
            # Re-import with trimesh to verify
            scene = trimesh.load(str(path))
            assert scene is not None

    def test_multi_mesh_export(self):
        mat1 = PBRMaterial(name="mat1", base_color=Color(1, 0, 0))
        mat2 = PBRMaterial(name="mat2", base_color=Color(0, 0, 1))
        root = AssetNode(name="root", children=[
            AssetNode(name="box", primitive=Box(), material=mat1),
            AssetNode(name="cylinder", primitive=Cylinder(), material=mat2,
                      transform=Transform3D(position=Vec3(2, 0, 0))),
        ])
        asset = Asset(name="multi", root=root)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "multi.glb"
            export_glb(asset, path)
            assert path.exists()
            scene = trimesh.load(str(path))
            assert scene is not None
