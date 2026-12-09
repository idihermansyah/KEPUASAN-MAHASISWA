import os
from datetime import datetime, date
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="SPMI Layanan Kemahasiswaan UNILED", page_icon="🏛️", layout="wide")

FILE_DATA = "data_spmi_uniled.csv"
DAFTAR_PRODI = ["S1 Manajemen (FEB)", "S1 Bisnis Digital (FEB)", "S2 Ilmu Manajemen / Magister Manajemen (FEB)", "S1 Sistem Informasi (FST)", "S1 Sains Data (FST)", "S1 Rekayasa Perangkat Lunak (FST)"]
STRUKTUR_ASPEK = {"X1": {"nama": "Layanan Organisasi Kemahasiswaan", "singkat": "Organisasi Mhs", "butir": {"ORG-01": "Ketersediaan dan kelayakan sekretariat serta fasilitas penunjang kegiatan Ormawa (BEM/HIMA/UKM) di kampus UNILED.", "ORG-02": "Kejelasan prosedur dan kecepatan proses perizinan pelaksanaan kegiatan organisasi kemahasiswaan.", "ORG-03": "Transparansi dan ketepatan waktu pencairan dana hibah atau bantuan anggaran kegiatan Ormawa.", "ORG-04": "Keaktifan dan kepedulian dosen pembina dalam mendampingi perencanaan hingga evaluasi program kerja Ormawa.", "ORG-05": "Dukungan institusi dalam memfasilitasi delegasi mahasiswa mengikuti forum atau kongres organisasi tingkat wilayah/nasional.", "ORG-06": "Keadilan dan objektivitas kebijakan kampus dalam memberikan ruang gerak bagi seluruh UKM dan HIMA.", "ORG-07": "Kemudahan akses informasi terkait jadwal, regulasi, dan pelaporan pertanggungjawaban (LPJ) kegiatan Ormawa."}}, "X2": {"nama": "Layanan Administrasi Kemahasiswaan", "singkat": "Administrasi Mhs", "butir": {"ADM-01": "Kemudahan akses sistem informasi/portal daring untuk pengajuan surat keterangan aktif kuliah dan administrasi kemahasiswaan.", "ADM-02": "Kejelasan standar operasional prosedur (SOP), persyaratan berkas, dan estimasi waktu penyelesaian layanan administrasi.", "ADM-03": "Kecepatan dan ketepatan waktu staf kemahasiswaan dalam menerbitkan surat rekomendasi, izin penelitian, atau keterangan aktif.", "ADM-04": "Keramahan, kesopanan, dan sikap responsif staf administrasi kemahasiswaan saat melayani mahasiswa.", "ADM-05": "Akurasi data pada dokumen kemahasiswaan (KTM, transkrip aktivitas/SKPI, surat keterangan) tanpa kesalahan ketik.", "ADM-06": "Ketersediaan layanan bantuan (helpdesk) yang sigap menangani kendala administrasi kemahasiswaan.", "ADM-07": "Efisiensi alur birokrasi pengesahan dokumen kemahasiswaan tanpa proses yang berbelit-belit."}}, "X3": {"nama": "Layanan Kesejahteraan & Bantuan Pendidikan", "singkat": "Kesejahteraan & Beasiswa", "butir": {"KES-01": "Keterbukaan dan pemerataan penyebaran informasi peluang beasiswa (KIP-Kuliah, Yayasan Lembah Dempo, Pemda, dan mitra).", "KES-02": "Transparansi kriteria seleksi dan objektivitas penetapan mahasiswa penerima bantuan pendidikan.", "KES-03": "Ketepatan waktu penyaluran dana bantuan biaya hidup atau pencairan beasiswa kepada mahasiswa penerima.", "KES-04": "Ketersediaan mekanisme keringanan, penundaan, atau angsuran biaya pendidikan bagi mahasiswa yang mengalami kendala ekonomi.", "KES-05": "Kelayakan fasilitas penunjang kesejahteraan di lingkungan kampus (kantin sehat, area parkir, tempat ibadah, dan ruang diskusi).", "KES-06": "Kemudahan proses konsultasi dengan pengelola beasiswa terkait kewajiban akademik dan laporan evaluasi penerima bantuan.", "KES-07": "Kepedulian institusi dalam memberikan santunan atau bantuan darurat bagi mahasiswa yang tertimpa musibah."}}, "X4": {"nama": "Layanan Konseling & Bimbingan Psikologis", "singkat": "Konseling Mhs", "butir": {"KON-01": "Ketersediaan unit layanan bimbingan konseling yang mudah diakses oleh seluruh mahasiswa Universitas Lembah Dempo.", "KON-02": "Kenyamanan dan privasi ruang konseling yang menjamin kerahasiaan masalah pribadi maupun akademik mahasiswa.", "KON-03": "Kompetensi dan empati konselor/dosen pembimbing akademik dalam mendengarkan serta memberikan solusi konstruktif.", "KON-04": "Kemudahan mekanisme penjadwalan sesi konsultasi (baik secara tatap muka maupun daring) sesuai kebutuhan mahasiswa.", "KON-05": "Efektivitas layanan bimbingan dalam membantu mahasiswa mengatasi hambatan studi, stres akademik, maupun perencanaan karir.", "KON-06": "Keaktifan kampus dalam menyelenggarakan seminar atau edukasi kesehatan mental dan pengembangan diri.", "KON-07": "Tindak lanjut dan pemantauan berkala terhadap perkembangan mahasiswa yang pernah mengikuti sesi konseling."}}, "X5": {"nama": "Layanan Karakter & Orientasi Mahasiswa", "singkat": "Karakter & Orientasi", "butir": {"KAR-01": "Kualitas materi dan relevansi kegiatan Pengenalan Kehidupan Kampus bagi Mahasiswa Baru (PKKMB) dalam beradaptasi di UNILED.", "KAR-02": "Pelaksanaan kegiatan orientasi mahasiswa baru yang edukatif, humanis, dan bebas dari praktik perpeloncoan.", "KAR-03": "Efektivitas program pembinaan karakter, etika akademik, dan integritas (anti-plagiarisme dan anti-perundungan) di kampus.", "KAR-04": "Ketersediaan pelatihan kepemimpinan (leadership training) dan soft skills yang terstruktur bagi mahasiswa.", "KAR-05": "Penanaman nilai-nilai kebangsaan, toleransi, dan kearifan lokal Pagar Alam/Lembah Dempo dalam kegiatan kemahasiswaan.", "KAR-06": "Keteladanan sivitas akademika dalam menegakkan budaya disiplin, sopan santun, dan tanggung jawab sosial.", "KAR-07": "Ketersediaan program pengabdian masyarakat atau kerelawanan yang menumbuhkan kepekaan sosial mahasiswa."}}, "X6": {"nama": "Layanan Penalaran, Kreativitas, Minat & Bakat", "singkat": "Penalaran & Bakat", "butir": {"PKM-01": "Sosialisasi dan pendampingan intensif penyusunan proposal Program Kreativitas Mahasiswa (PKM), P2MW, dan kompetisi nasional.", "PKM-02": "Ketersediaan dosen pembimbing yang kompeten dan responsif dalam membimbing tim lomba ilmiah, debat, maupun karya tulis.", "PKM-03": "Dukungan fasilitas sarana dan prasarana untuk pengembangan minat dan bakat di bidang olahraga, seni, dan budaya.", "PKM-04": "Fasilitasi inkubasi bisnis dan pelatihan kewirausahaan bagi mahasiswa yang merintis usaha rintisan (startup/UMKM).", "PKM-05": "Dukungan pendanaan/insentif bagi mahasiswa atau tim yang mewakili UNILED dalam ajang kompetisi tingkat regional maupun nasional.", "PKM-06": "Pemberian penghargaan/rekognisi akademik (konversi SKS atau poin SKPI) atas prestasi mahasiswa di bidang penalaran dan bakat.", "PKM-07": "Penyelenggaraan ajang kompetisi internal kampus secara rutin untuk menjaring bibit unggul mahasiswa berprestasi."}}, "X7": {"nama": "Layanan Kesehatan & Keselamatan Kampus", "singkat": "Kesehatan Kampus", "butir": {"SEH-01": "Ketersediaan ruang kesehatan/klinik kampus beserta perlengkapan Pertolongan Pertama Pada Kecelakaan (P3K) yang memadai.", "SEH-02": "Ketersediaan obat-obatan dasar dan alat kesehatan standar yang mudah diakses saat mahasiswa mengalami gangguan kesehatan di kampus.", "SEH-03": "Kecepatan tanggap petugas/unit terkait dalam memberikan pertolongan pertama atau rujukan medis saat terjadi kondisi darurat.", "SEH-04": "Kebersihan, sanitasi toilet, ketersediaan air bersih, dan sirkulasi udara di lingkungan ruang kuliah serta fasilitas umum kampus.", "SEH-05": "Ketersediaan informasi dan kerja sama rujukan dengan fasilitas kesehatan (Puskesmas/RS) di wilayah Kota Pagar Alam.", "SEH-06": "Pelaksanaan kegiatan promotif/preventif kesehatan (seperti pemeriksaan kesehatan berkala, donor darah, atau edukasi gizi).", "SEH-07": "Penerapan standar keselamatan dan keamanan lingkungan kampus (jalur evakuasi, APAR, dan penerangan area kampus)."}}}

