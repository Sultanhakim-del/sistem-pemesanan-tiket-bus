"""Uji asap antarmuka: menjalankan alur pelanggan dan admin pada jendela nyata.

Dilewati otomatis bila tidak ada layar (mis. server tanpa display).
Di Linux tanpa layar: xvfb-run -a python -m unittest tests.test_ui_smoke
"""

import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

try:
    import tkinter
    _root = tkinter.Tk()
    _root.destroy()
    ADA_LAYAR = True
except Exception:          # tidak ada tkinter / display
    ADA_LAYAR = False


@unittest.skipUnless(ADA_LAYAR, "memerlukan layar (Tk)")
class UIAsap(unittest.TestCase):
    def setUp(self):
        import ui.widget_dasar as wd
        from ui import AplikasiBus
        self.peringatan: list[str] = []
        self._tmp = tempfile.TemporaryDirectory()
        patch = [mock.patch.object(wd.messagebox, "showwarning", lambda t, m, **k: self.peringatan.append(m)),
                 mock.patch.object(wd.messagebox, "showinfo", lambda *a, **k: None),
                 mock.patch.object(wd.messagebox, "askyesno", lambda *a, **k: True)]
        for p in patch:
            p.start()
            self.addCleanup(p.stop)
        self.app = AplikasiBus(Path(self._tmp.name))
        self.app.update()
        self.addCleanup(self._tutup)

    def _tutup(self):
        self.app.destroy()
        self._tmp.cleanup()

    def _tutup_dialog(self, w=None):
        w = w or self.app
        for a in w.winfo_children():
            if a.winfo_class() == "Toplevel":
                a.destroy()
            else:
                self._tutup_dialog(a)

    def _masuk_pelanggan(self):
        l = self.app.layar
        l.e_hp.insert(0, "081200000001")
        l.e_sandi.insert(0, "demo123")
        l._masuk_pelanggan()
        self.app.update()
        self._tutup_dialog()
        return self.app.layar

    def _masuk_admin(self):
        l = self.app.layar
        l._ganti("Admin")
        l.e_user.insert(0, "admin")
        l.e_pass.insert(0, "admin123")
        l._masuk_admin()
        self.app.update()
        return self.app.layar

    # ── Login ────────────────────────────────────────────────────────
    def test_login_salah_ditolak_dan_peran_dipisah(self):
        l = self.app.layar
        l._ganti("Admin")
        l.e_user.insert(0, "admin")
        l.e_pass.insert(0, "salah")
        l._masuk_admin()
        self.assertIn("salah", l.galat.cget("text"))
        self.assertEqual(type(self.app.layar).__name__, "LayarMasuk")
        sh = self._masuk_admin()
        self.assertEqual(type(sh).__name__, "ShellAdmin")

    def test_sign_in_salah_ditolak_dan_sign_up_membuat_akun(self):
        l = self.app.layar
        l.e_hp.insert(0, "081200000001")
        l.e_sandi.insert(0, "salah")
        l._masuk_pelanggan()
        self.assertIn("salah", l.galat.cget("text"))
        self.assertEqual(type(self.app.layar).__name__, "LayarMasuk")
        l._ganti_mode("Sign Up")
        self.app.update()
        l.e_nama.insert(0, "Tia Baru")
        l.e_hp.insert(0, "081377770001")
        l.e_sandi.insert(0, "rahasia1")
        l.e_sandi2.insert(0, "beda")
        l._daftar_pelanggan()
        self.assertIn("Konfirmasi", l.galat.cget("text"))
        l.e_sandi2.delete(0, "end")
        l.e_sandi2.insert(0, "rahasia1")
        l._daftar_pelanggan()
        self.app.update()
        self._tutup_dialog()
        self.assertEqual(type(self.app.layar).__name__, "ShellPelanggan")
        self.assertEqual(self.app.layar.pelanggan.nama, "Tia Baru")

    # ── Pelanggan ────────────────────────────────────────────────────
    def test_hasil_surabaya_banyuwangi_menampilkan_rute_sambungan(self):
        sh = self._masuk_pelanggan()
        sh.pencarian.update(asal="Surabaya", tujuan="Banyuwangi", penumpang=1,
                            tanggal=sh.ctx.jadwal.sekarang().date() + timedelta(days=3))
        sh.buka("hasil")
        self.app.update()
        hasil = sh.halaman["hasil"]
        self.assertTrue(hasil.sambungan, "harus ada rekomendasi sambungan via Jember")
        s = hasil.sambungan[0]
        self.assertEqual((s.transit, s.leg1.asal, s.leg2.tujuan), ("Jember", "Surabaya", "Banyuwangi"))
        hasil._pilih(s.leg2)                       # tombol "Pilih Kursi Leg 2"
        self.app.update()
        self.assertEqual((sh.penawaran.asal, sh.penawaran.tujuan), ("Jember", "Banyuwangi"))
        self.assertEqual(self.peringatan, [])

    def test_pelanggan_cari_pilih_kursi_bayar_dan_batalkan(self):
        sh = self._masuk_pelanggan()
        self.assertEqual(type(sh).__name__, "ShellPelanggan")
        self.assertTrue(sh.daftar_pengingat(), "akun demo harus punya pengingat besok")
        beranda = sh.halaman["beranda"]
        beranda.isi_rute("Jakarta", "Bandung")
        self.assertGreaterEqual(len(beranda.opsi), 1)
        beranda.tanggal.atur(sh.ctx.jadwal.sekarang().date() + timedelta(days=4))
        beranda._ubah_jumlah(1)
        beranda.cari()
        self.app.update()
        hasil = sh.halaman["hasil"]
        self.assertGreater(len(hasil.semua), 1)
        hasil.tab.set("Rute & titik lewat")
        hasil._ganti_tab("Rute & titik lewat")
        self.app.update()
        hasil.banding = hasil.semua[:2]
        hasil.tampil_banding()
        self.app.update()
        self._tutup_dialog()
        sh.penawaran = hasil.semua[0]
        sh.buka("kursi")
        kursi = sh.halaman["kursi"]
        bebas = [t.nomor_kursi for t in sh.penawaran.jadwal.tiket_tersedia()][:2]
        for k in bebas:
            kursi._klik(k)
        kursi._lanjut()
        self.app.update()
        bayar = sh.halaman["bayar"]
        for _, e in bayar.e_penumpang:
            if not e.get():
                e.insert(0, "Dimas")
        sebelum = len(sh.ctx.pemesanan.daftar_pemesanan)
        bayar._bayar()
        self.app.update()
        self.assertEqual(len(sh.ctx.pemesanan.daftar_pemesanan), sebelum + 1)
        b = sh.ctx.pemesanan.daftar_pemesanan[-1]
        self.assertEqual(len(b.item_pemesanan), 2)
        tiket = sh.halaman["tiket"]
        tiket.batalkan()
        self.assertEqual(b.status, "DIBATALKAN")
        sh.buka("tiket_saya")
        self.app.update()
        self.assertEqual(self.peringatan, [])

    def test_kursi_tidak_boleh_melebihi_jumlah_penumpang(self):
        sh = self._masuk_pelanggan()
        sh.pencarian.update(asal="Jakarta", tujuan="Bandung", penumpang=1,
                            tanggal=sh.ctx.jadwal.sekarang().date() + timedelta(days=3))
        sh.buka("hasil")
        sh.penawaran = sh.halaman["hasil"].semua[0]
        sh.buka("kursi")
        k = sh.halaman["kursi"]
        a, b = [t.nomor_kursi for t in sh.penawaran.jadwal.tiket_tersedia()][:2]
        k._klik(a)
        k._klik(b)
        self.assertEqual(k.dipilih, [a])

    # ── Admin ────────────────────────────────────────────────────────
    def test_admin_semua_halaman_terbuka_tanpa_error(self):
        sh = self._masuk_admin()
        for nama in sh.halaman:
            sh.buka(nama)
            self.app.update()
        self.assertEqual(self.peringatan, [])

    def test_dashboard_tidak_menampilkan_uang(self):
        sh = self._masuk_admin()

        def semua_teks(w):
            for a in w.winfo_children():
                try:
                    yield str(a.cget("text"))
                except Exception:
                    pass
                yield from semua_teks(a)

        sh.buka("dashboard")
        self.app.update()
        gabung = " ".join(semua_teks(sh.halaman["dashboard"])).lower()
        for kata in ("pendapatan", "omzet", "keuntungan", "laba", "rp "):
            self.assertNotIn(kata, gabung)

    def test_admin_kelola_po_armada_denah_rute_dan_jadwal(self):
        sh = self._masuk_admin()
        m = sh.ctx.master
        # PO
        from ui.admin.mitra import FormPO
        f = FormPO(sh.halaman["mitra"], sh.ctx, None, lambda *_: None)
        f.e_nama.insert(0, "Uji Mandiri")
        f.e_basis.insert(0, "Malang")
        f.e_tarif.delete(0, "end")
        f.e_tarif.insert(0, "105")
        f._simpan()
        self.assertTrue(any(p.nama == "Uji Mandiri" for p in m.daftar_po.values()))
        # armada baru + ubah denah (tambah baris, nonaktifkan kursi)
        from ui.admin.armada import FormArmada
        baru = []
        fa = FormArmada(sh.halaman["armada"], sh.ctx, baru.append)
        fa.m_po.set("Uji Mandiri")
        fa.m_jenis.set("Sleeper")
        fa.e_plat.insert(0, "N 1111 UJ")
        fa._simpan()
        self.assertEqual(len(baru), 1)
        sh.buka("armada")
        h = sh.halaman["armada"]
        h.pilih(baru[0].kode)
        kap_awal = h.kerja.kapasitas
        h._baris(1)
        h._klik_kursi("1A")
        self.assertEqual(h.kerja.kapasitas, kap_awal + 2 - 1)
        h._simpan()
        self.assertEqual(m.daftar_armada[baru[0].kode].kapasitas, kap_awal + 1)
        # rute dari rekomendasi
        from ui.admin.rute import FormRute
        rute = []
        fr = FormRute(sh.halaman["rute"], sh.ctx, rute.append)
        fr.asal.atur("Malang")
        fr.tujuan.atur("Jakarta")
        fr._cari()
        fr._simpan()
        self.assertEqual(len(rute), 1)
        # jadwal baru pada rute itu -> dapat dicari pelanggan
        from ui.admin.jadwal import FormJadwal
        fj = FormJadwal(sh.halaman["jadwal"], sh.ctx, None, lambda *_: None)
        fj.m_rute.set(f"{rute[0].kode} · {rute[0].nama}")
        fj._ubah_rute(fj.m_rute.get())
        fj.m_po.set("UM · Uji Mandiri" if "UM · Uji Mandiri" in fj.peta_po else next(
            k for k in fj.peta_po if "Uji Mandiri" in k))
        fj._ubah_po(fj.m_po.get())
        fj.e_jam.delete(0, "end")
        fj.e_jam.insert(0, "05:30")
        fj._simpan()
        hasil = sh.ctx.jadwal.cari("Malang", "Jakarta", sh.ctx.jadwal.sekarang().date() + timedelta(days=2))
        self.assertTrue(any(p.po.nama == "Uji Mandiri" for p in hasil))
        self.assertEqual(self.peringatan, [])

    def test_admin_batalkan_pemesanan_dan_kalender(self):
        sh = self._masuk_admin()
        sh.buka("pemesanan")
        h = sh.halaman["pemesanan"]
        aktif = next(b for b in sh.ctx.pemesanan.daftar_pemesanan if b.status == "AKTIF")
        h.detail(aktif.kode_booking)
        self.app.update()
        hasil = []

        def cari(w):
            for a in w.winfo_children():
                if a.winfo_class() == "Toplevel":
                    hasil.append(a)
                cari(a)
        cari(h)
        self.assertEqual(len(hasil), 1, "dialog detail harus terbuka")
        h._batalkan(aktif, hasil[0])
        self.assertEqual(aktif.status, "DIBATALKAN")
        sh.buka("jadwal")
        j = sh.halaman["jadwal"]
        j._pilih(sh.ctx.jadwal.sekarang().date() + timedelta(days=3))
        self.app.update()
        j.tab.set("Pola jadwal")
        j._tampilkan("Pola jadwal")
        kode = next(iter(sh.ctx.master.daftar_rutin))
        j.terpilih = kode
        j._status()
        self.assertFalse(sh.ctx.master.daftar_rutin[kode].aktif)

    def test_ganti_tema_tidak_error(self):
        self._masuk_pelanggan()
        self.app.ganti_tema()
        self.app.update()
        self.app.ganti_tema()
        self.app.update()


if __name__ == "__main__":
    unittest.main()
