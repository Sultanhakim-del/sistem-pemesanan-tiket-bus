"""Pengguna sistem: pelanggan (user) dan admin agen."""

import hashlib
import hmac
import os
from abc import ABC, abstractmethod

from utils import normalisasi_telepon, valid_email, valid_nama, valid_telepon


class Pengguna(ABC):
    def __init__(self, nama: str):
        if not valid_nama(nama):
            raise ValueError("Nama wajib diisi.")
        self.nama = nama.strip()

    @property
    @abstractmethod
    def peran(self) -> str:
        """'pelanggan' atau 'admin' - menentukan tampilan yang dibuka."""


class Pelanggan(Pengguna):
    """Pelanggan dikenali dari nomor telepon."""

    def __init__(self, nama: str, telepon: str, email: str = ""):
        super().__init__(nama)
        if not valid_telepon(telepon):
            raise ValueError("Nomor telepon tidak valid (contoh: 081234567890).")
        if not valid_email(email):
            raise ValueError("Format email tidak valid.")
        self.telepon = normalisasi_telepon(telepon)
        self.email = email.strip()

    @property
    def peran(self) -> str:
        return "pelanggan"

    def __eq__(self, lain) -> bool:
        return isinstance(lain, Pelanggan) and lain.telepon == self.telepon

    def __hash__(self) -> int:
        return hash(self.telepon)

    def ke_dict(self) -> dict:
        return {"nama": self.nama, "telepon": self.telepon, "email": self.email}

    @classmethod
    def dari_dict(cls, d: dict) -> "Pelanggan":
        return cls(d["nama"], d["telepon"], d.get("email", ""))


class Admin(Pengguna):
    """Admin agen. Kata sandi disimpan sebagai hash, bukan teks biasa."""

    def __init__(self, username: str, nama: str, garam_hex: str, hash_hex: str):
        super().__init__(nama)
        self.username = username.strip().lower()
        self._garam = garam_hex
        self._hash = hash_hex

    @property
    def peran(self) -> str:
        return "admin"

    @staticmethod
    def _hitung(password: str, garam: bytes) -> str:
        return hashlib.pbkdf2_hmac("sha256", password.encode(), garam, 120_000).hex()

    @classmethod
    def buat(cls, username: str, nama: str, password: str) -> "Admin":
        garam = os.urandom(16)
        return cls(username, nama, garam.hex(), cls._hitung(password, garam))

    def cocok(self, password: str) -> bool:
        return hmac.compare_digest(
            self._hitung(password, bytes.fromhex(self._garam)), self._hash)

    def ke_dict(self) -> dict:
        return {"username": self.username, "nama": self.nama,
                "garam": self._garam, "hash": self._hash}

    @classmethod
    def dari_dict(cls, d: dict) -> "Admin":
        return cls(d["username"], d["nama"], d["garam"], d["hash"])
