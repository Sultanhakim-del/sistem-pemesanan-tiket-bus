"""Masuk (Sign In) dan daftar (Sign Up) ke aplikasi sebagai pelanggan atau admin."""

from models import Admin, Pelanggan
from utils import normalisasi_telepon
from .layanan_master import LayananMaster

MIN_SANDI = 6


class LayananAkun:
    def __init__(self, master: LayananMaster):
        self.master = master

    def masuk_admin(self, username: str, password: str) -> Admin:
        admin = self.master.daftar_admin.get((username or "").strip().lower())
        if admin is None or not admin.cocok(password or ""):
            raise ValueError("Username atau kata sandi salah.")
        return admin

    def masuk_pelanggan(self, nama: str, telepon: str, email: str = "") -> Pelanggan:
        """Pelanggan dikenali dari nomor telepon; akun baru dibuat otomatis."""
        pelanggan = Pelanggan(nama, telepon, email)
        return self.master.daftarkan_pelanggan(pelanggan)

    # ── Sign Up / Sign In pelanggan ──────────────────────────────────
    def buat_akun_pelanggan(self, nama: str, telepon: str, email: str, password: str,
                         ulangi_password: str) -> Pelanggan:
        """Sign Up: buat akun pelanggan dengan kata sandi, lalu kembalikan akunnya."""
        pelanggan = Pelanggan(nama, telepon, email)          # memvalidasi nama/telepon/email
        if len(password or "") < MIN_SANDI:
            raise ValueError(f"Kata sandi minimal {MIN_SANDI} karakter.")
        if password != ulangi_password:
            raise ValueError("Konfirmasi kata sandi tidak sama.")
        if self.master.punya_sandi_pelanggan(pelanggan.telepon):
            raise ValueError("Nomor telepon sudah terdaftar. Silakan Sign In.")
        # Nomor yang hanya pernah dipakai memesan (belum punya kata sandi) boleh diklaim.
        pelanggan = self.master.daftarkan_pelanggan(pelanggan)
        self.master.atur_sandi_pelanggan(pelanggan.telepon, password)
        return pelanggan

    def masuk_pelanggan_sandi(self, telepon: str, password: str) -> Pelanggan:
        """Sign In: nomor telepon + kata sandi."""
        nomor = normalisasi_telepon(telepon)
        pelanggan = self.master.daftar_pelanggan.get(nomor)
        if pelanggan is None:
            raise ValueError("Nomor telepon atau kata sandi salah.")
        if not self.master.punya_sandi_pelanggan(nomor):
            raise ValueError("Akun ini belum memiliki kata sandi. "
                             "Silakan Sign Up dengan nomor yang sama.")
        if not self.master.cocok_sandi_pelanggan(nomor, password or ""):
            raise ValueError("Nomor telepon atau kata sandi salah.")
        return pelanggan
