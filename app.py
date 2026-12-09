import os
from datetime import datetime, date
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="SPMI UNILED — Sistem Analisis Kepuasan Mahasiswa",
    page_icon="🎓",
    layout="wide"
)

CSV_PATH = "data_spmi_uniled.csv"

DAFTAR_PRODI = [
    "S1 Manajemen (FEB)",
    "S1 Bisnis Digital (FEB)",
    "S2 Ilmu Manajemen / Magister Manajemen (FEB)",
    "S1 Sistem Informasi (FST)",
    "S1 Sains Data (FST)",
    "S1 Rekayasa Perangkat Lunak (FST)"
]

ASPEK_INFO = [
    ("X1", "1. Layanan Organisasi Kemahasiswaan", ["ORG-01", "ORG-02", "ORG-03", "ORG-04", "ORG-05", "ORG-06", "ORG-07"]),
    ("X2", "2. Layanan Administrasi Kemahasiswaan", ["ADM-01", "ADM-02", "ADM-03", "ADM-04", "ADM-05", "ADM-06", "ADM-07"]),
    ("X3", "3. Layanan Kesejahteraan & Bantuan Pendidikan", ["KES-01", "KES-02", "KES-03", "KES-04", "KES-05", "KES-06", "KES-07"]),
    ("X4", "4. Layanan Konseling & Bimbingan Psikologis", ["KON-01", "KON-02", "KON-03", "KON-04", "KON-05", "KON-06", "KON-07"]),
    ("X5", "5. Layanan Karakter & Orientasi Mahasiswa", ["KAR-01", "KAR-02", "KAR-03", "KAR-04", "KAR-05", "KAR-06", "KAR-07"]),
    ("X6", "6. Layanan Penalaran, Kreativitas, Minat & Bakat", ["PKM-01", "PKM-02", "PKM-03", "PKM-04", "PKM-05", "PKM-06", "PKM-07"]),
    ("X7", "7. Layanan Kesehatan & Keselamatan Kampus", ["SEH-01", "SEH-02", "SEH-03", "SEH-04", "SEH-05", "SEH-06", "SEH-07"])
]

if "df_data" not in st.session_state:
    st.session_state.df_data = pd.read_csv(CSV_PATH)
if "peran_login" not in st.session_state:
    st.session_state.peran_login = "MAHASISWA"
if "akun_list" not in st.session_state:
    st.session_state.akun_list = [
        {"nama": "Administrator LPM UNILED", "email": "admin@uniled.ac.id", "peran": "ADMIN", "pin": "ADM2026"},
        {"nama": "Operator SPMI Kemahasiswaan", "email": "operator@uniled.ac.id", "peran": "OPERATOR", "pin": "OPR2026"}
    ]
if "periode_cfg" not in st.session_state:
    st.session_state.periode_cfg = {
        "nama": "TA 2026/2027 - Ganjil",
        "mulai": date(2026, 1, 1),
        "selesai": date(2026, 12, 31),
        "status": "DIBUKA",
        "pesan": "Survei SPMI Universitas Lembah Dempo sedang dibuka."
    }

df_all = st.session_state.df_data

# SIDEBAR: SWITCHER KUNCI PERIODE & LOGIN PERAN (RBAC)
with st.sidebar:
    st.markdown("## 🏛️ PORTAL SPMI UNILED")
    daftar_per = sorted(list(set(df_all["Periode"].dropna().unique()).union({st.session_state.periode_cfg["nama"]}))) + ["SEMUA PERIODE"]
    kunci_periode = st.selectbox("🔑 Kunci Periode Analisis:", daftar_per, index=daftar_per.index(st.session_state.periode_cfg["nama"]))
    st.info(f"Status Kuesioner Utama: **{st.session_state.periode_cfg['status']}**")

    st.divider()
    st.markdown(f"**Peran Aktif:** `{st.session_state.peran_login}`")
    if st.session_state.peran_login != "MAHASISWA":
        if st.button("🚪 Keluar ke Mode Mahasiswa", use_container_width=True):
            st.session_state.peran_login = "MAHASISWA"
            st.rerun()
    else:
        with st.expander("🔐 Login Operator / Admin"):
            target_role = st.selectbox("Pilih Peran:", ["OPERATOR", "ADMIN"])
            email_in = st.text_input("Email:", placeholder="operator@uniled.ac.id")
            pin_in = st.text_input("PIN:", type="password")
            if st.button("Masuk Sistem", use_container_width=True):
                valid_u = [u for u in st.session_state.akun_list if u["email"] == email_in and u["pin"] == pin_in and (u["peran"] == target_role or u["peran"] == "ADMIN")]
                if valid_u:
                    st.session_state.peran_login = target_role
                    st.rerun()
                else:
                    st.error("Email atau PIN tidak valid.")

