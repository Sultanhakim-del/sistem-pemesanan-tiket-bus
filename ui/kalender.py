"""Kalender bulanan dan pemilih tanggal."""

import calendar
from datetime import date, timedelta
from typing import Callable

import customtkinter as ctk

from utils import NAMA_BULAN, NAMA_HARI_SINGKAT, format_tanggal
from .tema import T, font
from .widget_dasar import Dialog, teks, tombol

# Tingkat keramaian -> warna sel (terang, gelap)
LATAR_TINGKAT = {
    0: "transparent",
    1: ("#E9F4F0", "#14302A"),
    2: ("#CDE8DF", "#1B4339"),
    3: ("#A9D7C8", "#245B4C"),
}

# penanda(tgl) -> (teks kecil atau None, tingkat 0-3)
Penanda = Callable[[date], tuple[str | None, int]]


class KalenderBulan(ctk.CTkFrame):
    """Kalender satu bulan; tiap tanggal dapat diberi keterangan dan warna."""

    def __init__(self, parent, awal: date, *, tanggal_min: date | None = None,
                 tanggal_maks: date | None = None, penanda: Penanda | None = None,
                 command: Callable[[date], None] | None = None, terpilih: date | None = None,
                 sel_lebar: int = 62, sel_tinggi: int = 48, ganti_bulan=None):
        super().__init__(parent, fg_color="transparent")
        self.tahun, self.bulan = awal.year, awal.month
        self.tanggal_min, self.tanggal_maks = tanggal_min, tanggal_maks
        self.penanda, self.command = penanda, command
        self.terpilih = terpilih
        self.ganti_bulan = ganti_bulan          # dipanggil (tahun, bulan) saat bulan berganti
        self._tombol: list[tuple[ctk.CTkButton, date]] = []

        kepala = ctk.CTkFrame(self, fg_color="transparent")
        kepala.pack(fill="x", pady=(0, 8))
        tombol(kepala, "‹", lambda: self.geser(-1), "garis", 36, 34, 16).pack(side="left")
        self.judul = teks(kepala, "", 16, True, anchor="center")
        self.judul.pack(side="left", fill="x", expand=True)
        tombol(kepala, "›", lambda: self.geser(1), "garis", 36, 34, 16).pack(side="right")
        tombol(kepala, "Hari ini", self.ke_hari_ini, "teks", 72, 34, 12).pack(side="right", padx=6)

        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack()
        for i, nama in enumerate(NAMA_HARI_SINGKAT):
            teks(grid, nama, 12, True, "redup", width=sel_lebar, anchor="center").grid(row=0, column=i)
        for baris in range(6):
            for kolom in range(7):
                b = ctk.CTkButton(grid, text="", width=sel_lebar - 4, height=sel_tinggi,
                                  corner_radius=9, font=font(12), fg_color="transparent",
                                  hover_color=T["kartu2"], text_color=T["teks"],
                                  text_color_disabled=T["garis"], border_width=0)
                b.grid(row=baris + 1, column=kolom, padx=2, pady=2)
                self._tombol.append((b, date.today()))
        self.segarkan()

    # ── Navigasi ─────────────────────────────────────────────────────
    def geser(self, arah: int) -> None:
        bulan = self.bulan + arah
        tahun = self.tahun + (bulan - 1) // 12
        self.tahun, self.bulan = tahun, (bulan - 1) % 12 + 1
        self.segarkan()
        if self.ganti_bulan:
            self.ganti_bulan(self.tahun, self.bulan)

    def ke_hari_ini(self) -> None:
        h = date.today()
        self.tahun, self.bulan = h.year, h.month
        self.segarkan()
        if self.ganti_bulan:
            self.ganti_bulan(self.tahun, self.bulan)

    def pilih(self, tgl: date) -> None:
        self.terpilih = tgl
        self.segarkan()
        if self.command:
            self.command(tgl)

    # ── Tampilan ─────────────────────────────────────────────────────
    def segarkan(self) -> None:
        self.judul.configure(text=f"{NAMA_BULAN[self.bulan - 1]} {self.tahun}")
        awal = date(self.tahun, self.bulan, 1)
        mulai = awal - timedelta(days=awal.weekday())
        hari_ini = date.today()
        for i, (b, _) in enumerate(self._tombol):
            tgl = mulai + timedelta(days=i)
            self._tombol[i] = (b, tgl)
            if tgl.month != self.bulan:
                b.configure(text="", state="disabled", fg_color="transparent", border_width=0)
                continue
            di_luar = (self.tanggal_min and tgl < self.tanggal_min) or \
                      (self.tanggal_maks and tgl > self.tanggal_maks)
            label, tingkat = self.penanda(tgl) if self.penanda else (None, 0)
            teks_sel = f"{tgl.day}\n{label}" if label else f"{tgl.day}"
            terpilih = self.terpilih == tgl
            b.configure(
                text=teks_sel, state="disabled" if di_luar else "normal",
                fg_color=T["primer"] if terpilih else LATAR_TINGKAT.get(tingkat, "transparent"),
                text_color=T["putih"] if terpilih else T["teks"],
                hover_color=T["primer_h"] if terpilih else T["primer_lembut"],
                border_width=2 if tgl == hari_ini else 0, border_color=T["aksen"],
                command=lambda t=tgl: self.pilih(t))


class PemilihTanggal(ctk.CTkButton):
    """Tombol yang menampilkan tanggal terpilih dan membuka kalender."""

    def __init__(self, parent, tanggal: date, tanggal_min: date, tanggal_maks: date,
                 command: Callable[[date], None] | None = None, penanda: Penanda | None = None,
                 **kw):
        super().__init__(parent, text="", height=44, corner_radius=10, anchor="w",
                         font=font(14, True), fg_color=T["kartu"], hover_color=T["kartu2"],
                         text_color=T["teks"], border_width=1, border_color=T["garis"],
                         command=self._buka, **kw)
        self.tanggal = tanggal
        self.tanggal_min, self.tanggal_maks = tanggal_min, tanggal_maks
        self.perubahan, self.penanda = command, penanda
        self._tampil()

    def _tampil(self):
        self.configure(text="   " + format_tanggal(self.tanggal))

    def atur(self, tgl: date, panggil: bool = False) -> None:
        self.tanggal = tgl
        self._tampil()
        if panggil and self.perubahan:
            self.perubahan(tgl)

    def _buka(self):
        dlg = Dialog(self, "Pilih tanggal keberangkatan", 520, 440)

        def dipilih(tgl):
            dlg.destroy()
            self.atur(tgl, True)

        KalenderBulan(dlg, self.tanggal, tanggal_min=self.tanggal_min,
                      tanggal_maks=self.tanggal_maks, penanda=self.penanda,
                      command=dipilih, terpilih=self.tanggal).pack(padx=16, pady=16)
