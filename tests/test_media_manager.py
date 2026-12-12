import json
import unittest
from pathlib import Path

from media_manager import ROOT, build_caption, wrap_text


class MediaManagerTests(unittest.TestCase):
    def test_project_catalog_has_unique_ids_and_required_fields(self):
        catalog = json.loads((ROOT / "config" / "projects.json").read_text(encoding="utf-8"))
        projects = catalog["projects"]
        self.assertTrue(projects)
        ids = [project["id"] for project in projects]
        self.assertEqual(len(ids), len(set(ids)))
        required = {"id", "name", "category", "headline", "description", "cta"}
        for project in projects:
            self.assertTrue(required.issubset(project))

    def test_caption_contains_project_details_and_hashtags(self):
        project = {
            "name": "Sinov loyiha",
            "description": "O'zbekcha tavsif",
        }
        caption = build_caption(project)
        self.assertIn("Sinov loyiha", caption)
        self.assertIn("O'zbekcha tavsif", caption)
        self.assertIn("#BEKIUZ", caption)

    def test_wrap_text_keeps_all_words(self):
        from PIL import Image, ImageDraw, ImageFont

        draw = ImageDraw.Draw(Image.new("RGB", (500, 200)))
        font = ImageFont.load_default()
        lines = wrap_text(draw, "BEKIUZ yangi texnologik loyiha", font, 90)
        self.assertGreater(len(lines), 1)
        self.assertEqual(" ".join(lines), "BEKIUZ yangi texnologik loyiha")

    def test_wrap_text_handles_empty_text(self):
        from PIL import Image, ImageDraw, ImageFont

        draw = ImageDraw.Draw(Image.new("RGB", (100, 100)))
        self.assertEqual(wrap_text(draw, "", ImageFont.load_default(), 80), [])


if __name__ == "__main__":
    unittest.main()
