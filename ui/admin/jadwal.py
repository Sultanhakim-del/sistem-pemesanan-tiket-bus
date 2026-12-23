"""Jadwal untuk admin: kalender keberangkatan dan pola jadwal rutin."""

from datetime import date

import customtkinter as ctk

from ui.denah import DenahKursi
from ui.kalender import KalenderBulan
from ui.tema import T, font
from ui.widget_dasar import (Dialog, TabPilihan, Tabel, bening, chip, galat, kartu, konfirmasi,
                             pemisah, pilihan, tarik, teks, toast, tombol, isian)
from utils import NAMA_HARI_SINGKAT, format_durasi, format_hari_operasi, format_jam, format_rupiah, format_tanggal
from .umum import judul_halaman

SEMUA = "Semua"


class HalamanJadwal(ctk.CTkFrame):
    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell, self.ctx = shell, shell.ctx
        self.tanggal: date | None = None
        self._cache: dict[tuple[int, int], dict] = {}
        self._dibangun = False

    def muat(self, **_):
        if not self._dibangun:
            self._bangun()
            self._dibangun = True
        if self.tanggal is None:
            self.tanggal = self.ctx.jadwal.sekarang().date()
        self._cache.clear()
        self._tampilkan(self.tab.get())

    def _bangun(self):
        aksi = judul_halaman(self, "Jadwal & Kalender",
                             "Klik tanggal untuk melihat arah dan keberangkatan yang tersedia")
        tombol(aksi, "+ Tambah jadwal", self.tambah, "aksen", 150, 40).pack(side="right")
        self.tab = TabPilihan(aksi, ["Kalender", "Pola jadwal"], self._tampilkan)
        self.tab.pack(side="right", padx=10)
        self.isi = bening(self)
        self.isi.pack(fill="both", expand=True, padx=28, pady=(0, 18))

    def _tampilkan(self, nama):
        for w in self.isi.winfo_children():
            w.destroy()
        (self._kalender if nama == "Kalender" else self._pola)()

    # ── Kalender ─────────────────────────────────────────────────────
    def _jumlah(self, tahun, bulan):
        if (tahun, bulan) not in self._cache:
            data = self.ctx.jadwal.jumlah_per_tanggal(tahun, bulan)
            nilai = [v for v in data.values() if v] or [0]
            self._cache[(tahun, bulan)] = {"data": data, "maks": max(nilai), "min": min(nilai)}
        return self._cache[(tahun, bulan)]

    def _penanda(self, tgl):
        c = self._jumlah(tgl.year, tgl.month)
        n = c["data"].get(tgl, 0)
        if n == 0:
            return "kosong", 0
        rentang = c["maks"] - c["min"]
        rasio = 0.5 if rentang == 0 else (n - c["min"]) / rentang
        return f"{n} jadwal", 3 if rasio >= 0.7 else 2 if rasio >= 0.3 else 1

    def _kalender(self):
        self.isi.columnconfigure(1, weight=1)
        self.isi.rowconfigure(0, weight=1)
        kiri = kartu(self.isi)
        kiri.grid(row=0, column=0, sticky="n", padx=(0, 14))
        self.kal = KalenderBulan(kiri, self.tanggal, penanda=self._penanda, command=self._pilih,
                                 terpilih=self.tanggal, sel_lebar=66, sel_tinggi=54)
        self.kal.pack(padx=16, pady=(16, 8))
        teks(kiri, "Warna makin hijau = keberangkatan makin banyak.\nKlik tanggal untuk melihat arah yang tersedia.",
             12, warna="redup").pack(anchor="w", padx=20, pady=(0, 16))
        self.panel = kartu(self.isi)
        self.panel.grid(row=0, column=1, sticky="nsew")
        self.f_arah, self.f_po = SEMUA, SEMUA
        self._render_hari()

    def _pilih(self, tgl):
        self.tanggal = tgl
        self.f_arah, self.f_po = SEMUA, SEMUA
        self._render_hari()

    def _render_hari(self):
        for w in self.panel.winfo_children():
            w.destroy()
        kelompok = self.ctx.jadwal.arah_pada(self.tanggal)
        total = sum(len(v) for v in kelompok.values())
        teks(self.panel, format_tanggal(self.tanggal, True), 20, True).pack(anchor="w", padx=20, pady=(16, 0))
        teks(self.panel, f"{total} keberangkatan pada {len(kelompok)} arah" if total else
             "Belum ada keberangkatan pada tanggal ini.", 13, warna="redup").pack(anchor="w", padx=20)
        if not total:
            tombol(self.panel, "+ Tambah jadwal", self.tambah, "primer", 150, 38).pack(anchor="w", padx=20, pady=14)
            return
        po_semua = sorted({j.po.nama for v in kelompok.values() for j in v})
        saring = bening(self.panel)
        saring.pack(fill="x", padx=20, pady=(10, 4))
        f, m = pilihan(saring, "Arah", [SEMUA, *kelompok], self.f_arah, self._ubah_arah, 230)
        f.pack(side="left", padx=(0, 10))
        f, m = pilihan(saring, "PO", [SEMUA, *po_semua], self.f_po, self._ubah_po, 190)
        f.pack(side="left")
        gulir = tarik(self.panel)
        gulir.pack(fill="both", expand=True, padx=8, pady=(4, 8))
        for arah, daftar in kelompok.items():
            if self.f_arah not in (SEMUA, arah):
                continue
            tampil = [j for j in daftar if self.f_po in (SEMUA, j.po.nama)]
            if not tampil:
                continue
            kepala = bening(gulir)
            kepala.pack(fill="x", padx=10, pady=(12, 2))
            teks(kepala, arah, 15, True).pack(side="left")
            chip(kepala, f"{len(tampil)} keberangkatan", "primer", 11, True).pack(side="left", padx=8)
            pemisah(gulir).pack(fill="x", padx=10, pady=2)
            for j in tampil:
                self._baris(gulir, j)

    def _ubah_arah(self, nilai):
        self.f_arah = nilai
        self._render_hari()

    def _ubah_po(self, nilai):
        self.f_po = nilai
        self._render_hari()

    def _baris(self, parent, j):
        r = bening(parent)
        r.pack(fill="x", padx=10, pady=3)
        teks(r, format_jam(j.waktu_berangkat), 15, True, width=58).pack(side="left")
        teks(r, j.po.nama, 13, width=136).pack(side="left")
        chip(r, j.kelas, "aksen", 11, True).pack(side="left", padx=(0, 8))
        tombol(r, "Kursi", lambda x=j: self.rincian(x), "garis", 64, 28, 11).pack(side="right")
        bar = ctk.CTkProgressBar(r, width=90, height=8, progress_color=T["primer"], fg_color=T["garis"])
        bar.set(j.jumlah_terisi / max(1, j.kapasitas))
        bar.pack(side="right", padx=10)
        teks(r, f"{j.jumlah_terisi}/{j.kapasitas}", 12, warna="redup", width=50, anchor="e").pack(side="right")

    def rincian(self, j):
        dlg = Dialog(self, "Rincian keberangkatan", 760, 680)
        teks(dlg, f"{j.rute} · {format_jam(j.waktu_berangkat)}", 20, True).pack(anchor="w", padx=22, pady=(18, 0))
        teks(dlg, f"{j.po.nama} · {j.armada.nama} · {j.armada.plat} · {format_tanggal(j.tanggal)}", 12,
             warna="redup").pack(anchor="w", padx=22)
        badan = bening(dlg)
        badan.pack(fill="both", expand=True, padx=16, pady=10)
        badan.columnconfigure(1, weight=1)
        badan.rowconfigure(0, weight=1)
        kiri = kartu(badan)
        kiri.grid(row=0, column=0, sticky="ns", padx=(0, 10))
        g = tarik(kiri)
        g.pack(fill="both", expand=True, padx=2, pady=2)
        DenahKursi(g, j.armada.tata_letak, "pilih",
                   terisi=lambda l: bool(j.tiket_kursi(l) and j.tiket_kursi(l).penumpang)).pack(padx=6, pady=6)
        kanan = kartu(badan)
        kanan.grid(row=0, column=1, sticky="nsew")
        teks(kanan, f"Penumpang ({j.jumlah_terisi} dari {j.kapasitas} kursi)", 14, True).pack(anchor="w", padx=16, pady=(14, 4))
        g = tarik(kanan)
        g.pack(fill="both", expand=True, padx=6, pady=(0, 8))
        ada = False
        for b in self.ctx.pemesanan.daftar_pemesanan:
            if b.jadwal is j and b.status == "AKTIF":
                for i in b.item_pemesanan:
                    ada = True
                    r = bening(g)
                    r.pack(fill="x", pady=3, padx=6)
                    chip(r, i.nomor_kursi, "aksen", 11, True).pack(side="left")
                    k = bening(r)
                    k.pack(side="left", padx=8)
                    teks(k, i.nama_penumpang, 13, True).pack(anchor="w")
                    teks(k, f"{b.kode_booking} · {b.kota_naik} → {b.kota_turun}", 11, warna="redup").pack(anchor="w")
        if not ada:
            teks(g, "Belum ada penumpang.", 13, warna="redup").pack(pady=20)
        tombol(dlg, "Tutup", dlg.destroy, "garis", 90, 36).pack(pady=(0, 14))

    # ── Pola jadwal ──────────────────────────────────────────────────
    def _pola(self):
        bar = bening(self.isi)
        bar.pack(fill="x", pady=(0, 8))
        tombol(bar, "Ubah", self._ubah, "garis", 80, 36).pack(side="left")
        self.btn_status = tombol(bar, "Nonaktifkan / aktifkan", self._status, "garis", 190, 36)
        self.btn_status.pack(side="left", padx=8)
        teks(bar, "Pilih satu baris lebih dahulu.", 12, warna="redup").pack(side="left", padx=8)
        self.tabel = Tabel(self.isi, [("Kode", 70), ("Arah", 215), ("Jam", 60), ("PO", 150),
                                      ("Armada", 120), ("Hari", 140), ("Status", 100)])
        self.tabel.pack(fill="both", expand=True)
        self.terpilih = None
        self.tabel.on_pilih = lambda k: setattr(self, "terpilih", k)
        self._isi_pola()

    def _isi_pola(self):
        data = []
        for r in sorted(self.ctx.master.daftar_rutin.values(), key=lambda x: (x.nama_arah, x.jam)):
            status = ("chip", "Aktif", "primer") if r.beroperasi else ("chip", "Nonaktif", "bahaya")
            data.append((r.kode, (r.kode, r.nama_arah, r.jam, r.po.nama,
                                  f"{r.armada.kode[-6:]} · {r.armada.jenis}", format_hari_operasi(r.hari), status)))
        self.tabel.isi(data)

    def _ubah(self):
        if not self.terpilih:
            return galat(self, "Pilih jadwal pada tabel terlebih dahulu.", "Belum ada pilihan")
        FormJadwal(self, self.ctx, self.ctx.master.daftar_rutin[self.terpilih], self._selesai)

    def _status(self):
        if not self.terpilih:
            return galat(self, "Pilih jadwal pada tabel terlebih dahulu.", "Belum ada pilihan")
        r = self.ctx.master.daftar_rutin[self.terpilih]
        if r.aktif and self.ctx.pemesanan.rutin_punya_pemesanan(r.kode):
            if not konfirmasi(self, "Jadwal ini masih punya pemesanan aktif. Menonaktifkan hanya menghentikan "
                                    "keberangkatan baru; pemesanan yang ada tetap berlaku. Lanjutkan?"):
                return
        try:
            self.ctx.master.atur_status_rutin(r.kode, not r.aktif)
        except ValueError as e:
            return galat(self, str(e))
        self._selesai("Status jadwal diperbarui")

    def tambah(self):
        FormJadwal(self, self.ctx, None, self._selesai)

    def _selesai(self, pesan="Jadwal disimpan"):
        toast(self, pesan)
        self._cache.clear()
        self.muat()


