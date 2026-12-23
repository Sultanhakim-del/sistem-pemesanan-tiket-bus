"""Armada & kursi: kelola bus tiap PO, kapasitas, dan tata letak kursi."""

import customtkinter as ctk

from models import JENIS_ARMADA, SEMUA_FASILITAS, SUSUNAN_TERSEDIA, TataLetakKursi
from ui.denah import DenahKursi
from ui.tema import T, font
from ui.widget_dasar import (Dialog, Tabel, bening, chip, galat, isian, kartu, konfirmasi, pemisah,
                             pilihan, tarik, teks, toast, tombol)
from .umum import judul_halaman

SEMUA = "Semua"


class HalamanArmada(ctk.CTkFrame):
    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell, self.ctx = shell, shell.ctx
        self.armada = None
        self._dibangun = False

    def muat(self, **_):
        if not self._dibangun:
            self._bangun()
            self._dibangun = True
        self.tampil_tabel()
        if self.armada is not None and self.armada.kode in self.ctx.master.daftar_armada:
            self.pilih(self.armada.kode)
        else:
            self.armada = None
            self._kosong()

    def _bangun(self):
        aksi = judul_halaman(self, "Armada & Kursi", "Atur unit bus, kapasitas, dan tata letak kursi sesuai jenis armada")
        tombol(aksi, "+ Tambah armada", lambda: FormArmada(self, self.ctx, self._baru), "aksen", 150, 40).pack(side="right")
        isi = bening(self)
        isi.pack(fill="both", expand=True, padx=28, pady=(0, 18))
        isi.columnconfigure(1, weight=1)
        isi.rowconfigure(0, weight=1)
        kiri = bening(isi)
        kiri.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        saring = bening(kiri)
        saring.pack(fill="x", pady=(0, 8))
        po = [SEMUA, *[p.nama for p in self.ctx.master.daftar_po.values()]]
        f, self.m_po = pilihan(saring, "PO", po, SEMUA, lambda _v: self.tampil_tabel(), 200)
        f.pack(side="left", padx=(0, 8))
        f, self.m_jenis = pilihan(saring, "Jenis", [SEMUA, *JENIS_ARMADA], SEMUA, lambda _v: self.tampil_tabel(), 130)
        f.pack(side="left")
        self.tabel = Tabel(kiri, [("Kode", 118), ("Jenis", 80), ("PO", 140), ("Kursi", 50), ("Status", 100)],
                           on_pilih=self.pilih, lebar_tetap=True)
        self.tabel.pack(fill="both", expand=True)
        self.editor = kartu(isi)
        self.editor.grid(row=0, column=1, sticky="nsew")

    def tampil_tabel(self):
        data = []
        for a in self.ctx.master.daftar_armada.values():
            po = self.ctx.master.daftar_po[a.kode_po]
            if self.m_po.get() not in (SEMUA, po.nama) or self.m_jenis.get() not in (SEMUA, a.jenis):
                continue
            data.append((a.kode, (a.kode, a.jenis, po.nama, a.kapasitas,
                                  ("chip", "Aktif", "primer") if a.aktif else ("chip", "Perawatan", "aksen"))))
        self.tabel.isi(data, "Tidak ada armada.")
        if self.armada:
            self.tabel.pilih(self.armada.kode)

    def _baru(self, armada):
        self.tampil_tabel()
        self.pilih(armada.kode)

    def _kosong(self):
        for w in self.editor.winfo_children():
            w.destroy()
        teks(self.editor, "Pilih armada di sebelah kiri", 16, True).pack(padx=24, pady=(40, 4), anchor="w")
        teks(self.editor, "Anda dapat mengubah nama, fasilitas, jumlah baris, susunan 2-2 / 2-1 / 1-1, dan "
                          "menonaktifkan kursi tertentu.", 13, warna="redup", wraplength=380).pack(padx=24, anchor="w")

    # ── Editor ───────────────────────────────────────────────────────
    def pilih(self, kode):
        self.armada = self.ctx.master.daftar_armada[kode]
        self.kerja = self.armada.tata_letak.salin()
        for w in self.editor.winfo_children():
            w.destroy()
        a = self.armada
        po = self.ctx.master.daftar_po[a.kode_po]
        g = tarik(self.editor)
        g.pack(fill="both", expand=True, padx=2, pady=2)
        k = bening(g)
        k.pack(fill="x", padx=18, pady=(14, 0))
        teks(k, a.kode, 20, True).pack(side="left")
        chip(k, a.jenis, "aksen", 12, True).pack(side="left", padx=8)
        teks(k, po.nama, 13, warna="redup").pack(side="left")
        teks(g, a.deskripsi, 12, warna="redup", wraplength=380).pack(anchor="w", padx=18, pady=(2, 8))

        baris = bening(g)
        baris.pack(fill="x", padx=18)
        baris.columnconfigure((0, 1), weight=1, uniform="a")
        f, self.e_nama = isian(baris, "Nama armada", a.nama)
        f.grid(row=0, column=0, padx=(0, 6), sticky="ew")
        f, self.e_plat = isian(baris, "Nomor polisi", a.plat)
        f.grid(row=0, column=1, padx=(6, 0), sticky="ew")
        f, self.m_status = pilihan(g, "Status", ["AKTIF", "PERAWATAN"], a.status)
        f.pack(fill="x", padx=18, pady=(8, 0))

        teks(g, "Fasilitas", 13, True).pack(anchor="w", padx=18, pady=(12, 2))
        fas = bening(g)
        fas.pack(fill="x", padx=18)
        self.var_fas = {}
        for i, nama in enumerate(SEMUA_FASILITAS):
            v = ctk.BooleanVar(value=nama in a.fasilitas)
            ctk.CTkCheckBox(fas, text=nama, variable=v, checkbox_width=18, checkbox_height=18, font=font(12),
                            fg_color=T["primer"], hover_color=T["primer_h"], border_color=T["garis"],
                            text_color=T["teks"]).grid(
                row=i // 3, column=i % 3, sticky="w", padx=(0, 14), pady=3)
            self.var_fas[nama] = v

        pemisah(g).pack(fill="x", padx=18, pady=12)
        teks(g, "Tata letak kursi", 15, True).pack(anchor="w", padx=18)
        ctl = bening(g)
        ctl.pack(fill="x", padx=18, pady=6)
        f, self.m_susunan = pilihan(ctl, "Susunan", list(SUSUNAN_TERSEDIA), self.kerja.susunan, self._ubah_susunan, 110)
        f.pack(side="left")
        b = bening(ctl)
        b.pack(side="left", padx=18)
        teks(b, "Jumlah baris", 12, warna="redup").pack(anchor="w", pady=(0, 3))
        r = bening(b)
        r.pack()
        tombol(r, "−", lambda: self._baris(-1), "garis", 36, 38, 16).pack(side="left")
        self.lbl_baris = teks(r, "", 15, True, width=40, anchor="center")
        self.lbl_baris.pack(side="left")
        tombol(r, "+", lambda: self._baris(1), "garis", 36, 38, 16).pack(side="left")
        tombol(ctl, "Layout bawaan", self._bawaan, "teks", 120, 36, 12).pack(side="right", pady=(18, 0))
        self.lbl_kapasitas = teks(g, "", 13, True, "primer")
        self.lbl_kapasitas.pack(anchor="w", padx=18)
        teks(g, "Klik kursi untuk menonaktifkan (mis. area toilet) atau mengaktifkannya kembali.", 12,
             warna="redup", wraplength=360).pack(anchor="w", padx=18, pady=(2, 6))
        self.denah = DenahKursi(g, self.kerja, "edit", on_klik=self._klik_kursi)
        self.denah.pack(pady=6)

        bawah = bening(g)
        bawah.pack(fill="x", padx=18, pady=(8, 18))
        tombol(bawah, "Simpan perubahan", self._simpan, "primer", 170, 42).pack(side="left")
        tombol(bawah, "Hapus armada", self._hapus, "bahaya_garis", 140, 42).pack(side="right")
        self._segarkan_denah()

    def _segarkan_denah(self):
        self.denah.atur(self.kerja)
        self.lbl_baris.configure(text=str(self.kerja.jumlah_baris))
        beda = self.kerja.kapasitas - self.armada.kapasitas
        tambah = f" ({beda:+d} dari semula)" if beda else ""
        self.lbl_kapasitas.configure(text=f"Kapasitas: {self.kerja.kapasitas} kursi{tambah}")

    def _ubah_susunan(self, nilai):
        self.kerja.ubah_susunan(nilai)
        self._segarkan_denah()

    def _baris(self, d):
        try:
            self.kerja.atur_baris(self.kerja.jumlah_baris + d)
        except ValueError as e:
            return galat(self, str(e))
        self._segarkan_denah()

    def _bawaan(self):
        self.kerja = TataLetakKursi(self.armada.BARIS_DEFAULT, self.armada.SUSUNAN_DEFAULT)
        self.m_susunan.set(self.kerja.susunan)
        self.denah.atur(self.kerja)
        self._segarkan_denah()

    def _klik_kursi(self, label):
        try:
            self.kerja.balik(label)
        except ValueError as e:
            return galat(self, str(e))
        self._segarkan_denah()

    def _simpan(self):
        m, a = self.ctx.master, self.armada
        try:
            if self.kerja.ke_dict() != a.tata_letak.ke_dict():
                m.ubah_tata_letak(a.kode, self.kerja.salin())
            m.ubah_armada(a.kode, nama=self.e_nama.get(), plat=self.e_plat.get(),
                          status=self.m_status.get(),
                          fasilitas=[n for n, v in self.var_fas.items() if v.get()])
        except ValueError as e:
            return galat(self, str(e))
        toast(self, "Armada disimpan")
        self.tampil_tabel()
        self.pilih(a.kode)

    def _hapus(self):
        if not konfirmasi(self, f"Hapus armada {self.armada.kode}?"):
            return
        try:
            self.ctx.master.hapus_armada(self.armada.kode)
        except ValueError as e:
            return galat(self, str(e))
        self.armada = None
        toast(self, "Armada dihapus", "bahaya")
        self.tampil_tabel()
        self._kosong()


class FormArmada(Dialog):
    def __init__(self, parent, ctx, setelah):
        super().__init__(parent, "Tambah armada", 480, 520)
        self.ctx, self.setelah = ctx, setelah
        teks(self, "Tambah armada", 22, True).pack(anchor="w", padx=24, pady=(20, 8))
        isi = bening(self)
        isi.pack(fill="x", padx=24)
        self.po = {p.nama: p for p in ctx.master.daftar_po.values()}
        f, self.m_po = pilihan(isi, "PO pemilik", list(self.po))
        f.pack(fill="x", pady=4)
        f, self.m_jenis = pilihan(isi, "Jenis armada", list(JENIS_ARMADA), None, self._info)
        f.pack(fill="x", pady=4)
        f, self.e_plat = isian(isi, "Nomor polisi", placeholder="mis. B 1234 XY")
        f.pack(fill="x", pady=4)
        f, self.e_nama = isian(isi, "Nama armada (opsional)")
        f.pack(fill="x", pady=4)
        self.lbl = teks(self, "", 12, warna="redup", wraplength=420)
        self.lbl.pack(anchor="w", padx=24, pady=6)
        self._info(self.m_jenis.get())
        baris = bening(self)
        baris.pack(side="bottom", fill="x", padx=24, pady=18)
        tombol(baris, "Batal", self.destroy, "garis", 90, 40).pack(side="right")
        tombol(baris, "Tambah", self._simpan, "primer", 110, 40).pack(side="right", padx=8)

    def _info(self, jenis):
        k = JENIS_ARMADA[jenis]
        self.lbl.configure(text=f"{k('X', 'X', 'X').deskripsi} Bawaan: {k.BARIS_DEFAULT} baris, susunan "
                                f"{k.SUSUNAN_DEFAULT}. Dapat diubah setelah ditambahkan.")

    def _simpan(self):
        try:
            a = self.ctx.master.tambah_armada(self.po[self.m_po.get()].kode, self.m_jenis.get(),
                                              self.e_plat.get(), self.e_nama.get())
        except ValueError as e:
            return galat(self, str(e))
        self.destroy()
        self.setelah(a)
