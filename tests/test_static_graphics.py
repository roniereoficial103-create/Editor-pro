import tempfile
import unittest
from pathlib import Path
from PIL import Image

from static_graphics import create_overlay


class StaticGraphicsTests(unittest.TestCase):
    def test_creates_transparent_full_frame_overlay(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "overlay.png"
            result = create_overlay(path, 2, width=720, height=1280)
            self.assertEqual(result, str(path))
            self.assertTrue(path.is_file())
            with Image.open(path) as image:
                self.assertEqual(image.size, (720, 1280))
                self.assertEqual(image.mode, "RGBA")
                self.assertEqual(image.getpixel((360, 640))[3], 0)
                self.assertGreater(image.getbbox()[2], 0)

    def test_long_headline_renders_without_overflowing_canvas(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "headline.png"
            create_overlay(path, 3, width=720, height=1280,
                           label="UMA HEADLINE EDITORIAL LONGA COM MAIS DE UMA LINHA")
            with Image.open(path) as image:
                self.assertEqual(image.size, (720, 1280))
                self.assertEqual(image.mode, "RGBA")

    def test_rejects_too_small_canvas(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                create_overlay(Path(folder) / "bad.png", 1, 100, 100)


if __name__ == "__main__":
    unittest.main()
