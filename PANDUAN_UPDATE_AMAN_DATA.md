# Panduan Pembaruan Sistem di GitHub Tanpa Mengganggu Data Responden

Folder **`07_Update_Sistem_GitHub_Aman_Data`** (dan arsip **`UNILED_SPMI_Update_Kode_Saja.zip`**) dirancang khusus untuk memperbarui tampilan maupun logika aplikasi di GitHub **tanpa menyertakan file database `data_spmi_uniled.csv`**.

### Langkah Update Aman:
1. Buka repository GitHub aplikasi SPMI UNILED Anda.
2. Unggah/timpa **hanya file yang ada di dalam folder ini** (`app.py`, `requirements.txt`, `.streamlit/config.toml`, `.gitignore`).
3. **JANGAN menghapus atau menimpa file `data_spmi_uniled.csv`** yang sudah ada di repository GitHub Anda.
4. Streamlit Cloud akan otomatis memuat ulang kode terbaru sementara seluruh data responden yang sudah masuk tetap utuh 100%.
