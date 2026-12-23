"""Ringkasan operasional untuk dashboard admin.

PENTING: agen hanya menjadi perantara pemesanan. Layanan ini sengaja tidak
menghitung pendapatan, omzet, keuntungan, atau nilai uang apa pun.
"""

from datetime import date, timedelta

from models import STATUS_AKTIF, STATUS_DIBATALKAN, STATUS_SELESAI
from .layanan_jadwal import LayananJadwal
from .layanan_master import LayananMaster
from .layanan_pemesanan import LayananPemesanan


class LayananStatistik:
    def __init__(self, master: LayananMaster, jadwal: LayananJadwal,
                 pemesanan: LayananPemesanan):
        self.master, self.jadwal, self.pemesanan = master, jadwal, pemesanan

    def status_pemesanan(self) -> dict[str, int]:
        sekarang = self.jadwal.sekarang()
        hitung = {STATUS_AKTIF: 0, STATUS_SELESAI: 0, STATUS_DIBATALKAN: 0}
        for b in self.pemesanan.daftar_pemesanan:
            hitung[b.status_tampil(sekarang)] += 1
        return hitung

    def ringkasan(self) -> dict[str, int]:
        m, status = self.master, self.status_pemesanan()
        pelanggan = {p.telepon for p in self.pemesanan.pelanggan_unik()} | set(m.daftar_pelanggan)
        return {
            "pemesanan": len(self.pemesanan.daftar_pemesanan),
            "pemesanan_aktif": status[STATUS_AKTIF],
            "pemesanan_selesai": status[STATUS_SELESAI],
            "pemesanan_dibatalkan": status[STATUS_DIBATALKAN],
            "pelanggan": len(pelanggan),
            "po_mitra": sum(1 for p in m.daftar_po.values() if p.aktif),
            "po_total": len(m.daftar_po),
            "armada": len(m.daftar_armada),
            "armada_aktif": sum(1 for a in m.daftar_armada.values() if a.aktif),
            "armada_perawatan": sum(1 for a in m.daftar_armada.values() if not a.aktif),
            "rute": len(m.daftar_rute),
            "jadwal_aktif": sum(1 for r in m.daftar_rutin.values() if r.beroperasi),
            "keberangkatan_hari_ini": len(self.jadwal.jadwal_pada(self.jadwal.sekarang().date())),
        }

    def pemesanan_per_hari(self, jumlah_hari: int = 7) -> list[tuple[date, int]]:
        """Jumlah pemesanan dibuat per hari (hitungan, bukan nilai uang)."""
        akhir = self.jadwal.sekarang().date()
        awal = akhir - timedelta(days=jumlah_hari - 1)
        hitung = {awal + timedelta(days=i): 0 for i in range(jumlah_hari)}
        for b in self.pemesanan.daftar_pemesanan:
            if b.waktu_pesan.date() in hitung:
                hitung[b.waktu_pesan.date()] += 1
        return list(hitung.items())

    def per_po(self) -> list[dict]:
        hasil = []
        for po in self.master.daftar_po.values():
            booking = [b for b in self.pemesanan.daftar_pemesanan
                       if b.jadwal is not None and getattr(b.jadwal.po, "kode", None) == po.kode]
            hasil.append({
                "po": po, "armada": len(po.daftar_armada),
                "jadwal": sum(1 for r in self.master.daftar_rutin.values()
                              if r.po.kode == po.kode and r.beroperasi),
                "pemesanan": len(booking),
            })
        return sorted(hasil, key=lambda d: d["po"].nama)

    def keberangkatan(self, tgl: date):
        return self.jadwal.jadwal_pada(tgl)

    def pemesanan_terbaru(self, n: int = 6):
        return sorted(self.pemesanan.daftar_pemesanan,
                      key=lambda b: b.waktu_pesan, reverse=True)[:n]

    def keterisian(self, tgl: date) -> tuple[int, int]:
        """(kursi terisi, total kursi) seluruh keberangkatan pada satu tanggal."""
        js = self.jadwal.jadwal_pada(tgl)
        return sum(j.jumlah_terisi for j in js), sum(j.kapasitas for j in js)
