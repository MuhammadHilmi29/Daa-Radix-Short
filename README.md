<<<<<<< HEAD
# Program Pencarian Lowongan Kerja Glints

Program ini memakai dataset asli Glints dengan 12 kolom:
`job_title`, `company_name`, `location`, `job_type`, `experience_level`, `education_req`, `salary_range`, `job_requirements`, `job_responsibilities`, `posted_date`, `source_platform`, dan `category_scraped`.

## Struktur folder

- `main.py`: program utama, input multi-kriteria, pencarian, dan sorting hasil.
- `preprocessing.py`: membersihkan dataset serta membentuk atribut angka dan search corpus.
- `Searching_code/binary_search.py`: Binary Search rekursif dengan paradigma Divide and Conquer dan indeks per kolom.
- `Sorting_code/`: implementasi Adaptive Hybrid Sorting dari paket program sebelumnya.
- `benchmark_search.py`: membandingkan Linear Search dan Binary Search untuk pencarian judul yang sama persis.

## Instalasi dan menjalankan

1. Ekstrak file ZIP dataset Glints sampai memperoleh CSV.
2. Letakkan CSV di folder yang sama dengan `main.py`.
3. Install dependensi: `pip install -r requirements.txt`
4. Jalankan: `python main.py`

## Kriteria pencarian

- Pekerjaan/kata kunci: semua token harus ditemukan di salah satu kolom teks pencarian. Kata-kata dapat ditemukan pada kolom teks yang berbeda.
- Skill: isi dipisahkan dengan koma. Lowongan masuk kandidat jika cocok dengan minimal satu skill; skor skill bertambah sesuai jumlah skill yang cocok.
- Lokasi: semua token lokasi harus ditemukan pada kolom `location`.
- Jenis pekerjaan: semua token harus ditemukan pada `job_type`.
- Pendidikan: lowongan dengan tingkat pendidikan yang diketahui dan tidak lebih tinggi dari pendidikan pengguna akan lolos.
- Pengalaman: lowongan dengan pengalaman minimum yang diketahui dan <= pengalaman pengguna akan lolos.
- Gaji: jika diisi, lowongan harus memiliki nilai gaji maksimum yang diketahui dan >= gaji minimum yang diminta.

Kriteria teks dan angka digunakan untuk menyaring kandidat. Hasil yang memenuhi seluruh kriteria diurutkan menggunakan fungsi `adaptive_hybrid_sort`.

## Penerapan Divide and Conquer

`buat_index()` membuat vocabulary terurut dan posting list untuk setiap kolom teks. Fungsi `binary_search()` mencari token pada vocabulary terurut dengan membagi ruang pencarian menjadi dua bagian pada setiap langkah. Fungsi `batas_bawah()` dan `batas_atas()` menerapkan binary search pada indeks numerik pengalaman, pendidikan, dan gaji.

Kompleksitas pencarian satu token pada vocabulary terurut adalah O(log V), dengan V jumlah token unik pada kolom. Pengambilan semua hasil tetap bergantung pada panjang posting list. Pembuatan indeks dilakukan satu kali di awal program dan dipakai ulang selama sesi pencarian.

## Catatan

- Binary Search mensyaratkan vocabulary/indeks telah terurut.
- Binary Search standar digunakan untuk pencarian token/kunci yang cocok, bukan fuzzy search atau kemiripan ejaan.
- Skill menggunakan aturan minimal satu skill cocok, sedangkan token dalam satu frasa skill harus cocok seluruhnya.
- Pengalaman yang tidak dapat dibaca angkanya dan gaji yang tidak tersedia tidak memenuhi filter numerik ketika filter tersebut diaktifkan.
- Skor relevansi digunakan untuk mengurutkan hasil. Skor bukan probabilitas diterima bekerja.
- `adaptive_hybrid_sort.py` disertakan dari paket program sebelumnya sebagai implementasi integrasi. Jika kelompok memiliki versi final sendiri, ganti file tersebut dengan versi kelompok selama antarmuka `adaptive_hybrid_sort(data, key=None, reverse=False)` dipertahankan.

## Benchmark

Jalankan `python benchmark_search.py`. Program membandingkan Linear Search dan Binary Search untuk judul pekerjaan yang sama persis. Waktu pembangunan indeks dilaporkan terpisah dari waktu pencarian Binary Search. Jalankan beberapa kali dan gunakan rata-rata untuk laporan.
=======
# Daa-Radix-Short
>>>>>>> aa4fd27d39241e3aa30c5e90195f22aa371aff4a
