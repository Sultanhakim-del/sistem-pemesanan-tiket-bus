"""Pembangkit jadwal harian, kalender ketersediaan, dan pencarian bus."""

import calendar
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Callable

from models import Jadwal, Penawaran
from .layanan_master import LayananMaster

MAKS_HARI_KE_DEPAN = 120

# Rute sambungan yang direkomendasikan: (asal, tujuan) -> kota transit.
# Berlaku untuk dua arah. Contoh: Surabaya -> Banyuwangi dilayani lewat
# Surabaya -> Jember lalu Jember -> Banyuwangi.
SAMBUNGAN = {("Surabaya", "Banyuwangi"): "Jember"}
MIN_TRANSIT = timedelta(minutes=30)       # jeda minimal pindah bus
MAKS_TRANSIT = timedelta(hours=6)         # lebih lama dari ini tidak direkomendasikan

WAKTU_HARI = {
    "Dini hari (00-05)": (0, 5),
    "Pagi (05-11)": (5, 11),
    "Siang (11-15)": (11, 15),
    "Sore (15-18)": (15, 18),
    "Malam (18-24)": (18, 24),
}


@dataclass
class PenawaranSambungan:
    """Dua bus berurutan (leg 1 lalu leg 2) yang bertemu di kota transit."""
    transit: str
    leg1: Penawaran
    leg2: Penawaran

    @property
    def berangkat(self) -> datetime:
        return self.leg1.berangkat

    @property
    def tiba(self) -> datetime:
        return self.leg2.tiba

    @property
    def jeda_menit(self) -> int:
        return int((self.leg2.berangkat - self.leg1.tiba).total_seconds() // 60)

    @property
    def harga(self) -> int:
        """Total harga per kursi untuk kedua ruas."""
        return self.leg1.harga + self.leg2.harga

    @property
    def kursi_tersedia(self) -> int:
        return min(self.leg1.kursi_tersedia, self.leg2.kursi_tersedia)


class LayananJadwal:
    """Membuat keberangkatan harian dari jadwal rutin dan mencarinya."""

    def __init__(self, master: LayananMaster, jam: Callable[[], datetime] = datetime.now):
        self.master = master
        self._jam = jam
        self._cache: dict[str, Jadwal] = {}
        master.pendengar_perubahan.append(self._master_berubah)

    def sekarang(self) -> datetime:
        return self._jam()

    # ── Sinkron dengan perubahan master ──────────────────────────────
    def _master_berubah(self, jenis: str, kode: str) -> None:
        if jenis == "armada":
            for j in self._cache.values():
                if j.armada is not None and j.armada.kode == kode:
                    j.sinkronkan_kursi()
        elif jenis == "rutin":
            for k in [k for k in self._cache if k.startswith(kode + "-")]:
                del self._cache[k]

    # ── Akses jadwal ─────────────────────────────────────────────────
    def jadwal_dari_kode(self, kode: str) -> Jadwal | None:
        if kode in self._cache:
            return self._cache[kode]
        try:
            kode_rutin, tgl = kode.rsplit("-", 1)
            tanggal = datetime.strptime(tgl, "%Y%m%d").date()
        except ValueError:
            return None
        rutin = self.master.daftar_rutin.get(kode_rutin)
        if rutin is None:
            return None
        jadwal = rutin.buat_jadwal(tanggal)
        self._cache[kode] = jadwal
        return jadwal

    def jadwal_pada(self, tgl: date) -> list[Jadwal]:
        hasil = []
        for rutin in self.master.daftar_rutin.values():
            if rutin.beroperasi_pada(tgl):
                hasil.append(self.jadwal_dari_kode(rutin.kode_jadwal(tgl)))
        return sorted(hasil, key=lambda j: (j.waktu_berangkat, j.rute))

    def arah_pada(self, tgl: date) -> dict[str, list[Jadwal]]:
        """Jadwal pada tanggal itu, dikelompokkan menurut arah perjalanan."""
        kelompok: dict[str, list[Jadwal]] = {}
        for j in self.jadwal_pada(tgl):
            kelompok.setdefault(j.rute, []).append(j)
        return dict(sorted(kelompok.items()))

    def jumlah_per_tanggal(self, tahun: int, bulan: int) -> dict[date, int]:
        """Banyaknya keberangkatan tiap tanggal dalam satu bulan (untuk kalender)."""
        hasil = {}
        for hari in range(1, calendar.monthrange(tahun, bulan)[1] + 1):
            tgl = date(tahun, bulan, hari)
            hasil[tgl] = sum(1 for r in self.master.daftar_rutin.values()
                             if r.beroperasi_pada(tgl))
        return hasil

    # ── Pencarian ────────────────────────────────────────────────────
    def cari(self, asal: str, tujuan: str, tgl: date, penumpang: int = 1) -> list[Penawaran]:
        """Penawaran bus dari `asal` ke `tujuan`, termasuk bus yang hanya lewat."""
        if asal == tujuan:
            raise ValueError("Kota asal dan tujuan tidak boleh sama.")
        sekarang = self.sekarang()
        hasil = []
        for j in self.jadwal_pada(tgl):
            if not j.rute_obj.melayani(asal, tujuan):
                continue
            p = j.penawaran(asal, tujuan)
            if p.berangkat <= sekarang:
                continue                       # bus sudah meninggalkan kota naik
            hasil.append(p)
        return sorted(hasil, key=lambda p: p.berangkat)

    def kota_transit(self, asal: str, tujuan: str) -> str | None:
        """Kota transit rute sambungan yang direkomendasikan (None bila tidak ada)."""
        return SAMBUNGAN.get((asal, tujuan)) or SAMBUNGAN.get((tujuan, asal))

    def cari_sambungan(self, asal: str, tujuan: str, tgl: date,
                       penumpang: int = 1) -> list[PenawaranSambungan]:
        """Rute sambungan (dua bus) untuk pasangan kota yang direkomendasikan.

        Untuk tiap bus leg 1 dipilih bus leg 2 paling awal yang berangkat setidaknya
        MIN_TRANSIT setelah leg 1 tiba. Hasil diurutkan dari yang paling cepat sampai.
        """
        transit = self.kota_transit(asal, tujuan)
        if transit is None:
            return []
        hasil = []
        for a in self.cari(asal, transit, tgl):
            if a.berangkat.date() != tgl or a.kursi_tersedia < penumpang:
                continue
            lanjut = [b for b in self.cari(transit, tujuan, a.tiba.date())
                      if a.tiba + MIN_TRANSIT <= b.berangkat <= a.tiba + MAKS_TRANSIT
                      and b.kursi_tersedia >= penumpang]
            if lanjut:
                hasil.append(PenawaranSambungan(transit, a, lanjut[0]))
        return sorted(hasil, key=lambda x: (x.tiba, x.harga))

    def harga_terendah_per_hari(self, asal: str, tujuan: str,
                                daftar_tgl: list[date]) -> dict[date, int | None]:
        """Harga termurah tiap tanggal (None bila tidak ada bus) - untuk strip tanggal."""
        hasil: dict[date, int | None] = {}
        for tgl in daftar_tgl:
            harga = [r.harga_tiket(asal, tujuan)
                     for r in self.master.daftar_rutin.values()
                     if r.beroperasi_pada(tgl) and r.rute_efektif.melayani(asal, tujuan)]
            hasil[tgl] = min(harga) if harga else None
        return hasil

    def tanggal_valid_pemesanan(self) -> tuple[date, date]:
        hari_ini = self.sekarang().date()
        return hari_ini, hari_ini + timedelta(days=MAKS_HARI_KE_DEPAN)


@dataclass
class FilterPencarian:
    """Pilihan penyaring di halaman hasil pencarian."""
    po: set[str] = field(default_factory=set)            # nama PO
    kelas: set[str] = field(default_factory=set)         # Ekonomi/Eksekutif/...
    waktu: set[str] = field(default_factory=set)         # kunci WAKTU_HARI
    fasilitas: set[str] = field(default_factory=set)
    maks_harga: int | None = None
    sembunyikan_penuh: bool = False

    def lolos(self, p: Penawaran) -> bool:
        if self.po and p.po.nama not in self.po:
            return False
        if self.kelas and p.kelas not in self.kelas:
            return False
        if self.waktu:
            jam = p.berangkat.hour
            if not any(WAKTU_HARI[k][0] <= jam < WAKTU_HARI[k][1] for k in self.waktu):
                return False
        if self.fasilitas and not self.fasilitas <= set(p.armada.fasilitas):
            return False
        if self.maks_harga is not None and p.harga > self.maks_harga:
            return False
        if self.sembunyikan_penuh and p.kursi_tersedia == 0:
            return False
        return True


URUTAN = {
    "Berangkat paling awal": lambda p: p.berangkat,
    "Harga termurah": lambda p: (p.harga, p.berangkat),
    "Perjalanan tercepat": lambda p: (p.durasi_menit, p.berangkat),
    "Rating PO tertinggi": lambda p: (-p.po.rating, p.berangkat),
    "Kursi terbanyak": lambda p: (-p.kursi_tersedia, p.berangkat),
}


def saring_dan_urutkan(daftar: list[Penawaran], filter_: FilterPencarian | None,
                       urutan: str = "Berangkat paling awal") -> list[Penawaran]:
    hasil = [p for p in daftar if filter_ is None or filter_.lolos(p)]
    return sorted(hasil, key=URUTAN[urutan])


def bandingkan(daftar: list[Penawaran]) -> list[tuple[str, list[str]]]:
    """Tabel perbandingan: baris (judul, nilai tiap penawaran) untuk 2-3 bus."""
    from utils import format_durasi, format_jam, format_rupiah
    return [
        ("PO", [p.po.nama for p in daftar]),
        ("Rating PO", [f"{p.po.rating:.1f} / 5" for p in daftar]),
        ("Kelas", [p.kelas for p in daftar]),
        ("Jam berangkat", [format_jam(p.berangkat) for p in daftar]),
        ("Jam tiba", [format_jam(p.tiba) for p in daftar]),
        ("Durasi", [format_durasi(p.durasi_menit) for p in daftar]),
        ("Harga per kursi", [format_rupiah(p.harga) for p in daftar]),
        ("Kursi tersisa", [str(p.kursi_tersedia) for p in daftar]),
        ("Susunan kursi", [p.armada.tata_letak.susunan for p in daftar]),
        ("Fasilitas", [", ".join(p.armada.fasilitas) or "-" for p in daftar]),
    ]
