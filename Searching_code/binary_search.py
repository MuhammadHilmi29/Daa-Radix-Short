import re

KOLOM_INDEX = [
    "job_title", "company_name", "location", "job_type",
    "experience_level", "education_req", "job_requirements",
    "job_responsibilities", "category_scraped"
]

BOBOT_KOLOM = {
    "job_title": 5,
    "category_scraped": 4,
    "job_requirements": 4,
    "location": 3,
    "company_name": 2,
    "job_type": 2,
    "experience_level": 1,
    "education_req": 1,
    "job_responsibilities": 1
}

def ambil_kata(teks):
    return re.findall(r"[a-z0-9+#]+", str(teks).lower())

def binary_search(data, target, low=0, high=None):

    if high is None:
        high = len(data) - 1
    if low > high:
        return -1

    tengah = (low + high) // 2
    if data[tengah] == target:
        return tengah
    if data[tengah] > target:
        return binary_search(data, target, low, tengah - 1)
    return binary_search(data, target, tengah + 1, high)

def batas_bawah(data, target, low=0, high=None):

    if high is None:
        high = len(data)
    if low >= high:
        return low
    tengah = (low + high) // 2
    if data[tengah][0] < target:
        return batas_bawah(data, target, tengah + 1, high)
    return batas_bawah(data, target, low, tengah)

def batas_atas(data, target, low=0, high=None):

    if high is None:
        high = len(data)
    if low >= high:
        return low
    tengah = (low + high) // 2
    if data[tengah][0] <= target:
        return batas_atas(data, target, tengah + 1, high)
    return batas_atas(data, target, low, tengah)

def buat_index(df):

    index = {"text": {}, "numeric": {}, "exact_title": {}}


    posting_judul = {}
    for nomor, judul in enumerate(df["job_title"].tolist()):
        kunci = str(judul).strip().lower()
        if kunci not in posting_judul:
            posting_judul[kunci] = []
        posting_judul[kunci].append(nomor)
    index["exact_title"] = {
        "vocabulary": sorted(posting_judul.keys()),
        "postings": posting_judul
    }

    for kolom in KOLOM_INDEX:
        if kolom not in df.columns:
            continue
        postings = {}
        nilai_kolom = df[kolom].tolist()
        for nomor, teks in enumerate(nilai_kolom):
            kata_unik = set(ambil_kata(teks))
            for kata in kata_unik:
                if kata not in postings:
                    postings[kata] = []
                postings[kata].append(nomor)
        index["text"][kolom] = {
            "vocabulary": sorted(postings.keys()),
            "postings": postings
        }


    index["numeric"]["experience"] = sorted(
        (int(nilai), nomor)
        for nomor, nilai in enumerate(df["min_exp_years"].tolist())
        if int(nilai) >= 0
    )
    index["numeric"]["education"] = sorted(
        (int(nilai), nomor)
        for nomor, nilai in enumerate(df["education_score"].tolist())
        if int(nilai) > 0
    )
    index["numeric"]["salary"] = sorted(
        (int(nilai), nomor)
        for nomor, nilai in enumerate(df["max_salary"].tolist())
        if int(nilai) > 0
    )
    index["row_count"] = len(df)
    return index


def posting_kata(index, kolom, kata):

    if kolom not in index["text"]:
        return set()
    bagian = index["text"][kolom]
    posisi = binary_search(bagian["vocabulary"], kata)
    if posisi == -1:
        return set()
    return set(bagian["postings"][kata])


def cari_semua_kata(index, kolom, kata_kata):

    kata_kata = list(dict.fromkeys(kata_kata))
    if not kata_kata:
        return set()
    hasil = None
    for kata in kata_kata:
        baris = posting_kata(index, kolom, kata)
        hasil = baris if hasil is None else hasil.intersection(baris)
        if not hasil:
            break
    return hasil if hasil is not None else set()


def kandidat_kata_kunci(index, kata_kata):

    kolom_cari = list(BOBOT_KOLOM.keys())
    kandidat = None
    for kata in kata_kata:
        baris_kata = set()
        for kolom in kolom_cari:
            baris_kata.update(posting_kata(index, kolom, kata))
        kandidat = baris_kata if kandidat is None else kandidat.intersection(baris_kata)
        if not kandidat:
            break
    return kandidat if kandidat is not None else set()


