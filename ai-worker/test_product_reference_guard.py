import unittest
from product_reference_guard import validate_product_reference

class ProductReferenceGuardTests(unittest.TestCase):
    def test_recognizes_jpeg_png_webp(self):
        self.assertEqual(validate_product_reference(b"\xff\xd8\xffdata")["format"],"jpeg")
        self.assertEqual(validate_product_reference(b"\x89PNG\r\n\x1a\ndata")["format"],"png")
        self.assertEqual(validate_product_reference(b"RIFFxxxxWEBPdata")["format"],"webp")
    def test_rejects_unknown_and_invalid_webp(self):
        with self.assertRaises(ValueError): validate_product_reference(b"not-image")
        with self.assertRaises(ValueError): validate_product_reference(b"RIFFxxxxNOPE")
if __name__ == "__main__": unittest.main()
