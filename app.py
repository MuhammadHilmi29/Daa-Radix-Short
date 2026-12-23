import html
import io
import contextlib
import math
import pandas as pd
import streamlit as st

from AHS import adaptive_hybrid_sort, model_xgboost
from binary_search import cari_kategori, siapkan_data_urut
from preprocessing import (
    LEVEL_PENDIDIKAN,
    LIST_PEKERJAAN,
    normalisasi_pendidikan,
    olah_data,
)

# ---------------------------------------------------------------------------
# Page Config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AHS Job Finder — Sistem Pencarian Lowongan Kerja",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Session State Initialization (Early so theme CSS reacts immediately)
# ---------------------------------------------------------------------------
if "dark_mode" not in st.session_state:
    st.session_state["dark_mode"] = False
if "page" not in st.session_state:
    st.session_state["page"] = "home"
if "has_searched" not in st.session_state:
    st.session_state["has_searched"] = False
if "search_params" not in st.session_state:
    st.session_state["search_params"] = {
        "gaji_min": 0,
        "kota": "",
        "exp": 0,
        "kategori": "Semua Kategori",
        "pendidikan": "Semua",
        "tipe": "Semua",
        "skills": "",
    }
if "page_num" not in st.session_state:
    st.session_state["page_num"] = 1

# ---------------------------------------------------------------------------
# Custom CSS (Editorial Corporate — Deep Blue #0b4da2 + Dark Mode Support)
# ---------------------------------------------------------------------------
dark_css = (
    """
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: #0b1120 !important;
        color: #e2e8f0 !important;
    }
    h1, h2, h3, h4, .stSubheader, [data-testid="stCaptionContainer"], .stMarkdown p, label {
        color: #e2e8f0 !important;
    }
    .ahs-hero p, .ahs-search-banner p, .ahs-blue-card, .ahs-blue-band {
        color: #e2e8f0 !important;
    }
    .ahs-brand-title {
        color: #f8fafc !important;
    }
    .ahs-brand-sub {
        color: #94a3b8 !important;
    }
    .ahs-stats-strip, .ahs-white-card, .ahs-kpi-card:not(.highlight), .job-card {
        background: #11192b !important;
        border-color: #25324a !important;
    }
    .ahs-stat-item {
        border-right-color: #25324a !important;
    }
    .ahs-stat-val, .ahs-kpi-value, .ahs-white-card h3 {
        color: #f8fafc !important;
    }
    .ahs-stat-val.blue {
        color: #60a5fa !important;
    }
    .ahs-stat-label, .ahs-stat-desc, .ahs-kpi-label, .ahs-kpi-sub, .ahs-white-card li, .job-desc {
        color: #94a3b8 !important;
    }
    .job-info-grid {
        color: #cbd5e1 !important;
        border-top-color: #25324a !important;
    }
    .skill-pill {
        background: #1e293b !important;
        color: #cbd5e1 !important;
        border-color: #334155 !important;
    }
    .skill-pill.matched {
        background: #2563eb !important;
        color: #ffffff !important;
        border-color: #2563eb !important;
    }
    [data-testid="stForm"] {
        background-color: #11192b !important;
        border-color: #25324a !important;
    }
    [data-testid="stForm"] input,
    [data-testid="stForm"] [data-baseweb="input"],
    [data-testid="stForm"] [data-baseweb="base-input"] {
        background-color: #0f172a !important;
        color: #f1f5f9 !important;
        border-color: #334155 !important;
        caret-color: #60a5fa !important;
    }
    [data-testid="stForm"] input::placeholder {
        color: #94a3b8 !important;
        opacity: 1 !important;
    }
    [data-testid="stTooltipIcon"] svg {
        fill: #94a3b8 !important;
        color: #94a3b8 !important;
    }
    [data-testid="stForm"] [data-testid="stNumberInputStepDown"],
    [data-testid="stForm"] [data-testid="stNumberInputStepUp"] {
        background-color: #1e293b !important;
        color: #f1f5f9 !important;
        border-color: #334155 !important;
    }
    [data-testid="stForm"] [data-testid="stNumberInputStepDown"] svg,
    [data-testid="stForm"] [data-testid="stNumberInputStepUp"] svg {
        fill: #f1f5f9 !important;
        color: #f1f5f9 !important;
    }
    [data-testid="stAppViewContainer"] button[kind="secondary"],
    [data-testid="stAppViewContainer"] button[kind="secondaryFormSubmit"],
    [data-testid="stAppViewContainer"] [data-testid="stBaseButton-secondary"],
    [data-testid="stAppViewContainer"] [data-testid="stBaseButton-secondaryFormSubmit"] {
        background-color: #162033 !important;
        color: #e2e8f0 !important;
        border: 1px solid #334155 !important;
    }
    [data-testid="stAppViewContainer"] button[kind="secondary"]:hover,
    [data-testid="stAppViewContainer"] button[kind="secondaryFormSubmit"]:hover,
    [data-testid="stAppViewContainer"] [data-testid="stBaseButton-secondary"]:hover,
    [data-testid="stAppViewContainer"] [data-testid="stBaseButton-secondaryFormSubmit"]:hover {
        border-color: #60a5fa !important;
        color: #ffffff !important;
    }
    [data-testid="stAppViewContainer"] button[kind="primaryFormSubmit"],
    [data-testid="stAppViewContainer"] [data-testid="stBaseButton-primaryFormSubmit"] {
        background-color: #2563eb !important;
        color: #ffffff !important;
        border-color: #2563eb !important;
    }
    [data-testid="stAppViewContainer"] button[kind="pills"],
    [data-testid="stAppViewContainer"] [data-testid="stBaseButton-pills"],
    [data-testid="stAppViewContainer"] [data-testid="stButtonGroup"] button[aria-pressed="false"],
    [data-testid="stAppViewContainer"] [data-baseweb="button-group"] button[aria-pressed="false"] {
        background-color: #162033 !important;
        color: #cbd5e1 !important;
        border: 1px solid #334155 !important;
    }
    [data-testid="stAppViewContainer"] button[kind="pills"]:hover,
    [data-testid="stAppViewContainer"] [data-testid="stBaseButton-pills"]:hover,
    [data-testid="stAppViewContainer"] [data-testid="stButtonGroup"] button[aria-pressed="false"]:hover {
        border-color: #60a5fa !important;
        color: #ffffff !important;
    }
    [data-testid="stAppViewContainer"] button[kind="pillsActive"],
    [data-testid="stAppViewContainer"] [data-testid="stBaseButton-pillsActive"],
    [data-testid="stAppViewContainer"] [data-testid="stButtonGroup"] button[aria-pressed="true"],
    [data-testid="stAppViewContainer"] [data-baseweb="button-group"] button[aria-pressed="true"] {
        background-color: #2563eb !important;
        color: #ffffff !important;
        border: 1px solid #2563eb !important;
    }
    [data-testid="stAppViewContainer"] button[kind="pills"] *,
    [data-testid="stAppViewContainer"] button[kind="pillsActive"] *,
    [data-testid="stAppViewContainer"] button[kind="secondaryFormSubmit"] *,
    [data-testid="stAppViewContainer"] button[kind="primaryFormSubmit"] *,
    [data-testid="stAppViewContainer"] [data-testid="stBaseButton-pills"] *,
    [data-testid="stAppViewContainer"] [data-testid="stBaseButton-pillsActive"] * {
        color: inherit !important;
    }
    """
    if st.session_state["dark_mode"]
    else ""
)