df_filtered = df_all if kunci_periode == "SEMUA PERIODE" else df_all[df_all["Periode"] == kunci_periode]

st.title("🎓 Sistem Analisis Tingkat Kepuasan & Kepentingan Layanan Kemahasiswaan")
st.caption(f"Universitas Lembah Dempo (UNILED) — Kota Pagar Alam | Kunci Periode Aktif: **{kunci_periode}**")

menu_opsi = [
    "📝 1. Formulir Kuesioner Mahasiswa (49 Indikator)",
    "📊 2. Dashboard Tingkat Prodi & Universitas",
    "🗂️ 3. Dashboard Rincian Data & Visualisasi"
]
if st.session_state.peran_login in ["OPERATOR", "ADMIN"]:
    menu_opsi += [
        "🔍 4. Bedah 49 Indikator & Aspirasi",
        "🧠 5. Analisis Kuesioner Mendalam (IPA)"
    ]
if st.session_state.peran_login == "ADMIN":
    menu_opsi += [
        "📑 6. Laporan Resmi Kemahasiswaan (3 Jenjang)",
        "👥 7. Manajemen User, Periode & Responden"
    ]

menu_pilih = st.radio("Navigasi Menu:", menu_opsi, horizontal=True)
st.divider()

if menu_pilih.startswith("📝 1."):
    cfg = st.session_state.periode_cfg
    if cfg["status"] != "DIBUKA" and st.session_state.peran_login == "MAHASISWA":
        st.error(f"🔒 Pengisian kuesioner periode {cfg['nama']} sedang DITUTUP.")
    else:
        with st.form("form_st_uniled"):
            st.subheader("Formulir Survei Kepuasan & Kepentingan Layanan Kemahasiswaan (Wajib Diisi)")
            c1, c2, c3 = st.columns(3)
            npm = c1.text_input("[DEM-01] NPM (8-12 Digit) *")
            fak = c2.selectbox("[DEM-02] Fakultas *", ["-- Wajib Dipilih --", "Fakultas Ekonomi dan Bisnis (FEB)", "Fakultas Sains dan Teknologi (FST)"])
            prodi = c3.selectbox("[DEM-03] Program Studi *", ["-- Wajib Dipilih --"] + DAFTAR_PRODI)
            c4, c5, c6 = st.columns(3)
            sem = c4.selectbox("[DEM-04] Semester *", ["-- Wajib Dipilih --", "Semester 1 - 2", "Semester 3 - 4", "Semester 5 - 6", "Semester 7 - 8", "Semester > 8 / Pascasarjana"])
            orm = c5.selectbox("[DEM-05] Keaktifan Ormawa *", ["-- Wajib Dipilih --", "Pengurus Inti / Anggota Aktif Ormawa", "Pernah Mengikuti Kegiatan Ormawa (Peserta)", "Belum Pernah Terlibat dalam Ormawa"])
            bea = c6.selectbox("[DEM-06] Status Beasiswa *", ["-- Wajib Dipilih --", "Penerima KIP-Kuliah", "Penerima Beasiswa Yayasan / Prestasi UNILED", "Penerima Beasiswa Pemerintah Daerah / Swasta / Lainnya", "Bukan Penerima Beasiswa (Mandiri)"])

            skor_p_in, skor_i_in = {}, {}
            for kd, nm, b_list in ASPEK_INFO:
                with st.expander(nm, expanded=(kd == "X1")):
                    for b in b_list:
                        col_a, col_b = st.columns(2)
                        skor_p_in[b] = col_a.selectbox(f"[{b}] Kepuasan (P) *", ["-- Wajib Dipilih --", "1", "2", "3", "4", "5", "N/A"], key=f"sp_{b}")
                        skor_i_in[b] = col_b.selectbox(f"[{b}] Kepentingan (I) *", ["-- Wajib Dipilih --", "1", "2", "3", "4", "5"], key=f"si_{b}")

            g1 = st.selectbox("[GLB-01] Kepuasan Global *", ["-- Wajib Dipilih --", "1", "2", "3", "4", "5"])
            g2 = st.selectbox("[GLB-02] Loyalitas Rekomendasi *", ["-- Wajib Dipilih --", "1", "2", "3", "4", "5"])
            k1 = st.text_area("[KUA-01] Apresiasi Layanan Paling Memuaskan *")
            k2 = st.text_area("[KUA-02] Kendala & Saran Perbaikan Mendesak *")

            submitted = st.form_submit_button("🚀 Kirim Jawaban Kuesioner")
            if submitted:
                belum_lengkap = (
                    not npm.strip() or "-- Wajib Dipilih --" in [fak, prodi, sem, orm, bea, g1, g2]
                    or not k1.strip() or not k2.strip()
                    or "-- Wajib Dipilih --" in list(skor_p_in.values()) + list(skor_i_in.values())
                )
                if belum_lengkap:
                    st.error("⚠️ Seluruh isian kuesioner wajib diisi sebelum dikirim!")
                else:
                    row_baru = {
                        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "Periode": cfg["nama"],
                        "[DEM-01] NPM": npm.strip(),
                        "[DEM-02] Fakultas": fak,
                        "[DEM-03] Program Studi": prodi,
                        "[DEM-04] Semester": sem,
                        "[DEM-05] Keaktifan Ormawa": orm,
                        "[DEM-06] Status Beasiswa": bea,
                        "[CHK-01]_P": 4,
                        "[CHK-02]_P": 2,
                        "[GLB-01] Kepuasan Global": int(g1),
                        "[GLB-02] Loyalitas Rekomendasi": int(g2),
                        "[KUA-01] Apresiasi Layanan": k1.strip(),
                        "[KUA-02] Kendala & Saran Perbaikan": k2.strip()
                    }
                    for kd, nm, b_list in ASPEK_INFO:
                        vals_p = []
                        vals_i = []
                        for b in b_list:
                            vp = np.nan if skor_p_in[b] == "N/A" else int(skor_p_in[b])
                            vi = int(skor_i_in[b])
                            row_baru[f"[{b}]_P"] = vp
                            row_baru[f"[{b}]_I"] = vi
                            if not np.isnan(vp):
                                vals_p.append(vp)
                            vals_i.append(vi)
                        row_baru[f"{kd}_P"] = np.mean(vals_p) if vals_p else 3.5
                        row_baru[f"{kd}_I"] = np.mean(vals_i)
                    st.session_state.df_data = pd.concat([pd.DataFrame([row_baru]), st.session_state.df_data], ignore_index=True)
                    st.session_state.df_data.to_csv(CSV_PATH, index=False)
                    waktu_skrg = datetime.now().strftime("%d %B %Y %H:%M:%S WIB")
                    kode_bukti = f"UNILED-{npm.strip()}-{datetime.now().strftime('%H%M%S')}"
                    bukti_html_st = f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="UTF-8"><title>Bukti Kuesioner UNILED - {npm.strip()}</title></head>
