import os
import pandas as pd

LIST_PEKERJAAN = {
    "SPG / Promotor": [
        "spg",
        "spb",
        "sales promotion girl",
        "sales promotion boy",
        "sales promoter",
        "sales promotor",
        "promotor",
        "promoter",
        "product promoter",
        "brand ambassador"
    ],

    "Sales": [
        "sales",
        "sales executive",
        "sales representative",
        "sales consultant",
        "sales assistant",
        "sales associate",
        "account executive",
        "account manager",
        "field sales",
        "inside sales",
        "telesales"
    ],

    "Marketing": [
        "marketing",
        "marketing executive",
        "marketing specialist",
        "marketing staff",
        "digital marketing",
        "digital marketer",
        "marketing communication",
        "marcom",
        "brand marketing"
    ],

    "Customer Service": [
        "customer service",
        "customer support",
        "customer care",
        "call center",
        "contact center",
        "client service",
        "customer relation"
    ],

    "Administrasi": [
        "admin",
        "administrator",
        "administrasi",
        "staff administrasi",
        "administration staff",
        "administrative assistant",
        "office administrator"
    ],

    "Akuntansi": [
        "accounting",
        "accountant",
        "staff accounting",
        "accounting staff",
        "accounting supervisor",
        "bookkeeper",
        "pembukuan"
    ],

    "Keuangan": [
        "finance",
        "financial analyst",
        "finance staff",
        "finance officer",
        "finance supervisor",
        "financial controller"
    ],

    "Kolektor / Penagihan": [
        "collection",
        "field collection",
        "kolektor",
        "collector",
        "debt collector"
    ],

    "Gudang": [
        "warehouse",
        "staff gudang",
        "staf gudang",
        "warehouse staff",
        "warehouse operator",
        "warehouse supervisor",
        "kepala gudang",
        "inventory staff"
    ],

    "Kasir": [
        "kasir",
        "cashier",
        "cashier staff",
        "cashier supervisor"
    ],

    "Barista": [
        "barista",
        "coffee maker"
    ],

    "Restoran / F&B": [
        "waiter",
        "waitress",
        "server",
        "cook",
        "chef",
        "cook helper",
        "kitchen staff",
        "kitchen crew",
        "crew outlet",
        "steward",
        "bartender",
        "baker"
    ],

    "Pengemudi": [
        "driver",
        "supir",
        "sopir",
        "pengemudi",
        "personal driver",
        "chauffeur"
    ],

    "Kurir": [
        "kurir",
        "courier",
        "delivery driver",
        "delivery courier",
        "rider"
    ],

    "Desain Grafis": [
        "graphic designer",
        "desainer grafis",
        "visual designer",
        "creative designer",
        "graphic artist"
    ],

    "Content Creator": [
        "content creator",
        "video content creator",
        "content specialist",
        "content writer",
        "content producer"
    ],

    "Video Editor": [
        "video editor",
        "editor video",
        "video editing",
        "video production editor"
    ],

    "Social Media": [
        "social media",
        "social media specialist",
        "social media officer",
        "social media admin",
        "social media manager"
    ],

    "Programmer / IT": [
        "programmer",
        "software developer",
        "software engineer",
        "web developer",
        "frontend developer",
        "backend developer",
        "full stack developer",
        "mobile developer",
        "it support",
        "system analyst",
        "data analyst",
        "data scientist"
    ],

    "Human Resources": [
        "hr",
        "hrd",
        "human resources",
        "hr generalist",
        "hr specialist",
        "recruiter",
        "talent acquisition",
        "staff recruitment",
        "recruitment officer"
    ],

    "Guru / Pengajar": [
        "guru",
        "teacher",
        "tutor",
        "pengajar",
        "instructor",
        "lecturer",
        "dosen"
    ],

    "Dokter Hewan": [
        "dokter hewan",
        "veterinarian",
        "veteriner",
        "vet",
        "asisten dokter hewan",
        "paramedik veteriner"
    ],

    "Kesehatan": [
        "perawat",
        "nurse",
        "dokter",
        "doctor",
        "dokter umum",
        "apoteker",
        "pharmacist",
        "asisten apoteker",
        "bidan",
        "ahli gizi",
        "nutritionist"
    ],

    "Teknisi": [
        "teknisi",
        "technician",
        "maintenance technician",
        "electrical technician",
        "teknisi ac",
        "mekanik",
        "mechanic"
    ],

    "Produksi": [
        "operator produksi",
        "production operator",
        "production staff",
        "production supervisor",
        "production worker",
        "operator mesin"
    ],

    "Quality Control": [
        "quality control",
        "qc",
        "quality assurance",
        "qa",
        "quality inspector"
    ],

    "Keamanan": [
        "security",
        "satpam",
        "security guard",
        "petugas keamanan"
    ],

    "Kebersihan": [
        "cleaning service",
        "cleaner",
        "office boy",
        "office girl",
        "housekeeping",
        "petugas kebersihan"
    ],

    "Public Relations": [
        "public relations",
        "public relation",
        "pr staff",
        "public relations officer",
        "communication officer"
    ],

    "Project Management": [
        "project manager",
        "project coordinator",
        "project officer",
        "project administrator"
    ],

    "Business Development": [
        "business development",
        "business development executive",
        "business development officer",
        "business development manager"
    ],

    "Logistik": [
        "logistics",
        "logistik",
        "logistics staff",
        "logistics officer",
        "supply chain",
        "procurement",
        "purchasing"
    ]
}

