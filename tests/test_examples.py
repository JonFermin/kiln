"""Tests for example asset definitions: verify they resolve and export without errors."""

import tempfile
from pathlib import Path

import numpy as np

from kiln.core.export.gltf import export_glb
from kiln.core.tree import resolve


class TestBarrelExample:
    def test_resolves(self):
        from examples.barrel import barrel
        resolved = resolve(barrel)
        assert len(resolved) == 4  # body + 3 bands
        for rm in resolved:
            assert rm.mesh.vertex_count() > 0
            assert rm.material is not None

    def test_exports(self):
        from examples.barrel import barrel
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "barrel.glb"
            export_glb(barrel, path)
            assert path.exists()


class TestCrateExample:
    def test_resolves(self):
        from examples.crate import crate
        resolved = resolve(crate)
        assert len(resolved) == 7  # body + 4 corners + 2 bands
        for rm in resolved:
            assert rm.mesh.vertex_count() > 0

    def test_exports(self):
        from examples.crate import crate
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "crate.glb"
            export_glb(crate, path)
            assert path.exists()


class TestWallExample:
    def test_resolves(self):
        from examples.wall_module import wall
        resolved = resolve(wall)
        assert len(resolved) == 3  # main wall + base trim + top trim

    def test_exports(self):
        from examples.wall_module import wall
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wall.glb"
            export_glb(wall, path)
            assert path.exists()


class TestSwordExample:
    def test_resolves(self):
        from examples.sword import sword
        resolved = resolve(sword)
        assert len(resolved) == 4  # blade + guard + grip + pommel

    def test_exports(self):
        from examples.sword import sword
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sword.glb"
            export_glb(sword, path)
            assert path.exists()


class TestDeterminism:
    def test_barrel_is_deterministic(self):
        from examples.barrel import barrel
        r1 = resolve(barrel)
        r2 = resolve(barrel)
        for a, b in zip(r1, r2):
            np.testing.assert_array_equal(a.mesh.vertices, b.mesh.vertices)
            np.testing.assert_array_equal(a.mesh.normals, b.mesh.normals)
            np.testing.assert_array_equal(a.mesh.uvs, b.mesh.uvs)
            np.testing.assert_array_equal(a.mesh.indices, b.mesh.indices)
