"""Peta skematis jaringan jalan: rute ala aplikasi peta dengan bus bergerak."""

import math
import tkinter as tk

from services.data_jaringan import PULAU
from . import tema
from .tema import font_kanvas as fk, warna


# Geser label (dx, dy) agar tidak menumpuk dengan kota di dekatnya
GESER_LABEL = {"Pekalongan": (0, -13), "Lumajang": (-16, -13), "Jember": (-4, 14),
               "Banyuwangi": (18, 14), "Tegal": (-6, 14), "Kediri": (-6, 14),
               "Jakarta": (-6, -14), "Purwakarta": (14, 13), "Probolinggo": (8, -13)}


class PetaJaringan(tk.Canvas):
    """Menggambar pulau, jalan, kota, serta rute yang dipilih.

    Tampilan otomatis diperbesar ke rute terpilih. Klik kota memanggil
    `on_klik_kota(nama)`.
    """

    def __init__(self, parent, jaringan, tinggi: int = 380, on_klik_kota=None,
                 beri_label_semua: bool = False, **kw):
        super().__init__(parent, height=tinggi, highlightthickness=0, bd=0, **kw)
        self.jaringan = jaringan
        self.on_klik_kota = on_klik_kota
        self.beri_label_semua = beri_label_semua
        self.rencana = None
        self.alternatif: list = []
        self.asal: str | None = None
        self.tujuan: str | None = None
        self.titik_henti: list[str] = []         # kota yang disorot (pemberhentian rute layanan)
        self._rute_anim: list[list[str]] = []
        self._fase: list[float] = []
        self._poli: list[list[tuple[float, float]]] = []
        self._panjang_poli: list[list[float]] = []
        self._total_poli: list[float] = []
        self._loop = False
        self._id_after = None
        self.bind("<Configure>", lambda _e: self.gambar())

    # ── Pengaturan ───────────────────────────────────────────────────
    def tampilkan(self, rencana=None, alternatif=(), asal=None, tujuan=None,
                  titik_henti=(), anim=True) -> None:
        """Sorot satu rute (RencanaRute atau Rute) beserta alternatif abu-abu."""
        self.rencana = rencana
        self.alternatif = [a for a in alternatif if a is not rencana]
        self.asal, self.tujuan = asal, tujuan
        self.titik_henti = list(titik_henti)
        if rencana is not None and anim:
            self._rute_anim = [[k.nama for k in rencana.daftar_kota]]
            self._fase = [0.0]
        elif rencana is None:
            self._rute_anim = []
        self.gambar()

    def animasikan(self, daftar_rute: list[list[str]]) -> None:
        """Bus-bus yang berjalan bolak-balik di sepanjang daftar kota (untuk hiasan)."""
        self._rute_anim = daftar_rute
        self._fase = [i / max(1, len(daftar_rute)) for i in range(len(daftar_rute))]
        self.gambar()

    # ── Proyeksi ─────────────────────────────────────────────────────
    def _batas(self):
        fokus = []
        if self.rencana is not None:
            fokus += list(self.rencana.daftar_kota)
            for a in self.alternatif:
                fokus += list(a.daftar_kota)
        if not fokus:
            fokus = self.jaringan.daftar_kota
        lat = [k.lat for k in fokus]
        lon = [k.lon for k in fokus]
        lat0, lat1, lon0, lon1 = min(lat), max(lat), min(lon), max(lon)
        pad_lon = max(0.5, (lon1 - lon0) * 0.12)
        pad_lat = max(0.35, (lat1 - lat0) * 0.18)
        lon0, lon1 = lon0 - pad_lon, lon1 + pad_lon
        lat0, lat1 = lat0 - pad_lat, lat1 + pad_lat
        if lon1 - lon0 < 3.2:
            t = (lon0 + lon1) / 2
            lon0, lon1 = t - 1.6, t + 1.6
        if lat1 - lat0 < 1.4:
            t = (lat0 + lat1) / 2
            lat0, lat1 = t - 0.7, t + 0.7
        return lat0, lat1, lon0, lon1

    def _siapkan_proyeksi(self):
        w, h = max(self.winfo_width(), 200), max(self.winfo_height(), 150)
        lat0, lat1, lon0, lon1 = self._batas()
        kos = math.cos(math.radians((lat0 + lat1) / 2))
        skala = min((w - 16) / ((lon1 - lon0) * kos), (h - 16) / (lat1 - lat0))
        ox = (w - (lon1 - lon0) * kos * skala) / 2
        oy = (h - (lat1 - lat0) * skala) / 2

        def proj(lat, lon):
            return ox + (lon - lon0) * kos * skala, oy + (lat1 - lat) * skala
        return proj

    # ── Gambar ───────────────────────────────────────────────────────
    def gambar(self) -> None:
        self.delete("all")
        self.configure(bg=warna("laut"))
        proj = self._siapkan_proyeksi()

        for poligon in PULAU:
            titik = [c for lat, lon in poligon for c in proj(lat, lon)]
            self.create_polygon(titik, fill=warna("darat"), outline=warna("garis"), width=1)

        for r in self.jaringan.daftar_ruas:
            self.create_line(*proj(r.a.lat, r.a.lon), *proj(r.b.lat, r.b.lon),
                             fill=warna("garis"), width=2)

        def garis(daftar_kota, lebar, warna_garis, halo=None):
            titik = [c for k in daftar_kota for c in proj(k.lat, k.lon)]
            if halo:
                self.create_line(titik, fill=halo, width=lebar + 4, capstyle="round", joinstyle="round")
            self.create_line(titik, fill=warna_garis, width=lebar, capstyle="round", joinstyle="round")

        for alt in self.alternatif:
            garis(alt.daftar_kota, 5, warna("redup"), warna("kartu"))
        utama = set()
        if self.rencana is not None:
            garis(self.rencana.daftar_kota, 7, warna("primer"), warna("kartu"))
            utama = {k.nama for k in self.rencana.daftar_kota}

        sorot = utama | set(self.titik_henti)
        for k in self.jaringan.daftar_kota:
            x, y = proj(k.lat, k.lon)
            aktif = k.nama in sorot
            r = 5 if aktif else 3
            self.create_oval(x - r, y - r, x + r, y + r,
                             fill=warna("kartu") if aktif else warna("redup"),
                             outline=warna("primer") if aktif else warna("redup"),
                             width=2 if aktif else 1, tags=("kota", f"k_{k.nama}"))
            if aktif or self.rencana is None or self.beri_label_semua:
                dx, dy = GESER_LABEL.get(k.nama, (0, 13))
                self._label(x + dx, y + dy, k.nama, aktif or self.rencana is None)
            self.tag_bind(f"k_{k.nama}", "<Button-1>", lambda _e, n=k.nama: self._klik(n))
            self.tag_bind(f"k_{k.nama}", "<Enter>", lambda _e: self.configure(cursor="hand2"))
            self.tag_bind(f"k_{k.nama}", "<Leave>", lambda _e: self.configure(cursor=""))

        for nama, huruf, isi, teks_warna in ((self.asal, "A", "primer", "putih"),
                                              (self.tujuan, "B", "aksen", "teks_aksen")):
            if nama and self.jaringan.ada_kota(nama):
                k = self.jaringan.kota(nama)
                x, y = proj(k.lat, k.lon)
                self.create_oval(x - 11, y - 11, x + 11, y + 11, fill=warna(isi),
                                 outline=warna("kartu"), width=3)
                self.create_text(x, y, text=huruf, fill=warna(teks_warna), font=fk(10, True))

        self._poli = []
        self._panjang_poli = []
        self._total_poli = []
        for nama_rute in self._rute_anim:
            poli = [proj(self.jaringan.kota(n).lat, self.jaringan.kota(n).lon)
                    for n in nama_rute if self.jaringan.ada_kota(n)]
            ruas = [math.dist(poli[i], poli[i + 1]) for i in range(len(poli) - 1)]
            self._poli.append(poli)
            self._panjang_poli.append(ruas)
            self._total_poli.append(sum(ruas))
        self._gambar_bus()
        if self._rute_anim and not self._loop:
            self._loop = True
            self._id_after = self.after(100, self._tick)

    def _label(self, x, y, nama, tebal):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            self.create_text(x + dx, y + dy, text=nama, fill=warna("darat"),
                             font=fk(9, tebal))
        self.create_text(x, y, text=nama, fill=warna("teks") if tebal else warna("redup"),
                         font=fk(9, tebal))

    def _klik(self, nama):
        if self.on_klik_kota:
            self.on_klik_kota(nama)

    # ── Animasi bus ──────────────────────────────────────────────────
    @staticmethod
    def _titik_di(poli, t, ruas=None, total=None):
        """Posisi pada polyline; panjang ruas dapat dipakai ulang antar-frame."""
        if len(poli) < 2:
            return poli[0] if poli else (0, 0)
        if ruas is None:
            ruas = [math.dist(poli[i], poli[i + 1]) for i in range(len(poli) - 1)]
        if total is None:
            total = sum(ruas)
        sisa = t * total
        for i, p in enumerate(ruas):
            if sisa <= p or i == len(ruas) - 1:
                f = 0 if p == 0 else min(1, sisa / p)
                (x0, y0), (x1, y1) = poli[i], poli[i + 1]
                return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            sisa -= p
        return poli[-1]

    def _gambar_bus(self):
        self.delete("bus")
        for poli, fase, ruas, total in zip(self._poli, self._fase, self._panjang_poli, self._total_poli):
            t = fase * 2 if fase < 0.5 else (1 - fase) * 2          # bolak-balik
            x, y = self._titik_di(poli, t, ruas, total)
            self.create_rectangle(x - 9, y - 5, x + 9, y + 5, fill=warna("aksen"),
                                  outline=warna("teks_aksen"), width=2, tags="bus")
            self.create_line(x - 5, y - 1, x + 5, y - 1, fill=warna("teks_aksen"), tags="bus")

    def _tick(self):
        self._id_after = None
        try:
            if not self.winfo_exists():
                return
            if not self._poli or not self.winfo_ismapped():
                self._loop = bool(self._poli)
                if self._loop:
                    self._id_after = self.after(250, self._tick)
                return
            for i in range(len(self._fase)):
                self._fase[i] = (self._fase[i] + 0.004) % 1.0
            self._gambar_bus()
            self._id_after = self.after(100, self._tick)
        except tk.TclError:
            self._loop = False

    def destroy(self):
        """Hentikan animasi agar tidak ada pewaktu yatim setelah widget hilang."""
        if self._id_after is not None:
            try:
                self.after_cancel(self._id_after)
            except tk.TclError:
                pass
            self._id_after = None
        self._loop = False
        super().destroy()
