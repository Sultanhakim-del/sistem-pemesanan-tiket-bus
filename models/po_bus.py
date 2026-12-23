"""Perusahaan otobus (PO) mitra agen."""

from .armada import Armada
from .tiket import Tiket

TARIF_DASAR_PER_KM = 450       # rupiah per km untuk kelas Ekonomi, PO standar
PEMBULATAN_HARGA = 5_000


def bulatkan_harga(nilai: float, kelipatan: int = PEMBULATAN_HARGA) -> int:
    return max(kelipatan, int(round(nilai / kelipatan)) * kelipatan)


class POBus:
    """Mitra PO. Mengelola armada dan menetapkan tarif relatifnya sendiri."""

    def __init__(self, nama: str, *, kode: str = "", kota_basis: str = "",
                 kontak: str = "", faktor_tarif: int = 100,
                 rating: float = 4.0, aktif: bool = True):
        if not nama.strip():
            raise ValueError("Nama PO bus wajib diisi.")
        if not 50 <= faktor_tarif <= 200:
            raise ValueError("Faktor tarif harus antara 50 dan 200 persen.")
        if not 0 <= rating <= 5:
            raise ValueError("Rating harus antara 0 dan 5.")
        self.nama = nama.strip()
        self.kode = (kode or "".join(w[0] for w in nama.split()[:3])).strip().upper()
        self.kota_basis = kota_basis.strip()
        self.kontak = kontak.strip()
        self.faktor_tarif = faktor_tarif
        self.rating = rating
        self.aktif = aktif
        self.daftar_armada: list[Armada] = []
        self.daftar_tiket: list[Tiket] = []      # dipertahankan dari versi awal

    # ── Armada ───────────────────────────────────────────────────────
    def tambah_armada(self, armada: Armada) -> None:
        if any(a.kode == armada.kode for a in self.daftar_armada):
            raise ValueError("Kode armada sudah dipakai PO ini.")
        self.daftar_armada.append(armada)

    def hapus_armada(self, kode: str) -> None:
        self.daftar_armada = [a for a in self.daftar_armada if a.kode != kode]

    @property
    def armada_aktif(self) -> list[Armada]:
        return [a for a in self.daftar_armada if a.aktif]

    # ── Tarif ────────────────────────────────────────────────────────
    def tarif_untuk(self, jarak_km: int) -> int:
        """Harga dasar (kelas Ekonomi) untuk jarak tertentu."""
        return bulatkan_harga(jarak_km * TARIF_DASAR_PER_KM * self.faktor_tarif / 100)

    # ── Tiket (alur versi awal) ──────────────────────────────────────
    def terbitkan_tiket(self, tiket: Tiket) -> None:
        if any(t.kode_tiket == tiket.kode_tiket for t in self.daftar_tiket):
            raise ValueError("Kode tiket sudah pernah diterbitkan.")
        self.daftar_tiket.append(tiket)

    # ── Serialisasi ──────────────────────────────────────────────────
    def ke_dict(self) -> dict:
        return {"kode": self.kode, "nama": self.nama, "kota_basis": self.kota_basis,
                "kontak": self.kontak, "faktor_tarif": self.faktor_tarif,
                "rating": self.rating, "aktif": self.aktif}

    @classmethod
    def dari_dict(cls, d: dict) -> "POBus":
        return cls(d["nama"], kode=d["kode"], kota_basis=d.get("kota_basis", ""),
                   kontak=d.get("kontak", ""), faktor_tarif=d.get("faktor_tarif", 100),
                   rating=d.get("rating", 4.0), aktif=d.get("aktif", True))

    def __str__(self) -> str:
        return self.nama
