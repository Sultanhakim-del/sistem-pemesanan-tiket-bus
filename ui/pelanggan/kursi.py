"""Pilih kursi pada denah bus (boleh lebih dari satu)."""

import customtkinter as ctk

from ui.denah import DenahKursi
from ui.tema import T
from ui.widget_dasar import bening, chip, galat, kartu, pemisah, tarik, teks, toast, tombol
from utils import format_durasi, format_jam, format_rupiah, format_tanggal


class HalamanKursi(ctk.CTkFrame):
    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell, self.ctx = shell, shell.ctx

    def muat(self, **_):
        for w in self.winfo_children():
            w.destroy()
        self.p = self.shell.penawaran
        self.butuh = self.shell.pencarian["penumpang"]
        self.dipilih: list[str] = list(self.shell.kursi_terpilih)
        j = self.p.jadwal

        atas = bening(self)
        atas.pack(fill="x", padx=28, pady=(16, 8))
        tombol(atas, "‹  Kembali ke hasil", lambda: self.shell.buka("hasil"), "garis", 160, 36, 12).pack(side="left")
        teks(atas, f"Pilih {self.butuh} kursi" if self.butuh > 1 else "Pilih kursi", 22, True).pack(side="left", padx=16)

        isi = bening(self)
        isi.pack(fill="both", expand=True, padx=28, pady=(0, 18))
        isi.columnconfigure(1, weight=1)
        isi.rowconfigure(0, weight=1)

        # kiri: info bus
        info = kartu(isi, width=290)
        info.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        info.grid_propagate(False)
        info = tarik(info)
        info.pack(fill="both", expand=True, padx=4, pady=6)
        teks(info, self.p.po.nama, 18, True).pack(anchor="w", padx=14, pady=(10, 0))
        row = bening(info)
        row.pack(anchor="w", padx=14, pady=4)
        chip(row, self.p.kelas, "aksen", 11, True).pack(side="left")
        chip(row, f"★ {self.p.po.rating:.1f}", "netral", 11).pack(side="left", padx=6)
        teks(info, f"{self.p.asal} → {self.p.tujuan}", 15, True).pack(anchor="w", padx=14, pady=(10, 0))
        teks(info, f"{format_tanggal(self.p.berangkat.date())}", 12, warna="redup").pack(anchor="w", padx=14)
        teks(info, f"{format_jam(self.p.berangkat)} → {format_jam(self.p.tiba)} · "
                   f"{format_durasi(self.p.durasi_menit)}", 13).pack(anchor="w", padx=14, pady=(2, 8))
        pemisah(info).pack(fill="x", padx=14, pady=6)
        teks(info, "Fasilitas", 13, True).pack(anchor="w", padx=14)
        for f in self.p.armada.fasilitas:
            teks(info, f"•  {f}", 12, warna="redup").pack(anchor="w", padx=18)
        pemisah(info).pack(fill="x", padx=14, pady=10)
        teks(info, "Keterangan", 13, True).pack(anchor="w", padx=14)
        for nama, gaya in (("Tersedia", "kosong"), ("Pilihan Anda", "pilih"), ("Sudah dipesan", "isi")):
            r = bening(info)
            r.pack(anchor="w", padx=14, pady=2)
            warna_kotak = {"kosong": T["kartu"], "pilih": T["aksen"], "isi": T["terisi"]}[gaya]
            ctk.CTkFrame(r, width=22, height=22, corner_radius=6, fg_color=warna_kotak, border_width=2,
                         border_color=T["primer"] if gaya == "kosong" else T["garis"]).pack(side="left")
            teks(r, nama, 12, warna="redup").pack(side="left", padx=8)

        # tengah: denah
        tengah = kartu(isi)
        tengah.grid(row=0, column=1, sticky="nsew", padx=(0, 14))
        teks(tengah, "Denah kursi · depan di atas", 12, warna="redup").pack(anchor="w", padx=18, pady=(12, 0))
        gulir = tarik(tengah)
        gulir.pack(fill="both", expand=True, padx=4, pady=4)
        self.denah = DenahKursi(gulir, j.armada.tata_letak, "pilih", terisi=self._terisi,
                                harga=self._harga, on_klik=self._klik)
        self.denah.pack(pady=8)
        self.denah.atur(terpilih=self.dipilih)

        # kanan: ringkasan
        kanan = kartu(isi, width=320)
        kanan.grid(row=0, column=2, sticky="ns")
        kanan.grid_propagate(False)
        teks(kanan, "Kursi dipilih", 16, True).pack(anchor="w", padx=18, pady=(16, 0))
        self.lbl_hitung = teks(kanan, "", 12, warna="redup")
        self.lbl_hitung.pack(anchor="w", padx=18)
        self.daftar = bening(kanan)
        self.daftar.pack(fill="x", padx=18, pady=10)
        self.lbl_total = teks(kanan, "", 22, True, "primer")
        self.lbl_total.pack(anchor="w", padx=18, side="bottom", pady=(0, 18))
        teks(kanan, "Total", 12, warna="redup").pack(anchor="w", padx=18, side="bottom")
        self.btn = tombol(kanan, "Lanjut ke pemesanan", self._lanjut, "aksen", tinggi=46, ukuran=14)
        self.btn.pack(fill="x", padx=18, side="bottom", pady=(0, 14))
        self._ringkasan()

    def _tiket(self, label):
        return self.p.jadwal.tiket_kursi(label)

    def _terisi(self, label) -> bool:
        t = self._tiket(label)
        return t is None or bool(t.penumpang)

    def _harga(self, label) -> int:
        return self.p.harga_untuk(self._tiket(label))

    def _klik(self, label):
        if label in self.dipilih:
            self.dipilih.remove(label)
        elif len(self.dipilih) >= self.butuh:
            toast(self, f"Anda memesan untuk {self.butuh} penumpang. Lepas satu kursi dahulu.", "aksen")
            return
        else:
            self.dipilih.append(label)
        self.denah.atur(terpilih=self.dipilih)
        self._ringkasan()

    def _ringkasan(self):
        for w in self.daftar.winfo_children():
            w.destroy()
        total = 0
        for l in self.dipilih:
            h = self._harga(l)
            total += h
            r = bening(self.daftar)
            r.pack(fill="x", pady=3)
            chip(r, l, "aksen", 12, True).pack(side="left")
            teks(r, format_rupiah(h), 13).pack(side="left", padx=8)
            tombol(r, "Lepas", lambda x=l: self._klik(x), "teks", 56, 26, 11, False).pack(side="right")
        if not self.dipilih:
            teks(self.daftar, "Belum ada kursi dipilih. Klik kursi pada denah.", 12, warna="redup",
                 wraplength=270).pack(anchor="w")
        self.lbl_hitung.configure(text=f"{len(self.dipilih)} dari {self.butuh} kursi")
        self.lbl_total.configure(text=format_rupiah(total))
        siap = len(self.dipilih) == self.butuh
        self.btn.configure(state="normal" if siap else "disabled",
                           text="Lanjut ke pemesanan" if siap else f"Pilih {self.butuh - len(self.dipilih)} kursi lagi")

    def _lanjut(self):
        if any(self._terisi(l) for l in self.dipilih):
            galat(self, "Ada kursi yang baru saja dipesan orang lain. Silakan pilih ulang.")
            self.muat()
            return
        self.shell.kursi_terpilih = sorted(self.dipilih, key=lambda x: (int(x[:-1]), x[-1]))
        self.shell.buka("bayar")
