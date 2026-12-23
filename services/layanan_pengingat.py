"""Pengingat perjalanan untuk pelanggan (seperti notifikasi aplikasi perjalanan)."""

from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from models import Pelanggan, STATUS_AKTIF
from utils import format_jam, format_tanggal
from .layanan_pemesanan import LayananPemesanan

BATAS_HARI_PENGINGAT = 3


@dataclass
class Pengingat:
    kode_booking: str
    jenis: str                  # HARI_INI | BESOK | SEGERA
    judul: str
    pesan: str
    waktu_berangkat: datetime


class LayananPengingat:
    def __init__(self, pemesanan: LayananPemesanan,
                 jam: Callable[[], datetime] = datetime.now):
        self.pemesanan = pemesanan
        self._jam = jam

    def untuk(self, pelanggan: Pelanggan) -> list[Pengingat]:
        """Pengingat untuk pemesanan aktif yang berangkat dalam 3 hari ke depan."""
        sekarang = self._jam()
        hasil = []
        for b in self.pemesanan.booking_pelanggan(pelanggan):
            naik = b.waktu_naik
            if b.status != STATUS_AKTIF or naik is None or naik <= sekarang:
                continue
            selisih_hari = (naik.date() - sekarang.date()).days
            if selisih_hari > BATAS_HARI_PENGINGAT:
                continue
            rute = f"{b.kota_naik} → {b.kota_turun}" if b.kota_naik else b.jadwal.rute
            kursi = ", ".join(b.kursi)
            if selisih_hari == 0:
                menit = int((naik - sekarang).total_seconds() // 60)
                sisa = (f"{menit // 60} jam {menit % 60} menit" if menit >= 60
                        else f"{menit} menit")
                jenis, judul = "HARI_INI", "Hari ini Anda berangkat"
                pesan = (f"{rute}, pukul {format_jam(naik)} ({sisa} lagi). "
                         f"Kursi {kursi}. Tiba di titik naik 30 menit lebih awal.")
            elif selisih_hari == 1:
                jenis, judul = "BESOK", "Besok ada perjalanan"
                pesan = (f"{rute}, besok pukul {format_jam(naik)}. Kursi {kursi}. "
                         f"Siapkan e-tiket dan kode booking {b.kode_booking}.")
            else:
                jenis, judul = "SEGERA", f"{selisih_hari} hari lagi berangkat"
                pesan = f"{rute}, {format_tanggal(naik.date())} pukul {format_jam(naik)}. Kursi {kursi}."
            hasil.append(Pengingat(b.kode_booking, jenis, judul, pesan, naik))
        return sorted(hasil, key=lambda p: p.waktu_berangkat)
