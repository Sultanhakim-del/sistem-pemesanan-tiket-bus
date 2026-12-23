"""Jendela utama: mengatur perpindahan antara layar masuk, tampilan pelanggan, dan admin."""

from datetime import datetime
from pathlib import Path

import tkinter as tk

import customtkinter as ctk

from services.konteks import KonteksAplikasi
from . import tema
from .admin import ShellAdmin
from .layar_masuk import LayarMasuk
from .pelanggan import ShellPelanggan
from .tema import T


class AplikasiBus(ctk.CTk):
    """Aplikasi agen tiket bus. Dua tampilan terpisah: PELANGGAN dan ADMIN."""

    def __init__(self, folder_data: Path | None = None, jam=datetime.now):
        super().__init__()
        ctk.set_appearance_mode("light")
        self.title("Sukses Lancar Rejeki Travel — Agen Tiket Bus")
        self.minsize(1180, 720)
        lebar, tinggi = 1320, 820
        x = max(0, (self.winfo_screenwidth() - lebar) // 2)
        y = max(0, (self.winfo_screenheight() - tinggi) // 3)
        self.geometry(f"{lebar}x{tinggi}+{x}+{y}")
        self.configure(fg_color=T["latar"])
        self.ctx = KonteksAplikasi.buat(folder_data, jam)
        self.layar = None
        self._id_pengingat = None
        self.tampil_masuk()

    def _ganti_layar(self, kelas, *args):
        if self._id_pengingat is not None:
            self.after_cancel(self._id_pengingat)
            self._id_pengingat = None
        if self.layar is not None:
            self.layar.destroy()
        self.layar = kelas(self, *args)
        self.layar.pack(fill="both", expand=True)

    def tampil_masuk(self):
        self._ganti_layar(LayarMasuk, self)

    def masuk_pelanggan(self, pelanggan):
        self._ganti_layar(ShellPelanggan, self, pelanggan)
        if self.layar.daftar_pengingat():
            self._id_pengingat = self.after(500, self._munculkan_pengingat)

    def _munculkan_pengingat(self):
        self._id_pengingat = None
        if isinstance(self.layar, ShellPelanggan):
            self.layar.tampil_pengingat()

    def masuk_admin(self, admin):
        self._ganti_layar(ShellAdmin, self, admin)

    def keluar(self):
        self.tampil_masuk()

    def destroy(self):
        """Batalkan pewaktu milik aplikasi agar penutupan jendela bersih."""
        for id_after in list(getattr(self, "pewaktu_toast", ())):
            try:
                self.after_cancel(id_after)
            except tk.TclError:
                pass
        if self._id_pengingat is not None:
            try:
                self.after_cancel(self._id_pengingat)
            except tk.TclError:
                pass
            self._id_pengingat = None
        super().destroy()

    def ganti_tema(self):
        ctk.set_appearance_mode("light" if tema.mode_gelap() else "dark")
        self.update_idletasks()
        tema.segarkan_kanvas(self)