if 'peran' not in st.session_state:
    st.session_state['peran'] = 'MAHASISWA'
if 'akun_list' not in st.session_state:
    st.session_state['akun_list'] = [
        {'nama': 'Operator LPM UNILED', 'email': 'operator@uniled.ac.id', 'role': 'OPERATOR', 'pin': 'OPR2026'},
        {'nama': 'Admin Utama SPMI', 'email': 'admin@uniled.ac.id', 'role': 'ADMIN', 'pin': 'ADM2026'}
    ]
if 'periode_survei' not in st.session_state:
    st.session_state['periode_survei'] = {
        'nama': 'Evaluasi Layanan Kemahasiswaan TA 2026/2027',
        'mulai': date(2026, 1, 1),
        'selesai': date(2026, 12, 31),
        'status': 'DIBUKA',
        'pesan': 'Silakan isi instrumen evaluasi secara objektif demi peningkatan mutu layanan UNILED.'
    }

def muat_dataset():
    df = pd.read_csv(FILE_DATA)
    if 'Periode_Survei' not in df.columns:
        df['Periode_Survei'] = 'Evaluasi Layanan Kemahasiswaan TA 2026/2027'
    for kode, info in STRUKTUR_ASPEK.items():
        kol_p = [c for c in df.columns if any(f'[{kb}]' in c and '[A]' in c for kb in info['butir'])]
        kol_i = [c for c in df.columns if any(f'[{kb}]' in c and '[B]' in c for kb in info['butir'])]
        for c in kol_p + kol_i:
            df[c] = pd.to_numeric(df[c], errors='coerce')
        df[f'{kode}_Kepuasan'] = df[kol_p].mean(axis=1)
        df[f'{kode}_Kepentingan'] = df[kol_i].mean(axis=1)
    return df

