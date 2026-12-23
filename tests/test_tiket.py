import unittest

from models import TiketEkonomi, TiketVIP


class TiketTests(unittest.TestCase):
    def test_tiket_ekonomi_menggunakan_harga_dasar(self):
        tiket = TiketEkonomi("tk001", 120_000, "a1")
        self.assertEqual(tiket.kode_tiket, "TK001")
        self.assertEqual(tiket.nomor_kursi, "A1")
        self.assertEqual(tiket.hitung_harga_akhir(), 120_000)

    def test_tiket_vip_menambahkan_lima_puluh_persen(self):
        tiket = TiketVIP("TV001", 120_000, "V1")
        self.assertEqual(tiket.hitung_harga_akhir(), 180_000)
        self.assertIn("Rp180.000", str(tiket))

    def test_harga_tidak_valid_ditolak(self):
        with self.assertRaises(ValueError):
            TiketEkonomi("TK001", 0, "A1")


if __name__ == "__main__":
    unittest.main()
