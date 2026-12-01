<<<<<<< HEAD
import pandas as pd
import re
import os


def bersihkan_teks(teks):
    if pd.isna(teks):
        return ""

    teks = str(teks).strip()
    teks = re.sub(r"\s+", " ", teks)

    if teks.lower() in ["n/a", "na", "none", "nan", "-"]:
        return ""

    return teks


def ambil_rentang_angka(teks):
    angka = re.findall(r"\d+", str(teks))

    if len(angka) == 0:
        return -1, -1

    if len(angka) == 1:
        return int(angka[0]), int(angka[0])

    return int(angka[0]), int(angka[1])


def ambil_rentang_gaji(teks):
    teks = str(teks).replace(",", "").replace(".", "")
    angka = re.findall(r"\d+", teks)

    if len(angka) == 0:
        return 0, 0

    if len(angka) == 1:
        return int(angka[0]), int(angka[0])

    return int(angka[0]), int(angka[1])


def preprocessing_data():
    folder_program = os.path.dirname(os.path.abspath(__file__))
    nama_file = os.path.join(folder_program, "glints_dataset.csv")
    file_bersih = os.path.join(folder_program, "dataset_glints_bersih.csv")

    if os.path.exists(file_bersih):
        print("\nDataset bersih ditemukan.")
        print("Membaca dataset tanpa preprocessing ulang...")

        df = pd.read_csv(file_bersih, encoding="utf-8-sig")

        print("Dataset berhasil dimuat!")
        print("Jumlah lowongan:", len(df))

        return df

    print("\nDataset bersih belum tersedia.")
    print("Melakukan preprocessing pertama kali...")

    try:
        df = pd.read_csv(
            nama_file,
            encoding="utf-8-sig",
            dtype=str,
            keep_default_na=False
        )
    except UnicodeDecodeError:
        df = pd.read_csv(
            nama_file,
            encoding="latin-1",
            dtype=str,
            keep_default_na=False
        )
    except FileNotFoundError:
        print("Dataset glints_dataset.csv tidak ditemukan!")
        return None

    df.columns = df.columns.str.strip().str.lower()

    kolom_dataset = [
        "job_title", "company_name", "location", "job_type",
        "experience_level", "education_req", "salary_range",
        "job_requirements", "job_responsibilities", "posted_date",
        "source_platform", "category_scraped"
    ]

    for kolom in kolom_dataset:
        if kolom not in df.columns:
            df[kolom] = ""

    jumlah_awal = len(df)

    for kolom in kolom_dataset:
        df[kolom] = df[kolom].apply(bersihkan_teks)

    df = df[df["job_title"] != ""].copy()

    rentang_pengalaman = df["experience_level"].apply(ambil_rentang_angka)
    df["min_exp_years"] = rentang_pengalaman.apply(lambda x: x[0])
    df["max_exp_years"] = rentang_pengalaman.apply(lambda x: x[1])

    rentang_gaji = df["salary_range"].apply(ambil_rentang_gaji)
    df["min_salary"] = rentang_gaji.apply(lambda x: x[0])
    df["max_salary"] = rentang_gaji.apply(lambda x: x[1])

    level_pendidikan = {
        "PRIMARY_SCHOOL": 1,
        "SECONDARY_SCHOOL": 2,
        "HIGH_SCHOOL": 2,
        "DIPLOMA": 3,
        "BACHELOR_DEGREE": 4,
        "PROFESSIONAL_EDUCATION": 4,
        "MASTER_DEGREE": 5,
        "DOCTORATE": 6
    }

    df["education_score"] = (
        df["education_req"]
        .str.upper()
        .map(level_pendidikan)
        .fillna(0)
        .astype(int)
    )

    kolom_corpus = [
        "job_title", "company_name", "location", "job_type",
        "experience_level", "education_req", "job_requirements",
        "job_responsibilities", "category_scraped"
    ]

    df["search_corpus"] = (
        df[kolom_corpus]
        .agg(" ".join, axis=1)
        .str.lower()
    )

    df = df.drop_duplicates(
        subset=[
            "job_title",
            "company_name",
            "location",
            "job_type",
            "experience_level",
            "education_req",
            "salary_range",
            "job_requirements",
            "job_responsibilities"
        ],
        keep="first"
    ).reset_index(drop=True)

    df.to_csv(file_bersih, index=False, encoding="utf-8-sig")

    print("\nPreprocessing selesai.")
    print("Jumlah data awal:", jumlah_awal)
    print("Jumlah data akhir:", len(df))
    print("Data yang dihapus:", jumlah_awal - len(df))
    print("Hasil disimpan pada dataset_glints_bersih.csv")

    return df
