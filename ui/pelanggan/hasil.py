"""Hasil pencarian: daftar bus berbagai PO, filter, banding, dan rute."""

from datetime import timedelta

import customtkinter as ctk

from services import FilterPencarian, URUTAN, WAKTU_HARI, bandingkan, saring_dan_urutkan
from ui.peta import PetaJaringan
from ui.tema import T, font
from ui.widget_dasar import (Dialog, TabPilihan, bening, chip, kartu, pemisah, tarik, teks,
                             toast, tombol)
from utils import (format_durasi, format_jam, format_rupiah, format_tanggal,
                   format_tanggal_pendek)

FASILITAS_FILTER = ["Toilet", "WiFi", "Colokan USB", "Selimut", "Makan"]


class HalamanHasil(ctk.CTkFrame):
    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell, self.ctx = shell, shell.ctx
        self.semua: list = []
        self.sambungan: list = []        # rute sambungan yang direkomendasikan
        self.filter = FilterPencarian()
        self.urutan = "Berangkat paling awal"
        self.banding: list = []

    # ── Memuat ───────────────────────────────────────────────────────
    def muat(self, **_):
        for w in self.winfo_children():
            w.destroy()
        p = self.shell.pencarian
        self.semua = self.ctx.jadwal.cari(p["asal"], p["tujuan"], p["tanggal"], p["penumpang"])
        self.sambungan = self.ctx.jadwal.cari_sambungan(p["asal"], p["tujuan"], p["tanggal"],
                                                        p["penumpang"])
        self.filter = FilterPencarian()
        self.banding = []

        atas = kartu(self)
        atas.pack(fill="x", padx=28, pady=(18, 10))
        kiri = bening(atas)
        kiri.pack(side="left", padx=20, pady=14)
        teks(kiri, f"{p['asal']} → {p['tujuan']}", 22, True).pack(anchor="w")
        teks(kiri, f"{format_tanggal(p['tanggal'], True)} · {p['penumpang']} penumpang", 13,
             warna="redup").pack(anchor="w")
        kanan = bening(atas)
        kanan.pack(side="right", padx=16)
        tombol(kanan, "Ubah pencarian", lambda: self.shell.buka("beranda"), "garis", 140, 38).pack(side="right")
        self.btn_banding = tombol(kanan, "Bandingkan", self.tampil_banding, "garis", 130, 38)
        self.btn_banding.pack(side="right", padx=8)

        self._strip_tanggal()
        self.tab = TabPilihan(self, ["Bus tersedia", "Rute & titik lewat"], self._ganti_tab)
        self.tab.pack(anchor="w", padx=28, pady=(6, 8))
        self.tab.set("Bus tersedia")
        self.isi = bening(self)
        self.isi.pack(fill="both", expand=True, padx=28, pady=(0, 14))
        self._ganti_tab("Bus tersedia")

    def _strip_tanggal(self):
        p = self.shell.pencarian
        awal, akhir = self.ctx.jadwal.tanggal_valid_pemesanan()
        mulai = max(awal, p["tanggal"] - timedelta(days=3))
        hari = [mulai + timedelta(days=i) for i in range(7) if mulai + timedelta(days=i) <= akhir]
        harga = self.ctx.jadwal.harga_terendah_per_hari(p["asal"], p["tujuan"], hari)
        strip = bening(self)
        strip.pack(fill="x", padx=28)
        strip.columnconfigure(tuple(range(len(hari))), weight=1, uniform="h")
        for i, tgl in enumerate(hari):
            aktif = tgl == p["tanggal"]
            h = harga[tgl]
            label = f"{format_tanggal_pendek(tgl)}\n{f'Rp{h // 1000}rb' if h else 'Tidak ada'}"
            ctk.CTkButton(
                strip, text=label, height=54, corner_radius=12, font=font(12, aktif),
                fg_color=T["primer"] if aktif else T["kartu"],
                hover_color=T["primer_h"] if aktif else T["primer_lembut"],
                text_color=T["putih"] if aktif else T["teks"], border_width=1,
                border_color=T["primer"] if aktif else T["garis"],
                command=lambda t=tgl: self._pilih_tanggal(t)).grid(row=0, column=i, padx=3, sticky="ew")

    def _pilih_tanggal(self, tgl):
        self.shell.pencarian["tanggal"] = tgl
        self.muat()

    def _ganti_tab(self, nilai):
        for w in self.isi.winfo_children():
            w.destroy()
        if nilai == "Bus tersedia":
            self._tab_bus()
        else:
            self._tab_rute()

    # ── Tab bus ──────────────────────────────────────────────────────
    def _tab_bus(self):
        self.isi.columnconfigure(1, weight=1)
        self.isi.rowconfigure(0, weight=1)
        panel = kartu(self.isi, width=250)
        panel.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        panel.grid_propagate(False)
        panel = tarik(panel)
        panel.pack(fill="both", expand=True, padx=2, pady=4)
        teks(panel, "Urutkan", 13, True).pack(anchor="w", padx=12, pady=(8, 2))
        om = ctk.CTkOptionMenu(panel, values=list(URUTAN), command=self._ubah_urutan, height=34,
                               font=font(12), dropdown_font=font(12), fg_color=T["kartu2"],
                               button_color=T["garis"], text_color=T["teks"],
                               dropdown_fg_color=T["kartu"], dropdown_text_color=T["teks"])
        om.set(self.urutan)
        om.pack(fill="x", padx=12)
        self._kelompok(panel, "PO bus", sorted({p.po.nama for p in self.semua}), self.filter.po)
        self._kelompok(panel, "Kelas", sorted({p.kelas for p in self.semua}), self.filter.kelas)
        self._kelompok(panel, "Waktu berangkat", list(WAKTU_HARI), self.filter.waktu)
        self._kelompok(panel, "Fasilitas", FASILITAS_FILTER, self.filter.fasilitas)
        sw = ctk.CTkSwitch(panel, text="Sembunyikan yang penuh", font=font(12),
                           progress_color=T["primer"], command=lambda: self._penuh(sw))
        sw.pack(anchor="w", padx=12, pady=14)
        tombol(panel, "Reset filter", self.muat, "teks", tinggi=32, ukuran=12).pack(anchor="w", padx=8)

        self.daftar = tarik(self.isi)
        self.daftar.grid(row=0, column=1, sticky="nsew")
        self._render_daftar()

    def _kelompok(self, parent, judul, pilihan, himpunan):
        teks(parent, judul, 13, True).pack(anchor="w", padx=12, pady=(14, 2))
        for nilai in pilihan:
            cb = ctk.CTkCheckBox(parent, text=nilai, font=font(12), checkbox_width=18,
                                 checkbox_height=18, fg_color=T["primer"], hover_color=T["primer_h"],
                                 border_color=T["garis"], text_color=T["teks"])
            cb.configure(command=lambda c=cb, n=nilai, h=himpunan: self._centang(c, n, h))
            cb.pack(anchor="w", padx=14, pady=2)

    def _centang(self, cb, nilai, himpunan):
        (himpunan.add if cb.get() else himpunan.discard)(nilai)
        self._render_daftar()

    def _penuh(self, sw):
        self.filter.sembunyikan_penuh = bool(sw.get())
        self._render_daftar()

    def _ubah_urutan(self, nilai):
        self.urutan = nilai
        self._render_daftar()

    def _render_daftar(self):
        for w in self.daftar.winfo_children():
            w.destroy()
        hasil = saring_dan_urutkan(self.semua, self.filter, self.urutan)
        teks(self.daftar, f"{len(hasil)} bus ditemukan dari {len({p.po.nama for p in hasil})} PO",
             14, True).pack(anchor="w", pady=(2, 8), padx=2)
        if self.sambungan:
            self._kartu_sambungan(self.sambungan[0])
        if not hasil:
            k = kartu(self.daftar)
            k.pack(fill="x", pady=6)
            teks(k, "Tidak ada bus yang cocok.", 16, True).pack(anchor="w", padx=20, pady=(18, 2))
            teks(k, "Coba tanggal lain pada strip tanggal di atas, atau longgarkan filter.",
                 13, warna="redup").pack(anchor="w", padx=20, pady=(0, 18))
        for p in hasil:
            self._kartu_bus(p)
        self._perbarui_banding()

    def _kartu_sambungan(self, s):
        """Rekomendasi rute sambungan: dua bus berurutan lewat satu kota transit."""
        k = ctk.CTkFrame(self.daftar, corner_radius=12, border_width=1, fg_color=T["aksen_lembut"],
                         border_color=T["aksen"])
        k.pack(fill="x", pady=6, padx=2)
        lintas = (s.tiba.date() - s.leg1.berangkat.date()).days
        sampai = f"{format_jam(s.tiba)} WIB" + (f" (+{lintas}h)" if lintas else "")
        teks(k, f"Rute Sambungan via {s.transit}  •  Est. Sampai Tujuan {sampai}", 16, True,
             "aksen_teks", wraplength=620).pack(anchor="w", padx=18, pady=(14, 6))
        for n, leg in enumerate((s.leg1, s.leg2), 1):
            teks(k, f"{n}) {leg.asal} → {leg.tujuan}  |  Berangkat {format_jam(leg.berangkat)} WIB → "
                    f"Est. Tiba {format_jam(leg.tiba)} WIB  ({leg.kursi_tersedia} kursi tersedia)",
                 13, wraplength=620).pack(anchor="w", padx=18, pady=1)
        teks(k, f"Transit di {s.transit} {format_durasi(s.jeda_menit)} · "
                f"{s.leg1.po.nama} + {s.leg2.po.nama} · Total {format_rupiah(s.harga)} per kursi",
             12, warna="redup", wraplength=620).pack(anchor="w", padx=18, pady=(4, 0))
        bawah = bening(k)
        bawah.pack(fill="x", padx=18, pady=(10, 14))
        for n, (leg, gaya) in enumerate(((s.leg1, "primer"), (s.leg2, "aksen")), 1):
            tombol(bawah, f"Pilih Kursi Leg {n} ({format_jam(leg.berangkat)})",
                   lambda x=leg: self._pilih(x), gaya, 0, 40).pack(side="left", padx=(0, 10))

    def _kartu_bus(self, p):
        butuh = self.shell.pencarian["penumpang"]
        k = kartu(self.daftar)
        k.pack(fill="x", pady=6, padx=2)
        atas = bening(k)
        atas.pack(fill="x", padx=18, pady=(14, 0))
        teks(atas, p.po.nama, 16, True).pack(side="left")
        chip(atas, p.kelas, "aksen", 11, True).pack(side="left", padx=8)
        chip(atas, f"★ {p.po.rating:.1f}", "netral", 11).pack(side="left")
        var = ctk.BooleanVar(value=p in self.banding)
        ctk.CTkCheckBox(atas, text="Bandingkan", variable=var, font=font(12), checkbox_width=18,
                        checkbox_height=18, fg_color=T["primer"], border_color=T["garis"],
                        text_color=T["redup"], command=lambda: self._toggle_banding(p, var)
                        ).pack(side="right")

        tengah = bening(k)
        tengah.pack(fill="x", padx=18, pady=(8, 0))
        tengah.columnconfigure(1, weight=1)
        waktu = bening(tengah)
        waktu.grid(row=0, column=0, sticky="w")
        lintas = f"  +{p.lintas_hari}h" if p.lintas_hari else ""
        teks(waktu, f"{format_jam(p.berangkat)}  →  {format_jam(p.tiba)}{lintas}", 24, True).pack(anchor="w")
        teks(waktu, f"{format_durasi(p.durasi_menit)} · {p.jarak_km} km · {p.armada.tata_letak.susunan}",
             12, warna="redup").pack(anchor="w")
        harga = bening(tengah)
        harga.grid(row=0, column=2, sticky="e")
        teks(harga, format_rupiah(p.harga), 22, True, "primer", anchor="e").pack(anchor="e")
        teks(harga, "per kursi", 11, warna="redup", anchor="e").pack(anchor="e")

        if p.pemberhentian:
            teks(k, "Berhenti di: " + ", ".join(p.pemberhentian), 12, warna="redup",
                 wraplength=620).pack(anchor="w", padx=18, pady=(6, 0))
        fas = bening(k)
        fas.pack(fill="x", padx=18, pady=(8, 0))
        for f in p.armada.fasilitas[:6]:
            chip(fas, f, "netral", 11).pack(side="left", padx=(0, 4))

        bawah = bening(k)
        bawah.pack(fill="x", padx=18, pady=(10, 14))
        sisa = p.kursi_tersedia
        warna_sisa = "bahaya" if sisa <= 5 else "redup"
        teks(bawah, "Habis" if sisa == 0 else f"{sisa} kursi tersisa", 12, True, warna_sisa).pack(side="left")
        detail = bening(k)
        tombol(bawah, "Detail rute", lambda d=detail: self._toggle_detail(d, p), "teks", 100, 34, 12).pack(
            side="left", padx=12)
        cukup = sisa >= butuh
        tombol(bawah, "Pilih Kursi" if cukup else ("Habis" if sisa == 0 else "Kursi kurang"),
               (lambda: self._pilih(p)) if cukup else None, "primer" if cukup else "garis",
               130, 38, state="normal" if cukup else "disabled").pack(side="right")
        detail.pack_forget()

    def _toggle_detail(self, detail, p):
        if detail.winfo_ismapped():
            detail.pack_forget()
            return
        for w in detail.winfo_children():
            w.destroy()
        detail.pack(fill="x", padx=18, pady=(0, 14))
        pemisah(detail).pack(fill="x", pady=(0, 8))
        rute = p.jadwal.rute_obj
        i, j = rute.posisi(p.asal), rute.posisi(p.tujuan)
        for n in range(i, j + 1):
            nama = rute.nama_kota[n]
            baris = bening(detail)
            baris.pack(fill="x", pady=1)
            waktu = p.jadwal.waktu_di(nama) if n == i else p.jadwal.waktu_tiba_di(nama)
            teks(baris, format_jam(waktu), 13, True, width=54).pack(side="left")
            teks(baris, "●", 12, warna="primer" if n in (i, j) else "redup", width=22).pack(side="left")
            teks(baris, nama, 13, n in (i, j)).pack(side="left")
            if n == i:
                chip(baris, "Naik", "primer", 10).pack(side="left", padx=8)
            if n == j:
                chip(baris, "Turun", "aksen", 10).pack(side="left", padx=8)
        lewat = p.titik_lewat
        if lewat:
            teks(detail, "Melewati: " + " · ".join(lewat), 12, warna="redup", wraplength=600).pack(
                anchor="w", pady=(8, 0))
        teks(detail, f"Armada: {p.armada.nama} ({p.armada.plat}) · {p.armada.kapasitas} kursi",
             12, warna="redup").pack(anchor="w", pady=(4, 0))

    def _pilih(self, p):
        self.shell.penawaran = p
        self.shell.kursi_terpilih = []
        self.shell.buka("kursi")

    # ── Banding ──────────────────────────────────────────────────────
    def _toggle_banding(self, p, var):
        if var.get():
            if len(self.banding) >= 3:
                var.set(False)
                toast(self, "Maksimal 3 bus untuk dibandingkan", "aksen")
                return
            self.banding.append(p)
        elif p in self.banding:
            self.banding.remove(p)
        self._perbarui_banding()

    def _perbarui_banding(self):
        n = len(self.banding)
        self.btn_banding.configure(text=f"Bandingkan ({n})" if n else "Bandingkan",
                                   state="normal" if n >= 2 else "disabled",
                                   fg_color=T["aksen"] if n >= 2 else "transparent",
                                   text_color=T["teks_aksen"] if n >= 2 else T["redup"])

    def tampil_banding(self):
        pilih = self.banding[:3]
        dlg = Dialog(self, "Bandingkan bus", 240 + 230 * len(pilih), 560)
        teks(dlg, "Perbandingan antar-PO", 20, True).pack(anchor="w", padx=22, pady=(18, 8))
        tabel = kartu(dlg)
        tabel.pack(fill="both", expand=True, padx=20, pady=(0, 8))
        isi = bandingkan(pilih)
        termurah = min(p.harga for p in pilih)
        for r, (judul, nilai) in enumerate(isi):
            teks(tabel, judul, 12, True, "redup", width=150).grid(row=r, column=0, padx=14, pady=7, sticky="nw")
            for c, v in enumerate(nilai, 1):
                sorot = judul == "Harga per kursi" and pilih[c - 1].harga == termurah
                teks(tabel, v, 13, judul in ("PO", "Harga per kursi"),
                     "primer" if sorot else "teks", wraplength=205, width=210).grid(
                    row=r, column=c, padx=8, pady=7, sticky="nw")
        baris = len(isi)
        for c, p in enumerate(pilih, 1):
            tombol(tabel, "Pilih bus ini", lambda x=p, d=dlg: (d.destroy(), self._pilih(x)),
                   "primer", 140, 36, 12).grid(row=baris, column=c, padx=8, pady=12, sticky="w")
        tombol(dlg, "Tutup", dlg.destroy, "garis", 90, 36).pack(pady=(0, 14))

    # ── Tab rute ─────────────────────────────────────────────────────
    def _tab_rute(self):
        p = self.shell.pencarian
        self.isi.columnconfigure(1, weight=1)
        self.isi.rowconfigure(0, weight=1)
        opsi = self.ctx.master.jaringan.rekomendasi(p["asal"], p["tujuan"])
        panel = tarik(self.isi)
        panel.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        panel.configure(width=360)
        kanan = kartu(self.isi)
        kanan.grid(row=0, column=1, sticky="nsew")
        peta = PetaJaringan(kanan, self.ctx.master.jaringan, tinggi=420)
        peta.pack(fill="both", expand=True, padx=14, pady=14)
        info = teks(kanan, "", 12, warna="redup", wraplength=520)
        info.pack(fill="x", padx=18, pady=(0, 14))
        kartu_opsi = []

        def pilih(i):
            peta.tampilkan(opsi[i], opsi, p["asal"], p["tujuan"])
            info.configure(text="Melewati: " + " → ".join(opsi[i].titik_lewat()))
            for n, k in enumerate(kartu_opsi):
                k.configure(border_color=T["primer"] if n == i else T["garis"],
                            fg_color=T["primer_lembut"] if n == i else T["kartu"])

        teks(panel, "Pilihan jalur", 15, True).pack(anchor="w", pady=(0, 6))
        for i, o in enumerate(opsi):
            k = ctk.CTkFrame(panel, corner_radius=12, border_width=2, fg_color=T["kartu"],
                             border_color=T["garis"], width=340)
            k.pack(fill="x", pady=5)
            atas = bening(k)
            atas.pack(fill="x", padx=12, pady=(10, 0))
            chip(atas, o.label, "solid" if i == 0 else "netral", 11, True).pack(side="left")
            teks(atas, o.jalur, 12, warna="redup").pack(side="left", padx=8)
            teks(k, format_durasi(o.durasi_menit), 22, True).pack(anchor="w", padx=14)
            teks(k, f"{o.jarak_km} km · {o.via_ringkas}", 12, warna="redup", wraplength=300).pack(
                anchor="w", padx=14)
            for c in o.catatan:
                teks(k, c, 11, warna="aksen_teks").pack(anchor="w", padx=14)
            teks(k, "Kota pemberhentian: " + ", ".join(o.kota_perantara or ["langsung"]), 11,
                 warna="redup", wraplength=300).pack(anchor="w", padx=14, pady=(0, 10))
            for w in [k, *k.winfo_children()]:
                w.bind("<Button-1>", lambda _e, n=i: pilih(n))
            kartu_opsi.append(k)
        pilih(0)
