"""Pola jadwal berulang: PO + armada + rute + jam + hari operasi."""

from datetime import date

from .armada import Armada
from .jadwal import Jadwal, harga_segmen
from .po_bus import POBus
from .rute import Rute
from .tiket import KELAS_TIKET

MENIT_PUTAR_BALIK = 120      # jeda armada sebelum dapat dipakai jadwal lain
MENIT_MINGGU = 7 * 24 * 60


class JadwalRutin:
    """Admin mengelola pola ini; keberangkatan harian dibuat darinya."""

    def __init__(self, kode: str, rute: Rute, berbalik: bool, po: POBus,
                 armada: Armada, jam: str, hari: set[int], aktif: bool = True):
        h, m = self.urai_jam(jam)
        if not hari or not hari <= set(range(7)):
            raise ValueError("Pilih minimal satu hari operasi.")
        if armada.kode_po != po.kode:
            raise ValueError("Armada bukan milik PO yang dipilih.")
        self.kode = kode.strip().upper()
        self.rute = rute                    # arah maju (asal -> tujuan awal)
        self.berbalik = berbalik
        self.po = po
        self.armada = armada
        self.jam = f"{h:02d}:{m:02d}"
        self.hari = set(hari)
        self.aktif = aktif
        self._efektif = rute.berbalik() if berbalik else rute

    @staticmethod
    def urai_jam(jam: str) -> tuple[int, int]:
        try:
            h, m = (int(x) for x in jam.strip().split(":"))
            if not (0 <= h < 24 and 0 <= m < 60):
                raise ValueError
        except ValueError as exc:
            raise ValueError("Jam harus berformat HH:MM (00:00 - 23:59).") from exc
        return h, m

    # ── Informasi ────────────────────────────────────────────────────
    @property
    def rute_efektif(self) -> Rute:
        """Rute sesuai arah jadwal ini."""
        return self._efektif

    @property
    def nama_arah(self) -> str:
        return self._efektif.nama_arah

    @property
    def harga_dasar(self) -> int:
        return self.po.tarif_untuk(self._efektif.jarak_km)

    @property
    def beroperasi(self) -> bool:
        return self.aktif and self.po.aktif and self.armada.aktif

    def beroperasi_pada(self, tgl: date) -> bool:
        return self.beroperasi and tgl.weekday() in self.hari

    def kode_jadwal(self, tgl: date) -> str:
        return f"{self.kode}-{tgl:%Y%m%d}"

    def harga_tiket(self, asal: str, tujuan: str) -> int:
        """Harga per kursi (kelas armada) untuk perjalanan asal -> tujuan."""
        jarak = self._efektif.segmen(asal, tujuan)["jarak_km"]
        dasar = harga_segmen(self.harga_dasar, jarak, self._efektif.jarak_km)
        return KELAS_TIKET[self.armada.kelas].harga_kelas(dasar)

    def buat_jadwal(self, tgl: date) -> Jadwal:
        return Jadwal(self._efektif, f"{tgl:%Y-%m-%d} {self.jam}",
                      kode=self.kode_jadwal(tgl), po=self.po, armada=self.armada,
                      harga_dasar=self.harga_dasar)

    # ── Bentrok pemakaian armada ─────────────────────────────────────
    def interval_minggu(self) -> list[tuple[int, int]]:
        """Rentang menit (dalam satu minggu) saat armada terpakai."""
        h, m = self.urai_jam(self.jam)
        lama = self._efektif.durasi_menit + MENIT_PUTAR_BALIK
        return [(d * 1440 + h * 60 + m, d * 1440 + h * 60 + m + lama)
                for d in sorted(self.hari)]

    def bentrok_dengan(self, lain: "JadwalRutin") -> bool:
        for a0, a1 in self.interval_minggu():
            for b0, b1 in lain.interval_minggu():
                for geser in (-MENIT_MINGGU, 0, MENIT_MINGGU):
                    if a0 < b1 + geser and b0 + geser < a1:
                        return True
        return False

    # ── Serialisasi ──────────────────────────────────────────────────
    def ke_dict(self) -> dict:
        return {"kode": self.kode, "rute": self.rute.kode, "berbalik": self.berbalik,
                "po": self.po.kode, "armada": self.armada.kode, "jam": self.jam,
                "hari": sorted(self.hari), "aktif": self.aktif}
