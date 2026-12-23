"""Pengelolaan PO mitra."""

import customtkinter as ctk

from ui.widget_dasar import Dialog, Tabel, bening, galat, isian, teks, toast, tombol
from .umum import judul_halaman


class HalamanMitra(ctk.CTkFrame):
    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell, self.ctx = shell, shell.ctx
        self.terpilih = None
        self._dibangun = False

    def muat(self, **_):
        if not self._dibangun:
            aksi = judul_halaman(self, "Mitra PO", "Perusahaan otobus yang bekerja sama dengan agen")
            tombol(aksi, "+ Tambah PO", lambda: FormPO(self, self.ctx, None, self._selesai), "aksen", 130, 40).pack(side="right")
            bar = bening(self)
            bar.pack(fill="x", padx=28, pady=(0, 8))
            tombol(bar, "Ubah", self._ubah, "garis", 80, 36).pack(side="left")
            tombol(bar, "Aktifkan / nonaktifkan kerja sama", self._status, "garis", 250, 36).pack(side="left", padx=8)
            self.tabel = Tabel(self, [("Kode", 60), ("Nama PO", 190), ("Kota basis", 110), ("Kontak", 110),
                                      ("Tarif", 60), ("Rating", 60), ("Armada", 70), ("Jadwal", 70), ("Status", 100)],
                               on_pilih=lambda k: setattr(self, "terpilih", k))
            self.tabel.pack(fill="both", expand=True, padx=28, pady=(0, 18))
            self._dibangun = True
        self.tampil()

    def tampil(self):
        data = []
        for p in self.ctx.master.daftar_po.values():
            jadwal = sum(1 for r in self.ctx.master.daftar_rutin.values() if r.po is p and r.beroperasi)
            data.append((p.kode, (p.kode, p.nama, p.kota_basis, p.kontak, f"{p.faktor_tarif}%", f"{p.rating:.1f}",
                                  len(p.daftar_armada), jadwal,
                                  ("chip", "Aktif", "primer") if p.aktif else ("chip", "Nonaktif", "bahaya"))))
        self.tabel.isi(data)

    def _ubah(self):
        if not self.terpilih:
            return galat(self, "Pilih PO pada tabel terlebih dahulu.", "Belum ada pilihan")
        FormPO(self, self.ctx, self.ctx.master.daftar_po[self.terpilih], self._selesai)

    def _status(self):
        if not self.terpilih:
            return galat(self, "Pilih PO pada tabel terlebih dahulu.", "Belum ada pilihan")
        po = self.ctx.master.daftar_po[self.terpilih]
        self.ctx.master.atur_status_po(po.kode, not po.aktif)
        self._selesai("Status kerja sama diperbarui")

    def _selesai(self, pesan="PO disimpan"):
        toast(self, pesan)
        self.tampil()


class FormPO(Dialog):
    def __init__(self, parent, ctx, po, setelah):
        super().__init__(parent, "Ubah PO" if po else "Tambah PO", 480, 560)
        self.ctx, self.po, self.setelah = ctx, po, setelah
        teks(self, "Ubah PO" if po else "Tambah PO mitra", 22, True).pack(anchor="w", padx=24, pady=(20, 8))
        isi = bening(self)
        isi.pack(fill="x", padx=24)
        f, self.e_nama = isian(isi, "Nama PO", po.nama if po else "")
        f.pack(fill="x", pady=4)
        f, self.e_basis = isian(isi, "Kota basis", po.kota_basis if po else "")
        f.pack(fill="x", pady=4)
        f, self.e_kontak = isian(isi, "Kontak", po.kontak if po else "")
        f.pack(fill="x", pady=4)
        f, self.e_tarif = isian(isi, "Tarif relatif (%) — 100 = standar, 120 = premium", str(po.faktor_tarif) if po else "100")
        f.pack(fill="x", pady=4)
        f, self.e_rating = isian(isi, "Rating (0–5)", f"{po.rating:.1f}" if po else "4.0")
        f.pack(fill="x", pady=4)
        baris = bening(self)
        baris.pack(side="bottom", fill="x", padx=24, pady=18)
        tombol(baris, "Batal", self.destroy, "garis", 90, 40).pack(side="right")
        tombol(baris, "Simpan", self._simpan, "primer", 110, 40).pack(side="right", padx=8)

    def _simpan(self):
        try:
            tarif, rating = int(self.e_tarif.get()), float(self.e_rating.get().replace(",", "."))
        except ValueError:
            return galat(self, "Tarif harus bilangan bulat dan rating berupa angka.")
        try:
            if self.po:
                self.ctx.master.ubah_po(self.po.kode, nama=self.e_nama.get(), kota_basis=self.e_basis.get(),
                                        kontak=self.e_kontak.get(), faktor_tarif=tarif, rating=rating)
            else:
                self.ctx.master.tambah_po(self.e_nama.get(), self.e_basis.get(), self.e_kontak.get(), tarif, rating)
        except ValueError as e:
            return galat(self, str(e))
        self.destroy()
        self.setelah()