def hitung_metrik_spmi(df):
    col_prodi = [c for c in df.columns if '[DEM-03]' in c][0]
    col_fak = [c for c in df.columns if '[DEM-02]' in c][0]
    col_glb1 = [c for c in df.columns if '[GLB-01]' in c][0]
    col_glb2 = [c for c in df.columns if '[GLB-02]' in c][0]
    rows_u = []
    for k, info in STRUKTUR_ASPEK.items():
        mp = float(df[f'{k}_Kepuasan'].mean())
        mi = float(df[f'{k}_Kepentingan'].mean())
        rows_u.append({'Kode': k, 'Aspek': info['nama'], 'Singkat': info['singkat'], 'Kepuasan': round(mp, 3), 'Kepentingan': round(mi, 3), 'GAP': round(mp - mi, 3)})
    df_u = pd.DataFrame(rows_u)
    cut_p, cut_i = float(df_u['Kepuasan'].mean()), float(df_u['Kepentingan'].mean())
    ws = ((df_u['Kepentingan'] / df_u['Kepentingan'].sum()) * df_u['Kepuasan']).sum()
    csi = round((ws / 5.0) * 100.0, 2)
    rows_p = []
    for p in DAFTAR_PRODI:
        sub = df[df[col_prodi] == p]
        rec = {'Program Studi': p, 'Fakultas': 'FEB' if '(FEB)' in p else 'FST', 'N': len(sub)}
        for k in STRUKTUR_ASPEK:
            rec[k] = round(float(sub[f'{k}_Kepuasan'].mean()), 2) if len(sub) > 0 else 0.0
        rec['CSI (%)'] = round((np.mean([rec[k] for k in STRUKTUR_ASPEK]) / 5.0) * 100.0, 2) if len(sub) > 0 else 0.0
        rows_p.append(rec)
    df_p = pd.DataFrame(rows_p)
    mean_glb1 = float(pd.to_numeric(df[col_glb1], errors='coerce').mean())
    s_glb2 = pd.to_numeric(df[col_glb2], errors='coerce')
    nps = round(((s_glb2 == 5).sum() - (s_glb2 <= 3).sum()) / max(1, len(df)) * 100.0, 2)
    return df_u, df_p, csi, cut_p, cut_i, mean_glb1, nps, col_prodi, col_fak

