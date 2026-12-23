import unittest

from models import (ArmadaEksekutif, ArmadaSleeper, Pelanggan, TataLetakKursi,
                    TiketEksekutif, TiketSleeper, buat_armada, Admin)


class TataLetakTests(unittest.TestCase):
    def test_kapasitas_mengikuti_baris_dan_susunan(self):
        self.assertEqual(TataLetakKursi(10, "2-2").kapasitas, 40)
        self.assertEqual(TataLetakKursi(8, "2-1").kapasitas, 24)
        self.assertEqual(TataLetakKursi(8, "1-1").kapasitas, 16)

    def test_tambah_dan_kurangi_baris(self):
        t = TataLetakKursi(5, "2-2")
        t.tambah_baris(2)
        self.assertEqual(t.kapasitas, 28)
        t.kurangi_baris(3)
        self.assertEqual(t.kapasitas, 16)

    def test_nonaktifkan_kursi_mengurangi_kapasitas(self):
        t = TataLetakKursi(3, "2-2")
        t.nonaktifkan("3D")
        self.assertEqual(t.kapasitas, 11)
        self.assertNotIn("3D", t.daftar_label())
        t.balik("3D")
        self.assertEqual(t.kapasitas, 12)

    def test_ubah_susunan_membuang_kursi_nonaktif_yang_tidak_ada(self):
        t = TataLetakKursi(2, "2-2", ["1D"])
        t.ubah_susunan("1-1")
        self.assertEqual(t.kapasitas, 4)
        self.assertEqual(t.kursi_nonaktif, set())

    def test_batas_baris_dan_kursi_minimal(self):
        with self.assertRaises(ValueError):
            TataLetakKursi(0, "2-2")
        with self.assertRaises(ValueError):
            TataLetakKursi(2, "3-3")
        t = TataLetakKursi(1, "1-1")
        t.nonaktifkan("1A")
        with self.assertRaises(ValueError):
            t.nonaktifkan("1B")

    def test_serialisasi_bolak_balik(self):
        t = TataLetakKursi(4, "2-1", ["2C"])
        self.assertEqual(TataLetakKursi.dari_dict(t.ke_dict()).daftar_label(), t.daftar_label())

    def test_grid_memuat_lorong(self):
        baris = TataLetakKursi(1, "2-2").baris_grid()[0]
        self.assertEqual(baris, ["1A", "1B", None, "1C", "1D"])


class ArmadaTests(unittest.TestCase):
    def test_tiap_jenis_menerbitkan_kelas_tiket_sendiri(self):
        eks = ArmadaEksekutif("A1", "PO", "B 1 XX")
        slp = ArmadaSleeper("A2", "PO", "B 2 XX")
        tiket_e = eks.buat_tiket("J1-20300101", 100_000)
        tiket_s = slp.buat_tiket("J1-20300101", 100_000)
        self.assertIsInstance(tiket_e[0], TiketEksekutif)
        self.assertIsInstance(tiket_s[0], TiketSleeper)
        self.assertEqual(len(tiket_e), eks.kapasitas)
        self.assertEqual(tiket_e[0].hitung_harga_akhir(), 125_000)
        self.assertEqual(tiket_s[0].hitung_harga_akhir(), 180_000)

    def test_kode_tiket_unik_per_jadwal(self):
        a = ArmadaEksekutif("A1", "PO", "B 1 XX")
        kode = [t.kode_tiket for t in a.buat_tiket("J1-20300101", 100_000)]
        self.assertEqual(len(kode), len(set(kode)))

    def test_serialisasi_armada(self):
        a = buat_armada("VIP", "A3", "PO", "N 3 XX", fasilitas=["AC", "WiFi"])
        b = a.dari_dict(a.ke_dict())
        self.assertEqual((b.jenis, b.plat, b.fasilitas, b.kapasitas),
                         ("VIP", "N 3 XX", ["AC", "WiFi"], 24))

    def test_jenis_tidak_dikenal_ditolak(self):
        with self.assertRaises(ValueError):
            buat_armada("Pesawat", "A", "PO", "X 1")


class PenggunaTests(unittest.TestCase):
    def test_telepon_dinormalisasi_dan_divalidasi(self):
        self.assertEqual(Pelanggan("Ayu", "+62 812-3456-7890").telepon, "081234567890")
        with self.assertRaises(ValueError):
            Pelanggan("Ayu", "123")

    def test_admin_menyimpan_hash_bukan_kata_sandi(self):
        a = Admin.buat("Admin", "Admin", "rahasia")
        self.assertTrue(a.cocok("rahasia"))
        self.assertFalse(a.cocok("salah"))
        self.assertNotIn("rahasia", str(a.ke_dict()))
        self.assertEqual(a.peran, "admin")
        self.assertEqual(Pelanggan("Ayu", "081234567890").peran, "pelanggan")


if __name__ == "__main__":
    unittest.main()
