"""Format tanggal, jam, dan durasi dalam bahasa Indonesia."""

from datetime import date, datetime

NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
NAMA_HARI_SINGKAT = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
NAMA_BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
              "Agustus", "September", "Oktober", "November", "Desember"]
NAMA_BULAN_SINGKAT = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu",
                      "Sep", "Okt", "Nov", "Des"]


def format_tanggal(tgl: date, panjang: bool = False) -> str:
    """'Kamis, 10 Des 2026' (atau 'Kamis, 10 Desember 2026' bila panjang)."""
    bulan = NAMA_BULAN[tgl.month - 1] if panjang else NAMA_BULAN_SINGKAT[tgl.month - 1]
    return f"{NAMA_HARI[tgl.weekday()]}, {tgl.day} {bulan} {tgl.year}"


def format_tanggal_pendek(tgl: date) -> str:
    return f"{NAMA_HARI_SINGKAT[tgl.weekday()]}, {tgl.day} {NAMA_BULAN_SINGKAT[tgl.month - 1]}"


def format_jam(waktu: datetime) -> str:
    return waktu.strftime("%H:%M")


def format_durasi(menit: int) -> str:
    """'5j 30m', '45m', atau '2j'."""
    menit = int(round(menit))
    jam, sisa = divmod(menit, 60)
    if jam and sisa:
        return f"{jam}j {sisa}m"
    return f"{jam}j" if jam else f"{sisa}m"


def format_hari_operasi(hari: set[int]) -> str:
    if len(hari) == 7:
        return "Setiap hari"
    if not hari:
        return "-"
    return ", ".join(NAMA_HARI_SINGKAT[h] for h in sorted(hari))
