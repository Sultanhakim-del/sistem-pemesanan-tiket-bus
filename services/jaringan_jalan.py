"""Jaringan jalan antarkota dan rekomendasi rute (seperti aplikasi peta)."""

import heapq
from dataclasses import dataclass, field

from models import Kota, Rute, Ruas
from .data_jaringan import KOTA_DATA, RUAS_DATA


@dataclass
class RencanaRute:
    """Satu opsi jalur dari kota asal ke tujuan beserta kota yang dilewati."""
    daftar_kota: list[Kota]
    daftar_ruas: list[Ruas]
    label: str = ""                  # 'Tercepat', 'Terpendek', 'Alternatif'
    jalur: str = ""                  # 'Via Tol Trans Jawa'
    catatan: list[str] = field(default_factory=list)

    @property
    def jarak_km(self) -> int:
        return sum(r.jarak_km for r in self.daftar_ruas)

    @property
    def durasi_menit(self) -> int:
        return sum(r.durasi_menit for r in self.daftar_ruas)

    @property
    def nama_kota(self) -> list[str]:
        return [k.nama for k in self.daftar_kota]

    @property
    def kota_perantara(self) -> list[str]:
        return self.nama_kota[1:-1]

    def titik_lewat(self) -> list[str]:
        """Urutan lengkap tempat yang dilalui, termasuk kota kecil di jalan."""
        hasil: list[str] = []
        for i, ruas in enumerate(self.daftar_ruas):
            if i > 0:
                hasil.append(self.daftar_kota[i].nama)
            hasil.extend(ruas.lewat_dari(self.daftar_kota[i]))
        return hasil

    def jalur_dominan(self) -> str:
        """Nama koridor yang paling membedakan jalur ini.

        Tol dipakai di hampir semua opsi sehingga tidak membedakan; koridor
        non-tol dipilih bila porsinya cukup besar (>= 30% jarak).
        """
        km: dict[str, int] = {}
        for r in self.daftar_ruas:
            km[r.jalur] = km.get(r.jalur, 0) + r.jarak_km
        lain = {j: v for j, v in km.items() if j != "Tol Trans Jawa"}
        if lain:
            terbesar = max(lain, key=lain.get)
            if lain[terbesar] >= 0.3 * self.jarak_km:
                return terbesar
        return max(km, key=km.get)

    @property
    def via_ringkas(self) -> str:
        """'via Cirebon, Semarang, Solo' (maksimal tiga kota, merata)."""
        mid = self.kota_perantara
        if not mid:
            return "langsung"
        if len(mid) > 3:
            mid = [mid[round(i * (len(mid) - 1) / 2)] for i in range(3)]
        return "via " + ", ".join(mid)

    def kunci(self) -> tuple[str, ...]:
        return tuple(self.nama_kota)


