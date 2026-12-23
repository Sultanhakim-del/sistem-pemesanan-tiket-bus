"""Kota dan ruas jalan yang menghubungkan dua kota."""


class Kota:
    def __init__(self, nama: str, lat: float, lon: float, pulau: str = "Jawa"):
        if not nama.strip():
            raise ValueError("Nama kota wajib diisi.")
        self.nama = nama.strip()
        self.lat = lat
        self.lon = lon
        self.pulau = pulau

    def __repr__(self):
        return f"Kota({self.nama})"

    def __str__(self):
        return self.nama


class Ruas:
    """Ruas jalan langsung antara dua kota (tanpa kota besar di antaranya)."""

    def __init__(self, a: Kota, b: Kota, jarak_km: int, durasi_menit: int,
                 jalur: str, lewat: tuple[str, ...] = ()):
        if jarak_km <= 0 or durasi_menit <= 0:
            raise ValueError("Jarak dan durasi ruas harus positif.")
        self.a = a
        self.b = b
        self.jarak_km = jarak_km
        self.durasi_menit = durasi_menit
        self.jalur = jalur                  # mis. "Tol Trans Jawa", "Pantura"
        self._lewat = tuple(lewat)          # kota kecil yang dilewati (a -> b)

    def lainnya(self, kota: Kota) -> Kota:
        return self.b if kota is self.a else self.a

    def lewat_dari(self, kota: Kota) -> list[str]:
        """Kota kecil yang dilewati bila ruas ditempuh mulai dari `kota`."""
        return list(self._lewat) if kota is self.a else list(reversed(self._lewat))

    def menghubungkan(self, x: Kota, y: Kota) -> bool:
        return {self.a, self.b} == {x, y}

    def __repr__(self):
        return f"Ruas({self.a.nama}-{self.b.nama}, {self.jarak_km}km)"
