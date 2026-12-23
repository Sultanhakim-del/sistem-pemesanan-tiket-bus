"""Beranda pelanggan: pencarian bus dan rekomendasi rute di peta."""

from datetime import timedelta

import customtkinter as ctk

from services import MAKS_KURSI_PER_PEMESANAN
from ui.kalender import PemilihTanggal
from ui.pemilih_kota import PemilihKota
from ui.peta import PetaJaringan
from ui.tema import T, font
from ui.widget_dasar import bening, chip, galat, kartu, tarik, teks, tombol
from utils import format_durasi

RUTE_POPULER = [("Jakarta", "Bandung"), ("Surabaya", "Jember"), ("Jakarta", "Surabaya"),
                ("Yogyakarta", "Malang"), ("Surabaya", "Denpasar"), ("Bandung", "Semarang")]


class HalamanBeranda(ctk.CTkFrame):
    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell, self.ctx = shell, shell.ctx
        self.opsi: list = []
        self.opsi_aktif = 0
        self.jumlah = 1
        self._dibangun = False

    def muat(self, **_):
        if not self._dibangun:
            self._bangun()
            self._dibangun = True
        self.banner_pengingat()
        p = self.shell.pencarian
        self.asal.atur(p["asal"])
        self.tujuan.atur(p["tujuan"])
        self.tanggal.atur(p["tanggal"])
        self.jumlah = p["penumpang"]
        self.lbl_jumlah.configure(text=str(self.jumlah))
        self.perbarui_rute()

    # ── Bangun tampilan ──────────────────────────────────────────────
    def _bangun(self):
        gulir = tarik(self)             # dapat digulir agar muat di layar yang pendek
        gulir.pack(fill="both", expand=True)
        self.banner = bening(gulir)
        self.banner.pack(fill="x", padx=14, pady=(14, 0))

        isi = bening(gulir)
        isi.pack(fill="both", expand=True, padx=14, pady=14)
        isi.columnconfigure(0, minsize=420)
        isi.columnconfigure(1, weight=1)
        isi.rowconfigure(0, weight=1)

        # kiri: kartu pencarian
        kiri = kartu(isi)
        kiri.grid(row=0, column=0, sticky="nsew", padx=(0, 18))
        teks(kiri, "Mau ke mana?", 26, True).pack(anchor="w", padx=24, pady=(24, 0))
        teks(kiri, "Bandingkan harga dan fasilitas dari berbagai PO bus dalam satu pencarian.",
             13, warna="redup", wraplength=360).pack(anchor="w", padx=24, pady=(4, 18))

        kota = self.ctx.master.jaringan.nama_kota()
        teks(kiri, "Dari", 12, warna="redup").pack(anchor="w", padx=24)
        self.asal = PemilihKota(kiri, kota, "Pilih kota asal", lambda _n: self.perbarui_rute())
        self.asal.pack(fill="x", padx=24, pady=(3, 6))
        tombol(kiri, "⇅  Tukar", self.tukar, "teks", 90, 28, 12).pack(anchor="e", padx=24)
        teks(kiri, "Ke", 12, warna="redup").pack(anchor="w", padx=24)
        self.tujuan = PemilihKota(kiri, kota, "Pilih kota tujuan", lambda _n: self.perbarui_rute())
        self.tujuan.pack(fill="x", padx=24, pady=(3, 14))

        awal, akhir = self.ctx.jadwal.tanggal_valid_pemesanan()
        teks(kiri, "Tanggal berangkat", 12, warna="redup").pack(anchor="w", padx=24)
        self.tanggal = PemilihTanggal(kiri, self.shell.pencarian["tanggal"], awal, akhir,
                                      lambda _t: self.perbarui_rute(), penanda=self._penanda)
        self.tanggal.pack(fill="x", padx=24, pady=(3, 14))

        baris = bening(kiri)
        baris.pack(fill="x", padx=24)
        teks(baris, "Jumlah penumpang", 12, warna="redup").pack(side="left")
        tombol(baris, "+", lambda: self._ubah_jumlah(1), "garis", 34, 34, 16).pack(side="right")
        self.lbl_jumlah = teks(baris, "1", 16, True, width=34, anchor="center")
        self.lbl_jumlah.pack(side="right")
        tombol(baris, "−", lambda: self._ubah_jumlah(-1), "garis", 34, 34, 16).pack(side="right")

        tombol(kiri, "Cari Bus", self.cari, "aksen", tinggi=50, ukuran=16).pack(
            fill="x", padx=24, pady=(20, 8))

        teks(kiri, "Rute populer", 12, warna="redup").pack(anchor="w", padx=24, pady=(12, 4))
        wadah = bening(kiri)
        wadah.pack(fill="x", padx=20)
        for i, (a, b) in enumerate(RUTE_POPULER):
            tombol(wadah, f"{a} → {b}", lambda x=a, y=b: self.isi_rute(x, y), "garis",
                   tinggi=30, ukuran=11, tebal=False).grid(row=i // 2, column=i % 2, padx=4,
                                                            pady=3, sticky="ew")
        wadah.columnconfigure((0, 1), weight=1)

        # kanan: peta rekomendasi
        kanan = kartu(isi)
        kanan.grid(row=0, column=1, sticky="nsew")
        kepala = bening(kanan)
        kepala.pack(fill="x", padx=20, pady=(16, 6))
        teks(kepala, "Rekomendasi rute", 18, True).pack(side="left")
        self.petunjuk = teks(kepala, "", 12, warna="redup")
        self.petunjuk.pack(side="right")
        self.peta = PetaJaringan(kanan, self.ctx.master.jaringan, tinggi=340,
                                 on_klik_kota=self.klik_kota)
        self.peta.pack(fill="both", expand=True, padx=16)
        self.panel_opsi = bening(kanan)
        self.panel_opsi.pack(fill="x", padx=16, pady=(10, 4))
        self.info_lewat = teks(kanan, "", 12, warna="redup", wraplength=640)
        self.info_lewat.pack(fill="x", padx=20, pady=(0, 14))

    # ── Pengingat ────────────────────────────────────────────────────
    def banner_pengingat(self):
        for w in self.banner.winfo_children():
            w.destroy()
        daftar = self.shell.daftar_pengingat()
        if not daftar:
            return
        p = daftar[0]
        k = ctk.CTkFrame(self.banner, fg_color=T["aksen_lembut"], corner_radius=14,
                         border_width=1, border_color=T["aksen"])
        k.pack(fill="x")
        ctk.CTkFrame(k, width=6, height=1, fg_color=T["aksen"], corner_radius=3).pack(
            side="left", fill="y", padx=(10, 0), pady=10)
        t = bening(k)
        t.pack(side="left", fill="x", expand=True, padx=14, pady=10)
        teks(t, p.judul, 15, True, "aksen_teks").pack(anchor="w")
        teks(t, p.pesan, 12, warna="aksen_teks", wraplength=780).pack(anchor="w")
        tombol(k, "Lihat e-tiket", lambda: self.shell.buka(
            "tiket", booking=self.ctx.pemesanan.cari_booking(p.kode_booking)),
            "aksen", 120, 34, 12).pack(side="right", padx=14)

    # ── Interaksi ────────────────────────────────────────────────────
    def _penanda(self, tgl):
        a, t = self.asal.nilai, self.tujuan.nilai
        if not a or not t or a == t:
            return None, 0
        harga = self.ctx.jadwal.harga_terendah_per_hari(a, t, [tgl])[tgl]
        return (f"{harga // 1000}rb" if harga else None), (1 if harga else 0)

    def _ubah_jumlah(self, d):
        self.jumlah = min(MAKS_KURSI_PER_PEMESANAN, max(1, self.jumlah + d))
        self.lbl_jumlah.configure(text=str(self.jumlah))

    def tukar(self):
        a, t = self.asal.nilai, self.tujuan.nilai
        self.asal.atur(t)
        self.tujuan.atur(a)
        self.perbarui_rute()

    def isi_rute(self, a, b):
        self.asal.atur(a)
        self.tujuan.atur(b)
        self.perbarui_rute()

    def klik_kota(self, nama):
        if self.asal.nilai is None or (self.asal.nilai and self.tujuan.nilai):
            self.asal.atur(nama)
            self.tujuan.atur(None)
        elif nama != self.asal.nilai:
            self.tujuan.atur(nama)
        self.perbarui_rute()

    def perbarui_rute(self):
        for w in self.panel_opsi.winfo_children():
            w.destroy()
        a, t = self.asal.nilai, self.tujuan.nilai
        if not a or not t or a == t:
            self.opsi = []
            self.peta.tampilkan(None, asal=a, tujuan=t)
            self.peta.animasikan([["Jakarta", "Cirebon", "Semarang", "Surabaya"],
                                  ["Surabaya", "Probolinggo", "Jember", "Banyuwangi", "Denpasar"],
                                  ["Bandung", "Tasikmalaya", "Purwokerto", "Yogyakarta"]])
            self.petunjuk.configure(text="Klik kota di peta atau pilih di kiri" if not a else
                                    ("Pilih kota tujuan" if not t else "Asal dan tujuan sama"))
            self.info_lewat.configure(
                text="Pilih kota asal dan tujuan untuk melihat jalur tercepat, terpendek, dan alternatif "
                     "lengkap dengan kota yang dilewati. Bus berhenti di setiap kota pada jalurnya, "
                     "sehingga Anda dapat naik atau turun di kota perantara.")
            return
        self.opsi = self.ctx.master.jaringan.rekomendasi(a, t)
        self.opsi_aktif = 0
        self.petunjuk.configure(text=f"{a} → {t}")
        self._tampil_opsi()

    def _tampil_opsi(self):
        for w in self.panel_opsi.winfo_children():
            w.destroy()
        self.panel_opsi.columnconfigure((0, 1, 2), weight=1, uniform="o")
        for i, o in enumerate(self.opsi):
            aktif = i == self.opsi_aktif
            k = ctk.CTkFrame(self.panel_opsi, corner_radius=12, border_width=2,
                             fg_color=T["primer_lembut"] if aktif else T["kartu"],
                             border_color=T["primer"] if aktif else T["garis"])
            k.grid(row=0, column=i, padx=4, sticky="ew")
            atas = bening(k)
            atas.pack(fill="x", padx=10, pady=(8, 0))
            chip(atas, o.label, "solid" if aktif else "netral", 11, True).pack(side="left")
            teks(k, format_durasi(o.durasi_menit), 18, True).pack(anchor="w", padx=12)
            teks(k, f"{o.jarak_km} km · {o.jalur}", 11, warna="redup").pack(anchor="w", padx=12)
            teks(k, o.via_ringkas, 11, warna="redup", wraplength=170).pack(anchor="w", padx=12, pady=(0, 8))
            for w in [k, *k.winfo_children()]:
                w.bind("<Button-1>", lambda _e, n=i: self._pilih_opsi(n))
        self._gambar_opsi()

    def _pilih_opsi(self, i):
        self.opsi_aktif = i
        self._tampil_opsi()

    def _gambar_opsi(self):
        utama = self.opsi[self.opsi_aktif]
        self.peta.tampilkan(utama, self.opsi, self.asal.nilai, self.tujuan.nilai)
        lewat = utama.titik_lewat()
        self.info_lewat.configure(text="Melewati: " + " → ".join(lewat) if lewat else "")

    def cari(self):
        a, t = self.asal.nilai, self.tujuan.nilai
        if not a or not t:
            return galat(self, "Pilih kota asal dan tujuan terlebih dahulu.")
        if a == t:
            return galat(self, "Kota asal dan tujuan tidak boleh sama.")
        self.shell.pencarian.update(asal=a, tujuan=t, tanggal=self.tanggal.tanggal,
                                    penumpang=self.jumlah)
        self.shell.buka("hasil")
