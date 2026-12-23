"""Rute layanan, titik yang dilewati, dan pembuatan rute dari rekomendasi jalur."""

import customtkinter as ctk

from ui.pemilih_kota import PemilihKota
from ui.peta import PetaJaringan
from ui.tema import T
from ui.widget_dasar import (Dialog, Tabel, bening, chip, galat, isian, kartu, konfirmasi, tarik, teks,
                             toast, tombol)
from utils import format_durasi
from .umum import judul_halaman


class HalamanRute(ctk.CTkFrame):
    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell, self.ctx = shell, shell.ctx
        self.terpilih = None
        self._dibangun = False

    def muat(self, **_):
        if not self._dibangun:
            self._bangun()
            self._dibangun = True
        self.tampil()

    def _bangun(self):
        aksi = judul_halaman(self, "Rute", "Lintasan layanan bus dan kota yang dilewati")
        tombol(aksi, "+ Tambah rute", lambda: FormRute(self, self.ctx, self._baru), "aksen", 140, 40).pack(side="right")
        tombol(aksi, "Hapus", self._hapus, "bahaya_garis", 80, 40).pack(side="right", padx=8)
        isi = bening(self)
        isi.pack(fill="both", expand=True, padx=28, pady=(0, 18))
        isi.columnconfigure(1, weight=1)
        isi.rowconfigure(0, weight=1)
        self.tabel = Tabel(isi, [("Kode", 50), ("Rute", 195), ("Asal → tujuan", 175), ("Km", 50), ("Jadwal", 60)],
                           on_pilih=self.pilih, lebar_tetap=True)
        self.tabel.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        self.kanan = kartu(isi)
        self.kanan.grid(row=0, column=1, sticky="nsew")
        self.peta = PetaJaringan(self.kanan, self.ctx.master.jaringan, tinggi=300)
        self.peta.pack(fill="x", padx=14, pady=14)
        self.detail = tarik(self.kanan)
        self.detail.pack(fill="both", expand=True, padx=4, pady=(0, 8))

    def tampil(self):
        m = self.ctx.master
        data = []
        for r in m.daftar_rute.values():
            n = sum(1 for x in m.daftar_rutin.values() if x.rute is r and x.beroperasi)
            data.append((r.kode, (r.kode, r.nama, r.nama_arah, r.jarak_km, n)))
        self.tabel.isi(data)
        if self.terpilih in m.daftar_rute:
            self.pilih(self.terpilih)
        elif m.daftar_rute:
            self.pilih(next(iter(m.daftar_rute)))

    def pilih(self, kode):
        self.terpilih = kode
        self.tabel.pilih(kode)
        r = self.ctx.master.daftar_rute[kode]
        self.peta.tampilkan(r, asal=r.asal.nama, tujuan=r.tujuan.nama, titik_henti=r.nama_kota)
        for w in self.detail.winfo_children():
            w.destroy()
        teks(self.detail, r.nama, 17, True).pack(anchor="w", padx=14)
        teks(self.detail, f"{r.jarak_km} km · {format_durasi(r.durasi_menit)} · {len(r.daftar_kota)} kota pemberhentian",
             13, warna="redup").pack(anchor="w", padx=14, pady=(0, 8))
        for i, nama in enumerate(r.nama_kota):
            baris = bening(self.detail)
            baris.pack(fill="x", padx=14, pady=1)
            teks(baris, "●", 12, warna="primer", width=22).pack(side="left")
            teks(baris, nama, 13, True, width=120).pack(side="left")
            teks(baris, f"{r.jarak_ke(nama)} km", 12, warna="redup", width=70).pack(side="left")
            teks(baris, f"+{format_durasi(r.menit_tiba(nama))}" if i else "berangkat", 12, warna="redup").pack(side="left")
            if i < len(r.daftar_ruas):
                lewat = r.daftar_ruas[i].lewat_dari(r.daftar_kota[i])
                if lewat:
                    teks(self.detail, "   melewati " + ", ".join(lewat), 11, warna="redup", wraplength=420).pack(
                        anchor="w", padx=36)

    def _baru(self, rute):
        self.terpilih = rute.kode
        self.tampil()
        toast(self, "Rute tersimpan. Tambahkan jadwal agar dapat dipesan.")

    def _hapus(self):
        if not self.terpilih:
            return galat(self, "Pilih rute pada tabel terlebih dahulu.", "Belum ada pilihan")
        if not konfirmasi(self, f"Hapus rute {self.terpilih}?"):
            return
        try:
            self.ctx.master.hapus_rute(self.terpilih)
        except ValueError as e:
            return galat(self, str(e))
        self.terpilih = None
        toast(self, "Rute dihapus", "bahaya")
        self.tampil()


