"""Regression checks for discovering profiles and exporting the documented HappyWan example."""
import json
from pathlib import Path
import re
import unittest


REFERENCES = Path(__file__).resolve().parents[1] / "video-directing" / "references"


class VideoModelGuideTests(unittest.TestCase):
    def test_all_profiles_are_reachable_in_the_installed_folder(self):
        index = (REFERENCES / "video-models.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\((video-models/[\w-]+\.md)\)", index)
        profiles = {path.relative_to(REFERENCES).as_posix()
                    for path in (REFERENCES / "video-models").glob("*.md")}
        self.assertTrue(profiles)
        self.assertEqual(set(links), profiles)
        entry = (REFERENCES.parent / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("](references/video-models.md)", entry)
        for link in profiles:
            with self.subTest(link=link):
                content = (REFERENCES / link).read_text(encoding="utf-8")
                self.assertRegex(content, r"checked \d{4}-\d{2}-\d{2}")
                self.assertRegex(content, r"\]\(https://")

    def test_happywan_frame_example_leaves_reference_and_planning_fields_out(self):
        profile = (REFERENCES / "video-models" / "happywan.md").read_text(encoding="utf-8")
        request = json.loads(re.search(r"```json\n(.*?)\n```", profile, re.DOTALL).group(1))
        self.assertEqual(request["model"], "happywan")
        self.assertEqual(set(request), {"model", "input", "parameters"})
        self.assertTrue(request["input"]["prompt"].strip())
        self.assertEqual([item["type"] for item in request["input"]["media"]], ["first_frame"])
        self.assertTrue(request["input"]["media"][0]["url"].startswith("https://"))
        self.assertIs(request["parameters"]["audio"], False)
        self.assertIn(request["parameters"]["duration"], range(2, 46))


if __name__ == "__main__":
    unittest.main()
