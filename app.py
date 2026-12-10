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

BUTIR_LENGKAP_LIST = [
    ("X1", "X1.1", "Kemudahan prosedur perizinan dan pengesahan kegiatan organisasi mahasiswa (BEM, HIMA, UKM)"),
    ("X1", "X1.2", "Kejelasan pedoman tata kelola dan standar operasional penyelenggaraan kegiatan kemahasiswaan"),
    ("X1", "X1.3", "Dukungan pendanaan dan fasilitas sarana prasarana kampus untuk program kerja organisasi mahasiswa"),
    ("X1", "X1.4", "Kecepatan proses pencairan dana dan transparansi pelaporan pertanggungjawaban kegiatan Ormawa"),
    ("X1", "X1.5", "Kualitas pembinaan dan pendampingan dosen pembina terhadap pengurus organisasi kemahasiswaan"),
    ("X1", "X1.6", "Kesempatan mengikuti pelatihan kepemimpinan (LKMM) dan pengembangan manajemen organisasi"),
    ("X1", "X1.7", "Keadilan distribusi akses penggunaan ruang sekretariat dan fasilitas aula kegiatan kemahasiswaan"),
    ("X2", "X2.1", "Kecepatan dan ketepatan pelayanan surat keterangan aktif kuliah, rekomendasi, dan dispensasi kegiatan"),
    ("X2", "X2.2", "Kemudahan akses sistem informasi kemahasiswaan secara daring (portal digital & layanan terpadu)"),
    ("X2", "X2.3", "Kejelasan alur informasi pengumuman akademik, kegiatan lomba, dan agenda kemahasiswaan"),
    ("X2", "X2.4", "Keramahan, kesopanan, dan sikap responsif staf bagian kemahasiswaan dalam melayani mahasiswa"),
    ("X2", "X2.5", "Ketepatan waktu penyelesaian dokumen administrasi sesuai standar waktu layanan yang dijanjikan"),
    ("X2", "X2.6", "Kemudahan layanan pengajuan dan pencatatan Surat Keterangan Pendamping Ijazah (SKPI)"),
    ("X2", "X2.7", "Ketersediaan kanal pengaduan dan kecepatan tindak lanjut atas keluhan layanan administrasi mahasiswa"),
    ("X3", "X3.1", "Keterbukaan dan pemerataan penyebaran informasi program beasiswa (KIP-Kuliah, Yayasan, Mitra)"),
    ("X3", "X3.2", "Objektivitas dan transparansi proses seleksi penerima beasiswa di lingkungan kampus"),
    ("X3", "X3.3", "Ketepatan waktu pencairan dana bantuan pendidikan atau beasiswa bagi mahasiswa penerima"),
    ("X3", "X3.4", "Kemudahan mekanisme pengajuan keringanan atau penundaan pembayaran UKT bagi mahasiswa terkendala"),
    ("X3", "X3.5", "Kualitas pembinaan dan monitoring prestasi akademik bagi mahasiswa penerima beasiswa"),
    ("X3", "X3.6", "Ketersediaan informasi peluang kerja paruh waktu, magang berbayar, dan bantuan kewirausahaan"),
    ("X3", "X3.7", "Kenyamanan fasilitas umum pendukung kesejahteraan mahasiswa (kantin sehat, area diskusi, Wi-Fi)"),
    ("X4", "X4.1", "Ketersediaan tenaga konselor profesional yang mudah dihubungi oleh mahasiswa"),
    ("X4", "X4.2", "Jaminan kerahasiaan data dan privasi mahasiswa dalam setiap sesi bimbingan konseling"),
    ("X4", "X4.3", "Kenyamanan dan kelayakan ruang layanan konseling yang menjaga privasi mahasiswa"),
    ("X4", "X4.4", "Efektivitas layanan pendampingan psikologis dalam membantu mengatasi tekanan studi maupun pribadi"),
    ("X4", "X4.5", "Ketersediaan program edukasi literasi kesehatan mental dan pencegahan perundungan (anti-bullying)"),
    ("X4", "X4.6", "Kualitas layanan pusat karir (career center), bimbingan penyusunan CV, dan persiapan wawancara kerja"),
    ("X4", "X4.7", "Ketersediaan informasi lowongan kerja, job fair, dan jejaring alumni bagi calon lulusan"),
    ("X5", "X5.1", "Kualitas penyelenggaraan Pengenalan Kehidupan Kampus bagi Mahasiswa Baru (PKKMB) yang edukatif"),
    ("X5", "X5.2", "Bebasnya kegiatan orientasi mahasiswa baru dari praktik perpeloncoan maupun kekerasan fisik/verbal"),
    ("X5", "X5.3", "Efektivitas program pembinaan karakter, etika akademik, dan integritas anti-plagiarisme"),
    ("X5", "X5.4", "Ketersediaan kegiatan pembinaan kerohanian dan toleransi antarumat beragama di lingkungan kampus"),
    ("X5", "X5.5", "Dukungan kampus terhadap kegiatan pengabdian masyarakat dan kepedulian sosial mahasiswa"),
    ("X5", "X5.6", "Kejelasan sosialisasi kode etik mahasiswa serta aturan tata tertib kehidupan kampus"),
    ("X5", "X5.7", "Peran teladan sivitas akademika dalam membangun budaya kampus yang santun dan inklusif"),
    ("X6", "X6.1", "Dukungan bimbingan dosen dalam penyusunan proposal Program Kreativitas Mahasiswa (PKM) dan hibah"),
    ("X6", "X6.2", "Fasilitasi pendanaan dan pengiriman delegasi mahasiswa pada kompetisi ilmiah tingkat regional/nasional"),
    ("X6", "X6.3", "Ketersediaan wadah pengembangan minat bakat di bidang olahraga, seni, dan budaya"),
    ("X6", "X6.4", "Kelayakan peralatan dan fasilitas latihan untuk mendukung pengembangan minat dan bakat mahasiswa"),
    ("X6", "X6.5", "Pemberian apresiasi atau penghargaan kampus atas prestasi akademik maupun non-akademik mahasiswa"),
    ("X6", "X6.6", "Ketersediaan klinik penulisan karya ilmiah, publikasi jurnal, dan pelatihan riset mahasiswa"),
    ("X6", "X6.7", "Kualitas penyelenggaraan seminar, lokakarya, dan kuliah umum untuk memperluas wawasan mahasiswa"),
    ("X7", "X7.1", "Ketersediaan fasilitas pertolongan pertama (P3K) dan layanan klinik kesehatan dasar bagi mahasiswa"),
    ("X7", "X7.2", "Kecepatan penanganan medis awal apabila terjadi kondisi darurat kesehatan mahasiswa di kampus"),
    ("X7", "X7.3", "Tingkat keamanan lingkungan kampus dan area parkir kendaraan mahasiswa pada jam perkuliahan"),
    ("X7", "X7.4", "Ketersediaan rambu keselamatan, jalur evakuasi bencana, dan alat pemadam api ringan (APAR)"),
    ("X7", "X7.5", "Kebersihan dan sanitasi fasilitas toilet, ruang kelas, serta area terbuka di lingkungan kampus"),
    ("X7", "X7.6", "Ketersediaan aksesibilitas fasilitas kampus yang ramah bagi mahasiswa berkebutuhan khusus"),
    ("X7", "X7.7", "Efektivitas satuan tugas pencegahan dan penanganan kekerasan seksual (Satgas PPKS) di kampus")
]

