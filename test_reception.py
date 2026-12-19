import importlib.util
import tempfile
import unittest
import wave
from pathlib import Path

from reception import face_present, listen, read_audio, reply


class DeskTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def silence(self, rate=16000, seconds=1):
        path = self.root / "silence.wav"
        with wave.open(str(path), "wb") as output:
            output.setparams((1, 2, rate, 0, "NONE", ""))
            output.writeframes(bytes(rate * 2 * seconds))
        return path

    def test_menu(self):
        self.assertIn("host", reply(" MEETING!"))
        self.assertIn("receptionist", reply("unknown"))
        self.assertEqual(reply("stop"), "Goodbye.")

    def test_audio_format(self):
        self.assertEqual(len(read_audio(self.silence())), 32000)
        for rate, seconds in [(8000, 1), (16000, 11), (16000, 0)]:
            with self.assertRaises(ValueError):
                read_audio(self.silence(rate, seconds))

    @unittest.skipUnless(importlib.util.find_spec("pocketsphinx"), "speech extra required")
    def test_silence(self):
        self.assertEqual(listen(self.silence()), "")

    @unittest.skipUnless(importlib.util.find_spec("cv2"), "image extra required")
    def test_blank_image(self):
        path = self.root / "empty.pgm"
        path.write_bytes(b"P5\n100 100\n255\n" + bytes(10000))
        self.assertFalse(face_present(path))