df_semua_periode = muat_dataset()
daftar_periode_unik = sorted(df_semua_periode['Periode_Survei'].dropna().unique().tolist())
if st.session_state['periode_survei']['nama'] not in daftar_periode_unik:
    daftar_periode_unik.insert(0, st.session_state['periode_survei']['nama'])

with st.sidebar:
    st.markdown("### 🏛️ SPMI UNILED Pagar Alam")
    st.caption("FM-SPMI-UNILED-03.04-REV02")
    st.markdown("#### 🔑 Kunci Periode Aktif (Semua Menu)")
    kunci_periode_pilih = st.selectbox(
        "Filter Kunci Periode:",
        daftar_periode_unik + ["Semua Periode (Gabungan)"],
        index=daftar_periode_unik.index(st.session_state['periode_survei']['nama'])
    )
    st.divider()
    st.info(f"Peran Aktif: **{st.session_state['peran']}**")
    if st.button("🎓 Mode Mahasiswa (3 Menu)", use_container_width=True):
        st.session_state['peran'] = 'MAHASISWA'
        st.rerun()
    with st.expander("🔐 Login Operator / Admin"):
        role_in = st.selectbox("Peran", ["OPERATOR", "ADMIN"])
        email_in = st.text_input("Email (@uniled.ac.id)")
        pin_in = st.text_input("PIN Akses", type="password")
        if st.button("Masuk Sistem", use_container_width=True):
            valid_acc = [a for a in st.session_state['akun_list'] if a['email'].lower() == email_in.strip().lower() and a['pin'] == pin_in.strip() and (a['role'] == role_in or a['role'] == 'ADMIN')]
            if valid_acc:
                st.session_state['peran'] = role_in
                st.rerun()
            else:
                st.error("Email atau PIN tidak valid.")

per = st.session_state['periode_survei']
hari_ini = datetime.now().date()
is_periode_aktif = (per['status'] == 'DIBUKA' and per['mulai'] <= hari_ini <= per['selesai'])

df_valid = df_semua_periode.copy() if kunci_periode_pilih == "Semua Periode (Gabungan)" else df_semua_periode[df_semua_periode['Periode_Survei'] == kunci_periode_pilih].copy()
if len(df_valid) > 0:
    df_univ, df_prodi, CSI_UNIV, CUT_P, CUT_I, MEAN_GLB1, SKOR_NPS, COL_PRODI, COL_FAK = hitung_metrik_spmi(df_valid)
else:
    df_univ, df_prodi, CSI_UNIV, CUT_P, CUT_I, MEAN_GLB1, SKOR_NPS, COL_PRODI, COL_FAK = hitung_metrik_spmi(df_semua_periode)
    CSI_UNIV, MEAN_GLB1, SKOR_NPS = 0.0, 0.0, 0.0

st.title("Sistem Analisis Kepuasan & Kepentingan Layanan Kemahasiswaan")
st.markdown("**Universitas Lembah Dempo (UNILED)** — Lembaga Penjaminan Mutu (LPM)")

if is_periode_aktif:
    st.success(f"🟢 **KUNCI PERIODE AKTIF:** {per['nama']} ({per['mulai']} s.d. {per['selesai']}) | **Kunci Data Menu:** `{kunci_periode_pilih}` ({len(df_valid)} Responden)")
else:
    st.error(f"🔴 **PERIODE PENGISIAN DITUTUP:** {per['nama']} ({per['mulai']} s.d. {per['selesai']}) | **Kunci Data Menu:** `{kunci_periode_pilih}` ({len(df_valid)} Responden)")

