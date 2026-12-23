"""Pengelolaan data master agen: PO, armada, rute, jadwal rutin, dan akun."""

import hashlib
import hmac
import os
from typing import Callable

from models import (Admin, Armada, JENIS_ARMADA, JadwalRutin, Pelanggan, POBus,
                    Rute, SEMUA_FASILITAS, TataLetakKursi, buat_armada)
from utils import FILE_MASTER, baca_json, simpan_json
from .jaringan_jalan import JaringanJalan, RencanaRute


class LayananMaster:
    """Repositori + aturan bisnis untuk data yang dikelola admin.

    `file=None` berarti tanpa penyimpanan (dipakai pengujian).
    """

    def __init__(self, file=None):
        self._file = file
        self.jaringan = JaringanJalan()
        self.daftar_po: dict[str, POBus] = {}
        self.daftar_armada: dict[str, Armada] = {}
        self.daftar_rute: dict[str, Rute] = {}
        self.daftar_rutin: dict[str, JadwalRutin] = {}
        self.daftar_admin: dict[str, Admin] = {}
        self.daftar_pelanggan: dict[str, Pelanggan] = {}
        # telepon -> {"garam": hex, "hash": hex}; terpisah dari Pelanggan agar hash
        # tidak ikut tersimpan di data pemesanan.
        self.sandi_pelanggan: dict[str, dict[str, str]] = {}
        self.mode_demo = False
        # Hook yang dipasang aplikasi agar aturan lintas-layanan dapat diperiksa.
        self.kursi_terpakai: Callable[[str], set[str]] = lambda kode_armada: set()
        self.rutin_dipakai: Callable[[str], bool] = lambda kode_rutin: False
        self.pendengar_perubahan: list[Callable[[str, str], None]] = []

    def _beritahu(self, jenis: str, kode: str) -> None:
        for fn in self.pendengar_perubahan:
            fn(jenis, kode)

    # ── Penyimpanan ──────────────────────────────────────────────────
    def ada_data(self) -> bool:
        return bool(self._file) and bool(baca_json(self._file, default={}))

    def simpan(self) -> None:
        if not self._file:
            return
        simpan_json({
            "demo": self.mode_demo,
            "po": [p.ke_dict() for p in self.daftar_po.values()],
            "armada": [a.ke_dict() for a in self.daftar_armada.values()],
            "rute": [{"kode": r.kode, "nama": r.nama, "kota": r.nama_kota}
                     for r in self.daftar_rute.values()],
            "rutin": [r.ke_dict() for r in self.daftar_rutin.values()],
            "admin": [a.ke_dict() for a in self.daftar_admin.values()],
            "pelanggan": [p.ke_dict() for p in self.daftar_pelanggan.values()],
            "sandi_pelanggan": self.sandi_pelanggan,
        }, self._file)

    def muat(self) -> None:
        data = baca_json(self._file, default={})
        self.mode_demo = bool(data.get("demo", False))
        for d in data.get("po", []):
            po = POBus.dari_dict(d)
            self.daftar_po[po.kode] = po
        for d in data.get("armada", []):
            a = Armada.dari_dict(d)
            self.daftar_armada[a.kode] = a
            if a.kode_po in self.daftar_po:
                self.daftar_po[a.kode_po].tambah_armada(a)
        for d in data.get("rute", []):
            self.daftar_rute[d["kode"]] = self.jaringan.buat_rute(d["kode"], d["nama"], d["kota"])
        for d in data.get("rutin", []):
            r = JadwalRutin(d["kode"], self.daftar_rute[d["rute"]], d["berbalik"],
                            self.daftar_po[d["po"]], self.daftar_armada[d["armada"]],
                            d["jam"], set(d["hari"]), d.get("aktif", True))
            self.daftar_rutin[r.kode] = r
        for d in data.get("admin", []):
            a = Admin.dari_dict(d)
            self.daftar_admin[a.username] = a
        for d in data.get("pelanggan", []):
            p = Pelanggan.dari_dict(d)
            self.daftar_pelanggan[p.telepon] = p
        self.sandi_pelanggan = dict(data.get("sandi_pelanggan", {}))

    # ── Kode otomatis ────────────────────────────────────────────────
    @staticmethod
    def _kode_unik(awalan: str, ada: set[str], lebar: int = 2) -> str:
        n = 1
        while f"{awalan}{n:0{lebar}d}" in ada:
            n += 1
        return f"{awalan}{n:0{lebar}d}"

    # ── PO ───────────────────────────────────────────────────────────
    def tambah_po(self, nama: str, kota_basis: str = "", kontak: str = "",
                  faktor_tarif: int = 100, rating: float = 4.0, kode: str = "") -> POBus:
        if any(p.nama.lower() == nama.strip().lower() for p in self.daftar_po.values()):
            raise ValueError("PO dengan nama itu sudah terdaftar.")
        kode = kode.strip().upper()
        if not kode:
            dasar = "".join(c for c in nama.upper() if c.isalpha())[:3] or "PO"
            kode = dasar if dasar not in self.daftar_po else self._kode_unik(dasar[:2], set(self.daftar_po), 1)
        if kode in self.daftar_po:
            raise ValueError("Kode PO sudah dipakai.")
        po = POBus(nama, kode=kode, kota_basis=kota_basis, kontak=kontak,
                   faktor_tarif=faktor_tarif, rating=rating)
        self.daftar_po[po.kode] = po
        self.simpan()
        return po

    def ubah_po(self, kode: str, *, nama=None, kota_basis=None, kontak=None,
                faktor_tarif=None, rating=None) -> POBus:
        po = self.daftar_po[kode]
        baru = POBus(nama if nama is not None else po.nama, kode=po.kode,
                     kota_basis=po.kota_basis if kota_basis is None else kota_basis,
                     kontak=po.kontak if kontak is None else kontak,
                     faktor_tarif=po.faktor_tarif if faktor_tarif is None else faktor_tarif,
                     rating=po.rating if rating is None else rating, aktif=po.aktif)   # memvalidasi
        if any(p.kode != kode and p.nama.lower() == baru.nama.lower() for p in self.daftar_po.values()):
            raise ValueError("PO dengan nama itu sudah terdaftar.")
        if baru.faktor_tarif != po.faktor_tarif and self.po_punya_pemesanan(kode):
            raise ValueError("Tarif tidak dapat diubah karena PO ini sudah memiliki pemesanan. "
                             "Nonaktifkan PO dan daftarkan ulang bila perlu.")
        po.nama, po.kota_basis, po.kontak = baru.nama, baru.kota_basis, baru.kontak
        po.faktor_tarif, po.rating = baru.faktor_tarif, baru.rating
        self.simpan()
        return po

    def po_punya_pemesanan(self, kode_po: str) -> bool:
        return any(self.rutin_dipakai(r.kode) for r in self.daftar_rutin.values() if r.po.kode == kode_po)

    def atur_status_po(self, kode: str, aktif: bool) -> None:
        self.daftar_po[kode].aktif = aktif
        self.simpan()
        self._beritahu("po", kode)

    # ── Armada ───────────────────────────────────────────────────────
    def tambah_armada(self, kode_po: str, jenis: str, plat: str, nama: str = "",
                      tata_letak: TataLetakKursi | None = None,
                      fasilitas: list[str] | None = None, kode: str = "") -> Armada:
        po = self.daftar_po.get(kode_po)
        if po is None:
            raise ValueError("PO tidak ditemukan.")
        if jenis not in JENIS_ARMADA:
            raise ValueError("Jenis armada tidak dikenal.")
        if any(a.plat == plat.strip().upper() for a in self.daftar_armada.values()):
            raise ValueError("Nomor polisi sudah terdaftar.")
        kode = kode or self._kode_unik(f"ARM-{kode_po}-", set(self.daftar_armada))
        armada = buat_armada(jenis, kode, kode_po, plat, nama=nama,
                             tata_letak=tata_letak, fasilitas=fasilitas)
        po.tambah_armada(armada)
        self.daftar_armada[armada.kode] = armada
        self.simpan()
        return armada

    def ubah_armada(self, kode: str, *, nama=None, plat=None, status=None,
                    fasilitas=None) -> Armada:
        a = self.daftar_armada[kode]
        if plat is not None:
            plat = plat.strip().upper()
            if not plat:
                raise ValueError("Nomor polisi wajib diisi.")
            if any(x.kode != kode and x.plat == plat for x in self.daftar_armada.values()):
                raise ValueError("Nomor polisi sudah terdaftar.")
            a.plat = plat
        if nama is not None:
            a.nama = nama.strip() or a.nama
        if fasilitas is not None:
            a.fasilitas = [f for f in fasilitas if f in SEMUA_FASILITAS]
        if status is not None:
            if status not in ("AKTIF", "PERAWATAN"):
                raise ValueError("Status armada tidak valid.")
            if status == "PERAWATAN" and self.kursi_terpakai(kode):
                raise ValueError("Armada masih punya pemesanan aktif pada jadwal mendatang.")
            a.status = status
        self.simpan()
        self._beritahu("armada", kode)
        return a

    def kursi_terancam(self, kode: str, tata_letak_baru: TataLetakKursi) -> list[str]:
        """Kursi berpemesanan aktif yang akan hilang bila denah diganti."""
        hilang = self.kursi_terpakai(kode) - set(tata_letak_baru.daftar_label())
        return sorted(hilang)

    def ubah_tata_letak(self, kode: str, tata_letak_baru: TataLetakKursi) -> Armada:
        """Ganti denah/kapasitas; ditolak bila kursi yang dihapus sudah dipesan."""
        a = self.daftar_armada[kode]
        terancam = self.kursi_terancam(kode, tata_letak_baru)
        if terancam:
            raise ValueError("Kursi " + ", ".join(terancam) +
                             " sudah dipesan pada jadwal mendatang sehingga tidak dapat dihapus.")
        a.tata_letak = tata_letak_baru
        self.simpan()
        self._beritahu("armada", kode)
        return a

    def hapus_armada(self, kode: str) -> None:
        if any(r.armada.kode == kode for r in self.daftar_rutin.values()):
            raise ValueError("Armada dipakai jadwal rutin. Nonaktifkan jadwalnya terlebih dahulu "
                             "atau ubah status armada menjadi Perawatan.")
        a = self.daftar_armada.pop(kode)
        self.daftar_po[a.kode_po].hapus_armada(kode)
        self.simpan()

    def armada_po(self, kode_po: str) -> list[Armada]:
        return list(self.daftar_po[kode_po].daftar_armada)

    # ── Rute ─────────────────────────────────────────────────────────
    def tambah_rute(self, nama: str, nama_kota: list[str], kode: str = "") -> Rute:
        if not nama.strip():
            raise ValueError("Nama rute wajib diisi.")
        if any(r.nama_kota == nama_kota for r in self.daftar_rute.values()):
            raise ValueError("Rute dengan urutan kota yang sama sudah ada.")
        kode = kode or self._kode_unik("R", set(self.daftar_rute))
        rute = self.jaringan.buat_rute(kode, nama, nama_kota)
        self.daftar_rute[rute.kode] = rute
        self.simpan()
        return rute

    def tambah_rute_dari_rencana(self, nama: str, rencana: RencanaRute) -> Rute:
        return self.tambah_rute(nama, rencana.nama_kota)

    def hapus_rute(self, kode: str) -> None:
        if any(r.rute.kode == kode for r in self.daftar_rutin.values()):
            raise ValueError("Rute masih dipakai jadwal rutin.")
        del self.daftar_rute[kode]
        self.simpan()

    def rute_melayani(self, asal: str, tujuan: str) -> list[Rute]:
        """Rute (dua arah) yang dapat mengantar `asal` ke `tujuan`."""
        hasil = []
        for r in self.daftar_rute.values():
            for arah in (r, r.berbalik()):
                if arah.melayani(asal, tujuan):
                    hasil.append(arah)
        return hasil

    def pasangan_tidak_terlayani(self) -> list[tuple[str, str]]:
        """Pasangan kota yang belum punya layanan langsung (cek cakupan jaringan)."""
        nama = self.jaringan.nama_kota()
        aktif = {r.rute.kode for r in self.daftar_rutin.values() if r.beroperasi}
        rute = [r for r in self.daftar_rute.values() if r.kode in aktif]
        hilang = []
        for i, a in enumerate(nama):
            for b in nama[i + 1:]:
                if not any(r.melayani(a, b) or r.melayani(b, a) for r in rute):
                    hilang.append((a, b))
        return hilang

    # ── Jadwal rutin ─────────────────────────────────────────────────
    def _cek_bentrok(self, calon: JadwalRutin) -> None:
        for lain in self.daftar_rutin.values():
            if lain.kode != calon.kode and lain.aktif and lain.armada.kode == calon.armada.kode \
                    and calon.bentrok_dengan(lain):
                raise ValueError(
                    f"Armada {calon.armada.kode} sudah dipakai jadwal {lain.kode} "
                    f"({lain.nama_arah}, {lain.jam}) pada waktu yang berimpitan.")

    def bentrok_armada(self, calon: JadwalRutin) -> JadwalRutin | None:
        for lain in self.daftar_rutin.values():
            if lain.kode != calon.kode and lain.aktif and lain.armada.kode == calon.armada.kode \
                    and calon.bentrok_dengan(lain):
                return lain
        return None

    def tambah_rutin(self, kode_rute: str, berbalik: bool, kode_po: str,
                     kode_armada: str, jam: str, hari: set[int], kode: str = "") -> JadwalRutin:
        rute = self.daftar_rute.get(kode_rute)
        po = self.daftar_po.get(kode_po)
        armada = self.daftar_armada.get(kode_armada)
        if rute is None or po is None or armada is None:
            raise ValueError("Rute, PO, dan armada wajib dipilih.")
        if not po.aktif:
            raise ValueError("PO sedang tidak aktif bekerja sama.")
        if not armada.aktif:
            raise ValueError("Armada sedang dalam perawatan.")
        kode = kode or self._kode_unik("J", set(self.daftar_rutin), 3)
        calon = JadwalRutin(kode, rute, berbalik, po, armada, jam, hari)
        self._cek_bentrok(calon)
        self.daftar_rutin[calon.kode] = calon
        self.simpan()
        self._beritahu("rutin", calon.kode)
        return calon

    def atur_status_rutin(self, kode: str, aktif: bool) -> None:
        r = self.daftar_rutin[kode]
        if aktif:
            r.aktif = True
            try:
                self._cek_bentrok(r)
            except ValueError:
                r.aktif = False
                raise
        else:
            r.aktif = False
        self.simpan()
        self._beritahu("rutin", kode)

    def ubah_rutin(self, kode: str, *, jam: str, hari: set[int], kode_armada: str) -> JadwalRutin:
        """Ubah jam/hari/armada; hanya bila belum ada pemesanan aktif pada jadwal ini."""
        lama = self.daftar_rutin[kode]
        if self.rutin_dipakai(kode):
            raise ValueError("Jadwal ini sudah memiliki pemesanan. Nonaktifkan jadwal lalu "
                             "buat jadwal baru agar penumpang tidak terdampak.")
        armada = self.daftar_armada[kode_armada]
        baru = JadwalRutin(kode, lama.rute, lama.berbalik, lama.po, armada, jam, hari, lama.aktif)
        self._cek_bentrok(baru)
        self.daftar_rutin[kode] = baru
        self.simpan()
        self._beritahu("rutin", kode)
        return baru

    # ── Akun ─────────────────────────────────────────────────────────
    def tambah_admin(self, username: str, nama: str, password: str) -> Admin:
        admin = Admin.buat(username, nama, password)
        self.daftar_admin[admin.username] = admin
        self.simpan()
        return admin

    def daftarkan_pelanggan(self, pelanggan: Pelanggan) -> Pelanggan:
        ada = self.daftar_pelanggan.get(pelanggan.telepon)
        if ada is not None:
            if pelanggan.email and not ada.email:
                ada.email = pelanggan.email
            return ada
        self.daftar_pelanggan[pelanggan.telepon] = pelanggan
        self.simpan()
        return pelanggan

    # ── Kata sandi pelanggan (Sign In / Sign Up) ─────────────────────
    @staticmethod
    def _hash_sandi(password: str, garam: bytes) -> str:
        return hashlib.pbkdf2_hmac("sha256", password.encode(), garam, 120_000).hex()

    def punya_sandi_pelanggan(self, telepon: str) -> bool:
        return telepon in self.sandi_pelanggan

    def atur_sandi_pelanggan(self, telepon: str, password: str) -> None:
        garam = os.urandom(16)
        self.sandi_pelanggan[telepon] = {"garam": garam.hex(),
                                         "hash": self._hash_sandi(password, garam)}
        self.simpan()

    def cocok_sandi_pelanggan(self, telepon: str, password: str) -> bool:
        data = self.sandi_pelanggan.get(telepon)
        if data is None:
            return False
        return hmac.compare_digest(
            self._hash_sandi(password, bytes.fromhex(data["garam"])), data["hash"])
