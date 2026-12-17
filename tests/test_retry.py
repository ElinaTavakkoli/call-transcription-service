import unittest
import tempfile
import requests

from pathlib import Path
from unittest.mock import Mock, patch

from main import process_file


class TestRetry(unittest.TestCase):

    def test_retry_uses_cached_transcription(self):

        with tempfile.TemporaryDirectory() as temp:

            root = Path(temp)

            processed_dir = root / "processed"
            processed_dir.mkdir()

            audio_file = (
                root / "out-09000000000-20261209-143015.mp3"
            )

            audio_file.touch()

            stat = audio_file.stat()

            signature = (
                stat.st_size,
                stat.st_mtime_ns
            )

            cache = {}

            transcriber = Mock()

            transcriber.transcribe.return_value = (
                "سلام، این یک تماس آزمایشی است."
            )

            with patch(
                "main.PROCESSED_DIR",
                processed_dir
            ), patch(
                "main.send_to_api",
                side_effect=[
                    requests.exceptions.ReadTimeout(
                        "Simulated timeout"
                    ),
                    200
                ]
            ) as mock_api:

                # First attempt: API fails.
                process_file(
                    audio_file,
                    transcriber,
                    cache,
                    signature
                )

                self.assertTrue(audio_file.exists())
                self.assertIn(audio_file, cache)

                # Second attempt: API succeeds.
                process_file(
                    audio_file,
                    transcriber,
                    cache,
                    signature
                )

                self.assertFalse(audio_file.exists())

                self.assertTrue(
                    (processed_dir / audio_file.name).exists()
                )

                self.assertNotIn(audio_file, cache)

                self.assertEqual(
                    transcriber.transcribe.call_count,
                    1
                )

                self.assertEqual(
                    mock_api.call_count,
                    2
                )


if __name__ == "__main__":
    unittest.main()