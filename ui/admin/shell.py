"""Kerangka tampilan ADMIN: halaman dibuat saat pertama kali dibuka."""

import customtkinter as ctk

from ui.tema import T, font
from ui.widget_dasar import bening, teks, tombol

MENU = [("dashboard", "Dashboard"), ("jadwal", "Jadwal & Kalender"), ("pemesanan", "Pemesanan"),
        ("mitra", "Mitra PO"), ("armada", "Armada & Kursi"), ("rute", "Rute"),
        ("pelanggan", "Pelanggan")]

# Impor kelas halaman hanya saat dibutuhkan, bukan ketika modul shell dimuat.
KELAS_HALAMAN = {
    "dashboard": ("ui.admin.dashboard", "HalamanDashboard"),
    "jadwal": ("ui.admin.jadwal", "HalamanJadwal"),
    "pemesanan": ("ui.admin.pemesanan_admin", "HalamanPemesanan"),
    "mitra": ("ui.admin.mitra", "HalamanMitra"),
    "armada": ("ui.admin.armada", "HalamanArmada"),
    "rute": ("ui.admin.rute", "HalamanRute"),
    "pelanggan": ("ui.admin.pelanggan_admin", "HalamanPelanggan"),
}


class ShellAdmin(ctk.CTkFrame):
    """Hanya untuk admin: kelola PO, armada, rute, jadwal, dan pantau pemesanan."""

    def __init__(self, parent, app, admin):
        super().__init__(parent, fg_color=T["latar"], corner_radius=0)
        self.app, self.ctx, self.admin = app, app.ctx, admin

        samping = ctk.CTkFrame(self, fg_color=T["samping"], corner_radius=0, width=236)
        samping.pack(side="left", fill="y")
        samping.pack_propagate(False)
        merek = bening(samping)
        merek.pack(fill="x", padx=18, pady=(22, 4))
        ctk.CTkLabel(merek, text="SLR", width=40, height=40, corner_radius=10, fg_color=T["primer"],
                     text_color=T["putih"], font=font(13, True)).pack(side="left")
        n = bening(merek)
        n.pack(side="left", padx=10)
        teks(n, "Sukses Lancar Rejeki", 14, True, "putih").pack(anchor="w")
        teks(n, "Panel admin agen", 11, warna="samping_teks").pack(anchor="w")

        self.tombol_menu = {}
        wadah = bening(samping)
        wadah.pack(fill="x", padx=12, pady=(26, 0))
        for kunci, label in MENU:
            b = tombol(wadah, label, lambda k=kunci: self.buka(k), "samping", tinggi=42, ukuran=14,
                       tebal=False)
            b.pack(fill="x", pady=2)
            self.tombol_menu[kunci] = b

        bawah = bening(samping)
        bawah.pack(side="bottom", fill="x", padx=14, pady=18)
        teks(bawah, self.admin.nama, 13, True, "putih").pack(anchor="w")
        teks(bawah, "Admin", 11, warna="samping_teks").pack(anchor="w", pady=(0, 10))
        tombol(bawah, "Ganti tema", self.app.ganti_tema, "samping", tinggi=34, ukuran=12, tebal=False).pack(fill="x")
        tombol(bawah, "Keluar", self.app.keluar, "samping", tinggi=34, ukuran=12, tebal=False).pack(fill="x")

        self.konten = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self.konten.pack(side="left", fill="both", expand=True)

        # Halaman disimpan setelah dibuat agar navigasi berikutnya tidak membuat ulang UI.
        self.halaman = {}
        self._aktif = None
        self.buka("dashboard")

    def buka(self, nama: str, **kw):
        if nama not in KELAS_HALAMAN:
            return

        if self._aktif is not None and self._aktif in self.halaman:
            self.halaman[self._aktif].pack_forget()

        if nama not in self.halaman:
            from importlib import import_module
            modul, nama_kelas = KELAS_HALAMAN[nama]
            kelas = getattr(import_module(modul), nama_kelas)
            self.halaman[nama] = kelas(self.konten, self)

        self._aktif = nama
        halaman = self.halaman[nama]
        halaman.pack(fill="both", expand=True)
        halaman.muat(**kw)

        for k, b in self.tombol_menu.items():
            if k == nama:
                b.configure(fg_color=T["primer"], hover_color=T["primer"], text_color=T["putih"])
            else:
                b.configure(fg_color="transparent", hover_color=T["samping_h"], text_color=T["samping_teks"])
