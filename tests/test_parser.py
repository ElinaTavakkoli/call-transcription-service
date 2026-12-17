import unittest

from parser import parse_filename


class TestFilenameParser(unittest.TestCase):

    def test_valid_wav(self):
        result = parse_filename(
            "out-09121234567-20261209-143015.wav"
        )

        self.assertEqual(result, {
            "phone": "09121234567",
            "date": "2026-12-09",
            "time": "14:30:15"
        })

    def test_valid_mp3(self):
        result = parse_filename(
            "out-09000000000-20261209-143015.mp3"
        )

        self.assertEqual(
            result["phone"], "09000000000"
        )

    def test_uppercase_extension(self):
        result = parse_filename(
            "out-09121234567-20261209-143015.WAV"
        )

        self.assertEqual(
            result["phone"], "09121234567"
        )

    def test_invalid_filename(self):
        with self.assertRaises(ValueError):
            parse_filename("audio.mp3")

    def test_invalid_phone(self):
        with self.assertRaises(ValueError):
            parse_filename(
                "out-09123-20261209-143015.wav"
            )

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            parse_filename(
                "out-09121234567-20260230-143015.wav"
            )

    def test_invalid_time(self):
        with self.assertRaises(ValueError):
            parse_filename(
                "out-09121234567-20261209-253015.wav"
            )

    def test_invalid_extension(self):
        with self.assertRaises(ValueError):
            parse_filename(
                "out-09121234567-20261209-143015.txt"
            )


if __name__ == "__main__":
    unittest.main()