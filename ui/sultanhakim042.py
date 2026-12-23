class Rekap:
    def __init__(self, nama, telepon, pemesanan):
        self.nama = nama
        self.telepon = telepon
        self.pemesanan = pemesanan

    def tampilkan_rekap(self):
        print("Nama:", self.nama)
        print("Telepon:", self.telepon)
        print("Pemesanan:", self.pemesanan)