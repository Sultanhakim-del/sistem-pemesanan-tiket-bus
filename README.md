# Sistem Agen Tiket Bus Multi-PO

Aplikasi desktop (Python + CustomTkinter) untuk **agen perjalanan bus** yang memasarkan tiket dari
**banyak PO** sekaligus. Dikembangkan dari proyek pemesanan tiket satu PO: struktur OOP lama
(`Tiket`, `Jadwal`, `POBus`, `Pemesanan`, `LayananPemesanan`) dipertahankan dan diperluas.

## Dua tampilan terpisah

| Pelanggan (user) | Admin |
|---|---|
| Cari bus (kota asal, tujuan, tanggal), rekomendasi rute di peta, bandingkan harga & fasilitas antar-PO, denah kursi visual (multi-kursi), data penumpang & pembayaran, e-tiket + kode booking, Tiket Saya, **pengingat perjalanan** (H-3, besok, hari ini) | Dashboard, **jadwal berbentuk kalender**, pemesanan, mitra PO, armada & tata letak kursi, rute, pelanggan |

Dashboard admin hanya memuat data operasional (jumlah pemesanan, pelanggan, PO mitra, armada, rute,
status pemesanan). **Tidak ada pendapatan, omzet, keuntungan, maupun grafik pemasukan**, karena agen
hanya perantara (diuji otomatis).

### Jadwal berbentuk kalender (admin)
Klik tanggal pada kalender untuk melihat **arah mana saja yang tersedia** pada tanggal itu, lengkap dengan
PO, kelas armada, dan keterisian kursi. Warna sel menunjukkan keramaian keberangkatan. Tab *Pola jadwal*
untuk menambah/mengubah/menonaktifkan jadwal rutin (hari operasi bebas dipilih).

### Rute seperti aplikasi peta
Jaringan 20 kota Jawa–Bali. Untuk sembarang pasangan kota sistem memberi hingga 3 opsi jalur
(**Tercepat / Terpendek / Alternatif**) di peta beserta **kota yang dilewati**. Bus melayani semua kota
pada jalurnya, jadi penumpang dapat naik/turun di kota perantara (harga dihitung sebanding jarak).
Data contoh dibuat agar **setiap pasangan kota memiliki layanan langsung**.

### Armada & kursi
Jenis armada (polimorfisme): Ekonomi, Eksekutif, VIP, Sleeper — masing-masing punya kelas tiket,
fasilitas, dan denah bawaan. Admin dapat menambah/mengurangi baris, mengganti susunan (1-1, 2-1, 2-2, 2-3),
dan menonaktifkan kursi tertentu. Perubahan ditolak bila kursi yang akan dihapus sudah dipesan.

## Menjalankan

```bash
python -m pip install -r requirements.txt
python main.py
```

Pertama kali dijalankan, data contoh dibuat otomatis di `data/` (6 PO, 80 armada, 28 rute, 98 jadwal rutin,
14 pemesanan). Hapus `data/master.json` dan isi `data/pemesanan.json` dengan `[]` untuk mengulang dari awal.

Akun contoh:
- **Admin:** `admin` / `admin123` (kata sandi disimpan sebagai hash PBKDF2)
- **Pelanggan:** tab **Sign In** (nomor telepon + kata sandi) dan **Sign Up** (nama, nomor telepon,
  email opsional, kata sandi min. 6 karakter). Tombol *Pakai akun demo* mengisi Rani Kusuma,
  `081200000001` / `demo123` — punya perjalanan besok agar pengingat dapat dicoba. Kata sandi pelanggan
  disimpan sebagai hash PBKDF2 di `data/master.json`, terpisah dari data pemesanan.

### Rute sambungan
Rute langsung khusus Surabaya - Banyuwangi (R07) dihapus. Untuk pasangan ini (dua arah) hasil pencarian
menampilkan **rekomendasi rute sambungan via Jember**: Surabaya → Jember (R06) lalu Jember → Banyuwangi
(R29), dengan jeda pindah bus 30 menit – 6 jam dan tombol *Pilih Kursi Leg 1* / *Leg 2*. Pasangan dan kota
transit diatur pada `SAMBUNGAN` di `services/layanan_jadwal.py`.

Terminal: `python cli.py` (cari bus, rekomendasi rute, pesan multi-kursi, cari booking).

## Struktur

```text
main.py, cli.py
models/      Tiket (+Eksekutif/Sleeper), Armada (+4 jenis), TataLetakKursi, Kota/Ruas/Rute,
             POBus, Jadwal & JadwalRutin, Pemesanan, ItemPemesanan, Pengguna (Pelanggan/Admin)
services/    JaringanJalan (rekomendasi rute), LayananMaster (PO/armada/rute/jadwal + validasi),
             LayananJadwal (kalender, pencarian, filter, banding), LayananPemesanan (multi-kursi, refund),
             LayananPengingat, LayananStatistik, LayananAkun, KonteksAplikasi (perakit), data_awal
ui/          app.py (pindah tampilan), layar_masuk.py, pelanggan/*, admin/*,
             widget: peta.py, denah.py, kalender.py, grafik.py, tiket_view.py, tema.py
utils/       validasi, format Rupiah/tanggal, penyimpanan JSON atomik
tests/       unit + uji antarmuka
```

## Aturan bisnis ringkas
- Maksimal 6 kursi per pemesanan; semua kursi dicek dulu, gagal sebagian = tidak ada yang dipesan.
- Harga = tarif dasar PO × jarak segmen × faktor kelas (Ekonomi 100%, Eksekutif 125%, VIP 150%, Sleeper 180%).
- Pembatalan: potongan administrasi 20%, kursi dilepas; tidak dapat dibatalkan setelah bus berangkat.
- Satu armada tidak boleh dijadwalkan pada waktu yang berimpitan (termasuk jeda putar balik 2 jam).
- Kursi dianggap terisi selama seluruh perjalanan (tidak dijual ulang per segmen). Pembayaran bersifat simulasi.

## Pengujian

```bash
python -m unittest discover -s tests -v
# uji antarmuka butuh layar; di Linux tanpa layar: xvfb-run -a python -m unittest tests.test_ui_smoke
```
