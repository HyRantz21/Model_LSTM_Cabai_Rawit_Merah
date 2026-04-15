# Blueprint: Pengembangan Aplikasi Prediksi Harga Cabai

## 1. Konteks Proyek & Aturan Dasar
- **Tujuan Utama:** Membangun antarmuka *Thin Client* untuk aplikasi prediksi harga pangan (Cabai Rawit Merah).
- **Status ML:** Model kecerdasan buatan (Stacked LSTM) sudah selesai dilatih dan dievaluasi (menggunakan proporsi pemisahan data 70:20:10). 
- **Aturan Ketat:** JANGAN mengubah, menghapus, atau memodifikasi file *training*, *preprocessing*, atau *data handler* Python yang sudah ada. Fokus murni pada pembuatan Backend API dan Frontend Mobile.

## 2. Aset yang Tersedia
- Direktori model: `saved_models/`
- File Model: `model_terbaik_ws7_n128_b16_mape3.12.keras`
- File Scaler: `scaler_cabai.pkl`

## 3. Tugas Fase 1: Backend API (Python / FastAPI)
1. Buat file `main_api.py` menggunakan kerangka kerja FastAPI.
2. Saat *startup*, muat model `.keras` dan *scaler* (`joblib`) ke dalam memori.
3. Buat *endpoint* `POST /api/predict` yang menerima payload JSON berupa tepat 7 harga harian berurutan (`Window Size = 7`).
4. Alur Logika *Endpoint*: 
   - Normalisasi *input* menggunakan *scaler*.
   - Ubah bentuk matriks menjadi `(1, 7, 1)` untuk LSTM.
   - Lakukan prediksi.
   - *Inverse-transform* hasil prediksi kembali ke wujud Rupiah murni.
   - Kembalikan respons JSON yang rapi berisi tebakan harga besok.

## 4. Tugas Fase 2: Frontend Mobile (Flutter)
1. Inisialisasi struktur proyek Flutter yang bersih.
2. **Wajib** menggunakan ekosistem **GetX** secara eksklusif untuk *State Management*, *Route Management*, dan *Dependency Injection*.
3. Buat antarmuka pengguna (UI) yang modern dan bersih untuk menginput 7 data harga historis.
4. Buat *GetX Controller* yang menangani:
   - Pengiriman *request* HTTP POST ke Backend API.
   - Manajemen *loading state* (indikator memuat).
   - Penanganan *error* jaringan.
   - Menampilkan hasil tebakan harga di layar dengan elegan.