@st.cache_data
def muat_data():
    if os.path.exists(CSV_PATH):
        df_loaded = pd.read_csv(CSV_PATH)
        # Buat cadangan otomatis sebelum sesi berjalan agar data responden aman saat pembaruan sistem
        df_loaded.to_csv("data_spmi_uniled_backup_aman.csv", index=False)
        return df_loaded
    return pd.DataFrame()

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
            st.markdown("#### Penilaian 49 Indikator Layanan Kemahasiswaan (Wajib Diisi Lengkap)")
            opsi_p_label = {
                "": "-- Pilih Tingkat Kepuasan --",
                5: "5 - Sangat Puas",
                4: "4 - Puas",
                3: "3 - Cukup Puas",
                2: "2 - Tidak Puas",
                1: "1 - Sangat Tidak Puas",
                0: "0 - Tidak Pernah Menggunakan Layanan (N/A)"
            }
            opsi_i_label = {
                "": "-- Pilih Tingkat Kepentingan --",
                5: "5 - Sangat Penting",
                4: "4 - Penting",
                3: "3 - Cukup Penting",
                2: "2 - Kurang Penting",
                1: "1 - Tidak Penting"
            }
            skor_p_in, skor_i_in = {}, {}
            nomor_soal = 0
            for k_a, n_a in ASPEK_LIST:
                st.markdown(f"##### {k_a}. Layanan {n_a}")
                for asp_b, kode_b, teks_b in [x for x in BUTIR_LENGKAP_LIST if x[0] == k_a]:
                    nomor_soal += 1
                    st.markdown(f"**{nomor_soal}. {teks_b} ***")
                    ca, cb = st.columns(2)
                    skor_p_in[kode_b] = ca.selectbox(
                        f"Tingkat Kepuasan / Kenyataan (No. {nomor_soal})",
                        options=list(opsi_p_label.keys()),
                        format_func=lambda x: opsi_p_label[x],
                        key=f"p_{kode_b}"
                    )
                    skor_i_in[kode_b] = cb.selectbox(
                        f"Tingkat Kepentingan / Harapan (No. {nomor_soal})",
                        options=list(opsi_i_label.keys()),
                        format_func=lambda x: opsi_i_label[x],
                        key=f"i_{kode_b}"
                    )
            st.markdown("#### Verifikasi Pengisian & Evaluasi Kepuasan Keseluruhan")
            cv1, cv2 = st.columns(2)
            chk1 = cv1.selectbox('50. Verifikasi Konsentrasi Pertama: Pilih opsi "Sangat Setuju" *', ["", "Sangat Setuju", "Setuju", "Netral", "Tidak Setuju"])
            chk2 = cv2.selectbox('51. Verifikasi Konsentrasi Kedua: Pilih angka "4" *', ["", "1", "2", "3", "4", "5"])
            cg1, cg2 = st.columns(2)
            glb1 = cg1.selectbox("52. Secara keseluruhan, bagaimana tingkat kepuasan Anda terhadap layanan kemahasiswaan Universitas Lembah Dempo? *", ["", 5, 4, 3, 2, 1])
            glb2 = cg2.selectbox("53. Seberapa besar keinginan Anda merekomendasikan Universitas Lembah Dempo kepada calon mahasiswa lain (Skala 1–10)? *", ["", 10, 9, 8, 7, 6, 5, 4, 3, 2, 1])
            kua1 = st.text_area("54. Tuliskan aspek layanan kemahasiswaan yang paling Anda apresiasi dan sudah berjalan baik *")
            kua2 = st.text_area("55. Tuliskan kendala yang masih Anda temui dan saran konkret untuk perbaikan layanan ke depan *")
            kirim = st.form_submit_button("🚀 Kirim Jawaban Kuesioner")

        if kirim:
            kosong_fields = []
            if not (npm.isdigit() and 6 <= len(npm) <= 12): kosong_fields.append("NPM (6–12 digit angka)")
            if not prodi: kosong_fields.append("Program Studi")
            if not semester: kosong_fields.append("Semester")
            if not ormawa: kosong_fields.append("Keaktifan Ormawa")
            if not beasiswa: kosong_fields.append("Status Beasiswa")
            for idx_b, (_, kode_b, _) in enumerate(BUTIR_LENGKAP_LIST, start=1):
                if skor_p_in[kode_b] == "": kosong_fields.append(f"Kepuasan Pertanyaan No. {idx_b}")
                if skor_i_in[kode_b] == "": kosong_fields.append(f"Kepentingan Pertanyaan No. {idx_b}")
            if not chk1: kosong_fields.append("Butir 50 (Verifikasi Konsentrasi 1)")
            if not chk2: kosong_fields.append("Butir 51 (Verifikasi Konsentrasi 2)")
            if glb1 == "" or glb2 == "" or not kua1.strip() or not kua2.strip():
                kosong_fields.append("Butir 52–55 (Evaluasi Global & Aspirasi)")

            if kosong_fields:
                st.error("⚠️ Formulir belum terisi penuh! Masih ada " + str(len(kosong_fields)) + " isian wajib yang kosong, antara lain: " + ", ".join(kosong_fields[:8]) + (" ..." if len(kosong_fields) > 8 else ""))
            elif chk1 != "Sangat Setuju" or str(chk2) != "4":
                st.error("⚠️ Verifikasi Konsentrasi tidak sesuai! Pada Butir 50 wajib memilih 'Sangat Setuju' dan Butir 51 wajib memilih angka '4'.")
            else:
                periode_simpan_st = list(st.session_state.periode_cfg.keys())[0] if kunci_periode == "SEMUA PERIODE" else kunci_periode
                duplikat_st = not st.session_state.df_data[
                    (st.session_state.df_data["NPM"].astype(str) == str(npm)) &
                    (st.session_state.df_data["Periode"] == periode_simpan_st)
                ].empty
                if duplikat_st:
                    st.error(f"🚫 NPM **{npm}** sudah tercatat mengisi kuesioner pada periode **{periode_simpan_st}**.")
                else:
                    kode_bukti = f"SPMI-{datetime.now().strftime('%H%M%S')}"
                    waktu_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    baris_baru = {
                        "Timestamp": waktu_str,
                        "Periode": periode_simpan_st,
                        "NPM": str(npm),
                        "Fakultas": PETA_PRODI[prodi],
                        "Program Studi": prodi,
                        "Semester": semester,
                        "Keaktifan Ormawa": ormawa,
                        "Status Beasiswa": beasiswa,
                        "[CHK-01] Verifikasi Konsentrasi 1": chk1,
                        "[CHK-02] Verifikasi Konsentrasi 2": str(chk2),
                        "[GLB-01] Kepuasan Global": int(glb1),
                        "[GLB-02] Skor Rekomendasi NPS": int(glb2),
                        "[KUA-01] Apresiasi Layanan": kua1.strip(),
                        "[KUA-02] Kendala & Saran Perbaikan": kua2.strip()
                    }
                    for _, kode_b, _ in BUTIR_LENGKAP_LIST:
                        baris_baru[f"{kode_b}_P"] = int(skor_p_in[kode_b])
                        baris_baru[f"{kode_b}_I"] = int(skor_i_in[kode_b])
                    for k_a, _ in ASPEK_LIST:
                        vals_p_a = [int(skor_p_in[kb]) for ka, kb, _ in BUTIR_LENGKAP_LIST if ka == k_a and int(skor_p_in[kb]) > 0]
                        vals_i_a = [int(skor_i_in[kb]) for ka, kb, _ in BUTIR_LENGKAP_LIST if ka == k_a]
                        baris_baru[f"{k_a}_Mean_P"] = round(float(np.mean(vals_p_a)), 3) if vals_p_a else 0.0
                        baris_baru[f"{k_a}_Mean_I"] = round(float(np.mean(vals_i_a)), 3)
                    baris_baru["Total_Mean_P"] = round(float(np.mean([baris_baru[f"{k}_Mean_P"] for k, _ in ASPEK_LIST])), 3)
                    baris_baru["Total_Mean_I"] = round(float(np.mean([baris_baru[f"{k}_Mean_I"] for k, _ in ASPEK_LIST])), 3)
                    baris_baru["Total_GAP"] = round(baris_baru["Total_Mean_P"] - baris_baru["Total_Mean_I"], 3)

                    st.session_state.df_data = pd.concat([pd.DataFrame([baris_baru]), st.session_state.df_data], ignore_index=True)
                    st.session_state.df_data.to_csv(CSV_PATH, index=False)

                    def buat_bukti_pdf_bytes(kode_b, npm_v, prodi_v, fak_v, per_v, wkt_v):
                        def esc(txt):
                            return str(txt).encode("ascii", "ignore").decode("ascii").replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
                        baris_pdf = [
                            (745, 13, True, "YAYASAN PENDIDIKAN LEMBAH DEMPO"),
                            (727, 14, True, "UNIVERSITAS LEMBAH DEMPO (UNILED)"),
                            (711, 9, False, "LEMBAGA PENJAMINAN MUTU (LPM) - KOTA PAGAR ALAM, SUMATERA SELATAN"),
                            (678, 12, True, "BUKTI SAH PENGISIAN KUESIONER LAYANAN KEMAHASISWAAN"),
                            (663, 9, False, "Dokumen Mutu SPMI: FM-SPMI-UNILED-03.04-REV02"),
                            (625, 10, True, f"Nomor Registrasi Bukti   : {kode_b}"),
                            (605, 10, False, f"Periode Akademik         : {per_v}"),
                            (585, 10, False, f"NPM Mahasiswa            : {npm_v}"),
                            (565, 10, False, f"Program Studi            : {prodi_v}"),
                            (545, 10, False, f"Fakultas                 : {fak_v}"),
                            (525, 10, False, f"Waktu Pengiriman         : {wkt_v}"),
                            (505, 10, False, "Kelengkapan Instrumen    : 49 Indikator Layanan + Evaluasi Global (100% Terisi)"),
                            (462, 10, True, "STATUS: TERVERIFIKASI SAH OLEH SISTEM SPMI UNIVERSITAS LEMBAH DEMPO"),
                            (432, 9, False, "Dokumen PDF ini diterbitkan secara elektronik sebagai bukti sah partisipasi"),
                            (419, 9, False, "mahasiswa dalam Survei Kepuasan & Kepentingan Layanan Kemahasiswaan UNILED."),
                            (375, 9, False, "Pagar Alam, Lembaga Penjaminan Mutu (LPM) Universitas Lembah Dempo"),
                            (360, 9, True, f"Kode Validasi Digital: {kode_b}-{npm_v}")
                        ]
                        stream = "0.118 0.227 0.541 RG 2 w 42 335 511 435 re S\n0.118 0.227 0.541 RG 1.2 w 55 698 m 540 698 l S\n0.020 0.588 0.412 RG 1 w 55 452 485 26 re S\n"
                        for y_p, sz, bld, tx in baris_pdf:
                            fk = "/F2" if bld else "/F1"
                            stream += f"BT {fk} {sz} Tf 58 {y_p} Td ({esc(tx)}) Tj ET\n"
                        objs_p = [
                            "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
                            "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
                            "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >>\nendobj\n",
                            f"4 0 obj\n<< /Length {len(stream)} >>\nstream\n{stream}endstream\nendobj\n",
                            "5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
                            "6 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n"
                        ]
                        pdf_str = "%PDF-1.4\n"
                        offs = [0]
                        for o_item in objs_p:
                            offs.append(len(pdf_str))
                            pdf_str += o_item
                        xref_p = len(pdf_str)
                        pdf_str += f"xref\n0 {len(objs_p) + 1}\n0000000000 65535 f \n"
                        for off_v in offs[1:]:
                            pdf_str += f"{off_v:010d} 00000 n \n"
                        pdf_str += f"trailer\n<< /Size {len(objs_p) + 1} /Root 1 0 R >>\nstartxref\n{xref_p}\n%%EOF"
                        return pdf_str.encode("latin-1")

                    bukti_pdf_bytes = buat_bukti_pdf_bytes(kode_bukti, npm, prodi, PETA_PRODI[prodi], periode_simpan_st, waktu_str)
                    st.success(f"✅ Berhasil! Jawaban seluruh 49 indikator tersimpan ke database dengan nomor registrasi **{kode_bukti}**.")
                    st.download_button("📥 Download Bukti Telah Melakukan Pengisian Kuesioner (PDF)", data=bukti_pdf_bytes, file_name=f"Bukti_Kuesioner_UNILED_{npm}_{kode_bukti}.pdf", mime="application/pdf")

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

        c_a, c_b = st.columns(2)
        df_p_chart = df_filtered.groupby("Program Studi", as_index=False)[["Total_Mean_P", "Total_Mean_I", "Total_GAP"]].mean()
        fig_p = px.bar(df_p_chart, x="Total_Mean_P", y="Program Studi", orientation="h", color="Program Studi", title="1. Peringkat Kepuasan Lintas 6 Program Studi")
        c_a.plotly_chart(fig_p, use_container_width=True)
        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(r=mp_list, theta=[k for k, _ in ASPEK_LIST], fill="toself", name="Kepuasan (P)"))
        fig_radar.add_trace(go.Scatterpolar(r=mi_list, theta=[k for k, _ in ASPEK_LIST], fill="toself", name="Kepentingan (I)"))
        fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[1, 5])), title="2. Radar Keseimbangan Mutu (X1–X7)")
        c_b.plotly_chart(fig_radar, use_container_width=True)

        c_c, c_d = st.columns(2)
        fig_fak = px.box(df_filtered, x="Fakultas", y="Total_Mean_P", color="Fakultas", points="all", title="3. Sebaran Distribusi Kepuasan Antar Fakultas (FEB vs FST)")
        c_c.plotly_chart(fig_fak, use_container_width=True)
        fig_sun = px.sunburst(df_filtered, path=["Fakultas", "Program Studi", "Semester"], title="4. Hierarki Partisipasi Responden (Fakultas → Prodi → Semester)")
        c_d.plotly_chart(fig_sun, use_container_width=True)

