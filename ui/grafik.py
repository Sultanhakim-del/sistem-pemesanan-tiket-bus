"""Grafik sederhana berbasis canvas untuk dashboard (hanya jumlah, bukan uang)."""

import tkinter as tk

from .tema import font_kanvas as fk, warna


class Donat(tk.Canvas):
    """Diagram donat: data = [(label, nilai, nama_warna_tema), ...]."""

    def __init__(self, parent, data, ukuran: int = 170, judul_tengah: str = "pemesanan"):
        super().__init__(parent, width=ukuran, height=ukuran, highlightthickness=0, bd=0)
        self.data, self.ukuran, self.judul_tengah = data, ukuran, judul_tengah
        self.gambar()

    def atur(self, data) -> None:
        self.data = data
        self.gambar()

    def gambar(self) -> None:
        self.delete("all")
        self.configure(bg=warna("kartu"))
        u, tebal = self.ukuran, 24
        kotak = (tebal / 2 + 6, tebal / 2 + 6, u - tebal / 2 - 6, u - tebal / 2 - 6)
        total = sum(v for _, v, _ in self.data)
        if total == 0:
            self.create_oval(*kotak, outline=warna("garis"), width=tebal)
        else:
            sudut = 90.0
            for _, v, w in self.data:
                if v == 0:
                    continue
                sapuan = -360.0 * v / total
                self.create_arc(*kotak, start=sudut, extent=sapuan - 0.01 if v < total else sapuan,
                                style="arc", outline=warna(w), width=tebal)
                sudut += sapuan
        self.create_text(u / 2, u / 2 - 8, text=str(total), font=fk(26, True), fill=warna("teks"))
        self.create_text(u / 2, u / 2 + 16, text=self.judul_tengah, font=fk(10), fill=warna("redup"))


class BatangHarian(tk.Canvas):
    """Batang vertikal: data = [(label, nilai), ...]."""

    def __init__(self, parent, data, lebar: int = 300, tinggi: int = 170):
        super().__init__(parent, width=lebar, height=tinggi, highlightthickness=0, bd=0)
        self.data = data
        self.bind("<Configure>", lambda _e: self.gambar())

    def atur(self, data) -> None:
        self.data = data
        self.gambar()

    def gambar(self) -> None:
        self.delete("all")
        self.configure(bg=warna("kartu"))
        w, h = max(self.winfo_width(), 200), max(self.winfo_height(), 120)
        if not self.data:
            return
        maks = max(1, max(v for _, v in self.data))
        n = len(self.data)
        lebar_kolom = (w - 16) / n
        dasar = h - 24
        self.create_line(8, dasar, w - 8, dasar, fill=warna("garis"))
        for i, (label, v) in enumerate(self.data):
            x0 = 8 + i * lebar_kolom + lebar_kolom * 0.22
            x1 = 8 + (i + 1) * lebar_kolom - lebar_kolom * 0.22
            tinggi_batang = (dasar - 22) * v / maks
            if v:
                self.create_rectangle(x0, dasar - tinggi_batang, x1, dasar,
                                      fill=warna("primer"), outline="")
            else:
                self.create_line(x0, dasar - 1, x1, dasar - 1, fill=warna("garis"), width=3)
            self.create_text((x0 + x1) / 2, dasar - tinggi_batang - 10, text=str(v),
                             font=fk(10, True), fill=warna("teks"))
            self.create_text((x0 + x1) / 2, dasar + 12, text=label, font=fk(9), fill=warna("redup"))
