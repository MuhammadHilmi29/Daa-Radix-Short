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
