import tempfile
import unittest
import wave
from pathlib import Path

from autopilot.cinematic_media import GeminiMedia, MediaError


class SpeechMediaContractTests(unittest.TestCase):
    def test_pcm_sample_rate_is_parsed_and_written(self):
        class FakeMedia(GeminiMedia):
            def request(self, model, parts, config, kind):
                self.parts = parts
                return "audio/L16; rate=24000", b"\\x00\\x00" * 2400

        media = FakeMedia("test-key")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "voice.wav"
            media.speech("model", "Hindi")( "नमस्ते", output)
            with wave.open(str(output), "rb") as audio:
                self.assertEqual(audio.getframerate(), 24000)
                self.assertEqual(audio.getnframes(), 2400)
        self.assertIn("\\nनमस्ते", media.parts[0]["text"])

    def test_unexpected_pcm_sample_rate_is_rejected(self):
        class FakeMedia(GeminiMedia):
            def request(self, model, parts, config, kind):
                return "audio/L16; rate=16000", b"\\x00\\x00" * 2400

        media = FakeMedia("test-key")
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(MediaError, "sample rate"):
                media.speech("model", "Hindi")("नमस्ते", Path(directory) / "voice.wav")


if __name__ == "__main__":
    unittest.main()
