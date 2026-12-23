"""Data statis jaringan jalan Jawa-Bali (kota, ruas, dan garis pantai peta).

Jarak dan durasi merupakan perkiraan rata-rata untuk bus antarkota.
"""

# nama: (lintang, bujur, pulau)
KOTA_DATA = {
    "Jakarta":      (-6.2088, 106.8456, "Jawa"),
    "Purwakarta":   (-6.5569, 107.4431, "Jawa"),
    "Bandung":      (-6.9175, 107.6191, "Jawa"),
    "Tasikmalaya":  (-7.3274, 108.2207, "Jawa"),
    "Cirebon":      (-6.7063, 108.5570, "Jawa"),
    "Tegal":        (-6.8694, 109.1402, "Jawa"),
    "Pekalongan":   (-6.8886, 109.6753, "Jawa"),
    "Semarang":     (-6.9667, 110.4167, "Jawa"),
    "Purwokerto":   (-7.4242, 109.2396, "Jawa"),
    "Yogyakarta":   (-7.7956, 110.3695, "Jawa"),
    "Solo":         (-7.5755, 110.8243, "Jawa"),
    "Madiun":       (-7.6298, 111.5239, "Jawa"),
    "Kediri":       (-7.8480, 112.0178, "Jawa"),
    "Malang":       (-7.9666, 112.6326, "Jawa"),
    "Surabaya":     (-7.2575, 112.7521, "Jawa"),
    "Probolinggo":  (-7.7543, 113.2159, "Jawa"),
    "Lumajang":     (-8.1335, 113.2246, "Jawa"),
    "Jember":       (-8.1845, 113.6681, "Jawa"),
    "Banyuwangi":   (-8.2192, 114.3691, "Jawa"),
    "Denpasar":     (-8.6705, 115.2126, "Bali"),
}

TOL = "Tol Trans Jawa"
PANTURA = "Pantura"
SELATAN = "Jalur Selatan"
TENGAH = "Jalur Tengah"
TIMUR = "Jalur Timur"
SELAT = "Selat Bali"

# (kota A, kota B, jarak km, durasi menit, jalur, kota kecil yang dilewati A -> B)
RUAS_DATA = [
    ("Jakarta", "Purwakarta", 85, 75, TOL, ("Bekasi", "Karawang", "Cikampek")),
    ("Purwakarta", "Bandung", 70, 70, TOL, ("Padalarang", "Cimahi")),
    ("Jakarta", "Cirebon", 220, 170, TOL, ("Bekasi", "Karawang", "Subang", "Palimanan")),
    ("Purwakarta", "Cirebon", 140, 105, TOL, ("Subang", "Majalengka")),
    ("Bandung", "Cirebon", 135, 140, TOL, ("Sumedang", "Majalengka")),
    ("Bandung", "Tasikmalaya", 110, 150, SELATAN, ("Nagreg", "Garut")),
    ("Tasikmalaya", "Purwokerto", 135, 195, SELATAN, ("Ciamis", "Banjar", "Majenang")),
    ("Cirebon", "Purwokerto", 135, 200, TENGAH, ("Brebes", "Bumiayu")),
    ("Cirebon", "Tegal", 62, 55, TOL, ("Losari", "Brebes")),
    ("Tegal", "Pekalongan", 75, 65, TOL, ("Pemalang",)),
    ("Tegal", "Purwokerto", 95, 150, TENGAH, ("Bumiayu", "Ajibarang")),
    ("Pekalongan", "Semarang", 100, 95, TOL, ("Batang", "Weleri", "Kendal")),
    ("Purwokerto", "Yogyakarta", 190, 270, SELATAN, ("Gombong", "Kebumen", "Purworejo", "Wates")),
    ("Yogyakarta", "Semarang", 120, 170, TENGAH, ("Magelang", "Ambarawa")),
    ("Yogyakarta", "Solo", 66, 85, SELATAN, ("Prambanan", "Klaten")),
    ("Semarang", "Solo", 95, 90, TOL, ("Ungaran", "Salatiga", "Boyolali")),
    ("Solo", "Madiun", 105, 100, TOL, ("Sragen", "Ngawi")),
    ("Madiun", "Kediri", 95, 105, TOL, ("Nganjuk", "Kertosono")),
    ("Madiun", "Surabaya", 170, 160, TOL, ("Nganjuk", "Jombang", "Mojokerto")),
    ("Kediri", "Surabaya", 120, 115, TOL, ("Jombang", "Mojokerto")),
    ("Kediri", "Malang", 115, 150, TIMUR, ("Pare", "Batu")),
    ("Semarang", "Surabaya", 330, 400, PANTURA, ("Demak", "Kudus", "Rembang", "Tuban", "Gresik")),
    ("Surabaya", "Malang", 95, 100, TOL, ("Sidoarjo", "Pandaan", "Lawang")),
    ("Surabaya", "Probolinggo", 100, 95, TOL, ("Sidoarjo", "Bangil", "Pasuruan")),
    ("Malang", "Probolinggo", 90, 125, TIMUR, ("Lawang", "Pasuruan")),
    ("Probolinggo", "Lumajang", 80, 105, TIMUR, ("Gending", "Klakah")),
    ("Probolinggo", "Jember", 135, 170, TIMUR, ("Kraksaan", "Situbondo", "Bondowoso")),
    ("Lumajang", "Jember", 55, 80, TIMUR, ("Tanggul",)),
    ("Malang", "Lumajang", 100, 150, TIMUR, ("Turen", "Dampit")),
    ("Jember", "Banyuwangi", 110, 150, TIMUR, ("Kalibaru", "Glenmore")),
    ("Banyuwangi", "Denpasar", 145, 330, SELAT,
     ("Ketapang", "Selat Bali (feri)", "Gilimanuk", "Negara", "Tabanan")),
]

