"""Warna, huruf, dan ukuran bersama (mode terang & gelap)."""

import customtkinter as ctk

FAMILI = "Roboto"      # dibawa CustomTkinter, tersedia di semua platform

# Warna: (terang, gelap). Terinspirasi rambu hijau jalan tol dan marka kuning jalan.
T = {
    "latar": ("#F0F3F1", "#0E1417"),
    "kartu": ("#FFFFFF", "#182025"),
    "kartu2": ("#F4F7F6", "#202A30"),
    "garis": ("#D6DEDB", "#2B373E"),
    "teks": ("#1A2A30", "#E6EDEB"),
    "redup": ("#5A6A6F", "#97A7AC"),
    "primer": ("#0B6B57", "#38B898"),
    "primer_h": ("#08574A", "#2E9F82"),
    "primer_lembut": ("#DDF0EA", "#163830"),
    "aksen": ("#F5B700", "#F5B700"),
    "aksen_h": ("#DBA300", "#DBA300"),
    "teks_aksen": ("#2A2000", "#2A2000"),
    "aksen_lembut": ("#FFF1C4", "#3A3112"),
    "aksen_teks": ("#7A5600", "#F2CB5A"),
    "bahaya": ("#B3402B", "#E8826D"),
    "bahaya_h": ("#963322", "#D06F5A"),
    "bahaya_lembut": ("#F8E0DA", "#3A2420"),
    "info": ("#23548F", "#7FB1EA"),
    "samping": ("#16252B", "#0A1013"),
    "samping_h": ("#21343B", "#16222A"),
    "samping_teks": ("#C7D5D2", "#B5C5C2"),
    "laut": ("#E3EDEF", "#0C1A1F"),
    "darat": ("#FBFBF6", "#17262B"),
    "terisi": ("#CDD5D2", "#303D44"),
    "putih": ("#FFFFFF", "#FFFFFF"),
}


def mode_gelap() -> bool:
    return ctk.get_appearance_mode() == "Dark"


def warna(nama: str) -> str:
    """Warna tunggal untuk mode aktif (dipakai canvas)."""
    return T[nama][1 if mode_gelap() else 0]


_font_cache: dict = {}


def font(ukuran: int = 13, tebal: bool = False) -> ctk.CTkFont:
    kunci = (ukuran, tebal)
    if kunci not in _font_cache:
        _font_cache[kunci] = ctk.CTkFont(family=FAMILI, size=ukuran,
                                         weight="bold" if tebal else "normal")
    return _font_cache[kunci]


def font_kanvas(ukuran: int = 10, tebal: bool = False) -> tuple:
    return (FAMILI, ukuran, "bold") if tebal else (FAMILI, ukuran)


def segarkan_kanvas(widget) -> None:
    """Minta semua canvas menggambar ulang setelah tema berubah."""
    for anak in widget.winfo_children():
        gambar = getattr(anak, "gambar", None)
        if callable(gambar):
            try:
                gambar()
            except Exception:       # widget yang sedang dihancurkan
                pass
        segarkan_kanvas(anak)
