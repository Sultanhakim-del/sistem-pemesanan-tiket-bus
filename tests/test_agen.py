import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path

from models import Pelanggan, TataLetakKursi
from services import (FilterPencarian, JaringanJalan, bandingkan,
                      saring_dan_urutkan)
from services.konteks import KonteksAplikasi

SEKARANG = datetime(2026, 12, 10, 10, 0)
BESOK = date(2026, 12, 11)
LUSA = date(2026, 12, 12)


class DasarAgen(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self._tmp.name)
        self.k = KonteksAplikasi.buat(self.folder, jam=lambda: SEKARANG)
        self.ani = Pelanggan("Ani", "081299990001")

    def tearDown(self):
        self._tmp.cleanup()

    def cari(self, asal, tujuan, tgl=LUSA, n=1):
        return self.k.jadwal.cari(asal, tujuan, tgl, n)


class JaringanTests(unittest.TestCase):
    def test_rekomendasi_memberi_beberapa_jalur_berbeda(self):
        opsi = JaringanJalan().rekomendasi("Jakarta", "Surabaya")
        self.assertGreaterEqual(len(opsi), 2)
        self.assertEqual(opsi[0].label, "Tercepat")
        self.assertEqual(len({o.kunci() for o in opsi}), len(opsi))
        self.assertEqual(opsi[0].nama_kota[0], "Jakarta")
        self.assertEqual(opsi[0].nama_kota[-1], "Surabaya")
        self.assertLessEqual(opsi[0].durasi_menit, min(o.durasi_menit for o in opsi))

    def test_titik_lewat_memuat_kota_kecil(self):
        opsi = JaringanJalan().rekomendasi("Surabaya", "Jember")[0]
        lewat = opsi.titik_lewat()
        self.assertIn("Pasuruan", lewat)
        self.assertIn("Probolinggo", lewat)

    def test_asal_sama_tujuan_ditolak(self):
        with self.assertRaises(ValueError):
            JaringanJalan().rekomendasi("Jakarta", "Jakarta")

    def test_rute_tanpa_jalan_langsung_ditolak(self):
        with self.assertRaises(ValueError):
            JaringanJalan().buat_rute("X", "x", ["Jakarta", "Surabaya"])


class CakupanTests(DasarAgen):
    def test_setiap_pasangan_kota_punya_layanan_langsung(self):
        self.assertEqual(self.k.master.pasangan_tidak_terlayani(), [])

    def test_bus_yang_melewati_kota_dapat_dinaiki_dari_kota_perantara(self):
        hasil = self.cari("Probolinggo", "Lumajang")
        self.assertTrue(hasil)
        p = hasil[0]
        self.assertEqual((p.asal, p.tujuan), ("Probolinggo", "Lumajang"))
        self.assertLess(p.jarak_km, 100)

    def test_harga_segmen_lebih_murah_dari_rute_penuh(self):
        j = self.k.jadwal.jadwal_pada(LUSA)[0]
        penuh = j.penawaran()
        awal, akhir = j.rute_obj.nama_kota[0], j.rute_obj.nama_kota[1]
        sebagian = j.penawaran(awal, akhir)
        self.assertLess(sebagian.harga, penuh.harga)

    def test_kelas_armada_menentukan_harga(self):
        hasil = self.cari("Jakarta", "Bandung")
        harga = {p.kelas: p.harga_dasar for p in hasil}
        eko = next(p for p in hasil if p.kelas == "Ekonomi")
        vip = next(p for p in hasil if p.kelas == "VIP")
        self.assertGreater(vip.harga / vip.harga_dasar, eko.harga / eko.harga_dasar)

    def test_bus_yang_sudah_lewat_jam_naik_tidak_ditampilkan(self):
        hari_ini = self.k.jadwal.cari("Jakarta", "Bandung", SEKARANG.date())
        self.assertTrue(all(p.berangkat > SEKARANG for p in hari_ini))


