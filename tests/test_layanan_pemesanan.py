import unittest

from models import Jadwal, TiketEkonomi
from services import LayananPemesanan


class LayananPemesananTests(unittest.TestCase):
    def setUp(self):
        self.jadwal = Jadwal("Jakarta - Bandung", "2030-01-01 08:00")
        self.tiket = TiketEkonomi("TK001", 120_000, "A1")
        self.jadwal.tambah_tiket(self.tiket)
        self.layanan = LayananPemesanan()

    def test_pesan_menandai_tiket_dan_membuat_booking(self):
        booking = self.layanan.pesan(self.jadwal, "tk001", "Ayu")
        self.assertEqual(booking.kode_booking, "BK0001")
        self.assertEqual(booking.total, 120_000)
        self.assertEqual(self.tiket.penumpang, "Ayu")
        self.assertEqual(self.jadwal.tiket_tersedia(), [])
        self.assertIs(self.layanan.cari_booking("bk0001"), booking)

    def test_tiket_yang_sudah_dipesan_tidak_bisa_dipesan_kembali(self):
        self.layanan.pesan(self.jadwal, "TK001", "Ayu")
        with self.assertRaisesRegex(ValueError, "tidak ditemukan atau sudah dipesan"):
            self.layanan.pesan(self.jadwal, "TK001", "Bima")

    def test_nama_kosong_ditolak(self):
        with self.assertRaisesRegex(ValueError, "Nama penumpang wajib diisi"):
            self.layanan.pesan(self.jadwal, "TK001", "  ")

    # ── Pengujian Pembatalan & Refund ─────────────────────────────────
    def test_batalkan_booking_sukses_dengan_refund_80_persen(self):
        booking = self.layanan.pesan(self.jadwal, "TK001", "Ayu")
        rincian = self.layanan.batalkan_booking("BK0001")

        self.assertEqual(rincian["total_harga"], 120_000)
        self.assertEqual(rincian["potongan"], 24_000)        # 20%
        self.assertEqual(rincian["dana_kembali"], 96_000)     # 80%
        self.assertEqual(rincian["kode_booking"], "BK0001")
        self.assertEqual(booking.status, "DIBATALKAN")
        self.assertEqual(booking.potongan_refund, 24_000)
        self.assertEqual(booking.nominal_refund, 96_000)

    def test_batalkan_mengembalikan_kursi_menjadi_tersedia(self):
        self.layanan.pesan(self.jadwal, "TK001", "Ayu")
        self.assertEqual(self.jadwal.tiket_tersedia(), [])

        self.layanan.batalkan_booking("BK0001")
        self.assertEqual(len(self.jadwal.tiket_tersedia()), 1)
        self.assertEqual(self.tiket.penumpang, "")

    def test_batalkan_booking_yang_sudah_dibatalkan_ditolak(self):
        self.layanan.pesan(self.jadwal, "TK001", "Ayu")
        self.layanan.batalkan_booking("BK0001")

        with self.assertRaisesRegex(ValueError, "sudah dibatalkan"):
            self.layanan.batalkan_booking("BK0001")

    def test_batalkan_booking_tidak_ditemukan_ditolak(self):
        with self.assertRaisesRegex(ValueError, "tidak ditemukan"):
            self.layanan.batalkan_booking("BK9999")

    def test_kursi_yang_dibatalkan_bisa_dipesan_kembali(self):
        self.layanan.pesan(self.jadwal, "TK001", "Ayu")
        self.layanan.batalkan_booking("BK0001")

        booking_baru = self.layanan.pesan(self.jadwal, "TK001", "Bima")
        self.assertEqual(booking_baru.kode_booking, "BK0002")
        self.assertEqual(self.tiket.penumpang, "Bima")


if __name__ == "__main__":
    unittest.main()