elif menu_pilih == "🗂️ 3. Rincian Data & Visualisasi":
    df_asp_tbl = pd.DataFrame([
        {
            "Kode": k,
            "Dimensi Layanan": n,
            "Kepuasan (P)": round(df_filtered[f"{k}_Mean_P"].mean(), 3),
            "Kepentingan (I)": round(df_filtered[f"{k}_Mean_I"].mean(), 3),
            "GAP": round(df_filtered[f"{k}_Mean_P"].mean() - df_filtered[f"{k}_Mean_I"].mean(), 3),
            "TKi (%)": round((df_filtered[f"{k}_Mean_P"].mean() / df_filtered[f"{k}_Mean_I"].mean()) * 100, 2)
        } for k, n in ASPEK_LIST
    ])
    st.dataframe(df_asp_tbl, use_container_width=True)
    c1, c2 = st.columns(2)
    fig_gap = px.bar(df_asp_tbl, x="GAP", y="Dimensi Layanan", orientation="h", color="GAP", title="1. Analisis Kesenjangan (GAP = P - I) per Dimensi")
    c1.plotly_chart(fig_gap, use_container_width=True)
    fig_seg = px.violin(df_filtered, x="Status Beasiswa", y="Total_Mean_P", color="Status Beasiswa", box=True, title="2. Distribusi Kepuasan Berdasarkan Status Beasiswa")
    c2.plotly_chart(fig_seg, use_container_width=True)

