"""Tests for primitive mesh generation."""

import numpy as np
import pytest

from kiln.core.primitives import Box, Cylinder, Plane, Sphere, Wedge, generate


class TestBox:
    def test_vertex_count(self):
        mesh = generate(Box())
        assert mesh.vertex_count() == 24  # 6 faces * 4 verts

    def test_triangle_count(self):
        mesh = generate(Box())
        assert mesh.triangle_count() == 12  # 6 faces * 2 triangles

    def test_normals_are_unit_length(self):
        mesh = generate(Box())
        lengths = np.linalg.norm(mesh.normals, axis=1)
        np.testing.assert_allclose(lengths, 1.0, atol=1e-6)

    def test_uvs_in_01_range(self):
        mesh = generate(Box())
        assert mesh.uvs.min() >= -1e-6
        assert mesh.uvs.max() <= 1.0 + 1e-6

    def test_custom_dimensions(self):
        mesh = generate(Box(width=2.0, height=3.0, depth=4.0))
        assert mesh.vertices[:, 0].max() == pytest.approx(1.0)  # half width
        assert mesh.vertices[:, 1].max() == pytest.approx(1.5)  # half height
        assert mesh.vertices[:, 2].max() == pytest.approx(2.0)  # half depth

    def test_deterministic(self):
        m1 = generate(Box(1.0, 2.0, 3.0))
        m2 = generate(Box(1.0, 2.0, 3.0))
        np.testing.assert_array_equal(m1.vertices, m2.vertices)
        np.testing.assert_array_equal(m1.normals, m2.normals)
        np.testing.assert_array_equal(m1.uvs, m2.uvs)
        np.testing.assert_array_equal(m1.indices, m2.indices)


class TestCylinder:
    def test_default_segments(self):
        mesh = generate(Cylinder())
        # Side: (16+1)*2 = 34, top cap: 1+16 = 17, bottom cap: 1+16 = 17
        assert mesh.vertex_count() == 34 + 17 + 17

    def test_triangle_count(self):
        mesh = generate(Cylinder(segments=16))
        # Side: 16*2 = 32, top cap: 16, bottom cap: 16
        assert mesh.triangle_count() == 32 + 16 + 16

    def test_normals_are_unit_length(self):
        mesh = generate(Cylinder())
        lengths = np.linalg.norm(mesh.normals, axis=1)
        np.testing.assert_allclose(lengths, 1.0, atol=1e-6)

    def test_radius_and_height(self):
        mesh = generate(Cylinder(radius=1.0, height=2.0))
        assert mesh.vertices[:, 1].max() == pytest.approx(1.0)
        assert mesh.vertices[:, 1].min() == pytest.approx(-1.0)


class TestSphere:
    def test_vertex_count(self):
        mesh = generate(Sphere(rings=4, segments=8))
        expected = (4 + 1) * (8 + 1)  # (rings+1) * (segments+1)
        assert mesh.vertex_count() == expected

    def test_normals_are_unit_length(self):
        mesh = generate(Sphere())
        lengths = np.linalg.norm(mesh.normals, axis=1)
        np.testing.assert_allclose(lengths, 1.0, atol=1e-6)

    def test_radius(self):
        mesh = generate(Sphere(radius=2.0))
        distances = np.linalg.norm(mesh.vertices, axis=1)
        np.testing.assert_allclose(distances, 2.0, atol=1e-5)


class TestPlane:
    def test_vertex_count(self):
        mesh = generate(Plane(subdivisions_w=2, subdivisions_d=3))
        assert mesh.vertex_count() == 3 * 4  # (2+1) * (3+1)

    def test_triangle_count(self):
        mesh = generate(Plane(subdivisions_w=2, subdivisions_d=3))
        assert mesh.triangle_count() == 2 * 3 * 2  # w * d * 2

    def test_y_is_zero(self):
        mesh = generate(Plane())
        np.testing.assert_allclose(mesh.vertices[:, 1], 0.0, atol=1e-7)

    def test_normals_point_up(self):
        mesh = generate(Plane())
        np.testing.assert_allclose(mesh.normals, [[0, 1, 0]] * mesh.vertex_count(), atol=1e-7)


class TestWedge:
    def test_has_geometry(self):
        mesh = generate(Wedge())
        assert mesh.vertex_count() > 0
        assert mesh.triangle_count() > 0

    def test_normals_are_unit_length(self):
        mesh = generate(Wedge())
        lengths = np.linalg.norm(mesh.normals, axis=1)
        np.testing.assert_allclose(lengths, 1.0, atol=1e-6)

    def test_uvs_in_01_range(self):
        mesh = generate(Wedge())
        assert mesh.uvs.min() >= -1e-6
        assert mesh.uvs.max() <= 1.0 + 1e-6
