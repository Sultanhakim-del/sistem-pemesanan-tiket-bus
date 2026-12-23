"""Armada bus. Tiap jenis armada punya tata letak, fasilitas, dan kelas tiket."""

from abc import ABC, abstractmethod

from .tata_letak import TataLetakKursi
from .tiket import Tiket, buat_tiket

SEMUA_FASILITAS = ["AC", "Toilet", "WiFi", "Colokan USB", "Selimut", "Bantal",
                   "Makan", "Snack", "Reclining", "TV / Hiburan", "Legrest"]
STATUS_ARMADA = ("AKTIF", "PERAWATAN")


class Armada(ABC):
    """Satu unit bus milik sebuah PO."""

    JENIS = ""                                   # nama jenis (ditetapkan subclass)
    KELAS_TIKET = ""                             # kelas tiket yang diterbitkan
    BARIS_DEFAULT = 10
    SUSUNAN_DEFAULT = "2-2"
    FASILITAS_DEFAULT: tuple[str, ...] = ("AC",)

    def __init__(self, kode: str, kode_po: str, plat: str, nama: str = "",
                 tata_letak: TataLetakKursi | None = None,
                 fasilitas: list[str] | None = None, status: str = "AKTIF"):
        if not kode.strip():
            raise ValueError("Kode armada wajib diisi.")
        if not plat.strip():
            raise ValueError("Nomor polisi wajib diisi.")
        if status not in STATUS_ARMADA:
            raise ValueError("Status armada tidak valid.")
        self.kode = kode.strip().upper()
        self.kode_po = kode_po.strip().upper()
        self.plat = plat.strip().upper()
        self.nama = nama.strip() or f"{self.JENIS} {self.kode}"
        self.tata_letak = tata_letak or TataLetakKursi(
            self.BARIS_DEFAULT, self.SUSUNAN_DEFAULT)
        self.fasilitas = list(self.FASILITAS_DEFAULT if fasilitas is None else fasilitas)
        self.status = status

    # ── Informasi ────────────────────────────────────────────────────
    @property
    def jenis(self) -> str:
        return self.JENIS

    @property
    def kelas(self) -> str:
        return self.KELAS_TIKET

    @property
    def kapasitas(self) -> int:
        return self.tata_letak.kapasitas

    @property
    def aktif(self) -> bool:
        return self.status == "AKTIF"

    @property
    @abstractmethod
    def deskripsi(self) -> str:
        """Penjelasan singkat jenis armada untuk pelanggan."""

    def terapkan_layout_default(self) -> None:
        self.tata_letak = TataLetakKursi(self.BARIS_DEFAULT, self.SUSUNAN_DEFAULT)

    # ── Penerbitan tiket untuk satu jadwal ───────────────────────────
    def buat_tiket(self, kode_jadwal: str, harga_dasar: int) -> list[Tiket]:
        return [buat_tiket(self.KELAS_TIKET, f"{kode_jadwal}-{label}",
                           harga_dasar, label)
                for label in self.tata_letak.daftar_label()]

    # ── Serialisasi ──────────────────────────────────────────────────
    def ke_dict(self) -> dict:
        return {"kode": self.kode, "po": self.kode_po, "jenis": self.JENIS,
                "plat": self.plat, "nama": self.nama, "status": self.status,
                "fasilitas": self.fasilitas, "tata_letak": self.tata_letak.ke_dict()}

    @staticmethod
    def dari_dict(data: dict) -> "Armada":
        return buat_armada(
            data["jenis"], data["kode"], data["po"], data["plat"],
            nama=data.get("nama", ""), status=data.get("status", "AKTIF"),
            fasilitas=data.get("fasilitas"),
            tata_letak=TataLetakKursi.dari_dict(data["tata_letak"])
            if data.get("tata_letak") else None)

    def __str__(self) -> str:
        return f"{self.kode} · {self.nama} ({self.plat}) · {self.kapasitas} kursi"


class ArmadaEkonomi(Armada):
    JENIS = "Ekonomi"
    KELAS_TIKET = "Ekonomi"
    BARIS_DEFAULT = 10
    SUSUNAN_DEFAULT = "2-2"
    FASILITAS_DEFAULT = ("AC", "Colokan USB")

    @property
    def deskripsi(self) -> str:
        return "Bus AC kursi standar, susunan 2-2. Pilihan hemat."


class ArmadaEksekutif(Armada):
    JENIS = "Eksekutif"
    KELAS_TIKET = "Eksekutif"
    BARIS_DEFAULT = 9
    SUSUNAN_DEFAULT = "2-2"
    FASILITAS_DEFAULT = ("AC", "Reclining", "Colokan USB", "Bantal", "Selimut", "Toilet")

    @property
    def deskripsi(self) -> str:
        return "Kursi reclining lega susunan 2-2 dengan bantal dan selimut."


class ArmadaVIP(Armada):
    JENIS = "VIP"
    KELAS_TIKET = "VIP"
    BARIS_DEFAULT = 8
    SUSUNAN_DEFAULT = "2-1"
    FASILITAS_DEFAULT = ("AC", "Reclining", "Legrest", "Colokan USB", "Selimut",
                         "Makan", "Toilet", "TV / Hiburan")

    @property
    def deskripsi(self) -> str:
        return "Kursi 2-1 yang lapang dengan legrest, makan, dan hiburan."


class ArmadaSleeper(Armada):
    JENIS = "Sleeper"
    KELAS_TIKET = "Sleeper"
    BARIS_DEFAULT = 8
    SUSUNAN_DEFAULT = "1-1"
    FASILITAS_DEFAULT = ("AC", "Toilet", "WiFi", "Colokan USB", "Selimut",
                         "Bantal", "Makan", "Snack", "TV / Hiburan")

    @property
    def deskripsi(self) -> str:
        return "Kursi bisa direbahkan penuh seperti tempat tidur, susunan 1-1."


JENIS_ARMADA: dict[str, type[Armada]] = {
    c.JENIS: c for c in (ArmadaEkonomi, ArmadaEksekutif, ArmadaVIP, ArmadaSleeper)
}


def buat_armada(jenis: str, kode: str, kode_po: str, plat: str, **kw) -> Armada:
    """Pabrik armada berdasarkan nama jenis."""
    try:
        kelas = JENIS_ARMADA[jenis]
    except KeyError as exc:
        raise ValueError(f"Jenis armada tidak dikenal: {jenis}") from exc
    return kelas(kode, kode_po, plat, **kw)
