import unittest

from utils import format_rupiah, valid_nama


class ValidasiTests(unittest.TestCase):
    def test_valid_nama_menerima_nama_non_kosong(self):
        self.assertTrue(valid_nama("Ayu"))
        self.assertFalse(valid_nama("  "))
        self.assertFalse(valid_nama(None))

    def test_format_rupiah_menggunakan_pemisah_ribuan_indonesia(self):
        self.assertEqual(format_rupiah(1_250_000), "Rp1.250.000")


if __name__ == "__main__":
    unittest.main()
