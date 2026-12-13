import random

DERET_CONTOH = [4, 1, 13, 7, 0, 2, 8, 11, 3]
MAKS_ELEMEN = 16
MAKS_SIMPUL_TAMPIL = 80


class Simpul:
    def __init__(self, nilai, indeks):
        self.nilai = nilai
        self.indeks = indeks
        self.anak = []


def boleh_disambung(nilai_awal, nilai_berikut, izinkan_sama):
    if izinkan_sama:
        return nilai_berikut >= nilai_awal
    return nilai_berikut > nilai_awal


def tambah_anak(induk, deret, izinkan_sama):
    for j in range(induk.indeks + 1, len(deret)):
        if boleh_disambung(induk.nilai, deret[j], izinkan_sama):
            anak_baru = Simpul(deret[j], j)
            induk.anak.append(anak_baru)
            tambah_anak(anak_baru, deret, izinkan_sama)


def bangun_pohon(deret, izinkan_sama):
    akar = Simpul(None, -1)
    for i in range(len(deret)):
        cabang = Simpul(deret[i], i)
        akar.anak.append(cabang)
        tambah_anak(cabang, deret, izinkan_sama)
    return akar


def hitung_simpul(simpul):
    total = 1
    for anak in simpul.anak:
        total += hitung_simpul(anak)
    return total


def hitung_daun(simpul):
    if not simpul.anak:
        return 1
    return sum(hitung_daun(anak) for anak in simpul.anak)


def tinggi_pohon(simpul):
    if not simpul.anak:
        return 0
    return 1 + max(tinggi_pohon(anak) for anak in simpul.anak)


def kumpulkan_jalur(simpul, jalur_sekarang, semua_jalur):
    if simpul.nilai is not None:
        jalur_sekarang = jalur_sekarang + [simpul.nilai]
    if not simpul.anak:
        semua_jalur.append(jalur_sekarang)
        return
    for anak in simpul.anak:
        kumpulkan_jalur(anak, jalur_sekarang, semua_jalur)


def gambar_pohon(simpul, kedalaman, tinggi_total):
    if simpul.nilai is None:
        label = "(akar)"
    elif kedalaman + tinggi_pohon(simpul) == tinggi_total:
        label = "[" + str(simpul.nilai) + "]"
    else:
        label = str(simpul.nilai)

    if not simpul.anak:
        return [label]

    spasi = " " * len(label)
    baris = []
    banyak = len(simpul.anak)
    for urutan, anak in enumerate(simpul.anak):
        blok = gambar_pohon(anak, kedalaman + 1, tinggi_total)
        if banyak == 1:
            awalan_pertama = label + "---"
            awalan_lanjut = spasi + "   "
        elif urutan == 0:
            awalan_pertama = label + "-+-"
            awalan_lanjut = spasi + " | "
        elif urutan == banyak - 1:
            awalan_pertama = spasi + " +-"
            awalan_lanjut = spasi + "   "
        else:
            awalan_pertama = spasi + " +-"
            awalan_lanjut = spasi + " | "
        baris.append(awalan_pertama + blok[0])
        for sisa in blok[1:]:
            baris.append(awalan_lanjut + sisa)
    return baris


