"""Daftar pelanggan terdaftar."""

import customtkinter as ctk

from ui.widget_dasar import Tabel
from .umum import judul_halaman


class HalamanPelanggan(ctk.CTkFrame):
    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell, self.ctx = shell, shell.ctx
        judul_halaman(self, "Pelanggan", "Pelanggan yang pernah masuk atau memesan")
        self.tabel = Tabel(self, [("Nama", 220), ("Telepon", 150), ("Email", 230), ("Pemesanan", 100), ("Aktif", 90)])
        self.tabel.pack(fill="both", expand=True, padx=28, pady=(0, 18))

    def muat(self, **_):
        peta = dict(self.ctx.master.daftar_pelanggan)
        for p in self.ctx.pemesanan.pelanggan_unik():
            peta.setdefault(p.telepon, p)
        sekarang = self.ctx.jadwal.sekarang()
        data = []
        for tel, p in sorted(peta.items(), key=lambda x: x[1].nama):
            milik = self.ctx.pemesanan.booking_pelanggan(p)
            aktif = sum(1 for b in milik if b.status_tampil(sekarang) == "AKTIF")
            data.append((tel, (p.nama, p.telepon, p.email or "-", len(milik), aktif)))
        self.tabel.isi(data, "Belum ada pelanggan.")
