"""Widget kecil yang dipakai di seluruh aplikasi."""

import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from . import tema
from .tema import T, font

RADIUS_KARTU = 14


def kartu(parent, **kw) -> ctk.CTkFrame:
    kw.setdefault("fg_color", T["kartu"])
    kw.setdefault("corner_radius", RADIUS_KARTU)
    kw.setdefault("border_width", 1)
    kw.setdefault("border_color", T["garis"])
    return ctk.CTkFrame(parent, **kw)


def bening(parent, **kw) -> ctk.CTkFrame:
    kw.setdefault("fg_color", "transparent")
    kw.setdefault("corner_radius", 0)
    return ctk.CTkFrame(parent, **kw)


def teks(parent, isi: str = "", ukuran: int = 13, tebal: bool = False,
         warna: str = "teks", **kw) -> ctk.CTkLabel:
    kw.setdefault("anchor", "w")
    kw.setdefault("justify", "left")
    return ctk.CTkLabel(parent, text=isi, font=font(ukuran, tebal),
                        text_color=T[warna], **kw)


GAYA_TOMBOL = {
    "primer": dict(fg_color=T["primer"], hover_color=T["primer_h"], text_color=T["putih"]),
    "aksen": dict(fg_color=T["aksen"], hover_color=T["aksen_h"], text_color=T["teks_aksen"]),
    "garis": dict(fg_color="transparent", hover_color=T["kartu2"], text_color=T["teks"],
                  border_width=1, border_color=T["garis"]),
    "teks": dict(fg_color="transparent", hover_color=T["primer_lembut"], text_color=T["primer"]),
    "bahaya": dict(fg_color=T["bahaya"], hover_color=T["bahaya_h"], text_color=T["putih"]),
    "bahaya_garis": dict(fg_color="transparent", hover_color=T["bahaya_lembut"],
                         text_color=T["bahaya"], border_width=1, border_color=T["bahaya"]),
    "samping": dict(fg_color="transparent", hover_color=T["samping_h"],
                    text_color=T["samping_teks"], anchor="w"),
    "samping_aktif": dict(fg_color=T["primer"], hover_color=T["primer"],
                          text_color=T["putih"], anchor="w"),
}


def tombol(parent, isi: str, command=None, gaya: str = "primer", lebar: int = 0,
           tinggi: int = 38, ukuran: int = 13, tebal: bool = True, **kw) -> ctk.CTkButton:
    opsi = dict(GAYA_TOMBOL[gaya])
    opsi.update(kw)
    if lebar:
        opsi["width"] = lebar
    return ctk.CTkButton(parent, text=isi, command=command, height=tinggi,
                         corner_radius=10, font=font(ukuran, tebal), **opsi)


GAYA_CHIP = {
    "primer": ("primer_lembut", "primer"),
    "aksen": ("aksen_lembut", "aksen_teks"),
    "bahaya": ("bahaya_lembut", "bahaya"),
    "netral": ("kartu2", "redup"),
    "info": ("kartu2", "info"),
    "solid": ("primer", "putih"),
}


def chip(parent, isi: str, gaya: str = "netral", ukuran: int = 11, tebal: bool = False,
         **kw) -> ctk.CTkLabel:
    bg, fg = GAYA_CHIP[gaya]
    return ctk.CTkLabel(parent, text=f"  {isi}  ", font=font(ukuran, tebal),
                        fg_color=T[bg], text_color=T[fg], corner_radius=9, height=22, **kw)


def pemisah(parent, **kw) -> ctk.CTkFrame:
    return ctk.CTkFrame(parent, height=1, fg_color=T["garis"], corner_radius=0, **kw)


def isian(parent, label: str, nilai: str = "", placeholder: str = "", lebar: int = 0,
          tampil: str = "") -> tuple[ctk.CTkFrame, ctk.CTkEntry]:
    """Label kecil + kotak isian dalam satu frame."""
    f = bening(parent)
    teks(f, label, 12, warna="redup").pack(anchor="w", pady=(0, 3))
    e = ctk.CTkEntry(f, height=38, corner_radius=9, font=font(13), placeholder_text=placeholder,
                     fg_color=T["kartu"], border_color=T["garis"], text_color=T["teks"],
                     show=tampil, **({"width": lebar} if lebar else {}))
    if nilai:
        e.insert(0, nilai)
    e.pack(fill="x")
    return f, e


