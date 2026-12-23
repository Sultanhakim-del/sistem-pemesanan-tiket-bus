"""Dashboard admin: ringkasan operasional. Tidak menampilkan data keuangan."""

import customtkinter as ctk

from ui.grafik import BatangHarian, Donat
from ui.tema import T
from ui.widget_dasar import bening, chip, kartu, kartu_stat, pemisah, tarik, teks
from utils import format_jam, format_tanggal, format_tanggal_pendek


class HalamanDashboard(ctk.CTkFrame):
    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell, self.ctx = shell, shell.ctx
        self.gulir = tarik(self)
        self.gulir.pack(fill="both", expand=True)

    def muat(self, **_):
        for w in self.gulir.winfo_children():
            w.destroy()
        st = self.ctx.statistik
        s = st.ringkasan()
        hari_ini = self.ctx.jadwal.sekarang().date()

        kepala = bening(self.gulir)
        kepala.pack(fill="x", padx=28, pady=(22, 12))
        teks(kepala, "Dashboard", 26, True).pack(anchor="w")
        teks(kepala, f"{format_tanggal(hari_ini, True)} · ringkasan operasional agen", 13, warna="redup").pack(anchor="w")

        baris = bening(self.gulir)
        baris.pack(fill="x", padx=28)
        isi = [("Pemesanan", s["pemesanan"], f"{s['pemesanan_aktif']} aktif · {s['pemesanan_selesai']} selesai"),
               ("Pelanggan", s["pelanggan"], "terdaftar"),
               ("PO mitra", s["po_mitra"], f"dari {s['po_total']} terdaftar"),
               ("Armada", s["armada"], f"{s['armada_aktif']} aktif · {s['armada_perawatan']} perawatan"),
               ("Rute", s["rute"], f"{len(self.ctx.master.jaringan.daftar_kota)} kota terhubung"),
               ("Jadwal aktif", s["jadwal_aktif"], f"{s['keberangkatan_hari_ini']} berangkat hari ini")]
        baris.columnconfigure(tuple(range(6)), weight=1, uniform="stat")
        for i, (judul, nilai, ket) in enumerate(isi):
            kartu_stat(baris, judul, nilai, ket, "primer").grid(row=0, column=i, padx=4, sticky="nsew")

        tengah = bening(self.gulir)
        tengah.pack(fill="x", padx=28, pady=12)
        tengah.columnconfigure((0, 1), weight=1, uniform="t")
        tengah.columnconfigure(2, weight=2, uniform="t")

        # status pemesanan
        k1 = kartu(tengah)
        k1.grid(row=0, column=0, padx=4, sticky="nsew")
        teks(k1, "Status pemesanan", 15, True).pack(anchor="w", padx=18, pady=(16, 8))
        status = st.status_pemesanan()
        data = [("Terkonfirmasi", status["AKTIF"], "primer"), ("Selesai", status["SELESAI"], "redup"),
                ("Dibatalkan", status["DIBATALKAN"], "bahaya")]
        Donat(k1, data, 150).pack(pady=2)
        for label, nilai, w in data:
            r = bening(k1)
            r.pack(fill="x", padx=22, pady=2)
            ctk.CTkFrame(r, width=12, height=12, corner_radius=6, fg_color=T[w]).pack(side="left")
            teks(r, label, 13).pack(side="left", padx=8)
            teks(r, str(nilai), 13, True).pack(side="right")
        teks(k1, " ", 6).pack(pady=4)

        # jumlah pemesanan per hari
        k2 = kartu(tengah)
        k2.grid(row=0, column=1, padx=4, sticky="nsew")
        teks(k2, "Pemesanan 7 hari terakhir", 15, True).pack(anchor="w", padx=18, pady=(16, 0))
        teks(k2, "jumlah pemesanan dibuat per hari", 12, warna="redup").pack(anchor="w", padx=18)
        data7 = [(format_tanggal_pendek(t).split(",")[0], n) for t, n in st.pemesanan_per_hari(7)]
        BatangHarian(k2, data7, tinggi=190).pack(fill="both", expand=True, padx=10, pady=10)

        # keberangkatan hari ini
        k3 = kartu(tengah)
        k3.grid(row=0, column=2, padx=4, sticky="nsew")
        teks(k3, "Keberangkatan berikutnya hari ini", 15, True).pack(anchor="w", padx=18, pady=(16, 0))
        terisi, total = st.keterisian(hari_ini)
        teks(k3, f"{s['keberangkatan_hari_ini']} keberangkatan · {terisi} dari {total} kursi terisi", 12,
             warna="redup").pack(anchor="w", padx=18, pady=(0, 6))
        sekarang = self.ctx.jadwal.sekarang()
        akan = [j for j in st.keberangkatan(hari_ini) if j.waktu_berangkat > sekarang][:6]
        if not akan:
            teks(k3, "Tidak ada keberangkatan lagi hari ini.", 13, warna="redup").pack(padx=18, pady=20)
        for j in akan:
            r = bening(k3)
            r.pack(fill="x", padx=18, pady=3)
            teks(r, format_jam(j.waktu_berangkat), 14, True, width=52).pack(side="left")
            teks(r, j.rute, 13, width=190).pack(side="left")
            teks(r, j.po.nama, 12, warna="redup", width=140).pack(side="left")
            bar = ctk.CTkProgressBar(r, width=90, height=8, progress_color=T["primer"], fg_color=T["garis"])
            bar.set(j.jumlah_terisi / max(1, j.kapasitas))
            bar.pack(side="right")
            teks(r, f"{j.jumlah_terisi}/{j.kapasitas}", 12, warna="redup", width=44, anchor="e").pack(side="right", padx=6)
        teks(k3, " ", 6).pack(pady=4)

        bawah = bening(self.gulir)
        bawah.pack(fill="x", padx=28, pady=(0, 24))
        bawah.columnconfigure(0, weight=1, uniform="b")
        bawah.columnconfigure(1, weight=1, uniform="b")

        k4 = kartu(bawah)
        k4.grid(row=0, column=0, padx=4, sticky="nsew")
        teks(k4, "Pemesanan terbaru", 15, True).pack(anchor="w", padx=18, pady=(16, 6))
        terbaru = st.pemesanan_terbaru(6)
        if not terbaru:
            teks(k4, "Belum ada pemesanan.", 13, warna="redup").pack(padx=18, pady=16)
        for b in terbaru:
            r = bening(k4)
            r.pack(fill="x", padx=18, pady=4)
            teks(r, b.kode_booking, 13, True, width=70).pack(side="left")
            kolom = bening(r)
            kolom.pack(side="left", fill="x", expand=True)
            teks(kolom, f"{b.pelanggan.nama if b.pelanggan else '-'}", 13).pack(anchor="w")
            teks(kolom, f"{b.kota_naik} → {b.kota_turun} · {len(b.item_pemesanan)} kursi", 11, warna="redup").pack(anchor="w")
            label, gaya = {"AKTIF": ("Terkonfirmasi", "primer"), "SELESAI": ("Selesai", "netral"),
                           "DIBATALKAN": ("Dibatalkan", "bahaya")}[b.status_tampil(sekarang)]
            chip(r, label, gaya, 11, True).pack(side="right")
        teks(k4, " ", 6).pack(pady=4)

        k5 = kartu(bawah)
        k5.grid(row=0, column=1, padx=4, sticky="nsew")
        teks(k5, "Mitra PO", 15, True).pack(anchor="w", padx=18, pady=(16, 6))
        kepala = bening(k5)
        kepala.pack(fill="x", padx=18)
        for judul, lebar in (("PO", 170), ("Armada", 70), ("Jadwal", 70), ("Pesanan", 70)):
            teks(kepala, judul, 11, True, "redup", width=lebar).pack(side="left")
        pemisah(k5).pack(fill="x", padx=18, pady=4)
        for d in st.per_po():
            r = bening(k5)
            r.pack(fill="x", padx=18, pady=3)
            teks(r, d["po"].nama, 13, True, width=170).pack(side="left")
            for v in (d["armada"], d["jadwal"], d["pemesanan"]):
                teks(r, str(v), 13, width=70).pack(side="left")
            if not d["po"].aktif:
                chip(r, "Nonaktif", "bahaya", 10).pack(side="left")
        teks(k5, " ", 6).pack(pady=4)
