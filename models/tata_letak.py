"""Tata letak (denah) kursi yang dapat disesuaikan per armada."""

SUSUNAN_TERSEDIA = {
    "1-1": (1, 1),
    "2-1": (2, 1),
    "2-2": (2, 2),
    "2-3": (2, 3),
}
MAKS_BARIS = 16
HURUF = "ABCDE"


class TataLetakKursi:
    """Denah kursi berbentuk grid: baris x kolom dengan satu lorong.

    Nomor kursi berformat <baris><huruf>, mis. 3A, 3B | lorong | 3C, 3D.
    Kursi dapat dinonaktifkan (mis. area toilet/bagasi) sehingga
    kapasitas bisa disesuaikan dengan jenis armada.
    """

    def __init__(self, jumlah_baris: int = 10, susunan: str = "2-2",
                 kursi_nonaktif=None):
        self._susunan = "2-2"
        self._jumlah_baris = 1
        self._nonaktif: set[str] = set()
        self.ubah_susunan(susunan)
        self.atur_baris(jumlah_baris)
        for label in kursi_nonaktif or []:
            self._nonaktif.add(label.strip().upper())
        self._bersihkan()
        self._pastikan_ada_kursi()

    # ── Properti ─────────────────────────────────────────────────────
    @property
    def susunan(self) -> str:
        return self._susunan

    @property
    def jumlah_baris(self) -> int:
        return self._jumlah_baris

    @property
    def kolom_kiri(self) -> int:
        return SUSUNAN_TERSEDIA[self._susunan][0]

    @property
    def kolom_kanan(self) -> int:
        return SUSUNAN_TERSEDIA[self._susunan][1]

    @property
    def jumlah_kolom(self) -> int:
        return self.kolom_kiri + self.kolom_kanan

    @property
    def kursi_nonaktif(self) -> set[str]:
        return set(self._nonaktif)

    def semua_label(self) -> list[str]:
        return [f"{b}{HURUF[k]}" for b in range(1, self._jumlah_baris + 1)
                for k in range(self.jumlah_kolom)]

    def daftar_label(self) -> list[str]:
        """Label kursi yang aktif (dapat dijual)."""
        return [x for x in self.semua_label() if x not in self._nonaktif]

    @property
    def kapasitas(self) -> int:
        return len(self.daftar_label())

    def aktif(self, label: str) -> bool:
        return label.upper() in set(self.daftar_label())

    # ── Perubahan ────────────────────────────────────────────────────
    def ubah_susunan(self, susunan: str) -> None:
        if susunan not in SUSUNAN_TERSEDIA:
            raise ValueError(f"Susunan kursi tidak dikenal: {susunan}")
        self._susunan = susunan
        self._bersihkan()

    def atur_baris(self, jumlah: int) -> None:
        if not 1 <= jumlah <= MAKS_BARIS:
            raise ValueError(f"Jumlah baris harus antara 1 dan {MAKS_BARIS}.")
        self._jumlah_baris = jumlah
        self._bersihkan()

    def tambah_baris(self, n: int = 1) -> None:
        self.atur_baris(self._jumlah_baris + n)

    def kurangi_baris(self, n: int = 1) -> None:
        self.atur_baris(self._jumlah_baris - n)

    def nonaktifkan(self, label: str) -> None:
        label = label.strip().upper()
        if label not in self.semua_label():
            raise ValueError(f"Kursi {label} tidak ada pada denah.")
        if self.kapasitas <= 1 and label not in self._nonaktif:
            raise ValueError("Minimal satu kursi harus aktif.")
        self._nonaktif.add(label)

    def aktifkan(self, label: str) -> None:
        self._nonaktif.discard(label.strip().upper())

    def balik(self, label: str) -> None:
        """Aktif <-> nonaktif (dipakai editor denah)."""
        if label.upper() in self._nonaktif:
            self.aktifkan(label)
        else:
            self.nonaktifkan(label)

    def _bersihkan(self) -> None:
        sah = set(self.semua_label())
        self._nonaktif &= sah

    def _pastikan_ada_kursi(self) -> None:
        if self.kapasitas < 1:
            raise ValueError("Minimal satu kursi harus aktif.")

    # ── Bentuk untuk tampilan ────────────────────────────────────────
    def baris_grid(self) -> list[list[str | None]]:
        """Tiap baris berisi label kursi; None menandai lorong.

        Kursi nonaktif tetap muncul (pemanggil dapat memeriksa aktif()).
        """
        hasil = []
        for b in range(1, self._jumlah_baris + 1):
            baris: list[str | None] = []
            for k in range(self.jumlah_kolom):
                if k == self.kolom_kiri:
                    baris.append(None)
                baris.append(f"{b}{HURUF[k]}")
            hasil.append(baris)
        return hasil

    # ── Serialisasi ──────────────────────────────────────────────────
    def salin(self) -> "TataLetakKursi":
        return TataLetakKursi(self._jumlah_baris, self._susunan, self._nonaktif)

    def ke_dict(self) -> dict:
        return {"baris": self._jumlah_baris, "susunan": self._susunan,
                "nonaktif": sorted(self._nonaktif)}

    @classmethod
    def dari_dict(cls, data: dict) -> "TataLetakKursi":
        return cls(data["baris"], data["susunan"], data.get("nonaktif", []))

    def __str__(self) -> str:
        return f"{self._jumlah_baris} baris, susunan {self._susunan}, {self.kapasitas} kursi"