def pilihan(parent, label: str, nilai: list[str], awal: str | None = None, command=None,
            lebar: int = 0) -> tuple[ctk.CTkFrame, ctk.CTkOptionMenu]:
    f = bening(parent)
    teks(f, label, 12, warna="redup").pack(anchor="w", pady=(0, 3))
    var = ctk.StringVar(value=awal if awal is not None else (nilai[0] if nilai else ""))
    m = ctk.CTkOptionMenu(f, values=nilai or [""], variable=var, height=38, corner_radius=9,
                          font=font(13), dropdown_font=font(13), fg_color=T["kartu"],
                          button_color=T["kartu2"], button_hover_color=T["garis"],
                          text_color=T["teks"], dropdown_fg_color=T["kartu"],
                          dropdown_text_color=T["teks"], dropdown_hover_color=T["primer_lembut"],
                          command=command, **({"width": lebar} if lebar else {}))
    m.pack(fill="x")
    return f, m


def tarik(parent) -> ctk.CTkScrollableFrame:
    """Frame yang dapat digulir dengan latar transparan."""
    return ctk.CTkScrollableFrame(parent, fg_color="transparent", corner_radius=0)


# ── Kartu statistik ──────────────────────────────────────────────────
def kartu_stat(parent, judul: str, nilai, keterangan: str = "", warna_nilai: str = "primer"):
    k = kartu(parent)
    teks(k, judul, 12, warna="redup").pack(anchor="w", padx=16, pady=(14, 0))
    teks(k, str(nilai), 30, True, warna_nilai).pack(anchor="w", padx=16)
    teks(k, keterangan or " ", 12, warna="redup").pack(anchor="w", padx=16, pady=(0, 14))
    return k


class TabPilihan(ctk.CTkFrame):
    """Deretan tombol pilihan tunggal (teks terpilih putih di atas hijau)."""

    def __init__(self, parent, nilai: list[str], command=None, tinggi: int = 36, lebar: int = 0):
        super().__init__(parent, fg_color=T["kartu2"], corner_radius=11, border_width=1,
                         border_color=T["garis"])
        self.nilai, self.command, self._pilih = nilai, command, nilai[0]
        self._tombol: dict[str, ctk.CTkButton] = {}
        for n in nilai:
            b = ctk.CTkButton(self, text=n, height=tinggi - 8, corner_radius=8, font=font(13, True),
                              command=lambda x=n: self._klik(x), border_width=0,
                              **({"width": lebar} if lebar else {}))
            b.pack(side="left", padx=3, pady=3)
            self._tombol[n] = b
        self.set(nilai[0])

    def set(self, n: str) -> None:
        self._pilih = n
        for k, b in self._tombol.items():
            if k == n:
                b.configure(fg_color=T["primer"], hover_color=T["primer"], text_color=T["putih"])
            else:
                b.configure(fg_color="transparent", hover_color=T["garis"], text_color=T["teks"])

    def get(self) -> str:
        return self._pilih

    def _klik(self, n: str) -> None:
        self.set(n)
        if self.command:
            self.command(n)


# ── Tabel sederhana ──────────────────────────────────────────────────
class Tabel(ctk.CTkFrame):
    """Tabel dengan judul tetap dan isi yang dapat digulir.

    Sel dapat berupa teks biasa atau tuple ("chip", teks, gaya).
    """

    def __init__(self, parent, kolom: list[tuple[str, int]], on_pilih=None, tinggi_baris: int = 40,
                 lebar_tetap: bool = False):
        super().__init__(parent, fg_color=T["kartu"], corner_radius=RADIUS_KARTU,
                         border_width=1, border_color=T["garis"])
        if lebar_tetap:                      # untuk tabel di kolom sempit samping panel lain
            self.configure(width=sum(l for _, l in kolom) + 12 * len(kolom) + 30)
            self.pack_propagate(False)
        self.kolom = kolom
        self.on_pilih = on_pilih
        self.tinggi_baris = tinggi_baris
        self._baris: list[tuple[ctk.CTkFrame, object]] = []
        self._terpilih = None
        kepala = ctk.CTkFrame(self, fg_color=T["kartu2"], corner_radius=RADIUS_KARTU, height=36)
        kepala.pack(fill="x", padx=1, pady=(1, 0))
        kepala.pack_propagate(False)
        for judul, lebar in kolom:
            teks(kepala, judul, 12, True, "redup", width=lebar).pack(side="left", padx=(12, 0))
        self.isi_frame = tarik(self)
        self.isi_frame.pack(fill="both", expand=True, padx=2, pady=2)
        self.kosong = teks(self.isi_frame, "", 13, warna="redup")

    def isi(self, data: list[tuple[object, tuple]], pesan_kosong: str = "Belum ada data.") -> None:
        """data: daftar (kunci, (sel1, sel2, ...))."""
        for b, _ in self._baris:
            b.destroy()
        self._baris.clear()
        self.kosong.pack_forget()
        self._terpilih = None
        if not data:
            self.kosong.configure(text=pesan_kosong)
            self.kosong.pack(pady=30)
            return
        for kunci, sel in data:
            baris = ctk.CTkFrame(self.isi_frame, fg_color="transparent", corner_radius=8,
                                 height=self.tinggi_baris)
            baris.pack(fill="x", pady=1)
            baris.pack_propagate(False)
            for (judul, lebar), nilai in zip(self.kolom, sel):
                if isinstance(nilai, tuple) and nilai and nilai[0] == "chip":
                    w = ctk.CTkFrame(baris, fg_color="transparent", width=lebar, height=28)
                    w.pack(side="left", padx=(12, 0))
                    w.pack_propagate(False)
                    chip(w, nilai[1], nilai[2]).pack(side="left")
                else:
                    w = teks(baris, str(nilai), 13, width=lebar, anchor="w")
                    w.pack(side="left", padx=(12, 0))
                    w.configure(wraplength=lebar - 4)
            self._pasang_klik(baris, kunci)
            self._baris.append((baris, kunci))

    def _pasang_klik(self, baris, kunci):
        def klik(_e=None, b=baris, k=kunci):
            self.pilih(k)
            if self.on_pilih:
                self.on_pilih(k)

        def masuk(_e=None, b=baris):
            if self._terpilih is not b:
                b.configure(fg_color=T["kartu2"])

        def keluar(_e=None, b=baris):
            if self._terpilih is not b:
                b.configure(fg_color="transparent")

        for w in [baris, *baris.winfo_children()]:
            w.bind("<Button-1>", klik, add="+")
            w.bind("<Enter>", masuk, add="+")
            w.bind("<Leave>", keluar, add="+")
            for anak in w.winfo_children():
                anak.bind("<Button-1>", klik, add="+")

    def pilih(self, kunci) -> None:
        for b, k in self._baris:
            if k == kunci:
                b.configure(fg_color=T["primer_lembut"])
                self._terpilih = b
            else:
                b.configure(fg_color="transparent")
        if not any(k == kunci for _, k in self._baris):
            self._terpilih = None


