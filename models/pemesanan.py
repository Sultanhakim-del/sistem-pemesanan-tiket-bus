"""Pemesanan memiliki item-itemnya secara eksklusif."""

from datetime import datetime

from .item_pemesanan import ItemPemesanan

STATUS_AKTIF = "AKTIF"
STATUS_DIBATALKAN = "DIBATALKAN"
STATUS_SELESAI = "SELESAI"        # status tampilan: perjalanan sudah berangkat


class Pemesanan:
    def __init__(self, kode_booking: str, pelanggan=None, jadwal=None,
                 kota_naik: str = "", kota_turun: str = "",
                 metode_bayar: str = "", waktu_pesan: datetime | None = None):
        if not kode_booking.strip():
            raise ValueError("Kode booking wajib diisi.")
        self.kode_booking = kode_booking.strip().upper()
        self.item_pemesanan: list[ItemPemesanan] = []
        self.status: str = STATUS_AKTIF
        self.potongan_refund: int = 0
        self.nominal_refund: int = 0
        self.pelanggan = pelanggan
        self.jadwal = jadwal
        self.kota_naik = kota_naik
        self.kota_turun = kota_turun
        self.metode_bayar = metode_bayar
        self.waktu_pesan = waktu_pesan or datetime.now()
        self.waktu_batal: datetime | None = None

    def tambah_item(self, item: ItemPemesanan) -> None:
        if any(i.tiket.kode_tiket == item.tiket.kode_tiket for i in self.item_pemesanan):
            raise ValueError("Tiket sudah ada dalam pemesanan ini.")
        self.item_pemesanan.append(item)

    @property
    def total(self) -> int:
        return sum(item.subtotal for item in self.item_pemesanan)

    @property
    def kursi(self) -> list[str]:
        return [i.nomor_kursi for i in self.item_pemesanan]

    @property
    def penumpang(self) -> list[str]:
        return [i.nama_penumpang for i in self.item_pemesanan]

    # ── Waktu perjalanan ─────────────────────────────────────────────
    @property
    def waktu_naik(self) -> datetime | None:
        """Jam penumpang naik bus di kota asalnya."""
        if self.jadwal is None:
            return None
        if self.kota_naik and getattr(self.jadwal, "rute_obj", None):
            return self.jadwal.waktu_di(self.kota_naik)
        return self.jadwal.waktu_berangkat

    def status_tampil(self, sekarang: datetime | None = None) -> str:
        """AKTIF dianggap SELESAI setelah bus berangkat."""
        if self.status == STATUS_AKTIF and self.waktu_naik is not None:
            if (sekarang or datetime.now()) >= self.waktu_naik:
                return STATUS_SELESAI
        return self.status

    def batalkan(self, persentase_potongan: int = 20) -> dict:
        """Batalkan pemesanan dan hitung dana refund.

        Args:
            persentase_potongan: Persentase biaya administrasi (default 20%).

        Returns:
            dict berisi total_harga, potongan, dana_kembali.

        Raises:
            ValueError: Jika pemesanan sudah dibatalkan sebelumnya.
        """
        if self.status == STATUS_DIBATALKAN:
            raise ValueError("Pemesanan sudah dibatalkan sebelumnya.")
        if not 0 <= persentase_potongan <= 100:
            raise ValueError("Persentase potongan harus antara 0-100.")

        total_harga = self.total
        self.potongan_refund = total_harga * persentase_potongan // 100
        self.nominal_refund = total_harga - self.potongan_refund
        self.status = STATUS_DIBATALKAN
        self.waktu_batal = datetime.now()

        # Lepaskan kepemilikan tiket agar kursi kembali tersedia
        for item in self.item_pemesanan:
            item.tiket.kosongkan_penumpang()

        return {
            "total_harga": total_harga,
            "potongan": self.potongan_refund,
            "dana_kembali": self.nominal_refund,
        }
