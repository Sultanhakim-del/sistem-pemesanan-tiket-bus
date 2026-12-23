"""Antarmuka terminal alternatif (memakai layanan agen yang sama dengan GUI)."""

from datetime import date, datetime, timedelta

from models import Pelanggan
from services.konteks import KonteksAplikasi
from utils import format_durasi, format_jam, format_rupiah, format_tanggal


def pilih_kota(ctx, label: str) -> str:
    nama = ctx.master.jaringan.nama_kota()
    kata = input(f"{label} (ketik sebagian nama, mis. 'sura'): ").strip().lower()
    cocok = [n for n in nama if kata in n.lower()]
    if not cocok:
        raise ValueError("Kota tidak ditemukan. Pilihan: " + ", ".join(nama))
    return cocok[0] if len(cocok) == 1 else cocok[int(input("Pilih " + ", ".join(
        f"{i}={n}" for i, n in enumerate(cocok, 1)) + ": ")) - 1]


def ambil_tanggal(ctx) -> date:
    teks = input("Tanggal (YYYY-MM-DD, kosong = besok): ").strip()
    return ctx.jadwal.sekarang().date() + timedelta(days=1) if not teks else datetime.strptime(teks, "%Y-%m-%d").date()


def cari_dan_pesan(ctx) -> None:
    asal, tujuan, tgl = pilih_kota(ctx, "Kota asal"), pilih_kota(ctx, "Kota tujuan"), ambil_tanggal(ctx)
    hasil = ctx.jadwal.cari(asal, tujuan, tgl)
    if not hasil:
        print("Tidak ada bus pada tanggal itu.")
        return
    print(f"\n{asal} → {tujuan}, {format_tanggal(tgl)}")
    for i, p in enumerate(hasil, 1):
        print(f"{i:>2}. {format_jam(p.berangkat)}→{format_jam(p.tiba)} {format_durasi(p.durasi_menit):>7} "
              f"{p.po.nama:<22}{p.kelas:<10}{format_rupiah(p.harga):>11}  sisa {p.kursi_tersedia}")
    p = hasil[int(input("Pilih nomor bus (0 = batal): ") or 0) - 1]
    print("Kursi tersedia:", " ".join(t.nomor_kursi for t in p.jadwal.tiket_tersedia()))
    kursi = input("Pilih kursi (pisahkan spasi, mis. 3A 3B): ").upper().split()
    pasangan = [(k, input(f"Nama penumpang kursi {k}: ")) for k in kursi]
    pemesan = Pelanggan(input("Nama pemesan: "), input("No. telepon: "))
    b = ctx.pemesanan.pesan_banyak(p.jadwal, pasangan, pemesan, asal, tujuan)
    ctx.master.daftarkan_pelanggan(pemesan)
    print(f"\nBerhasil! Kode booking {b.kode_booking}, kursi {', '.join(b.kursi)}, total {format_rupiah(b.total)}")


def rekomendasi(ctx) -> None:
    asal, tujuan = pilih_kota(ctx, "Kota asal"), pilih_kota(ctx, "Kota tujuan")
    for o in ctx.master.jaringan.rekomendasi(asal, tujuan):
        print(f"\n[{o.label}] {format_durasi(o.durasi_menit)} · {o.jarak_km} km · {o.jalur}")
        print("  Melewati:", " → ".join(o.titik_lewat()))


def cari_booking(ctx) -> None:
    b = ctx.pemesanan.cari_booking(input("Kode booking: "))
    if b is None:
        print("Tidak ditemukan.")
        return
    print(f"{b.kode_booking} | {b.kota_naik} → {b.kota_turun} | {format_jam(b.waktu_naik)} | "
          f"kursi {', '.join(b.kursi)} | {b.status_tampil()} | {format_rupiah(b.total)}")


def main() -> None:
    ctx = KonteksAplikasi.buat()
    aksi = {"1": cari_dan_pesan, "2": rekomendasi, "3": cari_booking}
    while True:
        print("\nSukses Lancar Rejeki Travel\n1. Cari bus & pesan tiket\n2. Rekomendasi rute\n3. Cari booking\n0. Keluar")
        pilihan = input("Pilih: ").strip()
        if pilihan == "0":
            break
        try:
            aksi.get(pilihan, lambda _c: print("Pilihan tidak dikenal."))(ctx)
        except (ValueError, IndexError) as exc:
            print(f"Input tidak valid: {exc}")


if __name__ == "__main__":
    main()
