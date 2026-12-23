"""Rute layanan bus: urutan kota tempat penumpang boleh naik/turun."""

from .kota import Kota, Ruas

MENIT_BERHENTI = 10   # waktu bus berhenti di tiap kota perantara


class Rute:
    """Satu lintasan layanan, mis. Jakarta - Cirebon - ... - Surabaya.

    Penumpang boleh naik dan turun di kota mana pun pada lintasan ini,
    selama kota naik berada sebelum kota turun menurut arah perjalanan.
    """

    def __init__(self, kode: str, nama: str, daftar_kota: list[Kota],
                 daftar_ruas: list[Ruas], arah_balik: bool = False):
        if len(daftar_kota) < 2:
            raise ValueError("Rute minimal memiliki dua kota.")
        if len(daftar_ruas) != len(daftar_kota) - 1:
            raise ValueError("Jumlah ruas harus sama dengan jumlah kota - 1.")
        if len({k.nama for k in daftar_kota}) != len(daftar_kota):
            raise ValueError("Kota pada satu rute tidak boleh berulang.")
        for i, ruas in enumerate(daftar_ruas):
            if not ruas.menghubungkan(daftar_kota[i], daftar_kota[i + 1]):
                raise ValueError(
                    f"Tidak ada jalan langsung {daftar_kota[i]} - {daftar_kota[i + 1]}.")
        self.kode = kode.strip().upper()
        self.nama = nama.strip()
        self.daftar_kota = list(daftar_kota)
        self.daftar_ruas = list(daftar_ruas)
        self.arah_balik = arah_balik

    # ── Informasi umum ───────────────────────────────────────────────
    @property
    def asal(self) -> Kota:
        return self.daftar_kota[0]

    @property
    def tujuan(self) -> Kota:
        return self.daftar_kota[-1]

    @property
    def nama_arah(self) -> str:
        return f"{self.asal.nama} → {self.tujuan.nama}"

    @property
    def nama_kota(self) -> list[str]:
        return [k.nama for k in self.daftar_kota]

    @property
    def via(self) -> list[str]:
        return self.nama_kota[1:-1]

    @property
    def jarak_km(self) -> int:
        return sum(r.jarak_km for r in self.daftar_ruas)

    @property
    def durasi_menit(self) -> int:
        return self.menit_tiba(self.tujuan.nama)

    def berbalik(self) -> "Rute":
        """Rute yang sama untuk arah sebaliknya."""
        return Rute(self.kode, self.nama, list(reversed(self.daftar_kota)),
                    list(reversed(self.daftar_ruas)), not self.arah_balik)

    # ── Posisi dan waktu tempuh ──────────────────────────────────────
    def posisi(self, nama_kota: str) -> int:
        try:
            return self.nama_kota.index(nama_kota)
        except ValueError as exc:
            raise ValueError(f"{nama_kota} tidak dilalui rute ini.") from exc

    def melayani(self, asal: str, tujuan: str) -> bool:
        nama = self.nama_kota
        return asal in nama and tujuan in nama and nama.index(asal) < nama.index(tujuan)

    def menit_tiba(self, nama_kota: str) -> int:
        """Menit sejak berangkat dari kota awal sampai tiba di `nama_kota`."""
        i = self.posisi(nama_kota)
        perjalanan = sum(r.durasi_menit for r in self.daftar_ruas[:i])
        berhenti = MENIT_BERHENTI * max(0, i - 1)
        return perjalanan + berhenti

    def menit_berangkat(self, nama_kota: str) -> int:
        """Menit sejak berangkat dari kota awal sampai meninggalkan `nama_kota`."""
        i = self.posisi(nama_kota)
        tiba = self.menit_tiba(nama_kota)
        return tiba + (MENIT_BERHENTI if 0 < i < len(self.daftar_kota) - 1 else 0)

    def jarak_ke(self, nama_kota: str) -> int:
        i = self.posisi(nama_kota)
        return sum(r.jarak_km for r in self.daftar_ruas[:i])

    def segmen(self, asal: str, tujuan: str) -> dict:
        """Jarak, durasi, dan titik yang dilewati untuk sebagian rute."""
        if not self.melayani(asal, tujuan):
            raise ValueError(f"Rute {self.nama_arah} tidak melayani {asal} → {tujuan}.")
        i, j = self.posisi(asal), self.posisi(tujuan)
        return {
            "jarak_km": self.jarak_ke(tujuan) - self.jarak_ke(asal),
            "durasi_menit": self.menit_tiba(tujuan) - self.menit_berangkat(asal),
            "pemberhentian": self.nama_kota[i + 1:j],
            "titik_lewat": self.titik_lewat(asal, tujuan),
        }

    def titik_lewat(self, asal: str | None = None, tujuan: str | None = None) -> list[str]:
        """Semua tempat yang dilalui (kota pemberhentian + kota kecil di jalan)."""
        i = self.posisi(asal) if asal else 0
        j = self.posisi(tujuan) if tujuan else len(self.daftar_kota) - 1
        hasil: list[str] = []
        for k in range(i, j):
            if k > i:
                hasil.append(self.daftar_kota[k].nama)
            hasil.extend(self.daftar_ruas[k].lewat_dari(self.daftar_kota[k]))
        return hasil

    def __str__(self) -> str:
        return f"{self.nama_arah} ({self.nama})"
