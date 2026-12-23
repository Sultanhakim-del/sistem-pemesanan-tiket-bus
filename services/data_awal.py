"""Data contoh agar aplikasi langsung bisa dicoba saat pertama dijalankan."""

from datetime import date, datetime, time, timedelta

from models import Pelanggan
from .layanan_jadwal import LayananJadwal
from .layanan_master import LayananMaster
from .layanan_pemesanan import LayananPemesanan, METODE_BAYAR

SEMUA_HARI = set(range(7))
SELANG_SELING = {0, 2, 4}        # Sen, Rab, Jum
SELANG_SELING_2 = {1, 3, 5}      # Sel, Kam, Sab
AKHIR_PEKAN = {4, 5, 6}
HARI_KERJA = {0, 1, 2, 3, 4}
JUM_SEN = {4, 5, 6, 0}

# kode, nama, kota basis, kontak, faktor tarif (%), rating
DATA_PO = [
    ("CNU", "Cahaya Nusantara", "Jakarta", "021-5550101", 110, 4.7),
    ("HMU", "Harapan Mulia", "Semarang", "024-5550202", 100, 4.4),
    ("BTM", "Bintang Timur", "Surabaya", "031-5550303", 100, 4.5),
    ("RJP", "Rajawali Prima", "Solo", "0271-5550404", 90, 4.1),
    ("LST", "Lintas Selatan Trans", "Yogyakarta", "0274-5550505", 100, 4.3),
    ("SMJ", "Samudra Jaya", "Malang", "0341-5550606", 120, 4.8),
]

# PO -> jumlah armada tiap jenis
DATA_ARMADA = {
    "CNU": {"Eksekutif": 6, "VIP": 6},
    "HMU": {"Eksekutif": 4, "Ekonomi": 6},
    "BTM": {"Eksekutif": 8, "Ekonomi": 3, "Sleeper": 2},
    "RJP": {"Ekonomi": 13},
    "LST": {"Eksekutif": 12, "Ekonomi": 8},
    "SMJ": {"VIP": 6, "Sleeper": 2, "Eksekutif": 4},
}
AWALAN_PLAT = {"CNU": "B", "HMU": "H", "BTM": "L", "RJP": "AD", "LST": "AB", "SMJ": "N"}

