# Panduan Update Sistem Tanpa Mengganggu Data yang Sudah Masuk

Folder **`07_Update_Sistem_Tanpa_Ganggu_Data`** (dan arsip **`07_Update_Sistem_Tanpa_Ganggu_Data.zip`**) dirancang khusus untuk memperbarui tampilan maupun logika aplikasi di GitHub **tanpa menyertakan file database `data_spmi_uniled.csv`**.

### Langkah Update Aman:
1. Buka repository GitHub aplikasi SPMI UNILED Anda.
2. Unggah/timpa **hanya file yang ada di dalam folder ini** (`app.py`, `requirements.txt`, `.streamlit/config.toml`, `.gitignore`).
3. **JANGAN menghapus atau menimpa file `data_spmi_uniled.csv`** yang sudah ada di repository GitHub Anda.
4. Streamlit Cloud akan otomatis memuat ulang kode terbaru sementara seluruh data responden yang sudah masuk tetap utuh 100%.
