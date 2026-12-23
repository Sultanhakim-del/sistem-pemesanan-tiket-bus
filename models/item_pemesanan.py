"""Satu baris pemesanan yang merujuk tepat pada satu tiket."""

from .tiket import Tiket


class ItemPemesanan:
    """Satu kursi dalam pemesanan.

    `harga` dicatat saat pemesanan karena penumpang dapat menempuh sebagian
    rute; nama penumpang dicatat agar tetap ada setelah tiket dibatalkan.
    """

    def __init__(self, tiket: Tiket, harga: int | None = None,
                 nama_penumpang: str = ""):
        self.tiket = tiket
        self._harga = harga
        self.nama_penumpang = (nama_penumpang or tiket.penumpang).strip()
        self.nomor_kursi = tiket.nomor_kursi

    @property
    def subtotal(self) -> int:
        return self._harga if self._harga is not None else self.tiket.hitung_harga_akhir()
