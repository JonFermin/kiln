"""Tests for material definitions."""

from kiln.core.material import Color, PBRMaterial, TextureRef


class TestColor:
    def test_defaults(self):
        c = Color()
        assert c.r == 0.8
        assert c.g == 0.8
        assert c.b == 0.8
        assert c.a == 1.0

    def test_to_tuple(self):
        c = Color(0.1, 0.2, 0.3, 0.4)
        assert c.to_tuple() == (0.1, 0.2, 0.3, 0.4)

    def test_to_rgb(self):
        c = Color(0.1, 0.2, 0.3)
        assert c.to_rgb() == (0.1, 0.2, 0.3)

    def test_frozen(self):
        c = Color()
        try:
            c.r = 0.5  # type: ignore
            assert False, "Should raise FrozenInstanceError"
        except AttributeError:
            pass


class TestPBRMaterial:
    def test_defaults(self):
        mat = PBRMaterial(name="test")
        assert mat.metallic == 0.0
        assert mat.roughness == 0.5
        assert mat.alpha_mode == "OPAQUE"
        assert mat.base_color_texture is None

    def test_with_texture(self):
        tex = TextureRef(path="textures/wood.png", tiling=(2.0, 2.0))
        mat = PBRMaterial(name="wood", base_color_texture=tex)
        assert mat.base_color_texture is not None
        assert mat.base_color_texture.path == "textures/wood.png"
        assert mat.base_color_texture.tiling == (2.0, 2.0)

    def test_frozen(self):
        mat = PBRMaterial(name="test")
        try:
            mat.metallic = 1.0  # type: ignore
            assert False, "Should raise FrozenInstanceError"
        except AttributeError:
            pass