# Garis pantai kasar (lintang, bujur) untuk gambar peta, bukan untuk navigasi.
PANTAI_JAWA = [
    (-5.92, 106.00), (-6.02, 106.05), (-6.03, 106.40), (-6.10, 106.70),
    (-6.10, 106.88), (-5.99, 107.03), (-5.95, 107.35), (-6.20, 107.80),
    (-6.30, 108.30), (-6.55, 108.50), (-6.62, 108.60), (-6.80, 109.00),
    (-6.80, 109.15), (-6.82, 109.65), (-6.84, 109.72), (-6.86, 110.10),
    (-6.90, 110.42), (-6.60, 110.65), (-6.42, 110.88), (-6.62, 111.30),
    (-6.88, 111.95), (-6.88, 112.30), (-6.90, 112.55), (-7.18, 112.73),
    (-7.60, 112.88), (-7.70, 113.20), (-7.68, 113.60), (-7.70, 114.00),
    (-7.95, 114.30), (-8.12, 114.40), (-8.45, 114.60), (-8.72, 114.45),
    (-8.45, 114.05), (-8.30, 113.70), (-8.40, 113.30), (-8.25, 112.90),
    (-8.40, 112.50), (-8.30, 112.00), (-8.30, 111.60), (-8.20, 111.10),
    (-8.15, 110.60), (-8.05, 110.30), (-7.85, 109.90), (-7.75, 109.40),
    (-7.72, 109.00), (-7.75, 108.50), (-7.70, 108.10), (-7.45, 107.60),
    (-7.25, 107.10), (-7.20, 106.60), (-6.95, 106.10), (-6.80, 105.40),
    (-6.50, 105.40), (-6.20, 105.85),
]
PANTAI_BALI = [
    (-8.17, 114.43), (-8.08, 114.75), (-8.10, 115.15), (-8.15, 115.60),
    (-8.40, 115.70), (-8.60, 115.60), (-8.80, 115.25), (-8.82, 115.10),
    (-8.60, 114.95), (-8.40, 114.60), (-8.20, 114.45),
]
PANTAI_MADURA = [
    (-7.17, 112.72), (-6.90, 113.10), (-6.88, 113.50), (-6.95, 114.10),
    (-7.10, 113.60), (-7.20, 113.00),
]
PULAU = [PANTAI_JAWA, PANTAI_BALI, PANTAI_MADURA]