DATA_RUTE = [
    ("R01", "Lintas Utara (Tol Trans Jawa)",
     ["Jakarta", "Cirebon", "Tegal", "Pekalongan", "Semarang", "Solo", "Madiun", "Surabaya"]),
    ("R02", "Lintas Selatan",
     ["Jakarta", "Purwakarta", "Bandung", "Tasikmalaya", "Purwokerto", "Yogyakarta",
      "Solo", "Madiun", "Kediri", "Surabaya"]),
    ("R03", "Jakarta - Malang",
     ["Jakarta", "Cirebon", "Tegal", "Pekalongan", "Semarang", "Solo", "Madiun", "Kediri", "Malang"]),
    ("R04", "Jakarta - Bandung", ["Jakarta", "Purwakarta", "Bandung"]),
    ("R05", "Bandung - Semarang", ["Bandung", "Cirebon", "Tegal", "Pekalongan", "Semarang"]),
    ("R06", "Surabaya - Jember", ["Surabaya", "Probolinggo", "Lumajang", "Jember"]),
    ("R08", "Surabaya - Denpasar", ["Surabaya", "Probolinggo", "Jember", "Banyuwangi", "Denpasar"]),
    ("R09", "Malang - Denpasar", ["Malang", "Lumajang", "Jember", "Banyuwangi", "Denpasar"]),
    ("R10", "Jakarta - Denpasar",
     ["Jakarta", "Cirebon", "Tegal", "Pekalongan", "Semarang", "Solo", "Madiun", "Surabaya",
      "Probolinggo", "Jember", "Banyuwangi", "Denpasar"]),
    ("R11", "Yogyakarta - Surabaya", ["Yogyakarta", "Solo", "Madiun", "Kediri", "Surabaya"]),
    ("R12", "Yogyakarta - Malang", ["Yogyakarta", "Solo", "Madiun", "Kediri", "Malang"]),
    ("R13", "Yogyakarta - Denpasar",
     ["Yogyakarta", "Solo", "Madiun", "Kediri", "Malang", "Lumajang", "Jember", "Banyuwangi",
      "Denpasar"]),
    ("R14", "Tasikmalaya - Semarang", ["Tasikmalaya", "Purwokerto", "Tegal", "Pekalongan", "Semarang"]),
    ("R15", "Jakarta - Yogyakarta (Selatan)",
     ["Jakarta", "Purwakarta", "Bandung", "Tasikmalaya", "Purwokerto", "Yogyakarta"]),
    ("R16", "Semarang - Surabaya (Pantura)", ["Semarang", "Surabaya"]),
    ("R17", "Surabaya - Malang", ["Surabaya", "Malang"]),
    ("R18", "Malang - Jember (Tapal Kuda)", ["Malang", "Probolinggo", "Lumajang", "Jember"]),
    ("R19", "Bandung - Denpasar",
     ["Bandung", "Tasikmalaya", "Purwokerto", "Yogyakarta", "Solo", "Madiun", "Kediri",
      "Malang", "Lumajang", "Jember", "Banyuwangi", "Denpasar"]),
    ("R20", "Jakarta - Semarang (via Purwakarta)",
     ["Jakarta", "Purwakarta", "Cirebon", "Tegal", "Pekalongan", "Semarang"]),
    ("R21", "Tasikmalaya - Cirebon", ["Tasikmalaya", "Purwokerto", "Cirebon"]),
    ("R22", "Cirebon - Yogyakarta", ["Cirebon", "Purwokerto", "Yogyakarta"]),
    ("R23", "Tegal - Yogyakarta", ["Tegal", "Pekalongan", "Semarang", "Yogyakarta"]),
    ("R24", "Kediri - Probolinggo", ["Kediri", "Malang", "Probolinggo"]),
    ("R25", "Jakarta - Denpasar (Selatan)",
     ["Jakarta", "Purwakarta", "Bandung", "Tasikmalaya", "Purwokerto", "Yogyakarta", "Solo",
      "Madiun", "Kediri", "Malang", "Lumajang", "Jember", "Banyuwangi", "Denpasar"]),
    ("R26", "Semarang - Denpasar (Pantura)",
     ["Semarang", "Surabaya", "Probolinggo", "Lumajang", "Jember", "Banyuwangi", "Denpasar"]),
    ("R27", "Jakarta - Jember (via Lumajang)",
     ["Jakarta", "Cirebon", "Tegal", "Pekalongan", "Semarang", "Surabaya", "Probolinggo",
      "Lumajang", "Jember"]),
    ("R28", "Jakarta - Probolinggo (Selatan)",
     ["Jakarta", "Purwakarta", "Bandung", "Tasikmalaya", "Purwokerto", "Yogyakarta", "Solo",
      "Madiun", "Kediri", "Malang", "Probolinggo"]),
    # Pengganti R07 (Surabaya - Banyuwangi): ruas kedua dari rute sambungan
    # Surabaya -> Jember (R06) lalu Jember -> Banyuwangi (R29).
    ("R29", "Jember - Banyuwangi", ["Jember", "Banyuwangi"]),
]