elif menu_pilih == "🔍 4. Bedah 49 Indikator":
    cols_49 = [c for c in df_filtered.columns if c.endswith("_P") and c.startswith("X")]
    df_49 = pd.DataFrame([{"Kode": c.replace("_P", ""), "Aspek": c.split(".")[0], "Mean_P": round(df_filtered[c].replace(0, np.nan).mean(), 3), "Mean_I": round(df_filtered[c.replace("_P", "_I")].mean(), 3)} for c in cols_49])
    df_49["GAP"] = (df_49["Mean_P"] - df_49["Mean_I"]).round(3)
    c1, c2 = st.columns(2)
    fig_line49 = px.line(df_49, x="Kode", y=["Mean_P", "Mean_I"], markers=True, title="1. Profil Fluktuasi 49 Indikator (Kepuasan vs Kepentingan)")
    c1.plotly_chart(fig_line49, use_container_width=True)
    fig_box49 = px.box(df_49, x="Aspek", y="GAP", color="Aspek", title="2. Sebaran Kesenjangan (GAP) Butir per Aspek")
    c2.plotly_chart(fig_box49, use_container_width=True)
    st.dataframe(df_49, use_container_width=True)

elif menu_pilih == "🧠 5. Analisis Mendalam (IPA)":
    df_ipa = pd.DataFrame([{"Kode": k, "Dimensi": n, "Kepuasan": df_filtered[f"{k}_Mean_P"].mean(), "Kepentingan": df_filtered[f"{k}_Mean_I"].mean()} for k, n in ASPEK_LIST])
    df_ipa["TKi (%)"] = (df_ipa["Kepuasan"] / df_ipa["Kepentingan"] * 100).round(2)
    c1, c2 = st.columns([3, 2])
    fig_ipa = px.scatter(df_ipa, x="Kepuasan", y="Kepentingan", text="Kode", size=[18]*len(df_ipa), color="Dimensi", title="1. Diagram Kartesius Importance-Performance Analysis (IPA)")
    fig_ipa.add_vline(x=df_ipa["Kepuasan"].mean(), line_dash="dash", line_color="red")
    fig_ipa.add_hline(y=df_ipa["Kepentingan"].mean(), line_dash="dash", line_color="red")
    c1.plotly_chart(fig_ipa, use_container_width=True)
    fig_tki = px.bar(df_ipa, x="Kode", y="TKi (%)", color="TKi (%)", title="2. Tingkat Kesesuaian Layanan TKi (%)")
    c2.plotly_chart(fig_tki, use_container_width=True)

