import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

import tts


class TextToSpeechTests(unittest.TestCase):
    @patch("tts.urlopen")
    def test_request_and_audio_response(self, mock_open):
        response = MagicMock()
        response.read.return_value = b"fake-mp3"
        mock_open.return_value.__enter__.return_value = response

        self.assertEqual(tts.synthesize("Hello, world!", "test-key"), b"fake-mp3")
        request = mock_open.call_args.args[0]
        self.assertEqual(request.get_method(), "POST")
        self.assertIn("/v1/text-to-speech/" + tts.DEFAULT_VOICE, request.full_url)
        self.assertIn("output_format=mp3_44100_128", request.full_url)
        self.assertEqual(request.get_header("Xi-api-key"), "test-key")
        self.assertEqual(json.loads(request.data), {
            "text": "Hello, world!",
            "model_id": tts.DEFAULT_MODEL,
        })

    @patch("tts.urlopen")
    def test_auth_error(self, mock_open):
        mock_open.side_effect = HTTPError("https://example.com", 401, "", {}, None)
        with self.assertRaisesRegex(RuntimeError, "HTTP 401"):
            tts.synthesize("Hello", "test-key")

    @patch("tts.urlopen")
    def test_network_error(self, mock_open):
        mock_open.side_effect = URLError("offline")
        with self.assertRaisesRegex(RuntimeError, "Unable to connect"):
            tts.synthesize("Hello", "test-key")

    def test_empty_text(self):
        with self.assertRaisesRegex(ValueError, "Text cannot be empty"):
            tts.synthesize(" ", "test-key")

    @patch.dict("os.environ", {"ELEVENLABS_API_KEY": "test-key"})
    @patch("tts.synthesize", return_value=b"fake-mp3")
    def test_cli_saves_audio(self, mock_synthesize):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "hello.mp3"
            self.assertEqual(tts.main(["Hello", "-o", str(output)]), 0)
            self.assertEqual(output.read_bytes(), b"fake-mp3")
            mock_synthesize.assert_called_once_with(
                "Hello", "test-key", tts.DEFAULT_VOICE, tts.DEFAULT_MODEL
            )

    @patch.dict("os.environ", {"ELEVENLABS_API_KEY": "test-key"})
    @patch("tts.synthesize", return_value=b"fake-mp3")
    def test_personalized_demo(self, mock_synthesize):
        with tempfile.TemporaryDirectory() as temp:
            self.assertEqual(tts.main(["--demo", "-o", str(Path(temp) / "demo.mp3")]), 0)
            mock_synthesize.assert_called_once_with(
                tts.DEMO_TEXT, "test-key", tts.DEFAULT_VOICE, tts.DEFAULT_MODEL
            )


if __name__ == "__main__":
    unittest.main()