peran = st.session_state['peran']
if peran == 'MAHASISWA':
    opsi_menu = ["📝 1. Formulir Kuesioner Mahasiswa (49 Indikator)", "📊 2. Dashboard Rincian Data & Visualisasi", "ℹ️ 3. Panduan Standar Mutu Layanan"]
elif peran == 'OPERATOR':
    opsi_menu = ["📝 1. Formulir Kuesioner Mahasiswa (49 Indikator)", "📊 2. Dashboard Tingkat Prodi & Universitas", "🗂️ 3. Dashboard Rincian Data & Visualisasi", "🔍 4. Bedah 49 Indikator & Aspirasi", "🧠 5. Analisis Kuesioner Mendalam"]
else:
    opsi_menu = ["📝 1. Formulir Kuesioner Mahasiswa (49 Indikator)", "📊 2. Dashboard Tingkat Prodi & Universitas", "🗂️ 3. Dashboard Rincian Data & Visualisasi", "🔍 4. Bedah 49 Indikator & Aspirasi", "🧠 5. Analisis Kuesioner Mendalam", "📑 6. Laporan Resmi Kemahasiswaan (Rektorat)", "👥 7. Tambah Admin, Operator & Periode"]

menu_pilih = st.radio("Navigasi Utama:", opsi_menu, horizontal=True)
st.divider()