def kandidat_skill(index, skill_input):

    daftar_skill = [s.strip() for s in str(skill_input).split(",") if s.strip()]
    hasil_per_skill = []
    for skill in daftar_skill:
        kata_skill = ambil_kata(skill)
        cocok = cari_semua_kata(index, "job_requirements", kata_skill)
        hasil_per_skill.append((skill, cocok))
    kandidat = set()
    for skill, baris in hasil_per_skill:
        kandidat.update(baris)
    return kandidat, hasil_per_skill


def kandidat_numerik(data_terurut, batas, mode):

    if mode == "maksimal":
        posisi = batas_atas(data_terurut, batas)
        return {nomor for nilai, nomor in data_terurut[:posisi]}
    posisi = batas_bawah(data_terurut, batas)
    return {nomor for nilai, nomor in data_terurut[posisi:]}


def cari_lowongan(df, index, pekerjaan="", skill="", lokasi="", jenis="",
                  pendidikan="", pengalaman=None, gaji_min=None):

    kandidat = set(range(len(df)))
    kata_pekerjaan = ambil_kata(pekerjaan)
    kata_lokasi = ambil_kata(lokasi)
    kata_jenis = ambil_kata(jenis)


    if kata_pekerjaan:
        kandidat.intersection_update(kandidat_kata_kunci(index, kata_pekerjaan))


    kandidat_skill_set, hasil_per_skill = kandidat_skill(index, skill)
    if hasil_per_skill:
        kandidat.intersection_update(kandidat_skill_set)


    if kata_lokasi:
        kandidat.intersection_update(cari_semua_kata(index, "location", kata_lokasi))


    if kata_jenis:
        kandidat.intersection_update(cari_semua_kata(index, "job_type", kata_jenis))


    level_pendidikan = {
        "PRIMARY_SCHOOL": 1, "SECONDARY_SCHOOL": 2, "HIGH_SCHOOL": 2,
        "DIPLOMA": 3, "BACHELOR_DEGREE": 4,
        "PROFESSIONAL_EDUCATION": 4, "MASTER_DEGREE": 5, "DOCTORATE": 6
    }
    pendidikan = str(pendidikan).strip().upper()
    if pendidikan in level_pendidikan:
        kandidat.intersection_update(
            kandidat_numerik(index["numeric"]["education"], level_pendidikan[pendidikan], "maksimal")
        )


    if pengalaman is not None:
        kandidat.intersection_update(
            kandidat_numerik(index["numeric"]["experience"], int(pengalaman), "maksimal")
        )


    if gaji_min is not None and int(gaji_min) > 0:
        kandidat.intersection_update(
            kandidat_numerik(index["numeric"]["salary"], int(gaji_min), "minimal")
        )


    posting_keyword = {}
    for kata in kata_pekerjaan:
        posting_keyword[kata] = {}
        for kolom, bobot in BOBOT_KOLOM.items():
            posting_keyword[kata][kolom] = posting_kata(index, kolom, kata)


    hasil = []
    for nomor in sorted(kandidat):
        skor_keyword = 0
        if kata_pekerjaan:
            nilai = 0
            for kata in kata_pekerjaan:
                bobot_tertinggi = 0
                for kolom, bobot in BOBOT_KOLOM.items():
                    if nomor in posting_keyword[kata][kolom]:
                        bobot_tertinggi = max(bobot_tertinggi, bobot)
                nilai += bobot_tertinggi
            skor_keyword = (nilai / (len(kata_pekerjaan) * 5)) * 40

        skor_skill = 0
        skill_cocok = 0
        if hasil_per_skill:
            for skill, baris in hasil_per_skill:
                if nomor in baris:
                    skill_cocok += 1
            skor_skill = (skill_cocok / len(hasil_per_skill)) * 40

        poin_filter = 0
        jumlah_filter = 0
        if lokasi:
            jumlah_filter += 1
            poin_filter += 1
        if jenis:
            jumlah_filter += 1
            poin_filter += 1
        if pendidikan in level_pendidikan:
            jumlah_filter += 1
            poin_filter += 1
        if pengalaman is not None:
            jumlah_filter += 1
            poin_filter += 1
        if gaji_min is not None and int(gaji_min) > 0:
            jumlah_filter += 1
            poin_filter += 1

        nilai_teks = 0
        bobot_teks = 0
        if kata_pekerjaan:
            nilai_teks += skor_keyword
            bobot_teks += 40
        if hasil_per_skill:
            nilai_teks += skor_skill
            bobot_teks += 40
        if jumlah_filter:
            nilai_teks += (poin_filter / jumlah_filter) * 20
            bobot_teks += 20
        skor = round(nilai_teks / bobot_teks * 100) if bobot_teks else 100

        hasil.append({"nomor": nomor, "skor_search": skor})

    return hasil