# rute, PO, jenis armada, jam arah maju, jam arah balik, hari operasi
DATA_JADWAL = [
    ("R04", "CNU", "Eksekutif", "06:00", "06:30", SEMUA_HARI),
    ("R04", "RJP", "Ekonomi", "08:00", "09:00", HARI_KERJA),
    ("R04", "CNU", "Eksekutif", "13:00", "14:00", SEMUA_HARI),
    ("R04", "CNU", "VIP", "17:00", "18:00", JUM_SEN),
    ("R04", "RJP", "Ekonomi", "20:30", "21:00", AKHIR_PEKAN),
    ("R06", "BTM", "Eksekutif", "08:00", "09:00", SEMUA_HARI),
    ("R06", "BTM", "Ekonomi", "13:00", "14:00", HARI_KERJA),
    ("R06", "RJP", "Ekonomi", "19:30", "20:00", SEMUA_HARI),
    ("R08", "BTM", "Sleeper", "19:00", "18:00", SEMUA_HARI),
    ("R08", "SMJ", "VIP", "20:00", "19:00", {1, 3, 4, 5, 6}),
    ("R09", "SMJ", "Sleeper", "18:30", "17:30", {0, 2, 4, 5, 6}),
    ("R10", "CNU", "VIP", "08:00", "08:00", SELANG_SELING),
    ("R10", "SMJ", "VIP", "17:00", "17:00", SELANG_SELING_2),
    ("R01", "CNU", "Eksekutif", "16:00", "17:00", SEMUA_HARI),
    ("R01", "HMU", "Eksekutif", "18:00", "18:30", SEMUA_HARI),
    ("R01", "RJP", "Ekonomi", "15:00", "15:30", HARI_KERJA),
    ("R01", "CNU", "VIP", "19:30", "19:00", JUM_SEN),
    ("R02", "LST", "Eksekutif", "14:00", "15:00", SEMUA_HARI),
    ("R02", "LST", "Ekonomi", "17:00", "16:00", SEMUA_HARI),
    ("R03", "HMU", "Ekonomi", "16:30", "16:00", HARI_KERJA),
    ("R03", "BTM", "Eksekutif", "17:30", "17:00", SEMUA_HARI),
    ("R05", "HMU", "Ekonomi", "07:00", "12:00", SEMUA_HARI),
    ("R05", "RJP", "Ekonomi", "19:00", "20:00", {4, 5, 6, 0}),
    ("R11", "LST", "Eksekutif", "07:00", "13:00", SEMUA_HARI),
    ("R11", "RJP", "Ekonomi", "10:00", "09:00", SEMUA_HARI),
    ("R11", "BTM", "Eksekutif", "21:00", "20:30", AKHIR_PEKAN),
    ("R12", "LST", "Ekonomi", "09:30", "10:00", HARI_KERJA),
    ("R12", "SMJ", "Eksekutif", "20:00", "19:30", SEMUA_HARI),
    ("R13", "LST", "Eksekutif", "12:00", "12:00", SELANG_SELING_2),
    ("R14", "HMU", "Ekonomi", "06:00", "13:00", SEMUA_HARI),
    ("R15", "LST", "Eksekutif", "19:00", "18:00", SEMUA_HARI),
    ("R15", "RJP", "Ekonomi", "20:00", "19:30", {5, 6}),
    ("R16", "HMU", "Eksekutif", "08:00", "08:30", SEMUA_HARI),
    ("R16", "RJP", "Ekonomi", "21:00", "21:30", {1, 3, 5, 6}),
    ("R17", "BTM", "Eksekutif", "06:00", "07:00", SEMUA_HARI),
    ("R17", "SMJ", "Eksekutif", "15:00", "16:00", JUM_SEN),
    ("R18", "SMJ", "Eksekutif", "09:00", "10:00", SEMUA_HARI),
    ("R19", "LST", "Eksekutif", "10:00", "10:00", SELANG_SELING),
    ("R20", "HMU", "Eksekutif", "21:00", "20:00", HARI_KERJA),
    ("R21", "RJP", "Ekonomi", "07:00", "13:00", SEMUA_HARI),
    ("R22", "LST", "Ekonomi", "08:00", "14:00", {0, 2, 4, 6}),
    ("R23", "HMU", "Ekonomi", "22:00", "21:00", {1, 3, 5}),
    ("R24", "SMJ", "Eksekutif", "08:00", "08:30", SEMUA_HARI),
    ("R25", "LST", "Eksekutif", "08:00", "08:00", SELANG_SELING_2),
    ("R26", "BTM", "Eksekutif", "14:00", "14:00", SEMUA_HARI),
    ("R27", "CNU", "Eksekutif", "06:00", "06:00", SELANG_SELING_2),
    ("R28", "LST", "Ekonomi", "07:30", "07:30", SELANG_SELING),
    ("R29", "SMJ", "VIP", "14:00", "08:00", SEMUA_HARI),
    ("R29", "BTM", "Ekonomi", "16:00", "10:30", SEMUA_HARI),
]


