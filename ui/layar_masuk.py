"""Layar awal: Sign In / Sign Up sebagai pelanggan, atau masuk sebagai admin."""

import customtkinter as ctk

from ui.peta import PetaJaringan
from ui.tema import T, font
from ui.widget_dasar import TabPilihan, bening, chip, isian, kartu, teks, tombol

AKUN_DEMO = ("Rani Kusuma", "081200000001")
SANDI_DEMO = "demo123"


class LayarMasuk(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=T["latar"], corner_radius=0)
        self.app, self.ctx = app, app.ctx
        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(0, weight=1)
        self._kiri()
        self._kanan()

    def _kiri(self):
        kiri = bening(self)
        kiri.grid(row=0, column=0, sticky="nsew", padx=(40, 10), pady=34)
        baris = bening(kiri)
        baris.pack(anchor="w")
        ctk.CTkLabel(baris, text="SLR", width=44, height=44, corner_radius=11, fg_color=T["primer"],
                     text_color=T["putih"], font=font(14, True)).pack(side="left")
        teks(baris, "Sukses Lancar Rejeki Travel", 17, True).pack(side="left", padx=12)
        teks(kiri, "Satu tempat untuk memesan\ntiket bus dari semua PO.", 34, True).pack(anchor="w", pady=(34, 8))
        teks(kiri, "Cari rute seperti di aplikasi peta, bandingkan harga dan fasilitas antar-PO, "
                   "pilih kursi di denah, lalu terima e-tiket dengan kode booking.", 14, warna="redup",
             wraplength=560).pack(anchor="w")
        s = self.ctx.statistik.ringkasan()
        chips = bening(kiri)
        chips.pack(anchor="w", pady=16)
        for isi in (f"{s['po_mitra']} PO mitra", f"{len(self.ctx.master.jaringan.daftar_kota)} kota",
                    f"{s['rute']} rute", f"{s['armada']} armada"):
            chip(chips, isi, "primer", 12, True).pack(side="left", padx=(0, 6))
        wadah = kartu(kiri)
        wadah.pack(fill="both", expand=True, pady=(4, 0))
        self.peta = PetaJaringan(wadah, self.ctx.master.jaringan, tinggi=280)
        self.peta.pack(fill="both", expand=True, padx=12, pady=12)
        self.peta.animasikan([["Jakarta", "Cirebon", "Semarang", "Surabaya"],
                              ["Surabaya", "Probolinggo", "Jember", "Banyuwangi", "Denpasar"],
                              ["Bandung", "Tasikmalaya", "Purwokerto", "Yogyakarta", "Solo", "Madiun"],
                              ["Surabaya", "Malang"]])

    def _kanan(self):
        kanan = bening(self)
        kanan.grid(row=0, column=1, sticky="nsew", padx=(10, 40), pady=34)
        k = kartu(kanan, width=420)
        k.place(relx=0.5, rely=0.5, anchor="center", relwidth=1.0)
        teks(k, "Masuk", 26, True).pack(anchor="w", padx=28, pady=(26, 2))
        teks(k, "Pilih tampilan sesuai peran Anda.", 13, warna="redup").pack(anchor="w", padx=28)
        self.peran = TabPilihan(k, ["Pelanggan", "Admin"], self._ganti, lebar=180)
        self.peran.pack(fill="x", padx=28, pady=(16, 6))
        self.peran.set("Pelanggan")
        self.mode = "Sign In"            # Pelanggan: "Sign In" atau "Sign Up"
        self.tab_mode = TabPilihan(k, ["Sign In", "Sign Up"], self._ganti_mode, lebar=180)
        self.tab_mode.pack(fill="x", padx=28, pady=(2, 6))
        self.form = bening(k)
        self.form.pack(fill="x", padx=28, pady=(6, 0))
        self.galat = teks(k, "", 12, warna="bahaya", wraplength=360)
        self.galat.pack(anchor="w", padx=28, pady=(6, 0))
        self.petunjuk = teks(k, "", 12, warna="redup", wraplength=360)
        self.petunjuk.pack(anchor="w", padx=28, pady=(4, 24))
        self._ganti("Pelanggan")

    def _ganti_mode(self, mode):
        self.mode = mode
        self._ganti("Pelanggan")

    def _ganti(self, peran):
        for w in self.form.winfo_children():
            w.destroy()
        self.galat.configure(text="")
        if peran == "Pelanggan":
            if not self.tab_mode.winfo_ismapped():
                self.tab_mode.pack(fill="x", padx=28, pady=(2, 6), before=self.form)
            self.tab_mode.set(self.mode)
            if self.mode == "Sign In":
                self._form_sign_in()
            else:
                self._form_sign_up()
        else:
            self.tab_mode.pack_forget()
            f, self.e_user = isian(self.form, "Username", placeholder="admin")
            f.pack(fill="x", pady=4)
            f, self.e_pass = isian(self.form, "Kata sandi", placeholder="••••••••", tampil="•")
            f.pack(fill="x", pady=4)
            tombol(self.form, "Masuk sebagai admin", self._masuk_admin, "primer", tinggi=46,
                   ukuran=14).pack(fill="x", pady=(12, 4))
            self.petunjuk.configure(text="Akun contoh: admin / admin123. Admin mengelola PO, armada, "
                                         "rute, jadwal, dan pemesanan.")
            self.e_pass.bind("<Return>", lambda _e: self._masuk_admin())

    def _form_sign_in(self):
        f, self.e_hp = isian(self.form, "Nomor telepon", placeholder="mis. 081234567890")
        f.pack(fill="x", pady=4)
        f, self.e_sandi = isian(self.form, "Kata sandi", placeholder="••••••••", tampil="•")
        f.pack(fill="x", pady=4)
        tombol(self.form, "Sign In", self._masuk_pelanggan, "aksen", tinggi=46,
               ukuran=14).pack(fill="x", pady=(12, 4))
        tombol(self.form, "Pakai akun demo", self._isi_demo, "teks", tinggi=32, ukuran=12).pack(anchor="w")
        tombol(self.form, "Belum punya akun? Sign Up", lambda: self._ganti_mode("Sign Up"), "teks",
               tinggi=32, ukuran=12).pack(anchor="w")
        self.petunjuk.configure(text=f"Akun demo: {AKUN_DEMO[1]} / {SANDI_DEMO}\n"
                                     f"(sudah punya perjalanan besok untuk uji pengingat)")
        for e in (self.e_hp, self.e_sandi):
            e.bind("<Return>", lambda _e: self._masuk_pelanggan())

    def _form_sign_up(self):
        f, self.e_nama = isian(self.form, "Nama lengkap", placeholder="mis. Rani Kusuma")
        f.pack(fill="x", pady=4)
        f, self.e_hp = isian(self.form, "Nomor telepon", placeholder="mis. 081234567890")
        f.pack(fill="x", pady=4)
        f, self.e_email = isian(self.form, "Email (opsional)", placeholder="nama@email.com")
        f.pack(fill="x", pady=4)
        baris = bening(self.form)
        baris.pack(fill="x", pady=4)
        baris.columnconfigure((0, 1), weight=1, uniform="sandi")
        f, self.e_sandi = isian(baris, "Kata sandi", placeholder="min. 6 karakter", tampil="•")
        f.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        f, self.e_sandi2 = isian(baris, "Ulangi kata sandi", placeholder="••••••••", tampil="•")
        f.grid(row=0, column=1, sticky="ew", padx=(5, 0))
        tombol(self.form, "Sign Up", self._daftar_pelanggan, "aksen", tinggi=46,
               ukuran=14).pack(fill="x", pady=(12, 4))
        tombol(self.form, "Sudah punya akun? Sign In", lambda: self._ganti_mode("Sign In"), "teks",
               tinggi=32, ukuran=12).pack(anchor="w")
        self.petunjuk.configure(text="Setelah Sign Up, Anda langsung masuk.")
        for e in (self.e_nama, self.e_hp, self.e_email, self.e_sandi, self.e_sandi2):
            e.bind("<Return>", lambda _e: self._daftar_pelanggan())

    def _isi_demo(self):
        for e, v in ((self.e_hp, AKUN_DEMO[1]), (self.e_sandi, SANDI_DEMO)):
            e.delete(0, "end")
            e.insert(0, v)

    def _masuk_pelanggan(self):
        """Sign In pelanggan: nomor telepon + kata sandi."""
        try:
            p = self.ctx.akun.masuk_pelanggan_sandi(self.e_hp.get(), self.e_sandi.get())
        except ValueError as e:
            self.galat.configure(text=str(e))
            return
        self.app.masuk_pelanggan(p)

    def _daftar_pelanggan(self):
        """Sign Up pelanggan baru, lalu langsung masuk."""
        try:
            p = self.ctx.akun.buat_akun_pelanggan(self.e_nama.get(), self.e_hp.get(),
                                                  self.e_email.get(), self.e_sandi.get(),
                                                  self.e_sandi2.get())
        except ValueError as e:
            self.galat.configure(text=str(e))
            return
        self.app.masuk_pelanggan(p)

    def _masuk_admin(self):
        try:
            a = self.ctx.akun.masuk_admin(self.e_user.get(), self.e_pass.get())
        except ValueError as e:
            self.galat.configure(text=str(e))
            return
        self.app.masuk_admin(a)
