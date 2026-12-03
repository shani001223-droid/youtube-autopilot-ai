import tempfile
import unittest
from unittest.mock import patch

from autopilot.cinematic_media import generate_visuals


class CharacterReferenceRecoveryTests(unittest.TestCase):
    def test_png_parser_syntax_error_falls_back_without_crashing(self):
        warnings = []
        media = type("UnusedMedia", (), {
            "image": lambda *args, **kwargs: self.fail("invalid reference must skip AI generation")
        })()
        script = {
            "logline": "A fictional mystery",
            "scenes": [{"visual_prompt": "A foggy corridor"}],
        }
        with tempfile.TemporaryDirectory() as directory:
            with patch("autopilot.cinematic_media.Image.open", side_effect=SyntaxError("corrupt PNG header")):
                result = generate_visuals(
                    media, "test-model", script, ["foggy corridor"], directory,
                    character_reference="approved-character.png",
                    log=lambda level, message: warnings.append((level, message)),
                )
        self.assertEqual(result, [{"path": None, "video_id": None, "credit": None}])
        self.assertEqual(len(warnings), 1)
        self.assertEqual(warnings[0][0], "warning")
        self.assertIn("reference invalid", warnings[0][1])


if __name__ == "__main__":
    unittest.main()
