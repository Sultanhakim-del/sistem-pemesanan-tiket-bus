"""Entitas tiket dan variasi kelas layanan."""

from abc import ABC, abstractmethod
from utils import format_rupiah


class Tiket(ABC):
    """Tiket abstrak yang diterbitkan untuk satu kursi."""

    # Persentase harga akhir terhadap harga dasar; ditetapkan tiap kelas.
    FAKTOR_PERSEN = 100

    def __init__(self, kode_tiket, harga_dasar, nomor_kursi,
                 penumpang=""):

        if not kode_tiket.strip() or not nomor_kursi.strip():
            raise ValueError("Kode tiket dan nomor kursi wajib diisi.")

        if not isinstance(harga_dasar, int) or harga_dasar <= 0:
            raise ValueError("Harga dasar harus berupa bilangan positif.")

        # Atribut privat
        self.__kode_tiket = kode_tiket.strip().upper()
        self.__harga_dasar = harga_dasar
        self.__nomor_kursi = nomor_kursi.strip().upper()
        self.__penumpang = penumpang.strip()

    # Getter menggunakan property

    @property
    def kode_tiket(self):
        return self.__kode_tiket

    @property
    def harga_dasar(self):
        return self.__harga_dasar

    @property
    def nomor_kursi(self):
        return self.__nomor_kursi

    @property
    def penumpang(self):
        return self.__penumpang

    # Method untuk mengatur penumpang

    def pesan_untuk(self, nama):
        if not nama.strip():
            raise ValueError("Nama penumpang wajib diisi.")

        if self.__penumpang:
            raise ValueError("Tiket sudah dipesan.")

        self.__penumpang = nama.strip()

    def kosongkan_penumpang(self):
        self.__penumpang = ""

    @property
    def terisi(self) -> bool:
        return bool(self.__penumpang)

    @classmethod
    def harga_kelas(cls, harga_dasar: int) -> int:
        """Harga akhir kelas ini bila tarif dasarnya `harga_dasar`."""
        return harga_dasar + harga_dasar * (cls.FAKTOR_PERSEN - 100) // 100

    def hitung_harga_untuk(self, harga_dasar: int) -> int:
        """Dipakai untuk penumpang yang hanya menempuh sebagian rute."""
        return self.harga_kelas(harga_dasar)

    @property
    @abstractmethod
    def fasilitas(self):
        pass

    @abstractmethod
    def hitung_harga_akhir(self):
        pass

    def __str__(self):
        nama = self.penumpang or "Belum dipesan"

        return (
            f"{self.kode_tiket} | {self.nomor_kursi} | "
            f"{self.kelas} | {self.fasilitas} | "
            f"{format_rupiah(self.hitung_harga_akhir())} | {nama}"
        )

    @property
    def kelas(self):
        return type(self).__name__.removeprefix("Tiket")


class TiketEkonomi(Tiket):
    FAKTOR_PERSEN = 100

    @property
    def fasilitas(self):
        return "AC, kursi standar"

    def hitung_harga_akhir(self):
        return self.hitung_harga_untuk(self.harga_dasar)


class TiketEksekutif(Tiket):
    FAKTOR_PERSEN = 125

    @property
    def fasilitas(self):
        return "AC, kursi reclining, bantal & selimut"

    def hitung_harga_akhir(self):
        return self.hitung_harga_untuk(self.harga_dasar)


class TiketVIP(Tiket):
    FAKTOR_PERSEN = 150

    @property
    def fasilitas(self):
        return "AC, kursi reclining, makanan"

    def hitung_harga_akhir(self):
        return self.hitung_harga_untuk(self.harga_dasar)


class TiketSleeper(Tiket):
    FAKTOR_PERSEN = 180

    @property
    def fasilitas(self):
        return "AC, kursi baring (sleeper), selimut, makanan"

    def hitung_harga_akhir(self):
        return self.hitung_harga_untuk(self.harga_dasar)


KELAS_TIKET = {
    "Ekonomi": TiketEkonomi,
    "Eksekutif": TiketEksekutif,
    "VIP": TiketVIP,
    "Sleeper": TiketSleeper,
}


def buat_tiket(kelas: str, kode_tiket: str, harga_dasar: int,
               nomor_kursi: str) -> Tiket:
    """Pabrik tiket: pilih subclass berdasarkan nama kelas."""
    try:
        return KELAS_TIKET[kelas](kode_tiket, harga_dasar, nomor_kursi)
    except KeyError as exc:
        raise ValueError(f"Kelas tiket tidak dikenal: {kelas}") from exc