LEVEL_PENDIDIKAN = {
    "TIDAK DISEBUTKAN": 0,
    "SD": 1,
    "SMP": 2,
    "SMA/SMK": 3,
    "D3/D4": 4,
    "S1": 5,
    "S2": 6,
    "S3": 7
}

MAP_PENDIDIKAN = {
    "SD": "SD",
    "PRIMARY_SCHOOL": "SD",
    "SMP": "SMP",
    "SECONDARY_SCHOOL": "SMP",
    "SMA": "SMA/SMK",
    "SMK": "SMA/SMK",
    "SMA/SMK": "SMA/SMK",
    "SLTA": "SMA/SMK",
    "HIGH_SCHOOL": "SMA/SMK",
    "D1": "D3/D4",
    "D2": "D3/D4",
    "D3": "D3/D4",
    "D4": "D3/D4",
    "D3/D4": "D3/D4",
    "DIPLOMA": "D3/D4",
    "S1": "S1",
    "SARJANA": "S1",
    "BACHELOR_DEGREE": "S1",
    "PROFESSIONAL_EDUCATION": "S1",
    "S2": "S2",
    "MAGISTER": "S2",
    "MASTER_DEGREE": "S2",
    "S3": "S3",
    "DOKTOR": "S3",
    "DOCTORATE": "S3"
}


def clean_text(text):
    text = " ".join(str(text).split())
    if text.lower() in ["n/a", "na", "none", "nan", "-"]:
        return ""
    return text


def normalisasi_pendidikan(text):
    key = str(text).upper().strip()
    if key in MAP_PENDIDIKAN:
        return MAP_PENDIDIKAN[key]
    else:
        return "TIDAK DISEBUTKAN"


def get_angka(text):
    s = str(text).replace(".", "").replace(",", "")
    temp = ""
    for c in s:
        if c.isdigit():
            temp += c
        else:
            temp += " "

    nums = temp.split()
    if len(nums) == 0:
        return 0, 0
    elif len(nums) == 1:
        return int(nums[0]), int(nums[0])
    else:
        return int(nums[0]), int(nums[1])
    

def get_kategori(judul):
    title = str(judul).lower()
    for c in ["/", "-", "(", ")", ",", ".", "&", "|", ":", ";", "+", "_"]:
        title = title.replace(c, " ")
    title = " " + " ".join(title.split()) + " "

    for kategori, keywords in LIST_PEKERJAAN.items():
        for kw in keywords:
            if " " + kw + " " in title:
                return kategori
    return "Lainnya"   


def olah_data(file_csv="glints_dataset - Copy.csv", ulang=False):
    output_csv = "glints_clean.csv"

    if os.path.exists(output_csv) and not ulang:
        print("Membaca dataset:", output_csv)
        return pd.read_csv(output_csv, keep_default_na=False)

    if not os.path.exists(file_csv):
        print("File tidak ditemukan:", file_csv)
        return None

    print("Melakukan preprocessing")
    df = pd.read_csv(file_csv, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    df.columns = df.columns.str.strip().str.lower()
    total_awal = len(df)

    cols = [
        "job_title",
        "company_name",
        "location",
        "job_type",
        "experience_level",
        "education_req",
        "salary_range",
        "job_requirements"
    ]
    df = df[cols].copy()

    for col in cols:
        df[col] = df[col].apply(clean_text)

    df = df[df["job_title"] != ""]
    df = df.drop_duplicates(subset=["job_title", "company_name", "location"]).reset_index(drop=True)

    df["pendidikan"] = df["education_req"].apply(normalisasi_pendidikan)
    df["skor_pendidikan"] = df["pendidikan"].map(LEVEL_PENDIDIKAN)

    min_exp = []
    max_exp = []
    for val in df["experience_level"]:
        a, b = get_angka(val)
        min_exp.append(a)
        max_exp.append(b)
    df["min_exp"] = min_exp
    df["max_exp"] = max_exp

    min_gaji = []
    max_gaji = []
    for val in df["salary_range"]:
        a, b = get_angka(val)
        min_gaji.append(a)
        max_gaji.append(b)
    df["min_gaji"] = min_gaji
    df["max_gaji"] = max_gaji

    df["kategori_pekerjaan"] = df["job_title"].apply(get_kategori)

    df.to_csv(output_csv, index=False, encoding="utf-8-sig")
    print(f"Jml data sebelum preprocessing: {total_awal}, Jml data setelah preprocessing: {len(df)}")
    return df


if __name__ == "__main__":
    olah_data(ulang=True)