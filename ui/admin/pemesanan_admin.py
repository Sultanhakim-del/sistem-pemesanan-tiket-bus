"""Daftar pemesanan untuk admin (tanpa ringkasan keuangan)."""

import customtkinter as ctk

from ui.tema import T, font
from ui.tiket_view import KartuETiket, susun_bukti
from ui.widget_dasar import (Dialog, TabPilihan, Tabel, bening, galat, konfirmasi, tarik, teks, toast, tombol)
from utils import format_jam, format_rupiah, format_tanggal_pendek
from .umum import judul_halaman

STATUS = {"Semua": None, "Terkonfirmasi": "AKTIF", "Selesai": "SELESAI", "Dibatalkan": "DIBATALKAN"}
LABEL = {"AKTIF": ("Terkonfirmasi", "primer"), "SELESAI": ("Selesai", "netral"), "DIBATALKAN": ("Dibatalkan", "bahaya")}


class HalamanPemesanan(ctk.CTkFrame):
    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell, self.ctx = shell, shell.ctx
        self._dibangun = False

    def muat(self, **_):
        if not self._dibangun:
            self._bangun()
            self._dibangun = True
        self.tampil()

    def _bangun(self):
        aksi = judul_halaman(self, "Pemesanan", "Pantau pemesanan dari seluruh PO")
        self.cari = ctk.CTkEntry(aksi, width=270, height=38, font=font(13), fg_color=T["kartu"],
                                 border_color=T["garis"], text_color=T["teks"],
                                 placeholder_text="Cari kode, nama, rute, atau PO…")
        self.cari.pack(side="right")
        self.cari.bind("<KeyRelease>", lambda _e: self.tampil())
        self.tab = TabPilihan(self, list(STATUS), lambda _v: self.tampil())
        self.tab.pack(anchor="w", padx=28, pady=(0, 10))
        self.tabel = Tabel(self, [("Kode", 80), ("Pemesan", 150), ("Rute", 200), ("Berangkat", 140),
                                  ("PO", 150), ("Kursi", 90), ("Status", 120)], on_pilih=self.detail)
        self.tabel.pack(fill="both", expand=True, padx=28, pady=(0, 18))

    def tampil(self):
        sekarang = self.ctx.jadwal.sekarang()
        saring = STATUS[self.tab.get()]
        data = []
        for b in sorted(self.ctx.pemesanan.cari_teks(self.cari.get()),
                        key=lambda x: x.waktu_pesan, reverse=True):
            st = b.status_tampil(sekarang)
            if saring and st != saring:
                continue
            naik = b.waktu_naik
            data.append((b.kode_booking, (
                b.kode_booking, b.pelanggan.nama if b.pelanggan else "-",
                f"{b.kota_naik} → {b.kota_turun}", f"{format_tanggal_pendek(naik.date())} {format_jam(naik)}",
                b.jadwal.po.nama, ", ".join(b.kursi), ("chip", *LABEL[st]))))
        self.tabel.isi(data, "Tidak ada pemesanan yang cocok.")

    def detail(self, kode):
        b = self.ctx.pemesanan.cari_booking(kode)
        if b is None:
            return
        dlg = Dialog(self, f"Pemesanan {kode}", 700, 720)
        gulir = tarik(dlg)
        gulir.pack(fill="both", expand=True, padx=14, pady=(14, 0))
        if b.pelanggan:
            teks(gulir, f"Pemesan: {b.pelanggan.nama} · {b.pelanggan.telepon}"
                        + (f" · {b.pelanggan.email}" if b.pelanggan.email else ""), 13, warna="redup").pack(
                anchor="w", padx=6, pady=(0, 8))
        KartuETiket(gulir, b).pack(fill="x", padx=4)
        aksi = bening(dlg)
        aksi.pack(fill="x", padx=18, pady=12)
        tombol(aksi, "Tutup", dlg.destroy, "garis", 90, 38).pack(side="right")
        if b.status_tampil(self.ctx.jadwal.sekarang()) == "AKTIF":
            tombol(aksi, "Batalkan pemesanan", lambda: self._batalkan(b, dlg), "bahaya_garis", 180, 38).pack(side="right", padx=8)

    def _batalkan(self, b, dlg):
        potongan = b.total * 20 // 100
        if not konfirmasi(dlg, f"Batalkan {b.kode_booking}? Potongan administrasi 20% "
                               f"({format_rupiah(potongan)}); dana kembali {format_rupiah(b.total - potongan)}."):
            return
        try:
            self.ctx.pemesanan.batalkan_booking(b.kode_booking)
        except ValueError as e:
            return galat(dlg, str(e))
        dlg.destroy()
        toast(self, "Pemesanan dibatalkan", "bahaya")
        self.tampil()