elif menu_pilih == "📑 6. Laporan Resmi Rektorat":
    jenjang = st.selectbox("Pilih Jenjang Laporan Resmi:", ["UNIVERSITAS"] + list(PETA_PRODI.keys()))
    df_lap = df_filtered if jenjang == "UNIVERSITAS" else df_filtered[df_filtered["Program Studi"] == jenjang]
    st.markdown(f"### LAPORAN RESMI EVALUASI KEMAHASISWAAN — {jenjang} ({kunci_periode})")
    st.write(f"Jumlah responden terverifikasi: **{len(df_lap)} mahasiswa**. Dokumen siap diekspor dan disahkan pimpinan unit.")
    if len(df_lap) > 0:
        df_rep_chart = pd.DataFrame([{"Aspek": n, "Kepuasan": df_lap[f"{k}_Mean_P"].mean(), "Kepentingan": df_lap[f"{k}_Mean_I"].mean()} for k, n in ASPEK_LIST])
        st.plotly_chart(px.bar(df_rep_chart, x="Aspek", y=["Kepuasan", "Kepentingan"], barmode="group", title=f"Profil Mutu Layanan — {jenjang}"), use_container_width=True)

elif menu_pilih == "👥 7. Manajemen User, Periode & Responden":
    c_m1, c_m2 = st.columns(2)
    c_m1.plotly_chart(px.bar(df_all.groupby("Periode", as_index=False)["NPM"].count(), x="Periode", y="NPM", title="1. Monitoring Responden per Periode"), use_container_width=True)
    c_m2.plotly_chart(px.pie(df_filtered, names="Status Beasiswa", hole=0.45, title="2. Komposisi Pembiayaan Mahasiswa"), use_container_width=True)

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