if "1. Formulir" in menu_pilih:
    if not is_periode_aktif and peran == 'MAHASISWA':
        st.warning(f"Pengisian kuesioner untuk periode **{per['nama']}** sedang ditutup. {per['pesan']}")
    else:
        with st.form("form_mhs_st"):
            st.subheader(f"📝 Formulir Kuesioner Mahasiswa — Kunci Periode: {per['nama']}")
            c1, c2, c3 = st.columns(3)
            npm = c1.text_input("[DEM-01] NPM (8-12 digit) *")
            prodi = c2.selectbox("[DEM-03] Program Studi *", ["-- Wajib Dipilih --"] + DAFTAR_PRODI)
            semester = c3.selectbox("[DEM-04] Semester *", ["-- Wajib Dipilih --", "Semester 1 - 2", "Semester 3 - 4", "Semester 5 - 6", "Semester 7 - 8", "Semester > 8 / Pascasarjana"])
            c4, c5 = st.columns(2)
            ormawa = c4.selectbox("[DEM-05] Keaktifan Ormawa *", ["-- Wajib Dipilih --", "Pengurus Inti / Anggota Aktif Ormawa", "Pernah Mengikuti Kegiatan Ormawa (Peserta)", "Belum Pernah Terlibat dalam Ormawa"])
            beasiswa = c5.selectbox("[DEM-06] Status Beasiswa *", ["-- Wajib Dipilih --", "Penerima KIP-Kuliah", "Penerima Beasiswa Yayasan / Prestasi UNILED", "Penerima Beasiswa Pemerintah Daerah / Swasta / Lainnya", "Bukan Penerima Beasiswa (Mandiri)"])

            jawaban_p, jawaban_i = {}, {}
            for k, info in STRUKTUR_ASPEK.items():
                with st.expander(f"{k} — {info['nama']} (7 Indikator Wajib Diisi)", expanded=(k == 'X1')):
                    for kb, tb in info['butir'].items():
                        col_a, col_b, col_c = st.columns([3, 1.3, 1.3])
                        col_a.markdown(f"**[{kb}]** {tb}")
                        jawaban_p[kb] = col_b.selectbox(f"Puas {kb}", ["-- Wajib --", "1", "2", "3", "4", "5", "N/A"], key=f"p_{kb}")
                        jawaban_i[kb] = col_c.selectbox(f"Penting {kb}", ["-- Wajib --", "1", "2", "3", "4", "5"], key=f"i_{kb}")
                    if k == 'X3':
                        chk1 = st.selectbox("[CHK-01] Validasi Perhatian: Pilih angka 4 *", ["-- Wajib --", "1", "2", "3", "4", "5"])
                    if k == 'X6':
                        chk2 = st.selectbox("[CHK-02] Validasi Perhatian: Pilih angka 2 *", ["-- Wajib --", "1", "2", "3", "4", "5"])

            g1, g2 = st.columns(2)
            glb1 = g1.selectbox("[GLB-01] Kepuasan Global (1-5) *", ["-- Wajib --", "1", "2", "3", "4", "5"])
            glb2 = g2.selectbox("[GLB-02] Rekomendasi Kampus (1-5) *", ["-- Wajib --", "1", "2", "3", "4", "5"])
            kua1 = st.text_area("[KUA-01] Aspek Layanan Paling Memuaskan *")
            kua2 = st.text_area("[KUA-02] Saran Perbaikan Utama *")

            if st.form_submit_button("🚀 Kirim Kuesioner Sekarang"):
                belum = (not npm.strip() or prodi == "-- Wajib Dipilih --" or semester == "-- Wajib Dipilih --" or ormawa == "-- Wajib Dipilih --" or beasiswa == "-- Wajib Dipilih --" or "-- Wajib --" in [glb1, glb2, chk1, chk2] or not kua1.strip() or not kua2.strip() or any(v == "-- Wajib --" for v in jawaban_p.values()) or any(v == "-- Wajib --" for v in jawaban_i.values()))
                if belum:
                    st.error("❌ Seluruh kolom dan 49 indikator wajib diisi sebelum dikirimkan!")
                elif chk1 != "4" or chk2 != "2":
                    st.warning("⚠️ Gagal validasi perhatian (Attention Check). Respons ditolak oleh filter Data Hygiene.")
                else:
                    baris_baru = {col: np.nan for col in df_semua_periode.columns}
                    baris_baru['Timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    baris_baru['Periode_Survei'] = per['nama']
                    for col in df_semua_periode.columns:
                        if '[DEM-01]' in col: baris_baru[col] = str(npm.strip())
                        elif '[DEM-02]' in col: baris_baru[col] = 'Fakultas Ekonomi dan Bisnis (FEB)' if '(FEB)' in prodi else 'Fakultas Sains dan Teknologi (FST)'
                        elif '[DEM-03]' in col: baris_baru[col] = prodi
                        elif '[DEM-04]' in col: baris_baru[col] = semester
                        elif '[DEM-05]' in col: baris_baru[col] = ormawa
                        elif '[DEM-06]' in col: baris_baru[col] = beasiswa
                        elif '[GLB-01]' in col: baris_baru[col] = float(glb1)
                        elif '[GLB-02]' in col: baris_baru[col] = float(glb2)
                        elif '[KUA-01]' in col: baris_baru[col] = kua1.strip()
                        elif '[KUA-02]' in col: baris_baru[col] = kua2.strip()
                        elif '[CHK-01]' in col: baris_baru[col] = 4.0
                        elif '[CHK-02]' in col: baris_baru[col] = 2.0
                        else:
                            for kb in jawaban_p:
                                if f'[{kb}]' in col and '[A]' in col:
                                    baris_baru[col] = np.nan if jawaban_p[kb] == "N/A" else float(jawaban_p[kb])
                                elif f'[{kb}]' in col and '[B]' in col:
                                    baris_baru[col] = float(jawaban_i[kb])
                    df_update = pd.concat([df_semua_periode, pd.DataFrame([baris_baru])], ignore_index=True)
                    df_update.to_csv(FILE_DATA, index=False, encoding='utf-8-sig')
                    st.success(f"✅ Jawaban tersimpan permanen pada kunci periode [{per['nama']}]!")
                    st.rerun()

elif "Rincian Data" in menu_pilih:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Customer Satisfaction Index", f"{CSI_UNIV}%")
    m2.metric("Responden Valid", f"{len(df_valid)} Mhs")
    m3.metric("Kepuasan Global [GLB-01]", f"{MEAN_GLB1:.2f} / 5.00")
    m4.metric("Net Promoter Score", f"+{SKOR_NPS}%")
    c1, c2 = st.columns(2)
    fig_bar = px.bar(df_univ, x='Kode', y=['Kepuasan', 'Kepentingan'], barmode='group', title="Perbandingan Kepuasan vs Kepentingan")
    c1.plotly_chart(fig_bar, use_container_width=True)
    fig_gap = px.bar(df_univ, x='GAP', y='Singkat', orientation='h', color='GAP', title="Analisis Kesenjangan Mutu (GAP)")
    c2.plotly_chart(fig_gap, use_container_width=True)

elif "Tingkat Prodi" in menu_pilih:
    st.subheader(f"📊 Rekapitulasi Program Studi — Kunci Periode: {kunci_periode_pilih}")
    st.dataframe(df_prodi, use_container_width=True)
    fig_p = px.bar(df_prodi, x='CSI (%)', y='Program Studi', color='Fakultas', orientation='h', title="Peringkat CSI Program Studi")
    st.plotly_chart(fig_p, use_container_width=True)

elif "Bedah 49" in menu_pilih:
    st.subheader("🔍 Bedah 49 Indikator & Umpan Balik Kualitatif")
    st.dataframe(df_valid[[COL_PRODI, '[KUA-01] Aspek Layanan Paling Memuaskan', '[KUA-02] Aspek Layanan Paling Mendesak Diperbaiki']].head(25), use_container_width=True)

elif "Analisis Kuesioner" in menu_pilih:
    st.subheader("🧠 Diagram Kartesius Importance-Performance Analysis (IPA)")
    fig_ipa = px.scatter(df_univ, x='Kepuasan', y='Kepentingan', text='Kode', size='Kepentingan', title="Diagram Kartesius IPA UNILED")
    fig_ipa.add_vline(x=CUT_P, line_dash="dash", line_color="red")
    fig_ipa.add_hline(y=CUT_I, line_dash="dash", line_color="red")
    st.plotly_chart(fig_ipa, use_container_width=True)

elif "Laporan Resmi" in menu_pilih:
    jenjang = st.selectbox("Pilih Jenjang Laporan Resmi Rektorat:", ["1. Tingkat Universitas", "2. Tingkat Fakultas (FEB & FST)", "3. Tingkat Program Studi (6 Prodi)"])
    st.markdown(f"### LAPORAN RESMI SPMI UNILED — {jenjang} (Kunci Periode: {kunci_periode_pilih})")
    st.write(f"Total Sampel Valid: **{len(df_valid)} Mahasiswa** | Capaian CSI: **{CSI_UNIV}%** | Kepuasan Global: **{MEAN_GLB1:.2f}/5.00**")
    st.dataframe(df_prodi if "Program Studi" in jenjang else df_univ, use_container_width=True)

elif "Tambah Admin" in menu_pilih:
    st.subheader("🔑 Pengaturan Periode Pengisian Kuesioner (Terintegrasi Semua Menu)")
    with st.form("form_periode_st"):
        p_nama = st.text_input("Nama Periode / Tahun Akademik", value=per['nama'])
        c1, c2, c3 = st.columns(3)
        p_mulai = c1.date_input("Tanggal Mulai", value=per['mulai'])
        p_selesai = c2.date_input("Tanggal Selesai", value=per['selesai'])
        p_status = c3.selectbox("Status Akses", ["DIBUKA", "DITUTUP"], index=0 if per['status'] == 'DIBUKA' else 1)
        p_pesan = st.text_input("Pesan Pengumuman Resmi", value=per['pesan'])
        if st.form_submit_button("💾 Simpan & Aktifkan Periode"):
            st.session_state['periode_survei'] = {'nama': p_nama, 'mulai': p_mulai, 'selesai': p_selesai, 'status': p_status, 'pesan': p_pesan}
            st.success("Pengaturan periode diperbarui ke seluruh menu!")
            st.rerun()

    st.subheader("📋 Manajemen Data Responden (Cari, Filter, Edit & Hapus)")
    cari_npm = st.text_input("Cari NPM Responden:")
    df_tampil = df_valid[df_valid['[DEM-01] Nomor Pokok Mahasiswa (NPM)'].astype(str).str.contains(cari_npm)] if cari_npm else df_valid
    st.dataframe(df_tampil[['Periode_Survei', '[DEM-01] Nomor Pokok Mahasiswa (NPM)', COL_PRODI, '[GLB-01] Kepuasan Global Layanan Kemahasiswaan']], use_container_width=True)
else:
    for k, info in STRUKTUR_ASPEK.items():
        with st.expander(f"{k} — {info['nama']}"):
            for kb, tb in info['butir'].items():
                st.write(f"**[{kb}]** {tb}")