def isi_master(master: LayananMaster) -> None:
    """Isi PO, armada, rute, jadwal rutin, dan akun admin awal."""
    master.mode_demo = True
    for kode, nama, basis, kontak, faktor, rating in DATA_PO:
        master.tambah_po(nama, basis, kontak, faktor, rating, kode=kode)

    nomor = 0
    for kode_po, jenis_jumlah in DATA_ARMADA.items():
        for jenis, jumlah in jenis_jumlah.items():
            for _ in range(jumlah):
                nomor += 1
                plat = f"{AWALAN_PLAT[kode_po]} {7000 + nomor * 37} {kode_po[:2]}"
                master.tambah_armada(kode_po, jenis, plat)

    for kode, nama, kota in DATA_RUTE:
        master.tambah_rute(nama, kota, kode=kode)

    for kode_rute, kode_po, jenis, jam_f, jam_b, hari in DATA_JADWAL:
        for balik, jam in ((False, jam_f), (True, jam_b)):
            armada = _armada_bebas(master, kode_rute, balik, kode_po, jenis, jam, hari)
            master.tambah_rutin(kode_rute, balik, kode_po, armada.kode, jam, set(hari))

    master.tambah_admin("admin", "Administrator", "admin123")
    master.simpan()


def _armada_bebas(master, kode_rute, balik, kode_po, jenis, jam, hari):
    """Pilih armada PO sejenis yang jadwalnya tidak berimpitan."""
    from models import JadwalRutin
    rute = master.daftar_rute[kode_rute]
    po = master.daftar_po[kode_po]
    for armada in master.armada_po(kode_po):
        if armada.jenis != jenis:
            continue
        calon = JadwalRutin("TMP", rute, balik, po, armada, jam, set(hari))
        if master.bentrok_armada(calon) is None:
            return armada
    raise RuntimeError(f"Armada {jenis} {kode_po} tidak cukup untuk {kode_rute} {jam}")


# ── Pemesanan contoh ──────────────────────────────────────────────────
PELANGGAN_CONTOH = [
    ("Rani Kusuma", "081200000001", "rani@contoh.id"),
    ("Budi Santoso", "081200000002", ""),
    ("Siti Rahma", "081200000003", "siti@contoh.id"),
    ("Agus Wijaya", "081200000004", ""),
    ("Dewi Lestari", "081200000005", "dewi@contoh.id"),
    ("Hendra Putra", "081200000006", ""),
    ("Maya Anggraini", "081200000007", ""),
    ("Fajar Nugroho", "081200000008", "fajar@contoh.id"),
    ("Lina Marlina", "081200000009", ""),
    ("Tono Wibowo", "081200000010", ""),
]

# pemesan(indeks), asal, tujuan, selisih hari berangkat, pilihan jadwal, nama penumpang, dipesan n hari lalu, batal?
PEMESANAN_CONTOH = [
    (0, "Surabaya", "Jember", 1, -1, ["Rani Kusuma", "Dimas Kusuma"], 3, False),
    (0, "Jember", "Surabaya", 4, 0, ["Rani Kusuma"], 1, False),
    (0, "Jakarta", "Bandung", -6, 0, ["Rani Kusuma"], 9, False),
    (1, "Jakarta", "Surabaya", 2, 0, ["Budi Santoso", "Ani Santoso"], 2, False),
    (2, "Yogyakarta", "Malang", 3, 0, ["Siti Rahma", "Rudi Rahma", "Nadia Rahma"], 5, False),
    (3, "Surabaya", "Denpasar", 5, 0, ["Agus Wijaya"], 0, False),
    (4, "Bandung", "Semarang", 1, 0, ["Dewi Lestari", "Wulan Lestari"], 4, True),
    (5, "Malang", "Denpasar", 6, 0, ["Hendra Putra"], 1, False),
    (6, "Semarang", "Surabaya", -3, 0, ["Maya Anggraini"], 6, False),
    (7, "Jakarta", "Denpasar", 7, 0, ["Fajar Nugroho", "Intan Nugroho"], 2, False),
    (8, "Probolinggo", "Lumajang", 2, 0, ["Lina Marlina"], 0, False),
    (9, "Solo", "Jakarta", 4, 0, ["Tono Wibowo"], 3, True),
    (1, "Surabaya", "Jember", 3, 1, ["Budi Santoso"], 0, False),
    (6, "Jakarta", "Bandung", 2, 2, ["Maya Anggraini", "Rina Anggraini"], 1, False),
]