class KalenderTests(DasarAgen):
    def test_arah_pada_tanggal_dikelompokkan(self):
        arah = self.k.jadwal.arah_pada(LUSA)
        self.assertIn("Jakarta → Bandung", arah)
        self.assertIn("Bandung → Jakarta", arah)

    def test_jumlah_per_tanggal_mengikuti_hari_operasi(self):
        jumlah = self.k.jadwal.jumlah_per_tanggal(2026, 12)
        self.assertEqual(len(jumlah), 31)
        hari = {tgl.weekday(): n for tgl, n in jumlah.items()}
        self.assertGreater(len(set(hari.values())), 1)     # tidak semua hari sama


class PemesananTests(DasarAgen):
    def test_pesan_banyak_kursi_sekaligus(self):
        p = self.cari("Jakarta", "Bandung")[0]
        kursi = [t.nomor_kursi for t in p.jadwal.tiket_tersedia()][:3]
        b = self.k.pemesanan.pesan_banyak(
            p.jadwal, list(zip(kursi, ["A", "B", "C"])), self.ani, p.asal, p.tujuan, "Dompet Digital")
        self.assertEqual(len(b.item_pemesanan), 3)
        self.assertEqual(b.total, p.harga * 3)
        self.assertEqual(p.jadwal.jumlah_tersedia, p.jadwal.kapasitas - 3)
        self.assertTrue(b.kode_booking.startswith("BK"))

    def test_gagal_sebagian_tidak_memesan_apa_pun(self):
        p = self.cari("Jakarta", "Bandung")[0]
        kursi = [t.nomor_kursi for t in p.jadwal.tiket_tersedia()][:2]
        self.k.pemesanan.pesan_banyak(p.jadwal, [(kursi[0], "X")], self.ani)
        terisi = p.jadwal.jumlah_terisi
        with self.assertRaises(ValueError):
            self.k.pemesanan.pesan_banyak(p.jadwal, [(kursi[1], "Y"), (kursi[0], "Z")], self.ani)
        self.assertEqual(p.jadwal.jumlah_terisi, terisi)

    def test_maksimal_enam_kursi(self):
        p = self.cari("Jakarta", "Bandung")[0]
        kursi = [t.nomor_kursi for t in p.jadwal.tiket_tersedia()][:7]
        with self.assertRaisesRegex(ValueError, "Maksimal"):
            self.k.pemesanan.pesan_banyak(p.jadwal, [(x, "N") for x in kursi], self.ani)

    def test_pembatalan_melepas_kursi_dan_menghitung_refund(self):
        p = self.cari("Jakarta", "Bandung")[0]
        kursi = p.jadwal.tiket_tersedia()[0].nomor_kursi
        b = self.k.pemesanan.pesan_banyak(p.jadwal, [(kursi, "Ani")], self.ani, p.asal, p.tujuan)
        r = self.k.pemesanan.batalkan_booking(b.kode_booking)
        self.assertEqual(r["potongan"], b.total * 20 // 100)
        self.assertEqual(p.jadwal.tiket_kursi(kursi).penumpang, "")
        self.assertEqual(b.status, "DIBATALKAN")

    def test_tidak_bisa_memesan_bus_yang_sudah_berangkat(self):
        j = next(x for x in self.k.jadwal.jadwal_pada(SEKARANG.date()) if x.waktu_berangkat < SEKARANG)
        kursi = j.tiket_tersedia()[0].nomor_kursi
        with self.assertRaisesRegex(ValueError, "sudah berangkat"):
            self.k.pemesanan.pesan_banyak(j, [(kursi, "Ani")], self.ani)

    def test_data_tersimpan_dan_kursi_terisi_pulih_setelah_muat_ulang(self):
        p = self.cari("Surabaya", "Malang")[0]
        kursi = p.jadwal.tiket_tersedia()[2].nomor_kursi
        b = self.k.pemesanan.pesan_banyak(p.jadwal, [(kursi, "Ani")], self.ani, p.asal, p.tujuan)
        k2 = KonteksAplikasi.buat(self.folder, jam=lambda: SEKARANG)
        b2 = k2.pemesanan.cari_booking(b.kode_booking)
        self.assertIsNotNone(b2)
        self.assertEqual(b2.total, b.total)
        self.assertEqual(b2.jadwal.tiket_kursi(kursi).penumpang, "Ani")
        self.assertEqual(b2.pelanggan.telepon, self.ani.telepon)


class PengingatTests(DasarAgen):
    def test_pengingat_besok_untuk_pemesan(self):
        rani = self.k.master.daftar_pelanggan["081200000001"]
        pengingat = self.k.pengingat.untuk(rani)
        self.assertTrue(any(x.jenis == "BESOK" for x in pengingat))

    def test_pengingat_diurutkan_dan_pembatalan_menghapusnya(self):
        p = self.cari("Jakarta", "Bandung", BESOK)[0]
        kursi = p.jadwal.tiket_tersedia()[0].nomor_kursi
        b = self.k.pemesanan.pesan_banyak(p.jadwal, [(kursi, "Ani")], self.ani, p.asal, p.tujuan)
        self.assertEqual(len(self.k.pengingat.untuk(self.ani)), 1)
        self.k.pemesanan.batalkan_booking(b.kode_booking)
        self.assertEqual(self.k.pengingat.untuk(self.ani), [])

    def test_perjalanan_jauh_tidak_diingatkan(self):
        p = self.cari("Jakarta", "Bandung", SEKARANG.date() + timedelta(days=10))[0]
        kursi = p.jadwal.tiket_tersedia()[0].nomor_kursi
        self.k.pemesanan.pesan_banyak(p.jadwal, [(kursi, "Ani")], self.ani, p.asal, p.tujuan)
        self.assertEqual(self.k.pengingat.untuk(self.ani), [])


class MasterTests(DasarAgen):
    def test_armada_tidak_boleh_dipakai_dua_jadwal_berimpitan(self):
        r = next(iter(self.k.master.daftar_rutin.values()))
        with self.assertRaisesRegex(ValueError, "sudah dipakai"):
            self.k.master.tambah_rutin(r.rute.kode, r.berbalik, r.po.kode, r.armada.kode,
                                       r.jam, set(r.hari))

    def test_ubah_denah_ditolak_bila_kursi_sudah_dipesan(self):
        p = self.cari("Jakarta", "Bandung")[0]
        kursi = p.jadwal.tiket_tersedia()[-1].nomor_kursi
        self.k.pemesanan.pesan_banyak(p.jadwal, [(kursi, "Ani")], self.ani, p.asal, p.tujuan)
        baru = p.armada.tata_letak.salin()
        baru.atur_baris(1)
        with self.assertRaisesRegex(ValueError, "sudah dipesan"):
            self.k.master.ubah_tata_letak(p.armada.kode, baru)

    def test_tambah_kapasitas_memperbarui_jadwal_yang_sudah_dibuat(self):
        p = self.cari("Jakarta", "Bandung")[0]
        sebelum = p.jadwal.kapasitas
        baru = p.armada.tata_letak.salin()
        baru.tambah_baris(2)
        self.k.master.ubah_tata_letak(p.armada.kode, baru)
        sesudah = self.k.jadwal.jadwal_dari_kode(p.jadwal.kode).kapasitas
        self.assertEqual(sesudah, sebelum + 2 * baru.jumlah_kolom)

    def test_rute_baru_dan_jadwal_baru_langsung_dapat_dicari(self):
        m = self.k.master
        rencana = m.jaringan.rekomendasi("Malang", "Surabaya")[0]
        rute = m.tambah_rute_dari_rencana("Uji Malang - Surabaya", rencana)
        po = next(iter(m.daftar_po.values()))
        armada = m.tambah_armada(po.kode, "Eksekutif", "Z 9999 ZZ")
        m.tambah_rutin(rute.kode, False, po.kode, armada.kode, "04:00", {0, 1, 2, 3, 4, 5, 6})
        jam = [p.berangkat.strftime("%H:%M") for p in self.cari("Malang", "Surabaya")]
        self.assertIn("04:00", jam)

    def test_nonaktifkan_po_menyembunyikan_jadwalnya(self):
        antes = len(self.cari("Jakarta", "Bandung"))
        self.k.master.atur_status_po("CNU", False)
        self.assertLess(len(self.cari("Jakarta", "Bandung")), antes)

    def test_login_admin_dan_pelanggan(self):
        self.assertEqual(self.k.akun.masuk_admin("ADMIN", "admin123").peran, "admin")
        with self.assertRaises(ValueError):
            self.k.akun.masuk_admin("admin", "salah")
        self.assertEqual(self.k.akun.masuk_pelanggan("Budi", "0812 5555 0001").peran, "pelanggan")


class SignInSignUpTests(DasarAgen):
    def test_sign_up_lalu_sign_in(self):
        p = self.k.akun.buat_akun_pelanggan("Tia", "0813 7777 0001", "", "rahasia1", "rahasia1")
        self.assertEqual(p.telepon, "081377770001")
        masuk = self.k.akun.masuk_pelanggan_sandi("+62 813-7777-0001", "rahasia1")
        self.assertEqual(masuk.nama, "Tia")

    def test_sign_in_ditolak_bila_sandi_salah_atau_nomor_tak_dikenal(self):
        self.k.akun.buat_akun_pelanggan("Tia", "081377770001", "", "rahasia1", "rahasia1")
        for telepon, sandi in (("081377770001", "salah"), ("081300000000", "rahasia1")):
            with self.assertRaises(ValueError):
                self.k.akun.masuk_pelanggan_sandi(telepon, sandi)

    def test_sign_up_validasi(self):
        akun = self.k.akun
        with self.assertRaises(ValueError):                        # sandi terlalu pendek
            akun.buat_akun_pelanggan("Tia", "081377770001", "", "abc", "abc")
        with self.assertRaises(ValueError):                        # konfirmasi tidak sama
            akun.buat_akun_pelanggan("Tia", "081377770001", "", "rahasia1", "rahasia2")
        akun.buat_akun_pelanggan("Tia", "081377770001", "", "rahasia1", "rahasia1")
        with self.assertRaises(ValueError):                        # nomor sudah terdaftar
            akun.buat_akun_pelanggan("Lain", "081377770001", "", "rahasia9", "rahasia9")

    def test_akun_demo_dan_sandi_tersimpan_sebagai_hash(self):
        self.assertEqual(self.k.akun.masuk_pelanggan_sandi("081200000001", "demo123").nama,
                         "Rani Kusuma")
        data = (self.folder / "master.json").read_text(encoding="utf-8")
        self.assertNotIn("demo123", data)
        self.assertNotIn("demo123", (self.folder / "pemesanan.json").read_text(encoding="utf-8"))
        baru = KonteksAplikasi.buat(self.folder, jam=lambda: SEKARANG)     # muat ulang dari berkas
        self.assertEqual(baru.akun.masuk_pelanggan_sandi("081200000001", "demo123").peran, "pelanggan")

    def test_pelanggan_lama_tanpa_sandi_diminta_sign_up(self):
        self.k.akun.masuk_pelanggan("Budi", "081255550001")
        with self.assertRaises(ValueError) as ctx:
            self.k.akun.masuk_pelanggan_sandi("081255550001", "apa-saja")
        self.assertIn("Sign Up", str(ctx.exception))
        self.k.akun.buat_akun_pelanggan("Budi", "081255550001", "", "rahasia1", "rahasia1")
        self.assertEqual(self.k.akun.masuk_pelanggan_sandi("081255550001", "rahasia1").nama, "Budi")


class RuteSambunganTests(DasarAgen):
    def test_rute_langsung_surabaya_banyuwangi_dihapus_diganti_jember_banyuwangi(self):
        daftar = {r.nama for r in self.k.master.daftar_rute.values()}
        self.assertNotIn("Surabaya - Banyuwangi", daftar)
        self.assertIn("Jember - Banyuwangi", daftar)

    def test_sambungan_surabaya_jember_lalu_jember_banyuwangi(self):
        hasil = self.k.jadwal.cari_sambungan("Surabaya", "Banyuwangi", LUSA)
        self.assertTrue(hasil)
        for s in hasil:
            self.assertEqual(s.transit, "Jember")
            self.assertEqual((s.leg1.asal, s.leg1.tujuan), ("Surabaya", "Jember"))
            self.assertEqual((s.leg2.asal, s.leg2.tujuan), ("Jember", "Banyuwangi"))
            self.assertGreaterEqual(s.leg2.berangkat - s.leg1.tiba, timedelta(minutes=30))
            self.assertEqual(s.harga, s.leg1.harga + s.leg2.harga)
        self.assertEqual([s.tiba for s in hasil], sorted(s.tiba for s in hasil))

    def test_sambungan_arah_sebaliknya_dan_pasangan_lain_kosong(self):
        balik = self.k.jadwal.cari_sambungan("Banyuwangi", "Surabaya", LUSA)
        self.assertTrue(balik)
        self.assertEqual((balik[0].leg1.asal, balik[0].leg2.tujuan), ("Banyuwangi", "Surabaya"))
        self.assertEqual(self.k.jadwal.cari_sambungan("Jakarta", "Bandung", LUSA), [])

    def test_sambungan_memperhitungkan_jumlah_penumpang(self):
        self.assertEqual(self.k.jadwal.cari_sambungan("Surabaya", "Banyuwangi", LUSA, 99), [])


class PencarianTests(DasarAgen):
    def test_filter_urut_dan_banding(self):
        hasil = self.cari("Jakarta", "Surabaya")
        self.assertGreaterEqual(len(hasil), 4)
        murah = saring_dan_urutkan(hasil, None, "Harga termurah")
        self.assertEqual([p.harga for p in murah], sorted(p.harga for p in hasil))
        f = FilterPencarian(kelas={"VIP"})
        self.assertTrue(all(p.kelas == "VIP" for p in saring_dan_urutkan(hasil, f)))
        tabel = dict(bandingkan(hasil[:3]))
        self.assertEqual(len(tabel["Harga per kursi"]), 3)

    def test_harga_terendah_per_hari(self):
        peta = self.k.jadwal.harga_terendah_per_hari("Jakarta", "Bandung", [BESOK, LUSA])
        self.assertTrue(all(v for v in peta.values()))


class StatistikTests(DasarAgen):
    def test_dashboard_tidak_memuat_data_keuangan(self):
        data = self.k.statistik.ringkasan()
        terlarang = ("pendapatan", "omzet", "untung", "laba", "revenue", "income", "rp", "uang", "bayar")
        for kunci in data:
            self.assertFalse(any(t in kunci.lower() for t in terlarang), kunci)
        self.assertTrue(all(isinstance(v, int) for v in data.values()))
        for kunci in ("pemesanan", "pelanggan", "po_mitra", "armada"):
            self.assertIn(kunci, data)

    def test_status_pemesanan_dihitung(self):
        s = self.k.statistik.status_pemesanan()
        self.assertEqual(sum(s.values()), len(self.k.pemesanan.daftar_pemesanan))
        self.assertGreater(s["SELESAI"], 0)
        self.assertGreater(s["DIBATALKAN"], 0)


if __name__ == "__main__":
    unittest.main()
