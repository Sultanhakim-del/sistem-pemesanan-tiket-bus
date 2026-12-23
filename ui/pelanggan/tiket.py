"""E-tiket dan daftar tiket milik pelanggan."""

from datetime import datetime
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from models import STATUS_AKTIF, STATUS_DIBATALKAN, STATUS_SELESAI
from ui.tema import T, font
from ui.tiket_view import KartuETiket, susun_bukti
from ui.widget_dasar import (TabPilihan, bening, chip, galat, info, kartu, konfirmasi, tarik, teks,
                             toast, tombol)
from utils import format_jam, format_rupiah, format_tanggal_pendek

POTONGAN_PERSEN = 20


class HalamanTiket(ctk.CTkFrame):
    """Satu e-tiket lengkap beserta aksinya (simpan bukti, batalkan)."""

    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell, self.ctx = shell, shell.ctx

    def muat(self, booking=None, baru: bool = False, **_):
        for w in self.winfo_children():
            w.destroy()
        self.booking = booking
        gulir = tarik(self)
        gulir.pack(fill="both", expand=True, padx=28, pady=12)
        tengah = bening(gulir)
        tengah.pack()
        atas = bening(tengah)
        atas.pack(fill="x", pady=(4, 10))
        tombol(atas, "‹  Tiket saya", lambda: self.shell.buka("tiket_saya"), "garis", 120, 36, 12).pack(side="left")
        if baru:
            ctk.CTkLabel(tengah, text="   Pemesanan berhasil. E-tiket Anda sudah terbit.   ", height=40,
                         fg_color=T["primer_lembut"], text_color=T["primer"], corner_radius=10,
                         font=font(14, True)).pack(fill="x", pady=(0, 12))
        KartuETiket(tengah, booking).pack(fill="x")
        aksi = bening(tengah)
        aksi.pack(fill="x", pady=14)
        tombol(aksi, "Simpan bukti (.txt)", self.simpan_bukti, "primer", 170, 40).pack(side="left")
        j = booking.jadwal
        bisa_batal = booking.status == STATUS_AKTIF and booking.status_tampil(self.ctx.jadwal.sekarang()) == STATUS_AKTIF
        if bisa_batal:
            tombol(aksi, "Batalkan pesanan", self.batalkan, "bahaya_garis", 160, 40).pack(side="left", padx=10)
            teks(aksi, f"Pembatalan dikenai potongan administrasi {POTONGAN_PERSEN}%.", 12, warna="redup").pack(
                side="left", padx=6)

    def simpan_bukti(self):
        awal = f"bukti_{self.booking.kode_booking}.txt"
        path = filedialog.asksaveasfilename(parent=self.winfo_toplevel(), defaultextension=".txt",
                                            initialfile=awal, initialdir=str(Path.home()),
                                            filetypes=[("Teks", "*.txt")])
        if not path:
            return
        Path(path).write_text(susun_bukti(self.booking), encoding="utf-8")
        toast(self, "Bukti disimpan")

    def batalkan(self):
        total = self.booking.total
        potongan = total * POTONGAN_PERSEN // 100
        if not konfirmasi(self, f"Batalkan pemesanan {self.booking.kode_booking}?\n\n"
                                f"Potongan administrasi: {format_rupiah(potongan)}\n"
                                f"Dana kembali: {format_rupiah(total - potongan)}"):
            return
        try:
            self.ctx.pemesanan.batalkan_booking(self.booking.kode_booking, POTONGAN_PERSEN)
        except ValueError as e:
            return galat(self, str(e))
        toast(self, "Pesanan dibatalkan", "bahaya")
        self.muat(booking=self.booking)
        self.shell.perbarui_pengingat()