def _jadwal_untuk(jadwal_svc: LayananJadwal, asal, tujuan, tgl, pilihan):
    """Cari jadwal pada tanggal itu; maju ke hari berikutnya bila tak ada layanan."""
    for tambah in range(8):
        hari = tgl + timedelta(days=tambah)
        cocok = [j for j in jadwal_svc.jadwal_pada(hari) if j.rute_obj.melayani(asal, tujuan)]
        if cocok:
            return cocok[pilihan] if -len(cocok) <= pilihan < len(cocok) else cocok[0]
    raise RuntimeError(f"Tidak ada layanan {asal} -> {tujuan}")


def isi_pemesanan_contoh(master: LayananMaster, jadwal_svc: LayananJadwal,
                         pemesanan: LayananPemesanan) -> None:
    sekarang = jadwal_svc.sekarang()
    pelanggan = [master.daftarkan_pelanggan(Pelanggan(n, t, e)) for n, t, e in PELANGGAN_CONTOH]
    for i, (idx, asal, tujuan, selisih, pilihan, nama, lalu, batal) in enumerate(PEMESANAN_CONTOH):
        tgl = sekarang.date() + timedelta(days=selisih)
        jadwal = _jadwal_untuk(jadwal_svc, asal, tujuan, tgl, pilihan)
        saat_pesan = datetime.combine(sekarang.date() - timedelta(days=lalu),
                                      time(9 + i % 8, (i * 13) % 60))
        saat_pesan = min(saat_pesan, sekarang)
        bebas = [t.nomor_kursi for t in jadwal.tiket_tersedia()]
        awal = (i * 5) % max(1, len(bebas) - len(nama))
        kursi = bebas[awal:awal + len(nama)]
        b = pemesanan.pesan_banyak(jadwal, list(zip(kursi, nama)), pelanggan[idx],
                                   asal, tujuan, METODE_BAYAR[i % len(METODE_BAYAR)],
                                   sekarang=saat_pesan)
        if batal:
            pemesanan.batalkan_booking(b.kode_booking)


AKUN_DEMO_TELEPON = "081200000001"
AKUN_DEMO_SANDI = "demo123"


def pastikan_akun_demo(master: LayananMaster) -> None:
    """Akun demo (Rani Kusuma) diberi kata sandi agar dapat dipakai untuk Sign In."""
    if not master.mode_demo or AKUN_DEMO_TELEPON not in master.daftar_pelanggan:
        return
    if not master.punya_sandi_pelanggan(AKUN_DEMO_TELEPON):
        master.atur_sandi_pelanggan(AKUN_DEMO_TELEPON, AKUN_DEMO_SANDI)


def pastikan_pengingat_demo(master: LayananMaster, jadwal_svc: LayananJadwal,
                            pemesanan: LayananPemesanan) -> None:
    """Pastikan akun demo punya perjalanan besok (agar pengingat dapat dicoba)."""
    if not master.mode_demo:
        return
    rani = master.daftar_pelanggan.get("081200000001")
    if rani is None:
        return
    sekarang = jadwal_svc.sekarang()
    besok = sekarang.date() + timedelta(days=1)
    for b in pemesanan.booking_pelanggan(rani):
        if b.status == "AKTIF" and b.waktu_naik and b.waktu_naik.date() == besok:
            return
    jadwal = _jadwal_untuk(jadwal_svc, "Surabaya", "Jember", besok, -1)
    if jadwal.tanggal != besok:
        return
    bebas = [t.nomor_kursi for t in jadwal.tiket_tersedia()][:2]
    if len(bebas) == 2:
        pemesanan.pesan_banyak(jadwal, list(zip(bebas, ["Rani Kusuma", "Dimas Kusuma"])),
                               rani, "Surabaya", "Jember", METODE_BAYAR[0])
