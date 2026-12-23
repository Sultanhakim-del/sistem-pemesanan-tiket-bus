"""Komponen tampilan yang dipakai bersama halaman admin."""

from ui.widget_dasar import bening, teks


def judul_halaman(parent, judul: str, sub: str = ""):
    """Judul seragam untuk halaman admin; mengembalikan frame kanan untuk tombol aksi."""
    atas = bening(parent)
    atas.pack(fill="x", padx=28, pady=(22, 10))
    kiri = bening(atas)
    kiri.pack(side="left")
    teks(kiri, judul, 26, True).pack(anchor="w")
    if sub:
        teks(kiri, sub, 13, warna="redup").pack(anchor="w")
    aksi = bening(atas)
    aksi.pack(side="right")
    return aksi