class FormRute(Dialog):
    """Cari jalur seperti aplikasi peta, lalu jadikan rute layanan."""

    def __init__(self, parent, ctx, setelah):
        super().__init__(parent, "Tambah rute", 1000, 640)
        self.ctx, self.setelah = ctx, setelah
        self.opsi, self.aktif = [], 0
        teks(self, "Tambah rute dari rekomendasi jalur", 22, True).pack(anchor="w", padx=24, pady=(18, 0))
        teks(self, "Pilih kota asal dan tujuan, sistem merekomendasikan jalur beserta kota yang dilewati.",
             13, warna="redup").pack(anchor="w", padx=24, pady=(0, 8))
        isi = bening(self)
        isi.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        isi.columnconfigure(1, weight=1)
        isi.rowconfigure(0, weight=1)
        kiri = bening(isi)
        kiri.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        kota = ctx.master.jaringan.nama_kota()
        self.asal = PemilihKota(kiri, kota, "Kota asal", lambda _n: self._cari(), width=330)
        self.asal.pack(pady=(0, 6))
        self.tujuan = PemilihKota(kiri, kota, "Kota tujuan", lambda _n: self._cari(), width=330)
        self.tujuan.pack(pady=(0, 8))
        self.daftar = bening(kiri)
        self.daftar.pack(fill="x")
        self.btn = tombol(kiri, "Simpan sebagai rute layanan", self._simpan, "primer", tinggi=42)
        self.btn.pack(fill="x", side="bottom")
        f, self.e_nama = isian(kiri, "Nama rute")
        f.pack(fill="x", side="bottom", pady=(0, 10))
        kanan = kartu(isi)
        kanan.grid(row=0, column=1, sticky="nsew")
        self.peta = PetaJaringan(kanan, ctx.master.jaringan, tinggi=420, on_klik_kota=self._klik)
        self.peta.pack(fill="both", expand=True, padx=12, pady=12)
        self.lewat = teks(kanan, "", 12, warna="redup", wraplength=560)
        self.lewat.pack(fill="x", padx=16, pady=(0, 12))
        self._cari()

    def _klik(self, nama):
        if self.asal.nilai is None or (self.asal.nilai and self.tujuan.nilai):
            self.asal.atur(nama)
            self.tujuan.atur(None)
        elif nama != self.asal.nilai:
            self.tujuan.atur(nama)
        self._cari()

    def _cari(self):
        for w in self.daftar.winfo_children():
            w.destroy()
        a, t = self.asal.nilai, self.tujuan.nilai
        if not a or not t or a == t:
            self.opsi = []
            self.peta.tampilkan(None, asal=a, tujuan=t)
            self.lewat.configure(text="Klik kota di peta atau pilih di atas.")
            return
        self.opsi = self.ctx.master.jaringan.rekomendasi(a, t)
        self.aktif = 0
        self._gambar()

    def _gambar(self):
        for w in self.daftar.winfo_children():
            w.destroy()
        for i, o in enumerate(self.opsi):
            on = i == self.aktif
            k = ctk.CTkFrame(self.daftar, corner_radius=10, border_width=2, width=330,
                             fg_color=T["primer_lembut"] if on else T["kartu"],
                             border_color=T["primer"] if on else T["garis"])
            k.pack(fill="x", pady=3)
            r = bening(k)
            r.pack(fill="x", padx=10, pady=(8, 0))
            chip(r, o.label, "solid" if on else "netral", 11, True).pack(side="left")
            teks(r, format_durasi(o.durasi_menit), 15, True).pack(side="left", padx=8)
            teks(k, f"{o.jarak_km} km · {o.jalur} · {o.via_ringkas}", 11, warna="redup", wraplength=300).pack(
                anchor="w", padx=12, pady=(0, 8))
            for w in [k, *k.winfo_children()]:
                w.bind("<Button-1>", lambda _e, n=i: self._pilih(n))
        o = self.opsi[self.aktif]
        self.peta.tampilkan(o, self.opsi, self.asal.nilai, self.tujuan.nilai)
        self.lewat.configure(text="Melewati: " + " → ".join(o.titik_lewat()))
        self.e_nama.delete(0, "end")
        self.e_nama.insert(0, f"{self.asal.nilai} - {self.tujuan.nilai} ({o.jalur.replace('Via ', '')})")

    def _pilih(self, i):
        self.aktif = i
        self._gambar()

    def _simpan(self):
        if not self.opsi:
            return galat(self, "Pilih kota asal dan tujuan terlebih dahulu.")
        try:
            rute = self.ctx.master.tambah_rute_dari_rencana(self.e_nama.get(), self.opsi[self.aktif])
        except ValueError as e:
            return galat(self, str(e))
        self.destroy()
        self.setelah(rute)
