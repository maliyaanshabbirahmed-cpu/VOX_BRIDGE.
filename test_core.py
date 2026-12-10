import io
import wave
import unittest

from core.audio_processor import combine_wav_files
from core.speech_engine import _ssml
from core.text_processor import split_text, validate_english_text


def make_wav(frames: bytes):
    output = io.BytesIO()
    with wave.open(output, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(24000)
        wav.writeframes(frames)
    return output.getvalue()


class CoreTests(unittest.TestCase):
    def test_empty_text_rejected(self):
        self.assertFalse(validate_english_text(" ")[0])

    def test_english_text_accepted(self):
        self.assertTrue(validate_english_text("Hello, how are you?")[0])

    def test_non_english_script_rejected(self):
        self.assertFalse(validate_english_text("السلام عليكم")[0])

    def test_split_preserves_content_and_limit(self):
        text = ("This is a sentence. " * 500).strip()
        parts = split_text(text, 300)
        self.assertTrue(all(len(part) <= 300 for part in parts))
        self.assertEqual(" ".join(parts), text)

    def test_split_rejects_invalid_limit(self):
        with self.assertRaises(ValueError):
            split_text("Hello", 0)

    def test_ssml_escapes_markup(self):
        result = _ssml("Tom & Jerry <hello>", "ur-PK-UzmaNeural", "ur-PK", "0%")
        self.assertIn("Tom &amp; Jerry &lt;hello&gt;", result)

    def test_wav_segments_combine(self):
        merged = combine_wav_files(
            [make_wav(b"\x00\x00" * 10), make_wav(b"\x01\x00" * 10)]
        )
        with wave.open(io.BytesIO(merged), "rb") as wav:
            self.assertEqual(wav.getnframes(), 20)

    def test_empty_wav_list_rejected(self):
        with self.assertRaises(ValueError):
            combine_wav_files([])


if __name__ == "__main__":
    unittest.main()
