"""Penyimpanan data ke file JSON (penulisan atomik)."""

import json
import os
from pathlib import Path

# Lokasi folder utama proyek
FOLDER_PROYEK = Path(__file__).resolve().parent.parent

# Lokasi folder dan file penyimpanan
FOLDER_DATA = FOLDER_PROYEK / "data"
FILE_PEMESANAN = FOLDER_DATA / "pemesanan.json"   # data pemesanan (sudah ada sejak versi awal)
FILE_MASTER = FOLDER_DATA / "master.json"         # PO, armada, rute, jadwal rutin, akun


def simpan_json(data, file=None):
    """Menyimpan data ke file JSON. Tanpa argumen file -> data pemesanan."""
    tujuan = Path(file) if file else FILE_PEMESANAN
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    sementara = tujuan.with_suffix(tujuan.suffix + ".tmp")
    with open(sementara, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(sementara, tujuan)


def baca_json(file=None, default=None):
    """Membaca data dari file JSON; mengembalikan default bila file belum ada."""
    sumber = Path(file) if file else FILE_PEMESANAN
    if not sumber.exists():
        return [] if default is None else default
    try:
        with open(sumber, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return [] if default is None else default
