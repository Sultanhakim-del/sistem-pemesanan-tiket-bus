"""Kerangka tampilan PELANGGAN: header, navigasi, dan pengingat perjalanan."""

from datetime import date

import customtkinter as ctk

from ui.tema import T, font
from ui.widget_dasar import Dialog, bening, chip, kartu, tarik, teks, tombol
from .beranda import HalamanBeranda
from .hasil import HalamanHasil
from .kursi import HalamanKursi
from .bayar import HalamanBayar
from .tiket import HalamanTiket, HalamanTiketSaya


class ShellPelanggan(ctk.CTkFrame):
    """Semua yang dilihat pelanggan: cari bus, pilih kursi, bayar, tiket saya."""

    def __init__(self, parent, app, pelanggan):
        super().__init__(parent, fg_color=T["latar"], corner_radius=0)
        self.app, self.ctx, self.pelanggan = app, app.ctx, pelanggan
        hari_ini = self.ctx.jadwal.sekarang().date()
        self.pencarian = {"asal": None, "tujuan": None, "tanggal": hari_ini + _hari(1),
                          "penumpang": 1}
        self.penawaran = None            # bus yang sedang dipesan
        self.kursi_terpilih: list[str] = []

        self._header()
        self.konten = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self.konten.pack(fill="both", expand=True)
        self.halaman = {
            "beranda": HalamanBeranda(self.konten, self),
            "hasil": HalamanHasil(self.konten, self),
            "kursi": HalamanKursi(self.konten, self),
            "bayar": HalamanBayar(self.konten, self),
            "tiket": HalamanTiket(self.konten, self),
            "tiket_saya": HalamanTiketSaya(self.konten, self),
        }
        self._aktif = None
        self.buka("beranda")

    # ── Header ───────────────────────────────────────────────────────
    def _header(self):
        h = ctk.CTkFrame(self, fg_color=T["kartu"], corner_radius=0, height=66,
                         border_width=0)
        h.pack(fill="x")
        h.pack_propagate(False)
        ctk.CTkFrame(self, height=1, fg_color=T["garis"], corner_radius=0).pack(fill="x")

        merek = bening(h)
        merek.pack(side="left", padx=(24, 28))
        logo = ctk.CTkLabel(merek, text="SLR", width=40, height=40, corner_radius=10,
                            fg_color=T["primer"], text_color=T["putih"], font=font(13, True))
        logo.pack(side="left")
        nama = bening(merek)
        nama.pack(side="left", padx=10)
        teks(nama, "Sukses Lancar Rejeki", 15, True).pack(anchor="w", pady=(10, 0))
        teks(nama, "Agen tiket bus semua PO", 11, warna="redup").pack(anchor="w")

        self.nav = {}
        for kunci, label, tujuan in (("cari", "Cari Bus", "beranda"), ("tiket", "Tiket Saya", "tiket_saya")):
            b = tombol(h, label, lambda t=tujuan: self.buka(t), "teks", 110, 40, 14)
            b.pack(side="left", padx=2)
            self.nav[kunci] = b

        kanan = bening(h)
        kanan.pack(side="right", padx=20)
        tombol(kanan, "Keluar", self.app.keluar, "garis", 80, 36, 12).pack(side="right", padx=(8, 0))
        tombol(kanan, "Tema", self.app.ganti_tema, "garis", 64, 36, 12, False).pack(side="right", padx=4)
        chip(kanan, f"Pelanggan · {self.pelanggan.nama}", "netral", 12, True).pack(side="right", padx=8)
        self.tombol_lonceng = tombol(kanan, "Pengingat", self.tampil_pengingat, "garis", 104, 36, 12)
        self.tombol_lonceng.pack(side="right", padx=4)

    # ── Navigasi ─────────────────────────────────────────────────────
    def buka(self, nama: str, **kw):
        if self._aktif is not None:
            self.halaman[self._aktif].pack_forget()
        self._aktif = nama
        halaman = self.halaman[nama]
        halaman.pack(fill="both", expand=True)
        halaman.muat(**kw)
        aktif = {"beranda": "cari", "hasil": "cari", "kursi": "cari", "bayar": "cari",
                 "tiket": "tiket", "tiket_saya": "tiket"}[nama]
        for k, b in self.nav.items():
            b.configure(fg_color=T["primer_lembut"] if k == aktif else "transparent")
        self.perbarui_pengingat()

    # ── Pengingat perjalanan ─────────────────────────────────────────
    def daftar_pengingat(self):
        return self.ctx.pengingat.untuk(self.pelanggan)

    def perbarui_pengingat(self):
        n = len(self.daftar_pengingat())
        self.tombol_lonceng.configure(text=f"Pengingat ({n})" if n else "Pengingat",
                                      fg_color=T["aksen"] if n else "transparent",
                                      text_color=T["teks_aksen"] if n else T["teks"])

    def tampil_pengingat(self):
        daftar = self.daftar_pengingat()
        dlg = Dialog(self, "Pengingat perjalanan", 520, 160 + 118 * max(1, len(daftar)))
        teks(dlg, "Pengingat perjalanan", 20, True).pack(anchor="w", padx=22, pady=(20, 4))
        if not daftar:
            teks(dlg, "Belum ada perjalanan dalam 3 hari ke depan.", 13, warna="redup").pack(
                anchor="w", padx=22, pady=8)
        for p in daftar:
            k = kartu(dlg)
            k.pack(fill="x", padx=20, pady=6)
            baris = bening(k)
            baris.pack(fill="x", padx=14, pady=(12, 0))
            chip(baris, {"HARI_INI": "Hari ini", "BESOK": "Besok", "SEGERA": "Segera"}[p.jenis],
                 "bahaya" if p.jenis == "HARI_INI" else "aksen", 11, True).pack(side="left")
            teks(baris, p.judul, 14, True).pack(side="left", padx=8)
            teks(k, p.pesan, 12, warna="redup", wraplength=440).pack(fill="x", padx=14, pady=(6, 4))
            tombol(k, "Lihat e-tiket", lambda kode=p.kode_booking, d=dlg: self._ke_tiket(kode, d),
                   "primer", 120, 32, 12).pack(anchor="e", padx=14, pady=(0, 12))
        tombol(dlg, "Tutup", dlg.destroy, "garis", 90, 36).pack(pady=(8, 16))

    def _ke_tiket(self, kode, dlg):
        dlg.destroy()
        b = self.ctx.pemesanan.cari_booking(kode)
        if b:
            self.buka("tiket", booking=b)


def _hari(n):
    from datetime import timedelta
    return timedelta(days=n)