def susun_laporan(deret, izinkan_sama):
    akar = bangun_pohon(deret, izinkan_sama)
    jumlah_simpul = hitung_simpul(akar)
    jumlah_sisi = jumlah_simpul - 1
    jumlah_daun = hitung_daun(akar)
    panjang_terpanjang = tinggi_pohon(akar)

    semua_jalur = []
    kumpulkan_jalur(akar, [], semua_jalur)
    jalur_terpanjang = [j for j in semua_jalur if len(j) == panjang_terpanjang]

    aturan = "boleh sama (non-decreasing)" if izinkan_sama else "Hanya Naik"
    baris = []
    baris.append("=" * 56)
    baris.append("LARGEST MONOTONICALLY INCREASING SUBSEQUENCE (POHON)")
    baris.append("=" * 56)
    baris.append("Deret   : " + ", ".join(str(x) for x in deret))
    baris.append("Aturan  : " + aturan)
    baris.append("")
    baris.append("--- Pohon ---")
    if jumlah_simpul <= MAKS_SIMPUL_TAMPIL:
        baris.extend(gambar_pohon(akar, 0, panjang_terpanjang))
        baris.append("")
        baris.append(" [x] = Akar pada jalur terpanjang")
    else:
        baris.append("Pohon terlalu besar untuk digambar (" + str(jumlah_simpul) + " simpul).")
    baris.append("")
    baris.append("--- Karakteristik Tree ---")
    baris.append("Jumlah vertex (v)       : " + str(jumlah_simpul))
    baris.append("Jumlah edge (e)         : " + str(jumlah_sisi))
    cocok = "TERPENUHI" if jumlah_sisi == jumlah_simpul - 1 else "TIDAK TERPENUHI"
    baris.append("Teorema 2-2 (e = v - 1) : " + cocok)
    baris.append("Jumlah pendant (daun)   : " + str(jumlah_daun))
    baris.append("Jumlah jalur akar-daun  : " + str(len(semua_jalur)))
    baris.append("")
    baris.append("--- Hasil ---")
    baris.append("Panjang terpanjang      : " + str(panjang_terpanjang))
    baris.append("Banyak solusi           : " + str(len(jalur_terpanjang)))
    for nomor, jalur in enumerate(jalur_terpanjang, start=1):
        baris.append("  " + str(nomor) + ". " + " -> ".join(str(x) for x in jalur))
    baris.append("=" * 56)
    return "\n".join(baris)


def baca_deret(teks):
    potongan = teks.replace(",", " ").split()
    if not potongan:
        return None, "Deret tidak boleh kosong."
    try:
        deret = [int(p) for p in potongan]
    except ValueError:
        return None, "Hanya boleh bilangan bulat, dipisah spasi atau koma."
    if len(deret) > MAKS_ELEMEN:
        return None, "Maksimal " + str(MAKS_ELEMEN) + " elemen supaya pohon tidak terlalu besar."
    return deret, ""


def tampilkan_menu(deret, izinkan_sama):
    aturan = "boleh sama" if izinkan_sama else "naik Teruss"
    print()
    print("Deret aktif : " + ", ".join(str(x) for x in deret))
    print("Aturan      : " + aturan)
    print("-" * 40)
    print("1. Pakai deret contoh dari slide")
    print("2. Masukkan deret sendiri")
    print("3. Buat deret acak")
    print("4. Ubah aturan (Hanya naik / boleh sama)")
    print("5. Simpan laporan terakhir ke file")
    print("0. Keluar")


def main():
    deret = list(DERET_CONTOH)
    izinkan_sama = False
    laporan_terakhir = susun_laporan(deret, izinkan_sama)
    print(laporan_terakhir)

    while True:
        tampilkan_menu(deret, izinkan_sama)
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            deret = list(DERET_CONTOH)
            laporan_terakhir = susun_laporan(deret, izinkan_sama)
            print(laporan_terakhir)

        elif pilihan == "2":
            teks = input("Masukkan bilangan (contoh: 5 2 8 6 3 6 9 7): ")
            deret_baru, pesan = baca_deret(teks)
            if deret_baru is None:
                print("Gagal: " + pesan)
            else:
                deret = deret_baru
                laporan_terakhir = susun_laporan(deret, izinkan_sama)
                print(laporan_terakhir)

        elif pilihan == "3":
            teks = input("Berapa elemen (1-" + str(MAKS_ELEMEN) + ")? ")
            if teks.isdigit() and 1 <= int(teks) <= MAKS_ELEMEN:
                deret = [random.randint(0, 20) for _ in range(int(teks))]
                laporan_terakhir = susun_laporan(deret, izinkan_sama)
                print(laporan_terakhir)
            else:
                print("Gagal: masukkan angka 1 sampai " + str(MAKS_ELEMEN) + ".")

        elif pilihan == "4":
            izinkan_sama = not izinkan_sama
            laporan_terakhir = susun_laporan(deret, izinkan_sama)
            print(laporan_terakhir)

        elif pilihan == "5":
            nama_file = input("Nama file (kosongkan untuk hasil_lmis.txt): ").strip()
            if nama_file == "":
                nama_file = "hasil_lmis.txt"
            if not nama_file.endswith(".txt"):
                nama_file += ".txt"
            with open(nama_file, "w", encoding="utf-8") as berkas:
                berkas.write(laporan_terakhir + "\n")
            print("Laporan disimpan di " + nama_file)

        elif pilihan == "0":
            print("Terima kasih, program selesai.")
            break

        else:
            print("Pilihan tidak dikenal, coba lagi.")


if __name__ == "__main__":
    main()