class JaringanJalan:
    """Graf kota dan ruas jalan, dengan pencarian rute terbaik."""

    def __init__(self):
        self._kota: dict[str, Kota] = {
            n: Kota(n, lat, lon, pulau) for n, (lat, lon, pulau) in KOTA_DATA.items()}
        self._ruas: list[Ruas] = []
        self._tetangga: dict[str, list[Ruas]] = {n: [] for n in self._kota}
        for a, b, km, menit, jalur, lewat in RUAS_DATA:
            ruas = Ruas(self._kota[a], self._kota[b], km, menit, jalur, lewat)
            self._ruas.append(ruas)
            self._tetangga[a].append(ruas)
            self._tetangga[b].append(ruas)

    # ── Akses data ───────────────────────────────────────────────────
    @property
    def daftar_kota(self) -> list[Kota]:
        return sorted(self._kota.values(), key=lambda k: k.nama)

    @property
    def daftar_ruas(self) -> list[Ruas]:
        return list(self._ruas)

    def nama_kota(self) -> list[str]:
        return [k.nama for k in self.daftar_kota]

    def kota(self, nama: str) -> Kota:
        try:
            return self._kota[nama]
        except KeyError as exc:
            raise ValueError(f"Kota tidak dikenal: {nama}") from exc

    def ada_kota(self, nama: str) -> bool:
        return nama in self._kota

    def ruas_antara(self, a: str, b: str) -> Ruas | None:
        return next((r for r in self._tetangga[a] if r.lainnya(self._kota[a]).nama == b), None)

    def tetangga(self, nama: str) -> list[str]:
        k = self._kota[nama]
        return sorted(r.lainnya(k).nama for r in self._tetangga[nama])

    # ── Pencarian jalur ──────────────────────────────────────────────
    def _dijkstra(self, asal: str, tujuan: str, bobot) -> list[Ruas] | None:
        antrean = [(0.0, asal)]
        terbaik = {asal: 0.0}
        asal_ruas: dict[str, tuple[str, Ruas]] = {}
        while antrean:
            biaya, nama = heapq.heappop(antrean)
            if nama == tujuan:
                break
            if biaya > terbaik.get(nama, float("inf")):
                continue
            for ruas in self._tetangga[nama]:
                lain = ruas.lainnya(self._kota[nama]).nama
                baru = biaya + bobot(ruas)
                if baru < terbaik.get(lain, float("inf")):
                    terbaik[lain] = baru
                    asal_ruas[lain] = (nama, ruas)
                    heapq.heappush(antrean, (baru, lain))
        if tujuan not in asal_ruas and asal != tujuan:
            return None
        jalur: list[Ruas] = []
        sekarang = tujuan
        while sekarang != asal:
            sebelum, ruas = asal_ruas[sekarang]
            jalur.append(ruas)
            sekarang = sebelum
        jalur.reverse()
        return jalur

    def _susun(self, asal: str, ruas_jalur: list[Ruas]) -> RencanaRute:
        kota = [self._kota[asal]]
        for r in ruas_jalur:
            kota.append(r.lainnya(kota[-1]))
        return RencanaRute(kota, ruas_jalur)

    def rekomendasi(self, asal: str, tujuan: str, maks: int = 3) -> list[RencanaRute]:
        """Hingga `maks` opsi jalur berbeda: tercepat, terpendek, alternatif."""
        if asal == tujuan:
            raise ValueError("Kota asal dan tujuan tidak boleh sama.")
        self.kota(asal), self.kota(tujuan)

        hasil: list[RencanaRute] = []
        terlihat: set[tuple[str, ...]] = set()

        def tambah(ruas_jalur):
            if not ruas_jalur:
                return
            rencana = self._susun(asal, ruas_jalur)
            if rencana.kunci() not in terlihat:
                terlihat.add(rencana.kunci())
                hasil.append(rencana)

        tambah(self._dijkstra(asal, tujuan, lambda r: r.durasi_menit))
        tercepat = hasil[0] if hasil else None
        if tercepat is None:
            return []
        tambah(self._dijkstra(asal, tujuan, lambda r: r.jarak_km))

        # Alternatif: beri penalti pada ruas yang sudah dipakai opsi lain.
        pakai: dict[int, int] = {}
        for rencana in hasil:
            for r in rencana.daftar_ruas:
                pakai[id(r)] = pakai.get(id(r), 0) + 1
        for _ in range(8):
            if len(hasil) >= maks:
                break
            jalur = self._dijkstra(
                asal, tujuan,
                lambda r: r.durasi_menit * (1 + 0.7 * pakai.get(id(r), 0)))
            if jalur is None:
                break
            rencana = self._susun(asal, jalur)
            if rencana.kunci() not in terlihat and \
                    rencana.durasi_menit <= tercepat.durasi_menit * 1.6:
                tambah(jalur)
            for r in jalur:
                pakai[id(r)] = pakai.get(id(r), 0) + 1

        terpendek = min(hasil, key=lambda x: x.jarak_km)
        for i, rencana in enumerate(hasil[:maks]):
            rencana.jalur = f"Via {rencana.jalur_dominan()}"
            if rencana is tercepat:
                rencana.label = "Tercepat"
            elif rencana is terpendek:
                rencana.label = "Terpendek"
            else:
                rencana.label = "Alternatif"
            if rencana is not tercepat:
                selisih = rencana.durasi_menit - tercepat.durasi_menit
                if selisih > 0:
                    rencana.catatan.append(f"+{selisih // 60}j {selisih % 60}m dari tercepat")
        return hasil[:maks]

    # ── Membuat Rute layanan bus dari urutan kota ────────────────────
    def buat_rute(self, kode: str, nama: str, nama_kota: list[str]) -> Rute:
        """Rute layanan; setiap dua kota berurutan harus punya jalan langsung."""
        kota = [self.kota(n) for n in nama_kota]
        ruas = []
        for a, b in zip(nama_kota, nama_kota[1:]):
            r = self.ruas_antara(a, b)
            if r is None:
                raise ValueError(f"Tidak ada jalan langsung {a} - {b}.")
            ruas.append(r)
        return Rute(kode, nama, kota, ruas)

    def rute_dari_rencana(self, kode: str, nama: str, rencana: RencanaRute) -> Rute:
        return self.buat_rute(kode, nama, rencana.nama_kota)
