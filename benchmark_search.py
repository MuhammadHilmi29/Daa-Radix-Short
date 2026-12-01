import time
from preprocessing import preprocessing_data
from Searching_code.binary_search import buat_index, binary_search


def linear_search_judul(df, target):

    hasil = []
    target = target.lower().strip()
    for nomor, judul in enumerate(df["job_title"].tolist()):
        if judul.lower().strip() == target:
            hasil.append(nomor)
    return hasil

def binary_search_judul(index, target):

    bagian = index["exact_title"]
    target = target.lower().strip()
    posisi = binary_search(bagian["vocabulary"], target)
    if posisi == -1:
        return []
    return bagian["postings"][target]

def main():

    nama_file = input("Masukkan nama file CSV Glints: ").strip()
    df = preprocessing_data(nama_file)

    awal_index = time.perf_counter()
    index = buat_index(df)
    waktu_index = time.perf_counter() - awal_index

    kata = input("Masukkan judul pekerjaan yang diuji (contoh: Sales Promoter): ").strip().lower()

    awal_linear = time.perf_counter()
    hasil_linear = linear_search_judul(df, kata)
    waktu_linear = time.perf_counter() - awal_linear

    awal_binary = time.perf_counter()
    hasil_binary = binary_search_judul(index, kata)
    waktu_binary = time.perf_counter() - awal_binary

    print("\n===== HASIL BENCHMARK =====")
    print("Jumlah hasil Linear Search:", len(hasil_linear))
    print("Jumlah hasil Binary Search:", len(hasil_binary))
    print("Waktu pembuatan indeks:", round(waktu_index, 6), "detik")
    print("Waktu Linear Search:", round(waktu_linear, 6), "detik")
    print("Waktu Binary Search (di luar pembuatan indeks):", round(waktu_binary, 6), "detik")
    print("Hasil sama:", sorted(hasil_linear) == sorted(hasil_binary))


if __name__ == "__main__":
    main()