class HalamanTiketSaya(ctk.CTkFrame):
    TAB = {"Akan datang": STATUS_AKTIF, "Selesai": STATUS_SELESAI, "Dibatalkan": STATUS_DIBATALKAN}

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
        atas = bening(self)
        atas.pack(fill="x", padx=28, pady=(18, 8))
        teks(atas, "Tiket saya", 26, True).pack(side="left")
        tombol(atas, "Cari", self._cari, "primer", 70, 38).pack(side="right")
        self.kode = ctk.CTkEntry(atas, width=210, height=38, placeholder_text="Kode booking, mis. BK0001",
                                 font=font(13), fg_color=T["kartu"], border_color=T["garis"], text_color=T["teks"])
        self.kode.pack(side="right", padx=8)
        self.kode.bind("<Return>", lambda _e: self._cari())
        self.tab = TabPilihan(self, list(self.TAB), lambda _v: self.tampil())
        self.tab.pack(anchor="w", padx=28, pady=(0, 8))
        self.tab.set("Akan datang")
        self.daftar = tarik(self)
        self.daftar.pack(fill="both", expand=True, padx=28, pady=(0, 14))

    def _cari(self):
        b = self.ctx.pemesanan.cari_booking(self.kode.get())
        if b is None or b.pelanggan is None or b.pelanggan.telepon != self.shell.pelanggan.telepon:
            return galat(self, "Kode booking tidak ditemukan pada akun Anda.")
        self.shell.buka("tiket", booking=b)

    def tampil(self):
        for w in self.daftar.winfo_children():
            w.destroy()
        sekarang = self.ctx.jadwal.sekarang()
        status = self.TAB[self.tab.get()]
        semua = [b for b in self.ctx.pemesanan.booking_pelanggan(self.shell.pelanggan)
                 if b.status_tampil(sekarang) == status]
        if status == STATUS_AKTIF:
            semua.sort(key=lambda b: b.waktu_naik or sekarang)
        if not semua:
            k = kartu(self.daftar)
            k.pack(fill="x", pady=8)
            teks(k, "Belum ada tiket di sini.", 16, True).pack(anchor="w", padx=20, pady=(18, 2))
            teks(k, "Cari bus, pilih kursi, dan tiket Anda akan muncul di halaman ini.", 13,
                 warna="redup").pack(anchor="w", padx=20, pady=(0, 18))
            tombol(k, "Cari bus", lambda: self.shell.buka("beranda"), "primer", 120, 38).pack(
                anchor="w", padx=20, pady=(0, 18))
            return
        pengingat = {p.kode_booking: p for p in self.shell.daftar_pengingat()}
        for b in semua:
            self._kartu(b, pengingat.get(b.kode_booking))

    def _kartu(self, b, ingat):
        k = kartu(self.daftar)
        k.pack(fill="x", pady=6, padx=2)
        baris = bening(k)
        baris.pack(fill="x", padx=18, pady=(14, 0))
        teks(baris, f"{b.kota_naik} → {b.kota_turun}", 17, True).pack(side="left")
        if ingat:
            chip(baris, {"HARI_INI": "Hari ini", "BESOK": "Besok", "SEGERA": "Segera"}[ingat.jenis],
                 "aksen", 11, True).pack(side="left", padx=8)
        kode = {STATUS_AKTIF: ("Terkonfirmasi", "primer"), STATUS_SELESAI: ("Selesai", "netral"),
                STATUS_DIBATALKAN: ("Dibatalkan", "bahaya")}[b.status_tampil(self.ctx.jadwal.sekarang())]
        chip(baris, kode[0], kode[1], 11, True).pack(side="right")
        naik = b.waktu_naik
        teks(k, f"{format_tanggal_pendek(naik.date())} · {format_jam(naik)} · {b.jadwal.po.nama} · "
                f"{b.jadwal.kelas}", 13, warna="redup").pack(anchor="w", padx=18, pady=(2, 0))
        bawah = bening(k)
        bawah.pack(fill="x", padx=18, pady=(8, 14))
        chip(bawah, b.kode_booking, "netral", 12, True).pack(side="left")
        teks(bawah, f"Kursi {', '.join(b.kursi)}", 13).pack(side="left", padx=10)
        tombol(bawah, "Lihat e-tiket", lambda x=b: self.shell.buka("tiket", booking=x), "primer", 120, 34, 12).pack(side="right")
