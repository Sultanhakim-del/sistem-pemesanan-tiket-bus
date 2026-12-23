"""Tampilan e-tiket (dipakai pelanggan dan admin) dan teks bukti pemesanan."""

import tkinter as tk
from datetime import datetime

import customtkinter as ctk

from models import STATUS_AKTIF, STATUS_DIBATALKAN, STATUS_SELESAI
from utils import format_durasi, format_jam, format_rupiah, format_tanggal, format_tanggal_pendek
from .tema import T, font, font_kanvas as fk, warna
from .widget_dasar import bening, chip, kartu, pemisah, teks

NAMA_AGEN = "Sukses Lancar Rejeki Travel"
GAYA_STATUS = {STATUS_AKTIF: ("Terkonfirmasi", "primer"),
               STATUS_SELESAI: ("Selesai", "netral"),
               STATUS_DIBATALKAN: ("Dibatalkan", "bahaya")}


def susun_bukti(b) -> str:
    """Teks bukti pemesanan untuk disimpan sebagai berkas .txt."""
    j = b.jadwal
    garis = "=" * 48
    baris = [garis, f"  {NAMA_AGEN.upper()} — BUKTI PEMESANAN", garis,
             f"  Kode Booking  : {b.kode_booking}",
             f"  Status        : {GAYA_STATUS.get(b.status_tampil(), (b.status,))[0]}"]
    if b.pelanggan:
        baris.append(f"  Pemesan       : {b.pelanggan.nama} ({b.pelanggan.telepon})")
    if j is not None:
        baris.append(f"  PO / Armada   : {getattr(j.po, 'nama', '-')} · {j.kelas or '-'}")
        if j.rute_obj is not None and b.kota_naik:
            naik, turun = j.waktu_di(b.kota_naik), j.waktu_tiba_di(b.kota_turun)
            baris += [f"  Rute          : {b.kota_naik} → {b.kota_turun}",
                      f"  Berangkat     : {format_tanggal(naik.date())}, {format_jam(naik)}",
                      f"  Tiba (perkiraan): {format_tanggal(turun.date())}, {format_jam(turun)}"]
        else:
            baris += [f"  Rute          : {j.rute}", f"  Berangkat     : {j.jam_berangkat}"]
    baris.append("  Penumpang:")
    for i in b.item_pemesanan:
        baris.append(f"    - {i.nama_penumpang or '—'} · kursi {i.nomor_kursi} · "
                     f"{format_rupiah(i.subtotal)}")
    baris.append(f"  Total Bayar   : {format_rupiah(b.total)}")
    if b.metode_bayar:
        baris.append(f"  Metode        : {b.metode_bayar}")
    if b.status == STATUS_DIBATALKAN:
        baris += [f"  Potongan Admin: {format_rupiah(b.potongan_refund)}",
                  f"  Dana Kembali  : {format_rupiah(b.nominal_refund)}"]
    baris += [garis, f"  Terima kasih telah memesan melalui {NAMA_AGEN}", garis]
    return "\n".join(baris)


class Barcode(tk.Canvas):
    """Garis batang dekoratif yang diturunkan dari kode booking."""

    def __init__(self, parent, kode: str, lebar: int = 260, tinggi: int = 54):
        super().__init__(parent, width=lebar, height=tinggi, highlightthickness=0,
                         bg="#FFFFFF", bd=0)
        x = 8
        bit = "".join(f"{ord(c):08b}" for c in f"*{kode}*")
        for i, b in enumerate(bit):
            w = 3 if b == "1" else 1.5
            if i % 2 == 0:
                self.create_rectangle(x, 6, x + w, tinggi - 6, fill="#111111", outline="")
            x += w + 1
            if x > lebar - 8:
                break


class Perforasi(tk.Canvas):
    """Garis putus-putus dengan takik di kedua sisi, seperti sobekan tiket."""

    def __init__(self, parent, latar_luar: str = "latar"):
        super().__init__(parent, height=22, highlightthickness=0, bd=0)
        self.latar_luar = latar_luar
        self.bind("<Configure>", lambda _e: self.gambar())

    def gambar(self):
        self.delete("all")
        w = self.winfo_width()
        self.configure(bg=warna("kartu"))
        self.create_line(18, 11, w - 18, 11, fill=warna("garis"), dash=(5, 4), width=2)
        for x in (0, w):
            self.create_oval(x - 11, 0, x + 11, 22, fill=warna(self.latar_luar),
                             outline=warna("garis"))


