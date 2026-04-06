"""Tests for asset tree and resolve."""

import numpy as np
import pytest

from kiln.core.material import Color, PBRMaterial
from kiln.core.primitives import Box
from kiln.core.transform import Transform3D, Vec3
from kiln.core.tree import Asset, AssetNode, resolve


class TestAssetNode:
    def test_add_child(self):
        root = AssetNode(name="root")
        child = AssetNode(name="child")
        result = root.add(child)
        assert result is root
        assert len(root.children) == 1
        assert root.children[0].name == "child"

    def test_empty_node(self):
        node = AssetNode(name="group")
        assert node.primitive is None
        assert node.material is None
        assert node.children == []


class TestResolve:
    def test_single_primitive(self):
        mat = PBRMaterial(name="test")
        root = AssetNode(name="box", primitive=Box(), material=mat)
        asset = Asset(name="test", root=root)
        resolved = resolve(asset)
        assert len(resolved) == 1
        assert resolved[0].name == "box"
        assert resolved[0].material is mat
        assert resolved[0].mesh.vertex_count() == 24

    def test_nested_children(self):
        mat = PBRMaterial(name="m")
        root = AssetNode(name="root", children=[
            AssetNode(name="a", primitive=Box(), material=mat),
            AssetNode(name="b", primitive=Box(), material=mat),
        ])
        asset = Asset(name="test", root=root)
        resolved = resolve(asset)
        assert len(resolved) == 2
        assert {r.name for r in resolved} == {"a", "b"}

    def test_transform_applied(self):
        mat = PBRMaterial(name="m")
        root = AssetNode(
            name="box",
            primitive=Box(1.0, 1.0, 1.0),
            material=mat,
            transform=Transform3D(position=Vec3(10.0, 0.0, 0.0)),
        )
        asset = Asset(name="test", root=root)
        resolved = resolve(asset)
        # All vertices should be shifted +10 on X
        assert resolved[0].mesh.vertices[:, 0].min() == pytest.approx(9.5, abs=1e-4)
        assert resolved[0].mesh.vertices[:, 0].max() == pytest.approx(10.5, abs=1e-4)

    def test_empty_root(self):
        root = AssetNode(name="empty")
        asset = Asset(name="test", root=root)
        resolved = resolve(asset)
        assert len(resolved) == 0

    def test_group_node_not_resolved(self):
        """Group nodes (no primitive) should not produce meshes."""
        root = AssetNode(name="group", children=[
            AssetNode(name="leaf", primitive=Box(), material=PBRMaterial(name="m")),
        ])
        asset = Asset(name="test", root=root)
        resolved = resolve(asset)
        assert len(resolved) == 1
        assert resolved[0].name == "leaf"

    def test_nested_transforms(self):
        mat = PBRMaterial(name="m")
        root = AssetNode(
            name="parent",
            transform=Transform3D(position=Vec3(5.0, 0.0, 0.0)),
            children=[
                AssetNode(
                    name="child",
                    primitive=Box(1.0, 1.0, 1.0),
                    material=mat,
                    transform=Transform3D(position=Vec3(3.0, 0.0, 0.0)),
                ),
            ],
        )
        asset = Asset(name="test", root=root)
        resolved = resolve(asset)
        # Child should be at x=5+3=8
        assert resolved[0].mesh.vertices[:, 0].min() == pytest.approx(7.5, abs=1e-4)
        assert resolved[0].mesh.vertices[:, 0].max() == pytest.approx(8.5, abs=1e-4)