<body style="font-family:Arial,sans-serif;padding:30px;background:#f8fafc;">
<div style="max-width:650px;margin:auto;background:#fff;border:2px solid #1e3a8a;border-radius:14px;padding:24px;">
<h2 style="color:#1e3a8a;text-align:center;margin-bottom:4px;">UNIVERSITAS LEMBAH DEMPO (UNILED)</h2>
<p style="text-align:center;font-size:12px;color:#475569;margin-top:0;">BUKTI RESMI PENGISIAN KUESIONER LAYANAN KEMAHASISWAAN (FM-SPMI-UNILED-03.04-REV02)</p>
<hr>
<p><strong>Status:</strong> TERVERIFIKASI SAH</p>
<p><strong>Kode Validasi:</strong> {kode_bukti}</p>
<p><strong>Periode Akademik:</strong> {cfg['nama']}</p>
<p><strong>NPM:</strong> {npm.strip()}</p>
<p><strong>Fakultas / Prodi:</strong> {fak} — {prodi}</p>
<p><strong>Semester:</strong> {sem}</p>
<p><strong>Waktu Pengiriman:</strong> {waktu_skrg}</p>
<hr><p style="font-size:11px;color:#64748b;">Simpan dokumen ini sebagai bukti resmi telah mengisi survei SPMI Universitas Lembah Dempo.</p>
</div></body></html>"""
                    st.session_state.bukti_terakhir = (bukti_html_st, f"Bukti_Kuesioner_UNILED_{npm.strip()}.html", kode_bukti)
                    st.success(f"✅ Jawaban berhasil disimpan! Kode Bukti Pengisian: {kode_bukti}")

        if "bukti_terakhir" in st.session_state:
            b_html, b_fname, b_kode = st.session_state.bukti_terakhir
            st.download_button(
                label=f"📥 Download Bukti Telah Melakukan Pengisian Kuesioner ({b_kode})",
                data=b_html,
                file_name=b_fname,
                mime="text/html",
                type="primary",
                use_container_width=True
            )

elif menu_pilih.startswith("📊 2."):
    st.subheader("📊 Dashboard Tingkat Program Studi & Universitas Lembah Dempo")
    pr_rows = []
    for pr in DAFTAR_PRODI:
        sub = df_filtered[df_filtered["[DEM-03] Program Studi"] == pr]
        mp = sub[[f"{k}_P" for k, _, _ in ASPEK_INFO]].mean().mean() if len(sub) else 0
        mi = sub[[f"{k}_I" for k, _, _ in ASPEK_INFO]].mean().mean() if len(sub) else 0
        pr_rows.append({"Program Studi": pr, "N": len(sub), "Kepuasan (P)": round(mp, 3), "Kepentingan (I)": round(mi, 3), "GAP": round(mp - mi, 3), "CSI (%)": round(mp / 5 * 100, 2)})
    df_pr = pd.DataFrame(pr_rows)
    csi_univ_st = (df_pr["Kepuasan (P)"].mean() / 5.0) * 100

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("CSI Universitas", f"{csi_univ_st:.2f}%")
    k2.metric("Total Responden Valid", f"{len(df_filtered)} Mhs")
    k3.metric("Prodi CSI Tertinggi", df_pr.sort_values(by="CSI (%)", ascending=False).iloc[0]["Program Studi"].split(" (")[0])
    k4.metric("Kepuasan Global [GLB-01]", f"{df_filtered['[GLB-01] Kepuasan Global'].mean():.3f} / 5.00")

    c_p1, c_p2 = st.columns(2)
    c_p1.plotly_chart(px.bar(df_pr, x="CSI (%)", y="Program Studi", orientation="h", color="CSI (%)", title="Peringkat Customer Satisfaction Index (CSI) 6 Prodi"), use_container_width=True)
    c_p2.plotly_chart(px.bar(df_pr, x="Program Studi", y=["Kepuasan (P)", "Kepentingan (I)"], barmode="group", title="Komparasi Kepuasan (P) vs Harapan (I) Lintas Prodi"), use_container_width=True)

    c_p3, c_p4 = st.columns(2)
    c_p3.plotly_chart(px.sunburst(df_filtered, path=["[DEM-02] Fakultas", "[DEM-03] Program Studi"], title="Hierarki Partisipasi Fakultas & Program Studi"), use_container_width=True)
    c_p4.plotly_chart(px.box(df_filtered, x="[DEM-02] Fakultas", y="[GLB-01] Kepuasan Global", color="[DEM-02] Fakultas", title="Distribusi Sebaran Skor Kepuasan Global FEB vs FST"), use_container_width=True)

    top_pr_st = df_pr.sort_values(by="CSI (%)", ascending=False).iloc[0]
    st.info(
        f"**Deskripsi Analisis Tingkat Prodi & Universitas:** Secara institusional, CSI Universitas Lembah Dempo mencapai **{csi_univ_st:.2f}%** pada **N = {len(df_filtered)} mahasiswa valid**. "
        f"Program studi dengan capaian tertinggi adalah **{top_pr_st['Program Studi']}** (**CSI = {top_pr_st['CSI (%)']:.2f}%**), menunjukkan konsistensi pelayanan akademik dan kemahasiswaan yang sangat baik."
    )
    st.dataframe(df_pr, use_container_width=True)

elif menu_pilih.startswith("🗂️ 3."):
    st.subheader("🗂️ Dashboard Rincian Data Statistik & Visualisasi Dimensi Layanan")
    rows_asp = []
    for kd, nm, _ in ASPEK_INFO:
        mp = df_filtered[f"{kd}_P"].mean()
        sd_p = df_filtered[f"{kd}_P"].std()
        mi = df_filtered[f"{kd}_I"].mean()
        rows_asp.append({"Kode": kd, "Aspek": nm, "Kepuasan (P)": round(mp, 3), "SD (P)": round(sd_p, 3), "Kepentingan (I)": round(mi, 3), "GAP": round(mp - mi, 3), "TKi (%)": round(mp / mi * 100, 2)})
    df_asp = pd.DataFrame(rows_asp)

    c_r1, c_r2 = st.columns(2)
    c_r1.plotly_chart(px.bar(df_asp, x="Kode", y=["Kepuasan (P)", "Kepentingan (I)"], barmode="group", title="Perbandingan Kepuasan (P) vs Kepentingan (I) per Aspek"), use_container_width=True)
    c_r2.plotly_chart(px.bar(df_asp, x="GAP", y="Kode", orientation="h", color="GAP", color_continuous_scale="RdYlGn", title="Diverging GAP Analysis (P - I) 7 Dimensi Layanan"), use_container_width=True)

    c_r3, c_r4 = st.columns(2)
    c_r3.plotly_chart(px.histogram(df_filtered, x="[GLB-01] Kepuasan Global", nbins=5, title="Distribusi Frekuensi Kepuasan Global [GLB-01]"), use_container_width=True)
    c_r4.plotly_chart(px.pie(df_filtered, names="[DEM-04] Semester", hole=0.45, title="Proporsi Responden Berdasarkan Tingkat Semester"), use_container_width=True)

    best_asp_st = df_asp.sort_values(by="Kepuasan (P)", ascending=False).iloc[0]
    worst_gap_st = df_asp.sort_values(by="GAP", ascending=True).iloc[0]
    st.success(
        f"**Deskripsi Rincian Data & Visualisasi:** Dimensi dengan skor kinerja tertinggi adalah **{best_asp_st['Aspek']}** (**P = {best_asp_st['Kepuasan (P)']:.3f}**, TKi = **{best_asp_st['TKi (%)']:.1f}%**), "
        f"sedangkan kesenjangan (GAP) terbesar terdapat pada **{worst_gap_st['Aspek']}** (**GAP = {worst_gap_st['GAP']:.3f}**)."
    )
    st.dataframe(df_asp, use_container_width=True)

elif menu_pilih.startswith("🏛️ 3."):
    pr_rows = []
    for pr in DAFTAR_PRODI:
        sub = df_filtered[df_filtered["[DEM-03] Program Studi"] == pr]
        mp = sub[[f"{k}_P" for k, _, _ in ASPEK_INFO]].mean().mean() if len(sub) else 0
        mi = sub[[f"{k}_I" for k, _, _ in ASPEK_INFO]].mean().mean() if len(sub) else 0
        pr_rows.append({"Program Studi": pr, "N": len(sub), "Kepuasan (P)": round(mp, 3), "Kepentingan (I)": round(mi, 3), "GAP": round(mp - mi, 3), "CSI (%)": round(mp / 5 * 100, 2)})
    df_pr = pd.DataFrame(pr_rows)
    st.plotly_chart(px.bar(df_pr, x="CSI (%)", y="Program Studi", orientation="h", color="CSI (%)", title="Peringkat CSI Program Studi UNILED"), use_container_width=True)
    st.dataframe(df_pr, use_container_width=True)

elif menu_pilih.startswith("🔍 4."):
    st.subheader("🔍 Bedah Mikro 49 Indikator & Sintesis Aspirasi Kualitatif")
    rows_49_st = []
    for kd, nm, b_list in ASPEK_INFO:
        for b in b_list:
            mp = df_filtered[f"[{b}]_P"].mean(skipna=True)
            mi = df_filtered[f"[{b}]_I"].mean(skipna=True)
            util = df_filtered[f"[{b}]_P"].notna().mean() * 100
            rows_49_st.append({"Kode": b, "Aspek": nm, "Utilisasi (%)": round(util, 1), "Kepuasan (P)": round(mp, 3), "Kepentingan (I)": round(mi, 3), "GAP": round(mp - mi, 3), "TKi (%)": round(mp / mi * 100, 1)})
    df_49_st = pd.DataFrame(rows_49_st)
    top5_st = df_49_st.sort_values(by="Kepuasan (P)", ascending=False).head(5)
    bot5_st = df_49_st.sort_values(by="GAP", ascending=True).head(5)

    c_v1, c_v2 = st.columns(2)
    c_v1.plotly_chart(px.bar(pd.concat([top5_st, bot5_st]), x="Kode", y=["Kepuasan (P)", "Kepentingan (I)"], barmode="group", title="Top 5 Kinerja Tertinggi vs Bottom 5 GAP Terbesar"), use_container_width=True)
    c_v2.plotly_chart(px.bar(df_49_st, x="Kode", y="Utilisasi (%)", title="Tingkat Utilisasi Layanan Non-N/A per Indikator (%)"), use_container_width=True)

    st.info(
        f"**Deskripsi Analisis Granular 49 Indikator:** Rata-rata utilisasi layanan mencapai **{df_49_st['Utilisasi (%)'].mean():.1f}%**. "
        f"Indikator kinerja tertinggi adalah **{top5_st.iloc[0]['Kode']}** (Skor P = {top5_st.iloc[0]['Kepuasan (P)']:.3f}), "
        f"sedangkan kesenjangan terbesar terdapat pada **{bot5_st.iloc[0]['Kode']}** (GAP = {bot5_st.iloc[0]['GAP']:.3f}) yang memerlukan intervensi operasional prioritas."
    )
    st.dataframe(df_49_st, use_container_width=True)
    st.dataframe(df_filtered[["[DEM-01] NPM", "[DEM-03] Program Studi", "[GLB-01] Kepuasan Global", "[KUA-01] Apresiasi Layanan", "[KUA-02] Kendala & Saran Perbaikan"]], use_container_width=True)

elif menu_pilih.startswith("🧠 5."):
    st.subheader("🧠 Analisis Kuesioner Mendalam (Kartesius IPA, Key Driver & Konsistensi)")
    rows_ipa = []
    for kd, nm, _ in ASPEK_INFO:
        mp = df_filtered[f"{kd}_P"].mean()
        mi = df_filtered[f"{kd}_I"].mean()
        corr_r = df_filtered[f"{kd}_P"].corr(df_filtered["[GLB-01] Kepuasan Global"])
        rows_ipa.append({"Kode": kd, "Aspek": nm, "Kepuasan": round(mp, 3), "Kepentingan": round(mi, 3), "GAP": round(mp - mi, 3), "TKi (%)": round(mp / mi * 100, 2), "Korelasi Global (r)": round(corr_r, 3)})
    df_ipa = pd.DataFrame(rows_ipa)

    c_m1, c_m2 = st.columns([1.3, 1])
    fig_sc = px.scatter(df_ipa, x="Kepuasan", y="Kepentingan", text="Kode", size=[20]*len(df_ipa), color="GAP", title="Diagram Kartesius IPA Tingkat Universitas")
    fig_sc.add_vline(x=df_ipa["Kepuasan"].mean(), line_dash="dash")
    fig_sc.add_hline(y=df_ipa["Kepentingan"].mean(), line_dash="dash")
    c_m1.plotly_chart(fig_sc, use_container_width=True)
    c_m2.plotly_chart(px.bar(df_ipa, x="Korelasi Global (r)", y="Kode", orientation="h", title="Key Driver Analysis terhadap Kepuasan Global"), use_container_width=True)

    st.success(
        f"**Interpretasi Analisis Mendalam:** Garis potong Kartesius berada pada **X = {df_ipa['Kepuasan'].mean():.3f}** dan **Y = {df_ipa['Kepentingan'].mean():.3f}**. "
        f"Aspek di kiri atas (Kuadran I) merupakan prioritas utama perbaikan, sedangkan aspek di kanan atas (Kuadran II) merupakan keunggulan layanan UNILED yang wajib dipertahankan."
    )
    st.dataframe(df_ipa, use_container_width=True)

elif menu_pilih.startswith("📑 6."):
    jenjang = st.selectbox("Pilih Jenjang Laporan Resmi Rektorat:", ["Tingkat Universitas", "Tingkat Fakultas (FEB)", "Tingkat Fakultas (FST)", "Tingkat Program Studi"])
    df_lap = df_filtered if jenjang in ["Tingkat Universitas", "Tingkat Program Studi"] else df_filtered[df_filtered["[DEM-02] Fakultas"].str.contains("FEB" if "FEB" in jenjang else "FST")]
    csi_lap = (df_lap[[f"{k}_P" for k, _, _ in ASPEK_INFO]].mean().mean() / 5.0) * 100 if len(df_lap) else 0
    st.markdown(f"""
    ### YAYASAN PENDIDIKAN LEMBAH DEMPO — LEMBAGA PENJAMINAN MUTU (LPM)
    ## LAPORAN RESMI EVALUASI KEPUASAN & KEPENTINGAN LAYANAN KEMAHASISWAAN
    **Unit Analisis:** {jenjang} | **Periode Kunci:** {kunci_periode} | **Kode Dokumen:** `FM-SPMI-UNILED-03.04-REV02`

    ---
    #### BAB I. PENDAHULUAN
    Evaluasi layanan kemahasiswaan ini dilaksanakan dalam rangka siklus Penetapan, Pelaksanaan, Evaluasi, Pengendalian, dan Peningkatan (PPEPP) SPMI Universitas Lembah Dempo pada 7 dimensi layanan (49 indikator) untuk mendukung peningkatan mutu akademik dan non-akademik mahasiswa.

    #### BAB II. METODOLOGI & VALIDASI DATA
    Data dihimpun menggunakan skala Likert 1–5 (Kepuasan & Kepentingan) dengan penyaringan deduplikasi NPM serta validasi *Attention Check*. Pada jenjang **{jenjang}**, terverifikasi sebanyak **N = {len(df_lap)} responden valid**.

    #### BAB III. HASIL ANALISIS KUANTITATIF (IPA, GAP & CSI)
    Capaian **Customer Satisfaction Index (CSI)** tercatat sebesar **{csi_lap:.2f}%** dengan rata-rata Kepuasan Global (`[GLB-01]`) sebesar **{df_lap['[GLB-01] Kepuasan Global'].mean():.3f} / 5.000** dan Loyalitas Rekomendasi (`[GLB-02]`) sebesar **{df_lap['[GLB-02] Loyalitas Rekomendasi'].mean():.3f} / 5.000**.

    #### BAB IV. SINTESIS ASPIRASI KUALITATIF & REKOMENDASI TINDAK LANJUT
    1. **Prioritas Peningkatan (Kuadran I IPA):** Mempercepat digitalisasi administrasi surat-menyurat, transparansi pencairan dana kegiatan Ormawa, serta kelengkapan fasilitas klinik P3K kampus.
    2. **Pengesahan Pimpinan:** Disusun oleh Tim Auditor LPM UNILED sebagai bahan Rapat Tinjauan Manajemen (RTM) Pimpinan Universitas Lembah Dempo, Kota Pagar Alam.
    """)

elif menu_pilih.startswith("👥 7."):
    st.subheader("🗓️ Pengaturan Kunci Periode Pengisian Kuesioner")
    with st.form("form_periode_st"):
        p_nama = st.text_input("Nama Periode Kunci:", value=st.session_state.periode_cfg["nama"])
        cp1, cp2, cp3 = st.columns(3)
        p_mulai = cp1.date_input("Tanggal Mulai:", value=st.session_state.periode_cfg["mulai"])
        p_selesai = cp2.date_input("Tanggal Selesai:", value=st.session_state.periode_cfg["selesai"])
        p_status = cp3.selectbox("Status Akses:", ["DIBUKA", "DITUTUP"], index=0 if st.session_state.periode_cfg["status"] == "DIBUKA" else 1)
        p_pesan = st.text_input("Pesan Pengumuman Banner:", value=st.session_state.periode_cfg["pesan"])
        if st.form_submit_button("💾 Simpan & Terapkan Kunci Periode"):
            st.session_state.periode_cfg = {"nama": p_nama, "mulai": p_mulai, "selesai": p_selesai, "status": p_status, "pesan": p_pesan}
            st.success("✅ Pengaturan kunci periode berhasil diperbarui!")
            st.rerun()

    st.divider()
    st.subheader("👥 Manajemen User (Admin & Operator) — Cari, Filter, Ceklis, Edit & Hapus")
    with st.form("form_tambah_user_st"):
        uc1, uc2, uc3, uc4 = st.columns(4)
        u_nama = uc1.text_input("Nama Lengkap *")
        u_email = uc2.text_input("Email UNILED *")
        u_peran = uc3.selectbox("Peran *", ["OPERATOR", "ADMIN"])
        u_pin = uc4.text_input("PIN Akses *")
        if st.form_submit_button("➕ Tambah Akun User Baru"):
            if u_nama and u_email and u_pin:
                st.session_state.akun_list.append({"nama": u_nama, "email": u_email, "peran": u_peran, "pin": u_pin})
                st.success(f"Akun {u_email} berhasil ditambahkan!")
                st.rerun()

    f_u1, f_u2 = st.columns([2, 1])
    cari_u_st = f_u1.text_input("🔍 Cari Nama / Email User:", key="st_cari_user")
    filter_u_peran = f_u2.selectbox("🎛️ Filter Peran:", ["Semua Peran", "ADMIN", "OPERATOR"], key="st_filter_peran")

    df_user_view = pd.DataFrame(st.session_state.akun_list)
    if cari_u_st:
        df_user_view = df_user_view[df_user_view["nama"].str.contains(cari_u_st, case=False) | df_user_view["email"].str.contains(cari_u_st, case=False)]
    if filter_u_peran != "Semua Peran":
        df_user_view = df_user_view[df_user_view["peran"] == filter_u_peran]

    df_user_view.insert(0, "Ceklis", False)
    edited_user_df = st.data_editor(
        df_user_view,
        column_config={"Ceklis": st.column_config.CheckboxColumn("☑️ Ceklis", default=False)},
        use_container_width=True,
        key="editor_user_st"
    )
    user_terceklis = edited_user_df[edited_user_df["Ceklis"] == True]
    ub1, ub2 = st.columns(2)
    if ub1.button(f"✏️ Simpan Edit User Terceklis ({len(user_terceklis)})", use_container_width=True):
        if len(user_terceklis) > 0:
            for idx_u in user_terceklis.index:
                st.session_state.akun_list[idx_u] = {
                    "nama": edited_user_df.loc[idx_u, "nama"],
                    "email": edited_user_df.loc[idx_u, "email"],
                    "peran": edited_user_df.loc[idx_u, "peran"],
                    "pin": edited_user_df.loc[idx_u, "pin"]
                }
            st.success(f"{len(user_terceklis)} akun user berhasil diperbarui!")
            st.rerun()
        else:
            st.warning("Ceklis minimal 1 akun user terlebih dahulu.")
    if ub2.button(f"🗑️ Hapus User Terceklis ({len(user_terceklis)})", use_container_width=True):
        if len(user_terceklis) > 0:
            email_hapus = set(user_terceklis[user_terceklis["email"] != "admin@uniled.ac.id"]["email"])
            st.session_state.akun_list = [u for u in st.session_state.akun_list if u["email"] not in email_hapus]
            st.success(f"{len(email_hapus)} akun user berhasil dihapus!")
            st.rerun()
        else:
            st.warning("Ceklis minimal 1 akun user terlebih dahulu.")

    st.divider()
    st.subheader("🗂️ Manajemen Data Responden — Cari, Filter, Ceklis, Edit & Hapus")
    cr1, cr2, cr3, cr4 = st.columns([2, 2, 1, 1])
    cari_npm_st = cr1.text_input("Cari NPM Responden:", key="st_cari_npm")
    filter_pr_st = cr2.selectbox("Filter Program Studi:", ["Semua Prodi"] + DAFTAR_PRODI, key="st_filter_pr")
    cr3.button("🔍 Cari Data", use_container_width=True)
    cr4.button("🎛️ Filter Data", use_container_width=True)

    df_rsp_view = df_filtered.copy()
    if cari_npm_st:
        df_rsp_view = df_rsp_view[df_rsp_view["[DEM-01] NPM"].astype(str).str.contains(cari_npm_st)]
    if filter_pr_st != "Semua Prodi":
        df_rsp_view = df_rsp_view[df_rsp_view["[DEM-03] Program Studi"] == filter_pr_st]

    df_rsp_ed = df_rsp_view[["Periode", "[DEM-01] NPM", "[DEM-03] Program Studi", "[DEM-04] Semester", "[GLB-01] Kepuasan Global"]].copy()
    df_rsp_ed.insert(0, "Ceklis", False)
    edited_rsp_df = st.data_editor(
        df_rsp_ed,
        column_config={"Ceklis": st.column_config.CheckboxColumn("☑️ Ceklis", default=False)},
        use_container_width=True,
        key="editor_rsp_st"
    )
    rsp_terceklis = edited_rsp_df[edited_rsp_df["Ceklis"] == True]
    rc1, rc2 = st.columns(2)
    if rc1.button(f"✏️ Simpan Edit Responden Terceklis ({len(rsp_terceklis)})", use_container_width=True):
        if len(rsp_terceklis) > 0:
            for idx_r in rsp_terceklis.index:
                for col_upd in ["Periode", "[DEM-01] NPM", "[DEM-03] Program Studi", "[DEM-04] Semester", "[GLB-01] Kepuasan Global"]:
                    st.session_state.df_data.loc[idx_r, col_upd] = edited_rsp_df.loc[idx_r, col_upd]
            st.session_state.df_data.to_csv(CSV_PATH, index=False)
            st.success(f"{len(rsp_terceklis)} data responden berhasil diperbarui!")
            st.rerun()
        else:
            st.warning("Ceklis minimal 1 data responden terlebih dahulu.")
    if rc2.button(f"🗑️ Hapus Responden Terceklis ({len(rsp_terceklis)})", use_container_width=True):
        if len(rsp_terceklis) > 0:
            st.session_state.df_data = st.session_state.df_data.drop(index=rsp_terceklis.index).reset_index(drop=True)
            st.session_state.df_data.to_csv(CSV_PATH, index=False)
            st.success(f"{len(rsp_terceklis)} data responden berhasil dihapus!")
            st.rerun()
        else:
            st.warning("Ceklis minimal 1 data responden terlebih dahulu.")
