"""Data penumpang, metode pembayaran, dan penerbitan tiket."""

import customtkinter as ctk

from services import METODE_BAYAR
from ui.tema import T
from ui.widget_dasar import bening, chip, galat, isian, kartu, pemisah, tarik, teks, toast, tombol
from utils import format_durasi, format_jam, format_rupiah, format_tanggal


class HalamanBayar(ctk.CTkFrame):
    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell, self.ctx = shell, shell.ctx

    def muat(self, **_):
        for w in self.winfo_children():
            w.destroy()
        self.p = self.shell.penawaran
        self.kursi = self.shell.kursi_terpilih
        pel = self.shell.pelanggan

        atas = bening(self)
        atas.pack(fill="x", padx=28, pady=(16, 8))
        tombol(atas, "‹  Ubah kursi", lambda: self.shell.buka("kursi"), "garis", 130, 36, 12).pack(side="left")
        teks(atas, "Data penumpang & pembayaran", 22, True).pack(side="left", padx=16)

        isi = bening(self)
        isi.pack(fill="both", expand=True, padx=28, pady=(0, 18))
        isi.columnconfigure(0, weight=1)
        isi.rowconfigure(0, weight=1)

        kiri = tarik(isi)
        kiri.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        k1 = kartu(kiri)
        k1.pack(fill="x", pady=(0, 12), padx=2)
        teks(k1, "Kontak pemesan", 16, True).pack(anchor="w", padx=20, pady=(16, 6))
        baris = bening(k1)
        baris.pack(fill="x", padx=20, pady=(0, 16))
        baris.columnconfigure((0, 1), weight=1, uniform="k")
        f, self.e_nama = isian(baris, "Nama pemesan", pel.nama)
        f.grid(row=0, column=0, padx=(0, 8), sticky="ew")
        f, self.e_hp = isian(baris, "Nomor telepon", pel.telepon)
        f.grid(row=0, column=1, padx=(8, 0), sticky="ew")

        k2 = kartu(kiri)
        k2.pack(fill="x", pady=(0, 12), padx=2)
        teks(k2, "Penumpang", 16, True).pack(anchor="w", padx=20, pady=(16, 6))
        self.e_penumpang = []
        for i, l in enumerate(self.kursi):
            r = bening(k2)
            r.pack(fill="x", padx=20, pady=(0, 10))
            chip(r, f"Kursi {l}", "aksen", 12, True).pack(side="left", padx=(0, 12), pady=(18, 0))
            f, e = isian(r, f"Nama penumpang {i + 1}", pel.nama if i == 0 else "")
            f.pack(side="left", fill="x", expand=True)
            self.e_penumpang.append((l, e))
        teks(k2, "Tulis nama sesuai identitas penumpang.", 12, warna="redup").pack(anchor="w", padx=20, pady=(0, 14))

        k3 = kartu(kiri)
        k3.pack(fill="x", padx=2)
        teks(k3, "Metode pembayaran", 16, True).pack(anchor="w", padx=20, pady=(16, 6))
        self.metode = ctk.StringVar(value=METODE_BAYAR[0])
        for m in METODE_BAYAR:
            ctk.CTkRadioButton(k3, text=m, variable=self.metode, value=m, font=ctk.CTkFont(size=13),
                               fg_color=T["primer"], hover_color=T["primer_h"], border_color=T["garis"],
                               text_color=T["teks"]).pack(anchor="w", padx=22, pady=5)
        teks(k3, "Pembayaran pada aplikasi ini bersifat simulasi.", 12, warna="redup").pack(
            anchor="w", padx=22, pady=(4, 16))

        # kanan: ringkasan
        kanan = kartu(isi, width=340)
        kanan.grid(row=0, column=1, sticky="ns")
        kanan.grid_propagate(False)
        teks(kanan, "Ringkasan perjalanan", 16, True).pack(anchor="w", padx=20, pady=(18, 4))
        teks(kanan, self.p.po.nama, 15, True).pack(anchor="w", padx=20)
        chip(kanan, self.p.kelas, "aksen", 11, True).pack(anchor="w", padx=18, pady=4)
        teks(kanan, f"{self.p.asal} → {self.p.tujuan}", 14, True).pack(anchor="w", padx=20, pady=(6, 0))
        teks(kanan, format_tanggal(self.p.berangkat.date()), 12, warna="redup").pack(anchor="w", padx=20)
        teks(kanan, f"{format_jam(self.p.berangkat)} → {format_jam(self.p.tiba)} · "
                    f"{format_durasi(self.p.durasi_menit)}", 13).pack(anchor="w", padx=20, pady=(0, 8))
        pemisah(kanan).pack(fill="x", padx=20, pady=8)
        total = 0
        for l in self.kursi:
            h = self.p.harga_untuk(self.p.jadwal.tiket_kursi(l))
            total += h
            r = bening(kanan)
            r.pack(fill="x", padx=20, pady=2)
            teks(r, f"Kursi {l}", 13, warna="redup").pack(side="left")
            teks(r, format_rupiah(h), 13).pack(side="right")
        pemisah(kanan).pack(fill="x", padx=20, pady=8)
        r = bening(kanan)
        r.pack(fill="x", padx=20)
        teks(r, "Total bayar", 13, warna="redup").pack(side="left")
        teks(r, format_rupiah(total), 20, True, "primer").pack(side="right")
        tombol(kanan, "Bayar & terbitkan tiket", self._bayar, "aksen", tinggi=48, ukuran=14).pack(
            fill="x", padx=20, pady=18, side="bottom")

    def _bayar(self):
        pasangan = [(l, e.get().strip()) for l, e in self.e_penumpang]
        if any(not n for _, n in pasangan):
            return galat(self, "Nama setiap penumpang wajib diisi.")
        try:
            from models import Pelanggan
            pemesan = Pelanggan(self.e_nama.get(), self.e_hp.get(), self.shell.pelanggan.email)
        except ValueError as e:
            return galat(self, str(e))
        try:
            b = self.ctx.pemesanan.pesan_banyak(
                self.p.jadwal, pasangan, pemesan, self.p.asal, self.p.tujuan, self.metode.get())
        except ValueError as e:
            galat(self, str(e))
            self.shell.buka("kursi")
            return
        self.ctx.master.daftarkan_pelanggan(pemesan)
        self.shell.kursi_terpilih = []
        toast(self, f"Pemesanan {b.kode_booking} berhasil")
        self.shell.buka("tiket", booking=b, baru=True)