# ── Dialog dan toast ─────────────────────────────────────────────────
class Dialog(ctk.CTkToplevel):
    """Jendela modal dengan judul dan isi; diposisikan di tengah induknya."""

    def __init__(self, parent, judul: str, lebar: int = 480, tinggi: int = 420):
        super().__init__(parent)
        induk = parent.winfo_toplevel()
        self.title(judul)
        self.configure(fg_color=T["latar"])
        self.transient(induk)
        self.resizable(False, False)
        x = induk.winfo_rootx() + max(0, (induk.winfo_width() - lebar) // 2)
        y = induk.winfo_rooty() + max(0, (induk.winfo_height() - tinggi) // 3)
        self.geometry(f"{lebar}x{tinggi}+{x}+{y}")
        self.bind("<Escape>", lambda _e: self.destroy())
        self._id_modal = self.after(120, self._modal)

    def destroy(self):
        if self._id_modal is not None:
            try:
                self.after_cancel(self._id_modal)
            except tk.TclError:
                pass
            self._id_modal = None
        super().destroy()

    def _modal(self):
        self._id_modal = None
        try:
            self.grab_set()
            self.focus_force()
        except tk.TclError:
            pass


def galat(induk, pesan: str, judul: str = "Tidak dapat diproses") -> None:
    messagebox.showwarning(judul, pesan, parent=induk.winfo_toplevel())


def konfirmasi(induk, pesan: str, judul: str = "Konfirmasi") -> bool:
    return messagebox.askyesno(judul, pesan, parent=induk.winfo_toplevel())


def info(induk, pesan: str, judul: str = "Informasi") -> None:
    messagebox.showinfo(judul, pesan, parent=induk.winfo_toplevel())


def toast(induk, pesan: str, gaya: str = "primer", ms: int = 2800) -> None:
    """Pemberitahuan singkat di bawah jendela."""
    root = induk.winfo_toplevel()
    bg = {"primer": "primer", "bahaya": "bahaya", "aksen": "aksen"}.get(gaya, "primer")
    fg = "teks_aksen" if bg == "aksen" else "putih"
    lbl = ctk.CTkLabel(root, text=f"   {pesan}   ", font=font(13, True), height=40,
                       fg_color=T[bg], text_color=T[fg], corner_radius=20)
    lbl.place(relx=0.5, rely=0.96, anchor="s")
    lbl.lift()
    app = induk._root()
    pewaktu = getattr(app, "pewaktu_toast", None)
    if pewaktu is None:
        pewaktu = app.pewaktu_toast = set()

    def hapus():
        pewaktu.discard(id_after)
        if lbl.winfo_exists():
            lbl.destroy()
    id_after = app.after(ms, hapus)
    pewaktu.add(id_after)

