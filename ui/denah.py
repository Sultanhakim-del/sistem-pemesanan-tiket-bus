"""Denah kursi bus: untuk memilih kursi (pelanggan) dan menata layout (admin)."""

import tkinter as tk
from typing import Callable

from models import TataLetakKursi
from utils import format_rupiah
from .tema import font_kanvas as fk, warna

UKURAN = 44
JARAK = 8
LORONG = 34
MARGIN = 24
TINGGI_KABIN = 84


class DenahKursi(tk.Canvas):
    """Denah dari atas: depan bus di bagian atas.

    mode "pilih": kursi terisi tidak dapat diklik, kursi dipilih berwarna kuning.
    mode "edit": klik mengaktif/nonaktifkan kursi (mengubah kapasitas).
    """

    def __init__(self, parent, tata_letak: TataLetakKursi, mode: str = "pilih",
                 terisi: Callable[[str], bool] | None = None,
                 harga: Callable[[str], int] | None = None,
                 on_klik: Callable[[str], None] | None = None):
        super().__init__(parent, highlightthickness=0, bd=0)
        self.tata_letak = tata_letak
        self.mode = mode
        self.terisi = terisi or (lambda _l: False)
        self.harga = harga
        self.on_klik = on_klik
        self.terpilih: set[str] = set()
        self._kotak: dict[str, tuple[int, int, int, int]] = {}
        self._hover: str | None = None
        self.bind("<Motion>", self._gerak)
        self.bind("<Leave>", self._keluar)
        self.bind("<Button-1>", self._klik)
        self.gambar()

    # ── API ──────────────────────────────────────────────────────────
    def atur(self, tata_letak: TataLetakKursi | None = None, terpilih=None) -> None:
        if tata_letak is not None:
            self.tata_letak = tata_letak
        if terpilih is not None:
            self.terpilih = set(terpilih)
        self.gambar()

    def ukuran_total(self) -> tuple[int, int]:
        t = self.tata_letak
        lebar = 2 * MARGIN + t.jumlah_kolom * UKURAN + (t.jumlah_kolom - 1) * JARAK + LORONG
        tinggi = TINGGI_KABIN + t.jumlah_baris * (UKURAN + JARAK) + MARGIN
        return lebar, tinggi

    # ── Gambar ───────────────────────────────────────────────────────
    @staticmethod
    def _bulat(c, x0, y0, x1, y1, r, **kw):
        titik = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1,
                 x1 - r, y1, x0 + r, y1, x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
        return c.create_polygon(titik, smooth=True, **kw)

    def gambar(self) -> None:
        self.delete("all")
        lebar, tinggi = self.ukuran_total()
        self.configure(width=lebar, height=tinggi, bg=warna("kartu"))
        self._bulat(self, 4, 4, lebar - 4, tinggi - 4, 34, fill=warna("kartu2"),
                    outline=warna("redup"), width=2)
        # kabin: kemudi di kanan (lalu lintas Indonesia di sisi kiri)
        cx, cy = lebar - MARGIN - 26, 46
        self.create_oval(cx - 16, cy - 16, cx + 16, cy + 16, outline=warna("redup"), width=3)
        self.create_line(cx - 16, cy, cx + 16, cy, fill=warna("redup"), width=3)
        self.create_line(cx, cy, cx, cy + 16, fill=warna("redup"), width=3)
        self.create_text(cx, cy + 28, text="Sopir", fill=warna("redup"), font=fk(9))
        self.create_text(MARGIN + 28, 46, text="Pintu", fill=warna("redup"), font=fk(9))
        self.create_line(MARGIN, 66, MARGIN + 56, 66, fill=warna("redup"), width=3, dash=(4, 3))

        self._kotak.clear()
        t = self.tata_letak
        for b, baris in enumerate(t.baris_grid()):
            x = MARGIN
            y = TINGGI_KABIN + b * (UKURAN + JARAK)
            for sel in baris:
                if sel is None:
                    x += LORONG
                    continue
                self._kotak[sel] = (x, y, x + UKURAN, y + UKURAN)
                self._kursi(sel)
                x += UKURAN + JARAK
        self._tip()

    def _status(self, label: str) -> str:
        if not self.tata_letak.aktif(label):
            return "nonaktif"
        if label in self.terpilih:
            return "dipilih"
        if self.terisi(label):
            return "terisi"
        return "kosong"

    def _kursi(self, label: str) -> None:
        x0, y0, x1, y1 = self._kotak[label]
        s = self._status(label)
        if s == "nonaktif":
            if self.mode == "edit":
                self._bulat(self, x0, y0, x1, y1, 9, fill=warna("kartu"), outline=warna("garis"),
                            width=1, dash=(3, 3))
                self.create_text((x0 + x1) / 2, (y0 + y1) / 2, text="–", fill=warna("garis"),
                                 font=fk(14, True))
            return
        hover = self._hover == label and (s == "kosong" or self.mode == "edit")
        isi = {"kosong": warna("primer_lembut") if hover else warna("kartu"),
               "dipilih": warna("aksen"), "terisi": warna("terisi")}[s]
        garis = {"kosong": warna("primer"), "dipilih": warna("teks_aksen"),
                 "terisi": warna("garis")}[s]
        self._bulat(self, x0, y0, x1, y1, 9, fill=isi, outline=garis, width=2)
        # sandaran kepala
        self._bulat(self, x0 + 8, y0 + 4, x1 - 8, y0 + 10, 3, fill=garis, outline="")
        warna_teks = {"kosong": warna("teks"), "dipilih": warna("teks_aksen"),
                      "terisi": warna("redup")}[s]
        self.create_text((x0 + x1) / 2, y0 + 28, text=label, fill=warna_teks,
                         font=fk(10, s == "dipilih"))

    def _tip(self) -> None:
        self.delete("tip")
        l = self._hover
        if not l or l not in self._kotak or not self.tata_letak.aktif(l):
            return
        x0, y0, x1, _ = self._kotak[l]
        if self.mode == "edit":
            isi = f"{l} · klik untuk nonaktifkan"
        elif self.terisi(l):
            isi = f"{l} · sudah dipesan"
        else:
            isi = f"{l}" + (f" · {format_rupiah(self.harga(l))}" if self.harga else "")
        t = self.create_text(0, 0, text=isi, font=fk(10, True), fill=warna("putih"), tags="tip")
        a, b, c, d = self.bbox(t)
        w = c - a + 16
        cx = min(max((x0 + x1) / 2, w / 2 + 4), self.winfo_reqwidth() - w / 2 - 4)
        cy = y0 - 14
        self.move(t, cx - (a + c) / 2, cy - (b + d) / 2)
        a, b, c, d = self.bbox(t)
        r = self._bulat(self, a - 8, b - 4, c + 8, d + 4, 7, fill=warna("teks"), outline="", tags="tip")
        self.tag_raise(t)

    # ── Interaksi ────────────────────────────────────────────────────
    def _kursi_di(self, x, y) -> str | None:
        for label, (x0, y0, x1, y1) in self._kotak.items():
            if x0 <= x <= x1 and y0 <= y <= y1:
                return label
        return None

    def _gerak(self, e):
        l = self._kursi_di(e.x, e.y)
        if l != self._hover:
            self._hover = l
            self.gambar()
        bisa = l and (self.mode == "edit" or (self.tata_letak.aktif(l) and not self.terisi(l)))
        self.configure(cursor="hand2" if bisa else "")

    def _keluar(self, _e):
        if self._hover:
            self._hover = None
            self.gambar()

    def _klik(self, e):
        l = self._kursi_di(e.x, e.y)
        if l is None:
            return
        if self.mode == "pilih" and (not self.tata_letak.aktif(l) or self.terisi(l)):
            return
        if self.on_klik:
            self.on_klik(l)