class FormJadwal(Dialog):
    """Form tambah/ubah jadwal rutin."""

    def __init__(self, parent, ctx, rutin, setelah):
        super().__init__(parent, "Ubah jadwal" if rutin else "Tambah jadwal", 540, 700)
        self.ctx, self.rutin, self.setelah = ctx, rutin, setelah
        m = ctx.master
        teks(self, "Ubah jadwal" if rutin else "Tambah jadwal", 22, True).pack(anchor="w", padx=24, pady=(20, 2))
        teks(self, "Jadwal rutin dibuat otomatis tiap hari operasi pada kalender.", 12, warna="redup").pack(anchor="w", padx=24)
        isi = bening(self)
        isi.pack(fill="x", padx=24, pady=10)

        self.peta_rute = {f"{r.kode} · {r.nama}": r for r in m.daftar_rute.values()}
        awal_rute = f"{rutin.rute.kode} · {rutin.rute.nama}" if rutin else next(iter(self.peta_rute))
        f, self.m_rute = pilihan(isi, "Rute", list(self.peta_rute), awal_rute, self._ubah_rute)
        f.pack(fill="x", pady=4)
        f, self.m_arah = pilihan(isi, "Arah perjalanan", ["-"], None)
        f.pack(fill="x", pady=4)
        self.peta_po = {f"{p.kode} · {p.nama}": p for p in m.daftar_po.values() if p.aktif or (rutin and rutin.po is p)}
        awal_po = f"{rutin.po.kode} · {rutin.po.nama}" if rutin else next(iter(self.peta_po))
        f, self.m_po = pilihan(isi, "PO", list(self.peta_po), awal_po, self._ubah_po)
        f.pack(fill="x", pady=4)
        f, self.m_armada = pilihan(isi, "Armada", ["-"], None)
        f.pack(fill="x", pady=4)
        f, self.e_jam = isian(isi, "Jam berangkat (HH:MM)", rutin.jam if rutin else "08:00")
        f.pack(fill="x", pady=4)

        teks(isi, "Hari operasi", 12, warna="redup").pack(anchor="w", pady=(8, 2))
        hari = bening(isi)
        hari.pack(fill="x")
        self.var_hari = []
        for i, nama in enumerate(NAMA_HARI_SINGKAT):
            v = ctk.BooleanVar(value=(i in rutin.hari) if rutin else True)
            ctk.CTkCheckBox(hari, text=nama, variable=v, width=60, checkbox_width=18, checkbox_height=18,
                            font=font(12), fg_color=T["primer"], hover_color=T["primer_h"], border_color=T["garis"],
                            text_color=T["teks"]).pack(side="left", padx=(0, 6))
            self.var_hari.append(v)
        self.info = teks(self, "", 12, warna="redup", wraplength=480)
        self.info.pack(anchor="w", padx=24, pady=(6, 0))
        if rutin:
            for mm in (self.m_rute, self.m_arah, self.m_po):
                mm.configure(state="disabled")
        self._ubah_rute(awal_rute)
        self._ubah_po(awal_po)
        if rutin:
            self.m_arah.set(self._label_arah(rutin.rute, rutin.berbalik))
            self._pilih_armada(rutin.armada)
        baris = bening(self)
        baris.pack(side="bottom", fill="x", padx=24, pady=18)
        tombol(baris, "Batal", self.destroy, "garis", 90, 40).pack(side="right")
        tombol(baris, "Simpan", self._simpan, "primer", 110, 40).pack(side="right", padx=8)

    @staticmethod
    def _label_arah(rute, balik):
        return ("Pulang: " + rute.berbalik().nama_arah) if balik else ("Pergi: " + rute.nama_arah)

    def _ubah_rute(self, nama):
        r = self.peta_rute[nama]
        pilihan_arah = [self._label_arah(r, False), self._label_arah(r, True)]
        self.m_arah.configure(values=pilihan_arah)
        if not self.rutin:
            self.m_arah.set(pilihan_arah[0])
        self.info.configure(text=f"Jarak {r.jarak_km} km · durasi {format_durasi(r.durasi_menit)} · "
                                 f"melewati {', '.join(r.via) or 'tanpa kota perantara'}")

    def _ubah_po(self, nama):
        po = self.peta_po[nama]
        self.peta_armada = {f"{a.kode} · {a.jenis} · {a.plat} · {a.kapasitas} kursi": a
                            for a in po.daftar_armada if a.aktif or (self.rutin and self.rutin.armada is a)}
        nilai = list(self.peta_armada) or ["(tidak ada armada aktif)"]
        self.m_armada.configure(values=nilai)
        self.m_armada.set(nilai[0])

    def _pilih_armada(self, armada):
        for k, a in self.peta_armada.items():
            if a is armada:
                self.m_armada.set(k)

    def _simpan(self):
        hari = {i for i, v in enumerate(self.var_hari) if v.get()}
        armada = self.peta_armada.get(self.m_armada.get())
        if armada is None:
            return galat(self, "PO ini belum memiliki armada aktif.")
        m = self.ctx.master
        try:
            if self.rutin:
                m.ubah_rutin(self.rutin.kode, jam=self.e_jam.get(), hari=hari, kode_armada=armada.kode)
            else:
                rute = self.peta_rute[self.m_rute.get()]
                po = self.peta_po[self.m_po.get()]
                m.tambah_rutin(rute.kode, self.m_arah.get().startswith("Pulang"), po.kode,
                               armada.kode, self.e_jam.get(), hari)
        except ValueError as e:
            return galat(self, str(e))
        self.destroy()
        self.setelah()
