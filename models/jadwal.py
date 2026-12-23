"""Jadwal keberangkatan dan daftar tiket yang tersedia."""

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

from .po_bus import bulatkan_harga
from .rute import Rute
from .tiket import KELAS_TIKET, Tiket

FORMAT_WAKTU = "%Y-%m-%d %H:%M"


def harga_segmen(harga_dasar: int, jarak_segmen: int, jarak_total: int) -> int:
    """Tarif dasar untuk sebagian rute, sebanding dengan jarak tempuh."""
    if jarak_segmen >= jarak_total:
        return harga_dasar
    return bulatkan_harga(harga_dasar * jarak_segmen / jarak_total)


class Jadwal:
    """Satu keberangkatan bus pada tanggal dan jam tertentu.

    Versi awal: `Jadwal("Jakarta - Bandung", "2030-01-01 08:00")` lalu
    `tambah_tiket(...)`. Versi agen: jadwal dibuat dari armada sebuah PO
    sehingga tiket tiap kursi diterbitkan otomatis mengikuti denah armada.
    """

    def __init__(self, rute, jam_berangkat: str, *, kode: str | None = None,
                 po=None, armada=None, harga_dasar: int | None = None):
        teks = rute.nama_arah if isinstance(rute, Rute) else str(rute)
        if not teks.strip():
            raise ValueError("Rute wajib diisi.")
        try:
            self._waktu = datetime.strptime(jam_berangkat, FORMAT_WAKTU)
        except ValueError as exc:
            raise ValueError("Jam berangkat harus berformat YYYY-MM-DD HH:MM.") from exc
        self._rute_teks = teks.strip()
        self.rute_obj: Rute | None = rute if isinstance(rute, Rute) else None
        self.jam_berangkat = jam_berangkat
        self.kode = kode
        self.po = po
        self.armada = armada
        self.harga_dasar = harga_dasar
        self._tiket: list[Tiket] | None = None if armada is not None else []

    # ── Identitas ────────────────────────────────────────────────────
    @property
    def rute(self) -> str:
        return self._rute_teks

    @property
    def waktu_berangkat(self) -> datetime:
        return self._waktu

    @property
    def tanggal(self) -> date:
        return self._waktu.date()

    @property
    def kelas(self) -> str:
        return self.armada.kelas if self.armada else ""

    def sudah_berangkat(self, sekarang: datetime | None = None) -> bool:
        return (sekarang or datetime.now()) >= self._waktu

    # ── Waktu di tiap kota pada rute ─────────────────────────────────
    def waktu_tiba_di(self, nama_kota: str) -> datetime:
        return self._waktu + timedelta(minutes=self.rute_obj.menit_tiba(nama_kota))

    def waktu_di(self, nama_kota: str) -> datetime:
        """Jam bus meninggalkan `nama_kota`."""
        return self._waktu + timedelta(minutes=self.rute_obj.menit_berangkat(nama_kota))

    # ── Tiket ────────────────────────────────────────────────────────
    @property
    def daftar_tiket(self) -> list[Tiket]:
        if self._tiket is None:
            self._tiket = self.armada.buat_tiket(self.kode, self.harga_dasar)
        return self._tiket

    def sinkronkan_kursi(self) -> None:
        """Samakan tiket dengan denah armada terbaru (kursi terisi dipertahankan)."""
        if self.armada is None or self._tiket is None:
            return
        ada = {t.nomor_kursi: t for t in self._tiket}
        baru = []
        for t in self.armada.buat_tiket(self.kode, self.harga_dasar):
            baru.append(ada.get(t.nomor_kursi, t))
        self._tiket = baru

    def tambah_tiket(self, tiket: Tiket) -> None:
        if any(t.kode_tiket == tiket.kode_tiket for t in self.daftar_tiket):
            raise ValueError("Kode tiket sudah ada di jadwal ini.")
        self.daftar_tiket.append(tiket)

    def tiket_tersedia(self) -> list[Tiket]:
        return [t for t in self.daftar_tiket if not t.penumpang]

    def tiket_kursi(self, nomor_kursi: str) -> Tiket | None:
        nomor = nomor_kursi.strip().upper()
        return next((t for t in self.daftar_tiket if t.nomor_kursi == nomor), None)

    def tiket_kode(self, kode_tiket: str) -> Tiket | None:
        kode = kode_tiket.strip().upper()
        return next((t for t in self.daftar_tiket if t.kode_tiket == kode), None)

    @property
    def kapasitas(self) -> int:
        return len(self.daftar_tiket)

    @property
    def jumlah_tersedia(self) -> int:
        return len(self.tiket_tersedia())

    @property
    def jumlah_terisi(self) -> int:
        return self.kapasitas - self.jumlah_tersedia

    # ── Harga dan penawaran per segmen ───────────────────────────────
    def harga_dasar_segmen(self, asal: str, tujuan: str) -> int:
        """Tarif dasar (kelas Ekonomi) untuk sebagian rute, sebanding jarak."""
        if self.rute_obj is None or self.harga_dasar is None:
            raise ValueError("Jadwal ini tidak memiliki rute dan tarif.")
        seg = self.rute_obj.segmen(asal, tujuan)
        return harga_segmen(self.harga_dasar, seg["jarak_km"], self.rute_obj.jarak_km)

    def penawaran(self, asal: str | None = None, tujuan: str | None = None) -> "Penawaran":
        asal = asal or self.rute_obj.asal.nama
        tujuan = tujuan or self.rute_obj.tujuan.nama
        seg = self.rute_obj.segmen(asal, tujuan)
        return Penawaran(
            jadwal=self, asal=asal, tujuan=tujuan,
            berangkat=self.waktu_di(asal), tiba=self.waktu_tiba_di(tujuan),
            durasi_menit=seg["durasi_menit"], jarak_km=seg["jarak_km"],
            harga_dasar=self.harga_dasar_segmen(asal, tujuan),
            pemberhentian=seg["pemberhentian"], titik_lewat=seg["titik_lewat"])

    def __str__(self) -> str:
        return f"{self.rute} | {self.jam_berangkat} | tersedia: {len(self.tiket_tersedia())}"


@dataclass
class Penawaran:
    """Hasil pencarian: satu jadwal untuk pasangan kota naik-turun tertentu."""
    jadwal: Jadwal
    asal: str
    tujuan: str
    berangkat: datetime
    tiba: datetime
    durasi_menit: int
    jarak_km: int
    harga_dasar: int
    pemberhentian: list[str] = field(default_factory=list)
    titik_lewat: list[str] = field(default_factory=list)

    @property
    def po(self):
        return self.jadwal.po

    @property
    def armada(self):
        return self.jadwal.armada

    @property
    def kelas(self) -> str:
        return self.jadwal.kelas

    @property
    def kursi_tersedia(self) -> int:
        return self.jadwal.jumlah_tersedia

    @property
    def harga(self) -> int:
        """Harga per kursi, sudah memperhitungkan kelas armada."""
        return KELAS_TIKET[self.kelas].harga_kelas(self.harga_dasar)

    def harga_untuk(self, tiket: Tiket) -> int:
        return tiket.hitung_harga_untuk(self.harga_dasar)

    @property
    def lintas_hari(self) -> int:
        return (self.tiba.date() - self.berangkat.date()).days
