import tempfile
import threading
import unittest
from pathlib import Path

from PIL import Image
from pypdf import PdfReader
from convert_v8 import _photos_to_pdf


class PhotosPdfTests(unittest.TestCase):
    def test_pages_order_orientation_and_transparency(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            wide, tall = folder / 'wide.png', folder / 'tall.jpg'
            Image.new('RGBA', (120, 60), (255, 0, 0, 0)).save(wide)
            image = Image.new('RGB', (40, 80), 'blue')
            exif = image.getexif(); exif[274] = 6
            image.save(tall, exif=exif)
            output = folder / 'result.pdf'
            self.assertTrue(_photos_to_pdf([wide, tall], output, threading.Event()))
            pages = PdfReader(output).pages
            self.assertEqual(len(pages), 2)
            self.assertGreater(float(pages[0].mediabox.width), float(pages[0].mediabox.height))
            self.assertGreater(float(pages[1].mediabox.width), float(pages[1].mediabox.height))

    def test_failure_and_cancellation_preserve_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp); output = folder / 'result.pdf'
            output.write_bytes(b'original')
            photo = folder / 'photo.png'; Image.new('RGB', (10, 20)).save(photo)
            cancel = threading.Event()
            with self.assertRaises(ValueError):
                _photos_to_pdf([photo, folder / 'missing.jpg'], output, cancel)
            self.assertEqual(output.read_bytes(), b'original')
            cancel.set()
            self.assertFalse(_photos_to_pdf([photo], output, cancel))
            self.assertEqual(output.read_bytes(), b'original')

if __name__ == '__main__':
    unittest.main()
