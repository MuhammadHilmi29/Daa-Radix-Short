from AHS import adaptive_hybrid_sort, model_xgboost
from preprocessing import (
    LIST_PEKERJAAN,
    LEVEL_PENDIDIKAN,
    normalisasi_pendidikan,
    olah_data
)
from binary_search import siapkan_data_urut, cari_kategori


def pilih_kategori():
    kategori_list = list(LIST_PEKERJAAN.keys()) + ["Lainnya"]

    print("\n=== Pilih Kategori Pekerjaan ===")
    print("0. Semua Kategori")
    for no, nama in enumerate(kategori_list, start=1):
        print(f"{no}. {nama}")

    while True:
        pilihan = input(f"\nPilih nomor kategori (0-{len(kategori_list)}): ").strip()
        if pilihan.isdigit():
            angka = int(pilihan)
            if angka == 0:
                return None
            elif 1 <= angka <= len(kategori_list):
                return kategori_list[angka - 1]
        print("Input tidak valid, coba lagi.")


def main():
    df = olah_data("glints_dataset - Copy.csv")
    if df is None:
        return

    print("Total data:", len(df))

    data_urut = siapkan_data_urut(df, kolom="kategori_pekerjaan")
    model_xgb = model_xgboost(nama_file="ahs_model.json")

    kategori = pilih_kategori()

    print("\n=== Filter Lowongan ===")
    gaji_input = input("Gaji minimal (isi 0 jika bebas): ").strip()
    if gaji_input.isdigit():
        gaji_min = int(gaji_input)
    else:
        gaji_min = 0

    edu_input = input("Pendidikan terakhir (SD/SMP/SMA/SMK/D3/D4/S1/S2/S3): ").strip().upper()
    edu_user = normalisasi_pendidikan(edu_input)
    skor_edu = LEVEL_PENDIDIKAN.get(edu_user, 0)

    exp_input = input("Pengalaman kerja dalam tahun (kosongkan jika 0): ").strip()
    if exp_input.isdigit():
        exp_user = int(exp_input)
    else:
        exp_user = 0

    skill_input = input("Skill yang dimiliki (pisahkan koma, cth: Python, SQL): ").lower()
    skill_user = []
    for s in skill_input.split(","):
        if s.strip() != "":
            skill_user.append(s.strip())

    if kategori is None:
        df_kandidat = df
        nama_kategori = "Semua Kategori"
    else:
        df_kandidat = cari_kategori(df, data_urut, kategori)
        nama_kategori = kategori

    print(f"\nKategori: {nama_kategori}")
    print(f"Hasil binary search: {len(df_kandidat)} lowongan")

    hasil = []
    for _, row in df_kandidat.iterrows():
        lokasi = str(row["location"])
        min_gaji = int(row["min_gaji"])
        max_gaji = int(row["max_gaji"])
        edu_loker = int(row["skor_pendidikan"])
        exp_loker = int(row["min_exp"])
        syarat = str(row["job_requirements"]).lower()
        judul = str(row["job_title"]).lower()

        if gaji_min > 0:
            if not (min_gaji == 0 and max_gaji == 0):
                if min_gaji < gaji_min:
                    continue

        skor = 0

        if len(skill_user) > 0:
            cocok = 0
            for s in skill_user:
                if s in syarat or s in judul:
                    cocok += 1
            skor += int((cocok / len(skill_user)) * 50)
        else:
            skor += 50

        if edu_loker == 0 or skor_edu == 0 or skor_edu >= edu_loker:
            skor += 25

        if exp_loker <= 0 or exp_user >= exp_loker:
            skor += 25

        hasil.append({
            "judul": row["job_title"],
            "perusahaan": row["company_name"],
            "lokasi": lokasi,
            "min_gaji": min_gaji,
            "max_gaji": max_gaji,
            "pendidikan": row["pendidikan"],
            "pengalaman": row["experience_level"],
            "skill": row["job_requirements"],
            "kategori": row["kategori_pekerjaan"],
            "tipe": row["job_type"],
            "skor": int(skor)
        })

    print("\n=== Hasil Rekomendasi ===")

    if len(hasil) == 0:
        print("Lowongan tidak ditemukan.")
        return

    list_skor = []
    for item in hasil:
        list_skor.append(int(item["skor"]))

    skor_urut = adaptive_hybrid_sort(list_skor, model_xgb)
    skor_urut.reverse()

    kelompok = {}
    for item in hasil:
        s = item["skor"]
        if s not in kelompok:
            kelompok[s] = []
        kelompok[s].append(item)

    rekomendasi = []
    done = set()
    for s in skor_urut:
        if s not in done:
            rekomendasi.extend(kelompok[s])
            done.add(s)

    print(f"Total lowongan cocok: {len(rekomendasi)}\n")
    for no, item in enumerate(rekomendasi, start=1):
        if item["min_gaji"] == 0 and item["max_gaji"] == 0:
            info_gaji = "Rp 0 - Rp 0 (Tidak disebutkan)"
        else:
            info_gaji = f"Rp {item['min_gaji']:,} - Rp {item['max_gaji']:,}"

        if item["pengalaman"] != "":
            info_exp = item["pengalaman"]
        else:
            info_exp = "-"

        if item["skill"] != "":
            info_skill = item["skill"]
        else:
            info_skill = "-"

        print(f"{no}. {item['judul']} - {item['perusahaan']} (Skor: {item['skor']}%)")
        print(f"Kategori: {item['kategori']} | Lokasi: {item['lokasi']} | Tipe: {item['tipe']}")
        print(f"Gaji: {info_gaji} | Pendidikan: {item['pendidikan']} | Exp: {info_exp}")
        print(f"Skill: {info_skill}\n")


if __name__ == "__main__":
    main()