st.markdown(
    """
<style>
    /* Hide default Streamlit chrome clutter while keeping layout clean */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {
        background: transparent !important;
        backdrop-filter: none !important;
    }

    .block-container {
        padding-top: 3.25rem;
        padding-bottom: 2.5rem;
        max-width: 1220px;
    }

    /* Navbar */
    .ahs-navbar {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 0.75rem 1.25rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }
    .ahs-brand {
        display: flex;
        align-items: center;
        gap: 0.65rem;
    }
    .ahs-logo {
        width: 36px;
        height: 36px;
        border-radius: 9px;
        background: #0b4da2;
        color: #ffffff;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 0.78rem;
    }
    .ahs-brand-title {
        font-weight: 800;
        font-size: 0.95rem;
        color: #0f172a;
        line-height: 1.15;
    }
    .ahs-brand-sub {
        font-size: 0.7rem;
        color: #64748b;
    }

    /* Hero Section */
    .ahs-hero {
        background:
            linear-gradient(135deg, rgba(6, 21, 41, 0.94) 0%, rgba(8, 43, 92, 0.86) 55%, rgba(6, 21, 41, 0.94) 100%),
            radial-gradient(circle at 20% 30%, rgba(59, 130, 246, 0.35), transparent 45%);
        color: #ffffff;
        border-radius: 18px 18px 0 0;
        padding: 3.25rem 2rem 2.75rem 2rem;
        text-align: center;
    }
    .ahs-hero-pill {
        display: inline-block;
        padding: 0.3rem 0.85rem;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.22);
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        margin-bottom: 1rem;
    }
    .ahs-hero h1 {
        font-size: 2.15rem;
        font-weight: 800;
        line-height: 1.2;
        margin: 0 auto 0.85rem auto;
        max-width: 820px;
        color: #ffffff;
    }
    .ahs-hero p {
        font-size: 0.92rem;
        color: #e2e8f0;
        max-width: 660px;
        margin: 0 auto;
        line-height: 1.6;
    }

    /* White 4-Stats Strip */
    .ahs-stats-strip {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-top: none;
        border-radius: 0 0 18px 18px;
        padding: 1.75rem 1.5rem;
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 1.25rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    .ahs-stat-item {
        padding-right: 1rem;
        border-right: 1px solid #e2e8f0;
    }
    .ahs-stat-item:last-child {
        border-right: none;
        padding-right: 0;
    }
    .ahs-stat-label {
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748b;
        margin-bottom: 0.25rem;
    }
    .ahs-stat-val {
        font-size: 1.65rem;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.2;
    }
    .ahs-stat-val.blue {
        color: #0b4da2;
        font-size: 1.45rem;
    }
    .ahs-stat-desc {
        font-size: 0.74rem;
        color: #64748b;
        margin-top: 0.25rem;
        line-height: 1.4;
    }

    /* Editorial Sections */
    .ahs-dark-band {
        background: linear-gradient(120deg, #061529 0%, #0b254b 60%, #0b4da2 100%);
        color: #ffffff;
        border-radius: 18px;
        padding: 2.25rem 2rem;
        margin-bottom: 1.5rem;
    }
    .ahs-blue-band {
        background: #0b4da2;
        color: #ffffff;
        border-radius: 18px;
        padding: 2.25rem 2rem;
        margin-bottom: 1.5rem;
    }
    .ahs-white-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 1.35rem;
        height: 100%;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    .ahs-blue-card {
        background: #0b4da2;
        color: #ffffff;
        border-radius: 14px;
        padding: 1.35rem;
        height: 100%;
        box-shadow: 0 2px 8px rgba(11, 77, 162, 0.2);
    }

    /* Search Page Header */
    .ahs-search-banner {
        background: #0b4da2;
        color: #ffffff;
        border-radius: 16px;
        padding: 1.5rem 1.75rem;
        margin-bottom: 1rem;
    }
    .ahs-search-banner h2 {
        margin: 0.25rem 0 0.35rem 0;
        font-size: 1.6rem;
        font-weight: 800;
        color: #ffffff;
    }
    .ahs-search-banner p {
        margin: 0;
        font-size: 0.85rem;
        color: #dbeafe;
    }

    /* Summary KPI Cards on Search Page */
    .ahs-kpi-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 1rem;
        margin: 1rem 0 1.25rem 0;
    }
    .ahs-kpi-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1rem 1.2rem;
    }
    .ahs-kpi-card.highlight {
        background: #0b4da2;
        border-color: #0b4da2;
        color: #ffffff;
    }
    .ahs-kpi-label {
        font-size: 0.68rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748b;
    }
    .ahs-kpi-card.highlight .ahs-kpi-label {
        color: #bfdbfe;
    }
    .ahs-kpi-value {
        font-size: 1.3rem;
        font-weight: 800;
        color: #0f172a;
        margin: 0.2rem 0;
    }
    .ahs-kpi-card.highlight .ahs-kpi-value {
        color: #ffffff;
    }
    .ahs-kpi-sub {
        font-size: 0.74rem;
        color: #64748b;
    }
    .ahs-kpi-card.highlight .ahs-kpi-sub {
        color: #dbeafe;
    }

    /* Job Card (Deep Blue Header + White Body) */
    .job-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        overflow: hidden;
        margin-bottom: 1rem;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.05);
    }
    .job-card-head {
        background: #0b4da2;
        color: #ffffff;
        padding: 0.9rem 1.15rem;
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        gap: 0.75rem;
    }
    .job-card-meta {
        font-size: 0.68rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #bfdbfe;
    }
    .job-card-title {
        font-size: 0.98rem;
        font-weight: 700;
        color: #ffffff;
        margin: 0.15rem 0;
        line-height: 1.3;
    }
    .job-card-company {
        font-size: 0.78rem;
        color: #dbeafe;
    }
    .job-badge {
        background: #ffffff;
        color: #0b4da2;
        font-size: 0.72rem;
        font-weight: 800;
        padding: 0.28rem 0.65rem;
        border-radius: 999px;
        white-space: nowrap;
        flex-shrink: 0;
    }
    .job-badge.preview {
        background: rgba(255, 255, 255, 0.16);
        color: #ffffff;
        border: 1px solid rgba(255, 255, 255, 0.35);
    }
    .job-card-body {
        padding: 1rem 1.15rem;
    }
    .job-desc {
        font-size: 0.8rem;
        color: #475569;
        margin-bottom: 0.75rem;
        line-height: 1.45;
    }
    .job-info-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.45rem 0.75rem;
        font-size: 0.78rem;
        color: #334155;
        padding-top: 0.6rem;
        border-top: 1px solid #f1f5f9;
        margin-bottom: 0.7rem;
    }
    .job-skills {
        display: flex;
        flex-wrap: wrap;
        gap: 0.35rem;
    }
    .skill-pill {
        font-size: 0.7rem;
        font-weight: 500;
        padding: 0.18rem 0.55rem;
        border-radius: 999px;
        background: #f1f5f9;
        color: #475569;
        border: 1px solid #e2e8f0;
    }
    .skill-pill.matched {
        background: #0b4da2;
        color: #ffffff;
        border-color: #0b4da2;
    }

    @media (max-width: 768px) {
        .ahs-stats-strip, .ahs-kpi-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
        .ahs-stat-item {
            border-right: none;
            padding-right: 0;
        }
        .ahs-hero h1 {
            font-size: 1.5rem;
        }
    }
    @media (max-width: 520px) {
        .ahs-stats-strip, .ahs-kpi-grid, .job-info-grid {
            grid-template-columns: 1fr;
        }
    }
"""
    + dark_css
    + """
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Cached Data & Model Loaders
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Memuat dataset lowongan kerja...")
def load_dataset():
    df = olah_data("glints_dataset - Copy.csv")
    if df is None:
        return None, None, {}
    data_urut = siapkan_data_urut(df, kolom="kategori_pekerjaan")

    # Compute exact dataset statistics for the Home white KPI strip
    total_loker = len(df)
    total_kota = int(df["location"].astype(str).str.strip().replace("", pd.NA).dropna().nunique())
    total_kategori = int(df["kategori_pekerjaan"].astype(str).str.strip().replace("", pd.NA).dropna().nunique())

    gaji_df = df[(df["min_gaji"] > 0) & (df["max_gaji"] > 0)]
    if len(gaji_df) > 0:
        p01 = int(gaji_df["min_gaji"].quantile(0.01))
        p99 = int(gaji_df["max_gaji"].quantile(0.99))
    else:
        p01, p99 = 0, 0

    stats = {
        "total_loker": total_loker,
        "total_kota": total_kota,
        "total_kategori": total_kategori,
        "with_salary": len(gaji_df),
        "p01_gaji": p01,
        "p99_gaji": p99,
    }
    return df, data_urut, stats


@st.cache_resource(show_spinner="Memuat model XGBoost AHS...")
def load_model():
    return model_xgboost(nama_file="ahs_model.json")


# ---------------------------------------------------------------------------
# Formatting & Filtering Helpers
# ---------------------------------------------------------------------------
def format_id_int(val: int) -> str:
    return f"{val:,}".replace(",", ".")


def format_rp_short(val: int) -> str:
    if val <= 0:
        return "0"
    if val >= 1_000_000:
        jt = val / 1_000_000
        return f"{int(jt)}jt" if jt.is_integer() else f"{jt:.1f}jt".replace(".", ",")
    if val >= 1_000:
        return f"{val // 1_000}rb"
    return str(val)


def format_gaji_range(min_g: int, max_g: int) -> str:
    if min_g == 0 and max_g == 0:
        return "Tidak disebutkan"
    if min_g == max_g:
        return f"Rp {format_id_int(min_g)}"
    return f"Rp {format_id_int(min_g)} – Rp {format_id_int(max_g)}"


def format_tipe(t: str) -> str:
    return str(t).replace("_", " ").title()


def build_job_description(row: dict) -> str:
    kategori = str(row.get("kategori_pekerjaan", "Lainnya"))
    tipe = format_tipe(row.get("job_type", ""))
    exp = str(row.get("experience_level", "")).strip() or "semua level pengalaman"
    edu = str(row.get("pendidikan", "")).strip() or "semua jenjang"
    perusahaan = str(row.get("company_name", "")).strip()
    lokasi = str(row.get("location", "")).strip()
    return (
        f"Posisi {kategori} ({tipe}) di {perusahaan}, penempatan {lokasi}. "
        f"Terbuka untuk kandidat minimal {edu} dengan pengalaman {exp}."
    )


def render_job_card_html(idx: int, item: dict, is_search_result: bool, skill_user: list[str]) -> str:
    judul = html.escape(str(item["judul"]))
    perusahaan = html.escape(str(item["perusahaan"]))
    kategori = html.escape(str(item["kategori"]))
    lokasi = html.escape(str(item["lokasi"]))
    tipe = html.escape(format_tipe(item["tipe"]))
    gaji = html.escape(format_gaji_range(item["min_gaji"], item["max_gaji"]))
    edu = html.escape(str(item["pendidikan"]) or "-")
    exp = html.escape(str(item["pengalaman"]) or "-")
    desc = html.escape(str(item["deskripsi"]))

    if is_search_result:
        badge_html = f'<span class="job-badge">Cocok {item["skor"]}%</span>'
    else:
        badge_html = '<span class="job-badge preview">Preview</span>'

    raw_skills = [s.strip() for s in str(item["skill"]).split(",") if s.strip()][:5]
    skill_pills = []
    for sk in raw_skills:
        sk_lower = sk.lower()
        is_match = is_search_result and any(u in sk_lower for u in skill_user)
        cls = "skill-pill matched" if is_match else "skill-pill"
        suffix = " ✓" if is_match else ""
        skill_pills.append(f'<span class="{cls}">{html.escape(sk)}{suffix}</span>')
    if not skill_pills:
        skill_pills.append('<span class="skill-pill">Tidak ada skill spesifik</span>')

    return f"""
    <div class="job-card">
        <div class="job-card-head">
            <div style="min-width: 0;">
                <div class="job-card-meta">#{idx} • {kategori}</div>
                <div class="job-card-title">{judul}</div>
                <div class="job-card-company">{perusahaan}</div>
            </div>
            {badge_html}
        </div>
        <div class="job-card-body">
            <div class="job-desc">{desc}</div>
            <div class="job-info-grid">
                <div>📍 {lokasi} ({tipe})</div>
                <div>💰 <strong>{gaji}</strong></div>
                <div>🎓 Min. {edu}</div>
                <div>💼 Exp: {exp}</div>
            </div>
            <div class="job-skills">{''.join(skill_pills)}</div>
        </div>
    </div>
    """


def run_job_search(df, data_urut, model_xgb, params: dict):
    kategori = params["kategori"]
    gaji_min = params["gaji_min"]
    kota_q = params["kota"].strip().lower()
    edu_input = params["pendidikan"]
    exp_user = params["exp"]
    tipe_filter = params["tipe"]
    skill_user = [s.strip().lower() for s in params["skills"].split(",") if s.strip()]

    if edu_input == "Semua":
        skor_edu = 0
    else:
        edu_user = normalisasi_pendidikan(edu_input.upper())
        skor_edu = LEVEL_PENDIDIKAN.get(edu_user, 0)

    if kategori == "Semua Kategori":
        df_kandidat = df
    else:
        df_kandidat = cari_kategori(df, data_urut, kategori)

    # Vectorized pre-filtering for fast performance on 39.955 rows
    kandidat = df_kandidat
    if tipe_filter != "Semua":
        kandidat = kandidat[kandidat["job_type"].astype(str).str.upper() == tipe_filter]

    if kota_q:
        kandidat = kandidat[kandidat["location"].astype(str).str.lower().str.contains(kota_q, regex=False, na=False)]

    if gaji_min > 0:
        no_salary = (kandidat["min_gaji"] == 0) & (kandidat["max_gaji"] == 0)
        kandidat = kandidat[no_salary | (kandidat["min_gaji"] >= gaji_min)]

    if len(kandidat) == 0:
        return [], "Tidak ada kandidat", 0

    # Calculate match score (identical formula to main.py)
    hasil = []
    for row in kandidat.to_dict("records"):
        min_gaji = int(row["min_gaji"])
        max_gaji = int(row["max_gaji"])
        edu_loker = int(row["skor_pendidikan"])
        exp_loker = int(row["min_exp"])
        syarat = str(row["job_requirements"]).lower()
        judul = str(row["job_title"]).lower()

        skor = 0
        if skill_user:
            cocok = sum(1 for s in skill_user if s in syarat or s in judul)
            skor += int((cocok / len(skill_user)) * 50)
        else:
            skor += 50

        if edu_loker == 0 or skor_edu == 0 or skor_edu >= edu_loker:
            skor += 25

        if exp_loker <= 0 or exp_user >= exp_loker:
            skor += 25

        hasil.append(
            {
                "judul": row["job_title"],
                "perusahaan": row["company_name"],
                "lokasi": str(row["location"]),
                "min_gaji": min_gaji,
                "max_gaji": max_gaji,
                "pendidikan": row["pendidikan"],
                "pengalaman": row["experience_level"],
                "skill": row["job_requirements"],
                "kategori": row["kategori_pekerjaan"],
                "tipe": row["job_type"],
                "deskripsi": build_job_description(row),
                "skor": int(skor),
            }
        )

    list_skor = [int(item["skor"]) for item in hasil]

    # Run adaptive_hybrid_sort and capture its chosen algorithm log
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        skor_urut = adaptive_hybrid_sort(list_skor, model_xgb)
    algo_log = buf.getvalue().strip() or "Selesai tanpa sort (n < 2 atau k = 1)"

    skor_urut.reverse()

    kelompok = {}
    for item in hasil:
        kelompok.setdefault(item["skor"], []).append(item)

    rekomendasi = []
    done = set()
    for s in skor_urut:
        if s not in done:
            rekomendasi.extend(kelompok[s])
            done.add(s)

    return rekomendasi, algo_log, len(df_kandidat)


def get_preview_jobs(df, limit: int = 6) -> list[dict]:
    """Select diverse real jobs with salary info for the initial preview."""
    subset = df[(df["min_gaji"] > 0) & (df["job_requirements"].astype(str).str.strip() != "")]
    if len(subset) == 0:
        subset = df
    picked = subset.drop_duplicates(subset=["kategori_pekerjaan"]).head(limit)
    previews = []
    for row in picked.to_dict("records"):
        previews.append(
            {
                "judul": row["job_title"],
                "perusahaan": row["company_name"],
                "lokasi": str(row["location"]),
                "min_gaji": int(row["min_gaji"]),
                "max_gaji": int(row["max_gaji"]),
                "pendidikan": row["pendidikan"],
                "pengalaman": row["experience_level"],
                "skill": row["job_requirements"],
                "kategori": row["kategori_pekerjaan"],
                "tipe": row["job_type"],
                "deskripsi": build_job_description(row),
                "skor": 0,
            }
        )
    return previews


def selector_widget(label: str, options: list[str], default: str, key: str):
    """Clickable pills on Streamlit >= 1.40, with clean horizontal radio/selectbox fallback."""
    if hasattr(st, "pills"):
        selected = st.pills(label, options, default=default, key=key)
        return selected if selected is not None else default
    return st.selectbox(label, options, index=options.index(default), key=key)


def go_to(page_name: str):
    st.session_state["page"] = page_name


# ---------------------------------------------------------------------------
# Load Data & Model
# ---------------------------------------------------------------------------
df, data_urut, stats = load_dataset()
if df is None:
    st.error("Dataset `glints_clean.csv` atau `glints_dataset - Copy.csv` tidak ditemukan.")
    st.stop()

model_xgb = load_model()


# ---------------------------------------------------------------------------
# Top Navigation Bar
# ---------------------------------------------------------------------------
nav_col1, nav_col2, nav_col3, nav_col4 = st.columns([4.4, 1.3, 2.3, 1.2])
with nav_col1:
    st.markdown(
        """
        <div class="ahs-brand" style="padding: 0.25rem 0;">
            <div class="ahs-logo">AHS</div>
            <div>
                <div class="ahs-brand-title">AHS JOB FINDER</div>
                <div class="ahs-brand-sub">Sistem Pemeringkatan Lowongan Kerja • Adaptive Hybrid Sorting</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with nav_col2:
    is_home = st.session_state["page"] == "home"
    if st.button(
        "🏠 Home",
        use_container_width=True,
        type="primary" if is_home else "secondary",
        key="nav_home",
    ):
        go_to("home")
        st.rerun()
with nav_col3:
    is_search = st.session_state["page"] == "search"
    if st.button(
        "🔍 Sistem Pencarian Kerja",
        use_container_width=True,
        type="primary" if is_search else "secondary",
        key="nav_search",
    ):
        go_to("search")
        st.rerun()
with nav_col4:
    theme_label = "☀️ Light" if st.session_state["dark_mode"] else "🌙 Dark"
    if st.button(theme_label, use_container_width=True, type="secondary", key="nav_theme"):
        st.session_state["dark_mode"] = not st.session_state["dark_mode"]
        st.rerun()

st.markdown("<div style='height: 0.5rem'></div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# PAGE 1: HOME (EDITORIAL CORPORATE)
# ---------------------------------------------------------------------------
if st.session_state["page"] == "home":
    total_loker_str = format_id_int(stats["total_loker"])
    total_kota_str = format_id_int(stats["total_kota"])
    total_kat_str = f"{stats['total_kategori']} Kategori"
    range_gaji_str = f"{format_rp_short(stats['p01_gaji'])} – {format_rp_short(stats['p99_gaji'])}"
    with_salary_str = format_id_int(stats["with_salary"])

    st.markdown(
        f"""
        <div class="ahs-hero">
            <div class="ahs-hero-pill">Portal Informasi &amp; Pemeringkatan Lowongan Kerja</div>
            <h1>SISTEM PENCARIAN LOWONGAN KERJA BERDASARKAN SKILL &amp; PENGALAMAN</h1>
            <p>
                Memahami tantangan aksesibilitas informasi lowongan kerja, risiko penipuan data pribadi,
                dan solusi pemeringkatan terpercaya dengan pendekatan <strong>Binary Search</strong>
                dan <strong>Adaptive Hybrid Sorting</strong>.
            </p>
        </div>

        <div class="ahs-stats-strip">
            <div class="ahs-stat-item">
                <div class="ahs-stat-label">Total Lowongan Tersedia</div>
                <div class="ahs-stat-val">{total_loker_str}</div>
                <div class="ahs-stat-desc">Lowongan kerja bersih &amp; siap dicari dari dataset Glints.</div>
            </div>
            <div class="ahs-stat-item">
                <div class="ahs-stat-label">Total Kota Tersedia</div>
                <div class="ahs-stat-val">{total_kota_str}</div>
                <div class="ahs-stat-desc">Cakupan kota, kecamatan, dan wilayah kerja di Indonesia.</div>
            </div>
            <div class="ahs-stat-item">
                <div class="ahs-stat-label">Kategori Pekerjaan</div>
                <div class="ahs-stat-val">{total_kat_str}</div>
                <div class="ahs-stat-desc">32 bidang kerja spesifik (IT, Sales, Admin, F&amp;B, dll.) + Lainnya.</div>
            </div>
            <div class="ahs-stat-item">
                <div class="ahs-stat-label">Range Gaji (Rp/Bulan)</div>
                <div class="ahs-stat-val blue">{range_gaji_str}</div>
                <div class="ahs-stat-desc">Rentang umum dari {with_salary_str} lowongan yang mencantumkan gaji.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta_l, cta_c, cta_r = st.columns([2, 2, 2])
    with cta_c:
        if st.button("Buka Sistem Pencarian Kerja →", type="primary", use_container_width=True, key="hero_cta"):
            go_to("search")
            st.rerun()

    st.markdown("<div style='height: 1rem'></div>", unsafe_allow_html=True)

    # Dark Feature Section
    st.markdown(
        """
        <div class="ahs-dark-band">
            <div style="font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: #93c5fd;">
                Tantangan Pencari Kerja
            </div>
            <h2 style="color: #ffffff; margin: 0.35rem 0 0.75rem 0; font-size: 1.55rem; font-weight: 800;">
                Kesenjangan Info, Lowongan Palsu &amp; Peluang Kerja
            </h2>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem; margin-top: 1rem;">
                <div style="background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14); border-radius: 12px; padding: 1rem;">
                    <div style="font-weight: 700; font-size: 0.88rem; margin-bottom: 0.35rem;">1. Binary Search Kategori</div>
                    <div style="font-size: 0.78rem; color: #cbd5e1;">Mempersempit puluhan ribu lowongan berdasarkan kategori pekerjaan dalam kompleksitas O(log n).</div>
                </div>
                <div style="background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14); border-radius: 12px; padding: 1rem;">
                    <div style="font-weight: 700; font-size: 0.88rem; margin-bottom: 0.35rem;">2. Scoring Kecocokan Profil</div>
                    <div style="font-size: 0.78rem; color: #cbd5e1;">Menghitung skor 0–100% dari kecocokan Skill (50%), Pendidikan (25%), dan Pengalaman (25%).</div>
                </div>
                <div style="background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14); border-radius: 12px; padding: 1rem;">
                    <div style="font-weight: 700; font-size: 0.88rem; margin-bottom: 0.35rem;">3. Adaptive Hybrid Sort</div>
                    <div style="font-size: 0.78rem; color: #cbd5e1;">Memilih Insertion, Counting, atau Radix Sort secara otomatis via FSM &amp; model XGBoost.</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Mengapa Platform Ini Hadir
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(
            """
            <div class="ahs-white-card">
                <div style="font-size: 0.7rem; font-weight: 700; text-transform: uppercase; color: #0b4da2; margin-bottom: 0.3rem;">Pertanyaan Utama</div>
                <h3 style="margin: 0 0 0.65rem 0; font-size: 1.05rem; font-weight: 800; color: #0f172a;">Mengapa Platform Ini Hadir</h3>
                <ul style="font-size: 0.82rem; color: #475569; padding-left: 1.1rem; margin: 0; line-height: 1.65;">
                    <li>Membantu pencari kerja menemukan lowongan sesuai gaji dan kota yang diinginkan.</li>
                    <li>Mengurutkan ribuan lowongan secara cepat dan adaptif.</li>
                    <li>Menampilkan transparansi skor kecocokan terhadap profil pelamar.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_b:
        st.markdown(
            """
            <div class="ahs-blue-card">
                <div style="font-size: 0.7rem; font-weight: 700; text-transform: uppercase; color: #bfdbfe; margin-bottom: 0.3rem;">Komitmen &amp; Solusi</div>
                <h3 style="margin: 0 0 0.65rem 0; font-size: 1.05rem; font-weight: 800; color: #ffffff;">Fokus Layanan Kami</h3>
                <ul style="font-size: 0.82rem; color: #eff6ff; padding-left: 1.1rem; margin: 0; line-height: 1.65;">
                    <li>Pencarian kategori cepat dengan <strong>Binary Search</strong>.</li>
                    <li>Input gaji dan kota fleksibel dari user; kategori, pendidikan, dan tipe tinggal pencet.</li>
                    <li>Pemeringkatan hanya dijalankan setelah user menekan tombol <strong>Cari &amp; Urutkan</strong>.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 1.25rem'></div>", unsafe_allow_html=True)

    # Bottom CTA Banner
    st.markdown(
        """
        <div class="ahs-blue-band" style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 1rem;">
            <div>
                <div style="font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: #bfdbfe;">
                    Siap Mencari Pekerjaan?
                </div>
                <div style="font-size: 1.25rem; font-weight: 800; margin-top: 0.2rem;">
                    Ingin Mencoba Pemeringkatan Lowongan Secara Langsung?
                </div>
                <div style="font-size: 0.82rem; color: #dbeafe;">
                    Masukkan gaji, kota, dan skill pilihanmu lalu klik <strong>Cari &amp; Urutkan</strong>.
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Mulai Cari Lowongan Sekarang →", type="primary", key="bottom_cta"):
        go_to("search")
        st.rerun()


# ---------------------------------------------------------------------------
# PAGE 2: SISTEM PENCARIAN KERJA
# ---------------------------------------------------------------------------
else:
    st.markdown(
        f"""
        <div class="ahs-search-banner">
            <div style="font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.07em; color: #bfdbfe;">
                Sistem Pencarian Kerja • {format_id_int(stats["total_loker"])} Lowongan Tersedia
            </div>
            <h2>Cari &amp; Urutkan Lowongan Sesuai Profilmu</h2>
            <p>
                Ketik <strong>gaji minimal</strong> dan <strong>kota</strong> yang kamu inginkan, pilih <strong>kategori</strong>,
                <strong>pendidikan</strong>, dan <strong>tipe pekerjaan</strong> dengan satu klik, lalu tekan <strong>Cari &amp; Urutkan</strong>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    kategori_options = ["Semua Kategori"] + list(LIST_PEKERJAAN.keys()) + ["Lainnya"]
    edu_options = ["Semua", "SD", "SMP", "SMA/SMK", "D3/D4", "S1", "S2", "S3"]
    tipe_options = ["Semua", "FULL_TIME", "CONTRACT", "PART_TIME", "PROJECT_BASED", "INTERNSHIP"]

    # Form keeps all inputs buffered until user explicitly clicks "Cari & Urutkan"
    with st.form("search_form", border=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            in_gaji = st.number_input(
                "Gaji Minimal (Rp) • Ketik Sendiri",
                min_value=0,
                step=500000,
                value=int(st.session_state["search_params"]["gaji_min"]),
                help="Isi 0 jika bebas / semua nominal gaji.",
            )
        with c2:
            in_kota = st.text_input(
                "Kota / Lokasi • Ketik Sendiri",
                value=st.session_state["search_params"]["kota"],
                placeholder="cth: Jakarta, Tangerang, Bandung",
            )
        with c3:
            in_exp = st.number_input(
                "Pengalaman Kerja (Tahun)",
                min_value=0,
                max_value=40,
                step=1,
                value=int(st.session_state["search_params"]["exp"]),
                help="Isi 0 jika Fresh Graduate.",
            )

        in_kategori = selector_widget(
            "Kategori Pekerjaan • Langsung Pencet",
            kategori_options,
            default=st.session_state["search_params"]["kategori"],
            key="form_kat",
        )

        in_edu = selector_widget(
            "Pendidikan Terakhir • Langsung Pencet",
            edu_options,
            default=st.session_state["search_params"]["pendidikan"],
            key="form_edu",
        )
        in_tipe = selector_widget(
            "Tipe Pekerjaan • Langsung Pencet",
            tipe_options,
            default=st.session_state["search_params"]["tipe"],
            key="form_tipe",
        )

        in_skill = st.text_input(
            "Skill yang Dimiliki (pisahkan dengan koma)",
            value=st.session_state["search_params"]["skills"],
            placeholder="cth: Python, SQL, Microsoft Excel, Sales, Communication",
        )

        b_left, b_reset, b_submit = st.columns([6, 1.5, 2.5])
        with b_left:
            st.caption("Hasil hanya akan dicari & diurutkan setelah kamu menekan tombol **Cari & Urutkan**.")
        with b_reset:
            reset_clicked = st.form_submit_button("Reset", use_container_width=True)
        with b_submit:
            submit_clicked = st.form_submit_button("🔍 Cari & Urutkan", type="primary", use_container_width=True)

    if reset_clicked:
        st.session_state["has_searched"] = False
        st.session_state["page_num"] = 1
        st.session_state["search_params"] = {
            "gaji_min": 0,
            "kota": "",
            "exp": 0,
            "kategori": "Semua Kategori",
            "pendidikan": "Semua",
            "tipe": "Semua",
            "skills": "",
        }
        st.rerun()

    if submit_clicked:
        st.session_state["has_searched"] = True
        st.session_state["page_num"] = 1
        st.session_state["search_params"] = {
            "gaji_min": int(in_gaji),
            "kota": in_kota,
            "exp": int(in_exp),
            "kategori": in_kategori,
            "pendidikan": in_edu,
            "tipe": in_tipe,
            "skills": in_skill,
        }

    # -----------------------------------------------------------------------
    # Display either Initial Preview OR User Search Results
    # -----------------------------------------------------------------------
    if not st.session_state["has_searched"]:
        preview_jobs = get_preview_jobs(df, limit=6)
        st.markdown(
            f"""
            <div class="ahs-kpi-grid">
                <div class="ahs-kpi-card">
                    <div class="ahs-kpi-label">Preview Lowongan Aktif</div>
                    <div class="ahs-kpi-value">{len(preview_jobs)} Contoh Loker</div>
                    <div class="ahs-kpi-sub">Dari total {format_id_int(stats["total_loker"])} lowongan di dataset bersih.</div>
                </div>
                <div class="ahs-kpi-card">
                    <div class="ahs-kpi-label">Status Pencarian</div>
                    <div class="ahs-kpi-value" style="color: #0b4da2;">Menunggu Input</div>
                    <div class="ahs-kpi-sub">Hasil baru difilter setelah klik Cari &amp; Urutkan.</div>
                </div>
                <div class="ahs-kpi-card highlight">
                    <div class="ahs-kpi-label">Estimasi Kompensasi</div>
                    <div class="ahs-kpi-value">Rp {format_rp_short(stats["p01_gaji"])} – {format_rp_short(stats["p99_gaji"])}</div>
                    <div class="ahs-kpi-sub">Rentang umum gaji per bulan di dataset Glints.</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.subheader("Beberapa Lowongan Populer (Preview)")
        st.caption("Isi filter di atas sesuai keinginanmu, lalu klik **Cari & Urutkan** untuk menampilkan lowongan yang cocok.")

        col_l, col_r = st.columns(2)
        for i, item in enumerate(preview_jobs, start=1):
            target_col = col_l if i % 2 == 1 else col_r
            with target_col:
                st.markdown(render_job_card_html(i, item, is_search_result=False, skill_user=[]), unsafe_allow_html=True)

    else:
        active_params = st.session_state["search_params"]
        skill_user = [s.strip().lower() for s in active_params["skills"].split(",") if s.strip()]

        with st.spinner("Menjalankan Binary Search & Adaptive Hybrid Sort..."):
            rekomendasi, algo_log, jumlah_kandidat_bs = run_job_search(df, data_urut, model_xgb, active_params)

        total_found = len(rekomendasi)
        max_skor = rekomendasi[0]["skor"] if total_found > 0 else 0
        max_gaji_found = max((r["max_gaji"] for r in rekomendasi), default=0)
        kompensasi_str = f"Hingga Rp {format_id_int(max_gaji_found)}" if max_gaji_found > 0 else "Tidak disebutkan"

        st.markdown(
            f"""
            <div class="ahs-kpi-grid">
                <div class="ahs-kpi-card">
                    <div class="ahs-kpi-label">Lowongan Ditemukan</div>
                    <div class="ahs-kpi-value">{format_id_int(total_found)} Lowongan</div>
                    <div class="ahs-kpi-sub">Binary Search: {format_id_int(jumlah_kandidat_bs)} kandidat ({html.escape(active_params["kategori"])})</div>
                </div>
                <div class="ahs-kpi-card">
                    <div class="ahs-kpi-label">Kecocokan Profil</div>
                    <div class="ahs-kpi-value" style="color: #0b4da2;">Hingga {max_skor}%</div>
                    <div class="ahs-kpi-sub">{html.escape(algo_log)}</div>
                </div>
                <div class="ahs-kpi-card highlight">
                    <div class="ahs-kpi-label">Estimasi Kompensasi</div>
                    <div class="ahs-kpi-value">{kompensasi_str}</div>
                    <div class="ahs-kpi-sub">Dari hasil lowongan yang sesuai filtermu.</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.subheader("Rekomendasi Lowongan Terbaik")

        if total_found == 0:
            st.warning("Lowongan tidak ditemukan dengan kombinasi filter tersebut. Coba ubah kota, turunkan gaji minimal, atau klik **Reset**.")
        else:
            per_page = 20
            total_pages = max(1, math.ceil(total_found / per_page))
            cur_page = min(st.session_state["page_num"], total_pages)
            start_idx = (cur_page - 1) * per_page
            end_idx = min(start_idx + per_page, total_found)

            st.caption(
                f"Menampilkan lowongan **{start_idx + 1}–{end_idx}** dari **{format_id_int(total_found)}** hasil "
                f"(Halaman {cur_page} dari {total_pages})."
            )

            page_items = rekomendasi[start_idx:end_idx]
            col_l, col_r = st.columns(2)
            for offset, item in enumerate(page_items):
                rank = start_idx + offset + 1
                target_col = col_l if offset % 2 == 0 else col_r
                with target_col:
                    st.markdown(
                        render_job_card_html(rank, item, is_search_result=True, skill_user=skill_user),
                        unsafe_allow_html=True,
                    )

            if total_pages > 1:
                p1, p2, p3 = st.columns([1.5, 5, 1.5])
                with p1:
                    if st.button("← Sebelumnya", disabled=(cur_page <= 1), use_container_width=True):
                        st.session_state["page_num"] = cur_page - 1
                        st.rerun()
                with p2:
                    st.markdown(
                        f"<div style='text-align:center; padding-top:0.4rem; font-size:0.82rem; color:#64748b;'>Halaman <strong>{cur_page}</strong> / {total_pages}</div>",
                        unsafe_allow_html=True,
                    )
                with p3:
                    if st.button("Berikutnya →", disabled=(cur_page >= total_pages), use_container_width=True):
                        st.session_state["page_num"] = cur_page + 1
                        st.rerun()
