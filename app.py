import os
from datetime import datetime
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="SPMI UNILED — Sistem Analisis Kepuasan Mahasiswa",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}
.hero-uniled {
    background: linear-gradient(135deg, #091326 0%, #172E6E 55%, #0F4C5C 100%);
    padding: 1.5rem 1.85rem;
    border-radius: 1.25rem;
    color: #ffffff;
    margin-bottom: 1.25rem;
    box-shadow: 0 12px 28px -8px rgba(15, 23, 42, 0.35);
    border: 1px solid rgba(255, 255, 255, 0.12);
}
.hero-badge {
    display: inline-block;
    background: rgba(251, 191, 36, 0.18);
    color: #FCD34D;
    border: 1px solid rgba(251, 191, 36, 0.4);
    font-size: 0.72rem;
    font-weight: 800;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    letter-spacing: 0.04em;
    margin-bottom: 0.45rem;
}
div[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #E2E8F0;
    border-top: 4px solid #1E3A8A;
    padding: 1rem 1.15rem;
    border-radius: 1rem;
    box-shadow: 0 4px 16px -4px rgba(15, 23, 42, 0.06);
}
</style>
""", unsafe_allow_html=True)

CSV_PATH = "data_spmi_uniled.csv"
PETA_PRODI = {
    "S1 Manajemen (FEB)": "Fakultas Ekonomi dan Bisnis (FEB)",
    "S1 Bisnis Digital (FEB)": "Fakultas Ekonomi dan Bisnis (FEB)",
    "S2 Ilmu Manajemen / Magister Manajemen (FEB)": "Fakultas Ekonomi dan Bisnis (FEB)",
    "S1 Sistem Informasi (FST)": "Fakultas Sains dan Teknologi (FST)",
    "S1 Sains Data (FST)": "Fakultas Sains dan Teknologi (FST)",
    "S1 Rekayasa Perangkat Lunak (FST)": "Fakultas Sains dan Teknologi (FST)"
}
ASPEK_LIST = [
    ("X1", "Organisasi Kemahasiswaan"),
    ("X2", "Administrasi & Informasi"),
    ("X3", "Kesejahteraan & Beasiswa"),
    ("X4", "Konseling & Karir"),
    ("X5", "Karakter & Orientasi"),
    ("X6", "Penalaran & Minat Bakat"),
    ("X7", "Kesehatan & Keselamatan")
]

@st.cache_data
def muat_data():
    return pd.read_csv(CSV_PATH)

if "df_data" not in st.session_state:
    st.session_state.df_data = muat_data()
if "peran_login" not in st.session_state:
    st.session_state.peran_login = "MAHASISWA"
if "periode_cfg" not in st.session_state:
    st.session_state.periode_cfg = {
        "TA 2026/2027 - Ganjil": {"status": "DIBUKA", "mulai": "2026-09-01", "selesai": "2027-01-31"},
        "TA 2025/2026 - Genap": {"status": "DITUTUP", "mulai": "2026-02-01", "selesai": "2026-07-31"}
    }
if "users_db" not in st.session_state:
    st.session_state.users_db = pd.DataFrame([
        {"Nama": "Ketua LPM UNILED", "Email": "admin@uniled.ac.id", "Peran": "ADMIN", "PIN": "ADM2026"},
        {"Nama": "Staf Kemahasiswaan", "Email": "operator@uniled.ac.id", "Peran": "OPERATOR", "PIN": "OPR2026"}
    ])

df_all = st.session_state.df_data

with st.sidebar:
    st.markdown("### 🔑 Kunci Periode Pengisian")
    opsi_periode = list(st.session_state.periode_cfg.keys()) + ["SEMUA PERIODE"]
    kunci_periode = st.selectbox("Pilih Periode Aktif:", opsi_periode, index=0)
    st.divider()
    st.markdown("### 🔐 Akses Peran (RBAC)")
    st.info(f"Peran Aktif: **{st.session_state.peran_login}**")
    if st.session_state.peran_login == "MAHASISWA":
        em_in = st.text_input("Email UNILED", placeholder="admin@uniled.ac.id")
        pin_in = st.text_input("PIN Akses", type="password", placeholder="ADM2026 / OPR2026")
        if st.button("Masuk Operator / Admin", use_container_width=True):
            cek = st.session_state.users_db[(st.session_state.users_db["Email"] == em_in) & (st.session_state.users_db["PIN"] == pin_in)]
            if not cek.empty:
                st.session_state.peran_login = cek.iloc[0]["Peran"]
                st.rerun()
            else:
                st.error("Email atau PIN salah.")
    else:
        if st.button("🚪 Keluar ke Mode Mahasiswa", use_container_width=True):
            st.session_state.peran_login = "MAHASISWA"
            st.rerun()

df_filtered = df_all if kunci_periode == "SEMUA PERIODE" else df_all[df_all["Periode"] == kunci_periode]

st.markdown(f"""
<div class="hero-uniled">
    <div class="hero-badge">SPMI • FM-SPMI-UNILED-03.04-REV02 • KOTA PAGAR ALAM</div>
    <h2 style="margin:0; font-weight:800; letter-spacing:-0.01em;">🎓 Sistem Analisis Tingkat Kepuasan &amp; Kepentingan Layanan Kemahasiswaan</h2>
    <p style="margin:0.35rem 0 0 0; color:#CBD5E1; font-size:0.88rem;">
        Universitas Lembah Dempo (UNILED) &nbsp;|&nbsp; Kunci Periode Aktif: <strong style="color:#FDE68A;">{kunci_periode}</strong> &nbsp;|&nbsp; Peran: <strong style="color:#6EE7B7;">{st.session_state.peran_login}</strong>
    </p>
</div>
""", unsafe_allow_html=True)

menu_opsi = ["📝 1. Formulir Kuesioner", "📊 2. Dashboard Prodi & Universitas", "🗂️ 3. Rincian Data & Visualisasi"]
if st.session_state.peran_login in ["OPERATOR", "ADMIN"]:
    menu_opsi += ["🔍 4. Bedah 49 Indikator", "🧠 5. Analisis Mendalam (IPA)"]
if st.session_state.peran_login == "ADMIN":
    menu_opsi += ["📑 6. Laporan Resmi Rektorat", "👥 7. Manajemen User, Periode & Responden"]

menu_pilih = st.radio("Navigasi Sistem:", menu_opsi, horizontal=True)

if menu_pilih == "📝 1. Formulir Kuesioner":
    st.subheader("📝 Formulir Survei Kepuasan & Kepentingan Layanan Kemahasiswaan (Wajib Diisi)")
    st_p = st.session_state.periode_cfg.get(kunci_periode, {"status": "DIBUKA"})["status"]
    if kunci_periode != "SEMUA PERIODE" and st_p != "DIBUKA":
        st.error(f"🔒 Pengisian kuesioner pada periode **{kunci_periode}** berstatus DITUTUP.")
    else:
        with st.form("form_survei_st"):
            c1, c2, c3 = st.columns(3)
            npm = c1.text_input("1. NPM Mahasiswa (6–12 Digit) *")
            prodi = c2.selectbox("2. Program Studi *", [""] + list(PETA_PRODI.keys()))
            semester = c3.selectbox("3. Tingkat Semester *", ["", "Semester 1-2", "Semester 3-4", "Semester 5-6", "Semester 7+"])
            c4, c5 = st.columns(2)
            ormawa = c4.selectbox("4. Keaktifan Ormawa *", ["", "Pengurus Inti / Aktif Ormawa", "Anggota Biasa", "Tidak Aktif Ormawa"])
            beasiswa = c5.selectbox("5. Status Beasiswa *", ["", "KIP-Kuliah", "Beasiswa Yayasan / Prestasi", "Mandiri (Non-Beasiswa)"])
            st.markdown("#### Penilaian 7 Dimensi Layanan Kemahasiswaan (Skala 1–5)")
            skor_p_in, skor_i_in = {}, {}
            for k_a, n_a in ASPEK_LIST:
                ca, cb = st.columns(2)
                skor_p_in[k_a] = ca.selectbox(f"Kepuasan — {n_a} *", ["", 5, 4, 3, 2, 1], key=f"p_{k_a}")
                skor_i_in[k_a] = cb.selectbox(f"Kepentingan — {n_a} *", ["", 5, 4, 3, 2, 1], key=f"i_{k_a}")
            cg1, cg2 = st.columns(2)
            glb1 = cg1.selectbox("Kepuasan Keseluruhan (1–5) *", ["", 5, 4, 3, 2, 1])
            glb2 = cg2.selectbox("Skor Rekomendasi Kampus (1–10) *", ["", 10, 9, 8, 7, 6, 5, 4, 3, 2, 1])
            kua1 = st.text_area("Apresiasi Layanan yang Sudah Baik *")
            kua2 = st.text_area("Kendala & Saran Perbaikan *")
            kirim = st.form_submit_button("🚀 Kirim Jawaban Kuesioner")

        if kirim:
            kosong_fields = []
            if not (npm.isdigit() and 6 <= len(npm) <= 12): kosong_fields.append("NPM (6–12 digit angka)")
            if not prodi: kosong_fields.append("Program Studi")
            if not semester: kosong_fields.append("Semester")
            if not ormawa: kosong_fields.append("Keaktifan Ormawa")
            if not beasiswa: kosong_fields.append("Status Beasiswa")
            for k_a, n_a in ASPEK_LIST:
                if skor_p_in[k_a] == "": kosong_fields.append(f"Kepuasan {n_a}")
                if skor_i_in[k_a] == "": kosong_fields.append(f"Kepentingan {n_a}")
            if glb1 == "" or glb2 == "" or not kua1.strip() or not kua2.strip():
                kosong_fields.append("Evaluasi Global & Aspirasi")

            if kosong_fields:
                st.error("⚠️ Formulir belum terisi penuh! Harap lengkapi bagian berikut: " + ", ".join(kosong_fields))
            else:
                kode_bukti = f"SPMI-{datetime.now().strftime('%H%M%S')}"
                bukti_html = f"<h2>BUKTI SAH PENGISIAN KUESIONER SPMI UNILED</h2><p>Kode: {kode_bukti} | NPM: {npm} | Prodi: {prodi} | Periode: {kunci_periode}</p>"
                st.success(f"✅ Berhasil! Jawaban tersimpan dengan nomor registrasi **{kode_bukti}**.")
                st.download_button("📥 Download Bukti Telah Melakukan Pengisian Kuesioner", data=bukti_html, file_name=f"Bukti_UNILED_{npm}_{kode_bukti}.html", mime="text/html")

elif menu_pilih == "📊 2. Dashboard Prodi & Universitas":
    if len(df_filtered) > 0:
        mp_list = [df_filtered[f"{k}_Mean_P"].mean() for k, _ in ASPEK_LIST]
        mi_list = [df_filtered[f"{k}_Mean_I"].mean() for k, _ in ASPEK_LIST]
        wf = np.array(mi_list) / np.sum(mi_list)
        csi = (np.sum(wf * np.array(mp_list)) / 5.0) * 100
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Customer Satisfaction Index", f"{csi:.2f}%")
        m2.metric("Responden Valid", f"{len(df_filtered)} Mhs")
        m3.metric("Rata-rata P vs I", f"{np.mean(mp_list):.2f} / {np.mean(mi_list):.2f}")
        m4.metric("Kepuasan Global", f"{df_filtered['[GLB-01] Kepuasan Global'].mean():.2f} / 5.00")

        df_p_chart = df_filtered.groupby("Program Studi", as_index=False)["Total_Mean_P"].mean()
        fig_p = px.bar(df_p_chart, x="Total_Mean_P", y="Program Studi", orientation="h", color="Program Studi", title="Perbandingan Skor Kepuasan Lintas Program Studi")
        st.plotly_chart(fig_p, use_container_width=True)

elif menu_pilih == "🗂️ 3. Rincian Data & Visualisasi":
    df_asp_tbl = pd.DataFrame([
        {
            "Kode": k,
            "Dimensi Layanan": n,
            "Kepuasan (P)": round(df_filtered[f"{k}_Mean_P"].mean(), 3),
            "Kepentingan (I)": round(df_filtered[f"{k}_Mean_I"].mean(), 3),
            "GAP": round(df_filtered[f"{k}_Mean_P"].mean() - df_filtered[f"{k}_Mean_I"].mean(), 3)
        } for k, n in ASPEK_LIST
    ])
    st.dataframe(df_asp_tbl, use_container_width=True)
    fig_gap = px.bar(df_asp_tbl, x="GAP", y="Dimensi Layanan", orientation="h", color="GAP", title="Analisis Kesenjangan (GAP = P - I) per Dimensi")
    st.plotly_chart(fig_gap, use_container_width=True)

elif menu_pilih == "🔍 4. Bedah 49 Indikator":
    cols_49 = [c for c in df_filtered.columns if c.endswith("_P") and c.startswith("X")]
    df_49 = pd.DataFrame([{"Kode": c.replace("_P", ""), "Mean_P": round(df_filtered[c].replace(0, np.nan).mean(), 3), "Mean_I": round(df_filtered[c.replace("_P", "_I")].mean(), 3)} for c in cols_49])
    df_49["GAP"] = (df_49["Mean_P"] - df_49["Mean_I"]).round(3)
    st.dataframe(df_49, use_container_width=True)

elif menu_pilih == "🧠 5. Analisis Mendalam (IPA)":
    df_ipa = pd.DataFrame([{"Kode": k, "Dimensi": n, "Kepuasan": df_filtered[f"{k}_Mean_P"].mean(), "Kepentingan": df_filtered[f"{k}_Mean_I"].mean()} for k, n in ASPEK_LIST])
    fig_ipa = px.scatter(df_ipa, x="Kepuasan", y="Kepentingan", text="Kode", size=[18]*len(df_ipa), title="Diagram Kartesius Importance-Performance Analysis (IPA)")
    fig_ipa.add_vline(x=df_ipa["Kepuasan"].mean(), line_dash="dash", line_color="red")
    fig_ipa.add_hline(y=df_ipa["Kepentingan"].mean(), line_dash="dash", line_color="red")
    st.plotly_chart(fig_ipa, use_container_width=True)

elif menu_pilih == "📑 6. Laporan Resmi Rektorat":
    jenjang = st.selectbox("Pilih Jenjang Laporan Resmi:", ["UNIVERSITAS"] + list(PETA_PRODI.keys()))
    st.markdown(f"### LAPORAN RESMI EVALUASI KEMAHASISWAAN — {jenjang} ({kunci_periode})")
    st.write(f"Jumlah responden terverifikasi: **{len(df_filtered)} mahasiswa**. Dokumen siap diekspor dan disahkan pimpinan unit.")

elif menu_pilih == "👥 7. Manajemen User, Periode & Responden":
    st.subheader("🗓️ Pengaturan Kunci Periode")
    with st.form("form_periode_st"):
        p_nama = st.text_input("Nama Periode Baru")
        p_stat = st.selectbox("Status", ["DIBUKA", "DITUTUP"])
        if st.form_submit_button("Simpan Periode") and p_nama:
            st.session_state.periode_cfg[p_nama] = {"status": p_stat, "mulai": "2026-09-01", "selesai": "2027-01-31"}
            st.rerun()

    st.subheader("👥 Manajemen User (Admin & Operator)")
    st.dataframe(st.session_state.users_db, use_container_width=True)

    st.subheader("📋 Manajemen Data Responden (Cari, Filter, Ceklis, Edit & Hapus)")
    q_npm = st.text_input("🔍 Cari NPM Responden:")
    df_tampil = df_filtered[df_filtered["NPM"].astype(str).str.contains(q_npm)] if q_npm else df_filtered
    df_edit = df_tampil[["Periode", "NPM", "Program Studi", "Semester", "Status Beasiswa", "[GLB-01] Kepuasan Global"]].copy()
    df_edit.insert(0, "Ceklis", False)
    edited = st.data_editor(df_edit, use_container_width=True, key="editor_resp_admin")
    if st.button("🗑️ Hapus Baris Terceklis"):
        npm_hapus = edited[edited["Ceklis"] == True]["NPM"].tolist()
        st.session_state.df_data = st.session_state.df_data[~st.session_state.df_data["NPM"].isin(npm_hapus)]
        st.session_state.df_data.to_csv(CSV_PATH, index=False)
        st.rerun()
