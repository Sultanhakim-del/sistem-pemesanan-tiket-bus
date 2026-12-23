"""Alur pemesanan dengan penyimpanan data permanen."""

from datetime import datetime
from typing import Callable, Iterable

from models import (ItemPemesanan, Jadwal, Pelanggan, Pemesanan,
                    STATUS_AKTIF, STATUS_DIBATALKAN, STATUS_SELESAI)
from utils import FILE_PEMESANAN, valid_nama, simpan_json, baca_json

MAKS_KURSI_PER_PEMESANAN = 6
METODE_BAYAR = ("Transfer Bank (Virtual Account)", "Dompet Digital", "Gerai Minimarket")
FORMAT_WAKTU = "%Y-%m-%d %H:%M"


class LayananPemesanan:
    """Membuat, menyimpan, mencari, dan membatalkan pemesanan.

    Cara lama tetap berlaku: `LayananPemesanan()` (tanpa penyimpanan) dan
    `LayananPemesanan(daftar_jadwal)`. Mode agen memakai `layanan_jadwal`.
    """

    def __init__(self, daftar_jadwal=None, *, layanan_jadwal=None,
                 file_data=None, jam: Callable[[], datetime] = datetime.now):
        self.daftar_pemesanan: list[Pemesanan] = []
        self.daftar_jadwal = daftar_jadwal if daftar_jadwal is not None else []
        self.layanan_jadwal = layanan_jadwal
        self._file = file_data or FILE_PEMESANAN
        self._jam = jam
        self._nomor_booking = 1

        # Penyimpanan aktif hanya untuk aplikasi utama
        self._gunakan_penyimpanan = daftar_jadwal is not None or layanan_jadwal is not None

        if self._gunakan_penyimpanan:
            self.muat_pemesanan()

    # ── Penyimpanan ──────────────────────────────────────────────────
    def simpan_pemesanan(self):
        data = []
        for booking in self.daftar_pemesanan:
            item_data = []
            for item in booking.item_pemesanan:
                tiket = item.tiket
                item_data.append({
                    "kode_jadwal": getattr(booking.jadwal, "kode", None),
                    "kode_tiket": tiket.kode_tiket,
                    "kursi": item.nomor_kursi,
                    "nama_penumpang": item.nama_penumpang,
                    "harga": item.subtotal,
                })
            data.append({
                "kode_booking": booking.kode_booking,
                "status": booking.status,
                "potongan_refund": booking.potongan_refund,
                "nominal_refund": booking.nominal_refund,
                "pelanggan": booking.pelanggan.ke_dict() if booking.pelanggan else None,
                "kota_naik": booking.kota_naik,
                "kota_turun": booking.kota_turun,
                "metode_bayar": booking.metode_bayar,
                "waktu_pesan": booking.waktu_pesan.strftime(FORMAT_WAKTU),
                "waktu_batal": booking.waktu_batal.strftime(FORMAT_WAKTU) if booking.waktu_batal else None,
                "items": item_data,
            })
        simpan_json(data, self._file)

    def _temukan_tiket(self, data_item: dict):
        """Kembalikan (jadwal, tiket) untuk satu item tersimpan, atau (None, None)."""
        kode_jadwal = data_item.get("kode_jadwal")
        if kode_jadwal and self.layanan_jadwal is not None:
            jadwal = self.layanan_jadwal.jadwal_dari_kode(kode_jadwal)
            tiket = jadwal.tiket_kode(data_item["kode_tiket"]) if jadwal else None
            if tiket is None and jadwal and data_item.get("kursi"):
                tiket = jadwal.tiket_kursi(data_item["kursi"])
            return jadwal, tiket
        for jadwal in self.daftar_jadwal:           # data format lama
            tiket = jadwal.tiket_kode(data_item["kode_tiket"])
            if tiket is not None:
                return jadwal, tiket
        return None, None

    def muat_pemesanan(self):
        for data_booking in baca_json(self._file):
            try:
                booking = self._pulihkan(data_booking)
            except (KeyError, ValueError):
                continue                     # data rusak/usang tidak menghentikan aplikasi
            if booking is not None:
                self.daftar_pemesanan.append(booking)

        nomor = [
            int(b.kode_booking[2:])
            for b in self.daftar_pemesanan
            if b.kode_booking.startswith("BK")
            and b.kode_booking[2:].isdigit()
        ]
        if nomor:
            self._nomor_booking = max(nomor) + 1

    def _pulihkan(self, d: dict) -> Pemesanan | None:
        pel = Pelanggan.dari_dict(d["pelanggan"]) if d.get("pelanggan") else None
        waktu = datetime.strptime(d["waktu_pesan"], FORMAT_WAKTU) if d.get("waktu_pesan") else None
        booking = Pemesanan(d["kode_booking"], pel, None, d.get("kota_naik", ""),
                            d.get("kota_turun", ""), d.get("metode_bayar", ""), waktu)
        booking.status = d["status"]
        booking.potongan_refund = d.get("potongan_refund", 0)
        booking.nominal_refund = d.get("nominal_refund", 0)
        if d.get("waktu_batal"):
            booking.waktu_batal = datetime.strptime(d["waktu_batal"], FORMAT_WAKTU)

        for data_item in d["items"]:
            jadwal, tiket = self._temukan_tiket(data_item)
            if tiket is None:
                continue
            booking.jadwal = booking.jadwal or jadwal
            nama = data_item.get("nama_penumpang", "")
            if nama and booking.status == STATUS_AKTIF:
                tiket.pesan_untuk(nama)
            booking.tambah_item(ItemPemesanan(tiket, data_item.get("harga"), nama))
        return booking if booking.item_pemesanan else None

    # ── Memesan ──────────────────────────────────────────────────────
    def _buat_kode(self) -> str:
        kode = f"BK{self._nomor_booking:04d}"
        self._nomor_booking += 1
        return kode

    def pesan_banyak(self, jadwal: Jadwal, kursi_penumpang: Iterable[tuple[str, str]],
                     pelanggan: Pelanggan | None = None, kota_naik: str | None = None,
                     kota_turun: str | None = None, metode_bayar: str = "",
                     sekarang: datetime | None = None) -> Pemesanan:
        """Pesan beberapa kursi sekaligus: [(nomor_kursi, nama_penumpang), ...].

        Semua kursi dicek dahulu; bila ada yang gagal, tidak ada yang dipesan.
        """
        sekarang = sekarang or self._jam()
        pilihan = [(k.strip().upper(), n) for k, n in kursi_penumpang]
        if not pilihan:
            raise ValueError("Pilih minimal satu kursi.")
        if len(pilihan) > MAKS_KURSI_PER_PEMESANAN:
            raise ValueError(f"Maksimal {MAKS_KURSI_PER_PEMESANAN} kursi per pemesanan.")
        if len({k for k, _ in pilihan}) != len(pilihan):
            raise ValueError("Kursi yang sama dipilih lebih dari sekali.")
        for _, nama in pilihan:
            if not valid_nama(nama):
                raise ValueError("Nama penumpang wajib diisi.")

        if jadwal.rute_obj is not None:
            kota_naik = kota_naik or jadwal.rute_obj.asal.nama
            kota_turun = kota_turun or jadwal.rute_obj.tujuan.nama
            if not jadwal.rute_obj.melayani(kota_naik, kota_turun):
                raise ValueError("Jadwal ini tidak melayani perjalanan tersebut.")
            if jadwal.waktu_di(kota_naik) <= sekarang:
                raise ValueError("Bus sudah berangkat, pemesanan ditutup.")
            harga_dasar = jadwal.harga_dasar_segmen(kota_naik, kota_turun)
        else:
            harga_dasar = None

        tikets = []
        for kursi, _ in pilihan:
            tiket = jadwal.tiket_kursi(kursi)
            if tiket is None or tiket.penumpang:
                raise ValueError(f"Kursi {kursi} tidak tersedia atau sudah dipesan.")
            tikets.append(tiket)

        booking = Pemesanan(self._buat_kode(), pelanggan, jadwal, kota_naik or "",
                            kota_turun or "", metode_bayar, sekarang)
        for tiket, (_, nama) in zip(tikets, pilihan):
            tiket.pesan_untuk(nama)
            harga = tiket.hitung_harga_untuk(harga_dasar) if harga_dasar else None
            booking.tambah_item(ItemPemesanan(tiket, harga, nama))

        self.daftar_pemesanan.append(booking)
        if self._gunakan_penyimpanan:
            self.simpan_pemesanan()
        return booking

    def pesan(self, jadwal: Jadwal, kode_tiket: str,
              nama_penumpang: str) -> Pemesanan:
        """Memesan satu tiket berdasarkan kode tiket (cara versi awal)."""
        if not valid_nama(nama_penumpang):
            raise ValueError("Nama penumpang wajib diisi.")

        tiket = next(
            (t for t in jadwal.tiket_tersedia()
             if t.kode_tiket == kode_tiket.strip().upper()),
            None
        )
        if tiket is None:
            raise ValueError(
                "Tiket tidak ditemukan atau sudah dipesan pada jadwal ini."
            )
        return self.pesan_banyak(jadwal, [(tiket.nomor_kursi, nama_penumpang)])

    # ── Pencarian dan pembatalan ─────────────────────────────────────
    def cari_booking(self, kode_booking: str) -> Pemesanan | None:
        kode = kode_booking.strip().upper()
        return next((b for b in self.daftar_pemesanan if b.kode_booking == kode), None)

    def cari_teks(self, kata: str) -> list[Pemesanan]:
        """Cari menurut kode, pemesan, penumpang, PO, atau rute (untuk admin)."""
        k = kata.strip().lower()
        if not k:
            return list(self.daftar_pemesanan)
        hasil = []
        for b in self.daftar_pemesanan:
            bahan = [b.kode_booking, *b.penumpang]
            if b.pelanggan:
                bahan += [b.pelanggan.nama, b.pelanggan.telepon]
            if b.jadwal is not None:
                bahan += [b.jadwal.rute, getattr(b.jadwal.po, "nama", "")]
            if any(k in str(x).lower() for x in bahan):
                hasil.append(b)
        return hasil

    def booking_pelanggan(self, pelanggan: Pelanggan) -> list[Pemesanan]:
        milik = [b for b in self.daftar_pemesanan
                 if b.pelanggan is not None and b.pelanggan.telepon == pelanggan.telepon]
        return sorted(milik, key=lambda b: b.waktu_naik or b.waktu_pesan, reverse=True)

    def batalkan_booking(self, kode_booking: str,
                         persentase_potongan: int = 20) -> dict:

        booking = self.cari_booking(kode_booking)

        if booking is None:
            raise ValueError("Kode booking tidak ditemukan.")
        if booking.status == STATUS_AKTIF and \
                booking.status_tampil(self._jam()) == STATUS_SELESAI:
            raise ValueError("Bus sudah berangkat, pemesanan tidak dapat dibatalkan.")

        rincian = booking.batalkan(persentase_potongan)
        rincian["kode_booking"] = booking.kode_booking

        if self._gunakan_penyimpanan:
            self.simpan_pemesanan()

        return rincian

    # ── Pemeriksaan untuk pengelolaan master ─────────────────────────
    def kursi_terpakai_armada(self, kode_armada: str) -> set[str]:
        """Nomor kursi armada yang dipesan aktif pada keberangkatan mendatang."""
        sekarang = self._jam()
        hasil: set[str] = set()
        for b in self.daftar_pemesanan:
            j = b.jadwal
            if b.status == STATUS_AKTIF and j is not None and j.armada is not None \
                    and j.armada.kode == kode_armada and not j.sudah_berangkat(sekarang):
                hasil.update(b.kursi)
        return hasil

    def rutin_punya_pemesanan(self, kode_rutin: str) -> bool:
        sekarang = self._jam()
        return any(b.status == STATUS_AKTIF and b.jadwal is not None
                   and (b.jadwal.kode or "").startswith(kode_rutin + "-")
                   and not b.jadwal.sudah_berangkat(sekarang)
                   for b in self.daftar_pemesanan)

    def pelanggan_unik(self) -> list[Pelanggan]:
        peta: dict[str, Pelanggan] = {}
        for b in self.daftar_pemesanan:
            if b.pelanggan is not None:
                peta.setdefault(b.pelanggan.telepon, b.pelanggan)
        return list(peta.values())
