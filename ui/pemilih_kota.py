"""Pemilih kota dengan kotak pencarian (seperti Traveloka)."""

from typing import Callable

import customtkinter as ctk

from .tema import T, font
from .widget_dasar import Dialog, tarik, teks, tombol


class PemilihKota(ctk.CTkButton):
    def __init__(self, parent, daftar_kota: list[str], judul: str,
                 command: Callable[[str | None], None] | None = None, **kw):
        super().__init__(parent, text="", height=48, corner_radius=10, anchor="w",
                         font=font(15, True), fg_color=T["kartu"], hover_color=T["kartu2"],
                         text_color=T["teks"], border_width=1, border_color=T["garis"],
                         command=self._buka, **kw)
        self.daftar_kota = daftar_kota
        self.judul = judul
        self.nilai: str | None = None
        self.perubahan = command
        self._tampil()

    def _tampil(self):
        if self.nilai:
            self.configure(text=f"   {self.nilai}", text_color=T["teks"])
        else:
            self.configure(text=f"   {self.judul}", text_color=T["redup"])

    def atur(self, nama: str | None, panggil: bool = False) -> None:
        self.nilai = nama
        self._tampil()
        if panggil and self.perubahan:
            self.perubahan(nama)

    def _buka(self):
        dlg = Dialog(self, self.judul, 380, 520)
        cari = ctk.CTkEntry(dlg, height=40, corner_radius=10, font=font(14),
                            placeholder_text="Ketik nama kota…", fg_color=T["kartu"],
                            border_color=T["garis"], text_color=T["teks"])
        cari.pack(fill="x", padx=16, pady=(16, 8))
        daftar = tarik(dlg)
        daftar.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        def pilih(nama):
            dlg.destroy()
            self.atur(nama, True)

        def isi(*_):
            for w in daftar.winfo_children():
                w.destroy()
            kata = cari.get().strip().lower()
            cocok = [k for k in self.daftar_kota if kata in k.lower()]
            for k in cocok:
                tombol(daftar, k, lambda n=k: pilih(n), "teks", tinggi=40, ukuran=14,
                       tebal=False, anchor="w", text_color=T["teks"]).pack(fill="x", pady=1)
            if not cocok:
                teks(daftar, "Kota tidak ditemukan", 13, warna="redup").pack(pady=20)

        cari.bind("<KeyRelease>", isi)
        isi()
        dlg.after(200, cari.focus_set)