class KartuETiket(ctk.CTkFrame):
    """Tiket elektronik lengkap dengan kode booking, rute, penumpang, dan barcode."""

    def __init__(self, parent, booking, latar_luar: str = "latar"):
        super().__init__(parent, fg_color=T["kartu"], corner_radius=16, border_width=1,
                         border_color=T["garis"])
        self.latar_luar = latar_luar
        self.booking = booking
        self._susun()

    def _susun(self):
        b, j = self.booking, self.booking.jadwal
        status_tampil = b.status_tampil()
        label_status, gaya = GAYA_STATUS[status_tampil]

        atas = ctk.CTkFrame(self, fg_color=T["primer"], corner_radius=16, height=84)
        atas.pack(fill="x", padx=1, pady=(1, 0))
        atas.pack_propagate(False)
        kiri = bening(atas)
        kiri.pack(side="left", padx=20, fill="y")
        teks(kiri, getattr(j.po, "nama", NAMA_AGEN) if j else NAMA_AGEN, 17, True, "putih").pack(
            anchor="w", pady=(16, 0))
        armada = f"{j.kelas} · {j.armada.plat}" if j and j.armada else ""
        teks(kiri, armada or "E-Tiket Bus", 12, warna="putih").pack(anchor="w")
        kanan = bening(atas)
        kanan.pack(side="right", padx=20, fill="y")
        teks(kanan, "Kode booking", 11, warna="putih", anchor="e").pack(anchor="e", pady=(14, 0))
        teks(kanan, b.kode_booking, 24, True, "putih", anchor="e").pack(anchor="e")

        isi = bening(self)
        isi.pack(fill="x", padx=24, pady=(18, 4))
        isi.columnconfigure((0, 2), weight=1)
        naik = b.waktu_naik or datetime.now()
        if j is not None and j.rute_obj is not None and b.kota_turun:
            tiba = j.waktu_tiba_di(b.kota_turun)
            asal, tujuan = b.kota_naik, b.kota_turun
            durasi = int((tiba - naik).total_seconds() // 60)
        else:
            tiba, asal, tujuan, durasi = None, j.rute if j else "-", "", 0

        for kolom, (waktu, kota, rata) in enumerate(((naik, asal, "w"), (tiba, tujuan, "e"))):
            frm = bening(isi)
            frm.grid(row=0, column=0 if kolom == 0 else 2, sticky=rata)
            teks(frm, format_jam(waktu) if waktu else "", 30, True, anchor=rata).pack(anchor=rata)
            teks(frm, format_tanggal_pendek(waktu.date()) if waktu else "", 12, warna="redup",
                 anchor=rata).pack(anchor=rata)
            teks(frm, kota, 15, True, anchor=rata).pack(anchor=rata, pady=(2, 0))
        tengah = bening(isi)
        tengah.grid(row=0, column=1, padx=16)
        teks(tengah, format_durasi(durasi) if durasi else "", 12, warna="redup",
             anchor="center").pack()
        teks(tengah, "─────●─────", 14, warna="primer", anchor="center").pack()
        chip(tengah, label_status, gaya, 11, True).pack(pady=(4, 0))

        if j is not None and j.rute_obj is not None and b.kota_turun:
            lewat = j.rute_obj.titik_lewat(b.kota_naik, b.kota_turun)
            if lewat:
                teks(self, "Melewati: " + " · ".join(lewat), 12, warna="redup", wraplength=560,
                     anchor="w").pack(fill="x", padx=24, pady=(10, 0))

        Perforasi(self, self.latar_luar).pack(fill="x", pady=14)

        bawah = bening(self)
        bawah.pack(fill="x", padx=24, pady=(0, 20))
        kiri = bening(bawah)
        kiri.pack(side="left", fill="both", expand=True)
        teks(kiri, "Penumpang", 12, warna="redup").pack(anchor="w")
        for i, item in enumerate(b.item_pemesanan, 1):
            baris = bening(kiri)
            baris.pack(fill="x", pady=2)
            teks(baris, f"{i}. {item.nama_penumpang or '—'}", 14, True).pack(side="left")
            chip(baris, f"Kursi {item.nomor_kursi}", "aksen", 11, True).pack(side="left", padx=8)
            teks(baris, format_rupiah(item.subtotal), 13, warna="redup").pack(side="left")
        pemisah(kiri).pack(fill="x", pady=8)
        total = bening(kiri)
        total.pack(fill="x")
        teks(total, "Total", 13, warna="redup").pack(side="left")
        teks(total, format_rupiah(b.total), 17, True).pack(side="right")
        if b.metode_bayar:
            teks(kiri, f"Dibayar via {b.metode_bayar}", 12, warna="redup").pack(anchor="w", pady=(4, 0))
        if b.status == STATUS_DIBATALKAN:
            teks(kiri, f"Pembatalan: potongan administrasi {format_rupiah(b.potongan_refund)}, "
                       f"dana kembali {format_rupiah(b.nominal_refund)}",
                 12, warna="bahaya", wraplength=330).pack(anchor="w", pady=(6, 0))

        kanan = bening(bawah)
        kanan.pack(side="right", padx=(24, 0))
        Barcode(kanan, b.kode_booking, 210, 56).pack()
        teks(kanan, "Tunjukkan kode ini ke petugas", 11, warna="redup", anchor="center").pack(pady=(4, 0))