=======
import pandas as pd
from adaptive_hybrid_sort import adaptive_hybrid_sort

# 1. BACA FILE EXCEL
df = pd.read_excel("Untitled spreadsheet (3).xlsx")
df.columns = df.columns.str.strip()  # Hapus spasi di nama kolom ('Job ', 'skill ')

# Urutan level pendidikan untuk perbandingan
level_pendidikan = {"SMA": 1, "SMK": 1, "D3": 2, "D4": 3, "S1": 3, "S2": 4, "S3": 5}

#INPUT DATA PENGGUNA
print("CARI LOWONGAN KERJA")
job_dicari = input("Pekerjaan yang diinginkan (cth: Full Stuck / Data Analyst): ").strip().lower()
kota_dicari = input("Kota yang diinginkan (kosongkan jika bebas)               : ").strip().lower()
gaji_min = int(input("Gaji minimal (cth: 6000000, isi 0 jika bebas)             : ") or 0)
pendidikan = input("Pendidikan terakhir (SMA/D3/D4/S1/S2)                     : ").strip().upper()
pengalaman = int(input("Pengalaman kerja (tahun, cth: 2)                          : ") or 0)
skill_input = input("Skill yang dimiliki (pisahkan dengan koma, cth: Python, MySQL)   : ").lower()

skill_user = []
for s in skill_input.split(","):
    if s.strip():
        skill_user.append(s.strip())

#FILTER & HITUNG SKOR KECOCOKAN (0 - 100)
hasil_lowongan = []

for _, row in df.iterrows():
    job_lowongan = str(row["Job"]).strip()
    kota_lowongan = str(row["City"]).strip()
    gaji_lowongan = int(row["Salary"])
    edu_lowongan = str(row["Tingkat pendidikan"]).strip().upper()
    exp_lowongan = int(row["Pengalaman (Tahun)"])
    skill_lowongan = str(row["skill"]).lower()

    #kondisi kalau user isi job/kota/gaji, harus cocok
    if job_dicari and job_dicari not in job_lowongan.lower():
        continue
    if kota_dicari and kota_dicari != kota_lowongan.lower():
        continue
    if gaji_lowongan < gaji_min:
        continue

    # Hitung skor (Total maksimal 100)
    skor = 0

    # a. Skor Skill (maksimal 50 poin)
    cocok = 0
    for s in skill_user:
        if s in skill_lowongan:
            cocok += 1
    if skill_user:
        skor += int((cocok / len(skill_user)) * 50)

    # b. Skor Pendidikan (25 poin jika memenuhi)
    if level_pendidikan.get(pendidikan, 0) >= level_pendidikan.get(edu_lowongan, 0):
        skor += 25

    # c. Skor Pengalaman (25 poin jika memenuhi)
    if pengalaman >= exp_lowongan:
        skor += 25

    hasil_lowongan.append({
        "Perusahaan": row["Company"],
        "Job": job_lowongan,
        "Kota": kota_lowongan,
        "Gaji": gaji_lowongan,
        "Pendidikan": edu_lowongan,
        "Pengalaman": exp_lowongan,
        "Skill": row["skill"],
        "Skor": skor
    })

# URUTKAN PAKAI ADAPTIVE HYBRID SORT
daftar_skor = []
for item in hasil_lowongan:
    daftar_skor.append(item["Skor"])
skor_terurut = adaptive_hybrid_sort(daftar_skor)  # Hasil dari kecil ke besar
skor_terurut.reverse()                            # Dibalik jadi besar ke kecil

# Cocokkan kembali skor yang sudah urut dengan data lowongannya
hasil_final = []
for s in skor_terurut:
    for item in hasil_lowongan:
        if item["Skor"] == s and item not in hasil_final:
            hasil_final.append(item)
            break

# TAMPILKAN HASIL
print("\nHASIL REKOMENDASI LOWONGAN")
if not hasil_final:
    print("Tidak ada lowongan yang cocok.")
else:
    i = 1
    for item in hasil_final:
        print(f"{i}. {item['Perusahaan']} - {item['Job']} (Skor: {item['Skor']}%)")
        print(f"   Kota: {item['Kota']} | Gaji: Rp {item['Gaji']:,} | Min: {item['Pendidikan']}, {item['Pengalaman']} thn")
        print(f"   Skill: {item['Skill']}\n")
        i += 1
>>>>>>> aa4fd27d39241e3aa30c5e90195f22aa371aff4a
