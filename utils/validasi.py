"""Validasi input bersama untuk aplikasi."""

import re


def valid_nama(nama: str) -> bool:
    return isinstance(nama, str) and bool(nama.strip())


def normalisasi_telepon(telepon: str) -> str:
    """Ambil digit saja; awalan +62/62 diubah menjadi 0."""
    digit = re.sub(r"\D", "", telepon or "")
    if digit.startswith("62"):
        digit = "0" + digit[2:]
    return digit


def valid_telepon(telepon: str) -> bool:
    digit = normalisasi_telepon(telepon)
    return digit.startswith("0") and 9 <= len(digit) <= 14


def valid_email(email: str) -> bool:
    """Email boleh kosong; bila diisi harus berbentuk umum."""
    email = (email or "").strip()
    return not email or re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None


def format_rupiah(nilai: int) -> str:
    return f"Rp{nilai:,}".replace(",", ".")
