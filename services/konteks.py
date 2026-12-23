"""Perakit seluruh layanan aplikasi (satu pintu untuk UI dan pengujian)."""

from datetime import datetime
from pathlib import Path
from typing import Callable

from utils import FOLDER_DATA
from . import data_awal
from .layanan_akun import LayananAkun
from .layanan_jadwal import LayananJadwal
from .layanan_master import LayananMaster
from .layanan_pemesanan import LayananPemesanan
from .layanan_pengingat import LayananPengingat
from .layanan_statistik import LayananStatistik


class KonteksAplikasi:
    """Memegang semua layanan dan menghubungkan aturan antar-layanan."""

    def __init__(self, master, jadwal, pemesanan):
        self.master: LayananMaster = master
        self.jadwal: LayananJadwal = jadwal
        self.pemesanan: LayananPemesanan = pemesanan
        self.akun = LayananAkun(master)
        self.pengingat = LayananPengingat(pemesanan, jadwal.sekarang)
        self.statistik = LayananStatistik(master, jadwal, pemesanan)
        master.kursi_terpakai = pemesanan.kursi_terpakai_armada
        master.rutin_dipakai = pemesanan.rutin_punya_pemesanan

    @classmethod
    def buat(cls, folder: Path | None = None, jam: Callable[[], datetime] = datetime.now,
             contoh: bool = True) -> "KonteksAplikasi":
        """Muat data dari `folder` (default: folder data proyek).

        Pertama kali dijalankan, data contoh dibuat otomatis bila `contoh=True`.
        """
        folder = Path(folder) if folder else FOLDER_DATA
        master = LayananMaster(folder / "master.json")
        baru = not master.ada_data()
        if baru:
            if contoh:
                data_awal.isi_master(master)
        else:
            master.muat()
        jadwal = LayananJadwal(master, jam)
        pemesanan = LayananPemesanan(layanan_jadwal=jadwal, jam=jam,
                                     file_data=folder / "pemesanan.json")
        ctx = cls(master, jadwal, pemesanan)
        if baru and contoh:
            pemesanan.daftar_pemesanan.clear()          # abaikan sisa data lama yang tak cocok
            pemesanan._nomor_booking = 1
            data_awal.isi_pemesanan_contoh(master, jadwal, pemesanan)
            master.simpan()
        data_awal.pastikan_akun_demo(master)
        data_awal.pastikan_pengingat_demo(master, jadwal, pemesanan)
        return ctx
