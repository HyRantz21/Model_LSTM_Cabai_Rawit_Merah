# Blueprint: Aplikasi Prediksi Harga Cabai (Sinkronisasi Proposal)

## 1. Konteks & Batasan Masalah (Ref: Bab 1.3)
- [cite_start]**Tujuan:** Prediksi harga H+1 menggunakan LSTM[cite: 1, 12].
- [cite_start]**Sifat Input:** Volatile (sementara), tidak disimpan ke database utama untuk menjaga integritas data latih[cite: 1, 11].
- [cite_start]**Arsitektur:** Thin Client (Komputasi berat di server)[cite: 1, 40].

## 2. Fase 1: Backend API (Python/FastAPI)
- **Endpoint 1 (Dashboard):** `GET /api/prices/latest`
  - Mengambil 7 data historis terakhir dari database MySQL untuk visualisasi grafik.
- **Endpoint 2 (Prediksi):** `POST /api/predict/interactive`
  - [cite_start]**Input:** `{"harga_hari_ini": int}` (Ref: Use Case Spesifikasi Tabel 3.3).
  - **Logic:** 1. Ambil 6 harga terakhir dari database.
    2. Gabungkan (*append*) dengan `harga_hari_ini` dari user.
    3. Normalisasi & Sliding Window (Total 7 hari).
    4. Jalankan `model.predict()`.
  - **Output:** JSON berisi `predicted_price` dan `trend_label`.

## 3. Fase 2: Frontend Mobile (Flutter + GetX)
- **HomeView (Dashboard):**
  - Secara otomatis memanggil `GET /api/prices/latest`.
  - [cite_start]Menampilkan grafik `fl_chart` untuk tren historis[cite: 1, 32].
- **PredictionView (Formulir Prediksi):**
  - [cite_start]Menyediakan 1 `TextField` untuk input harga hari ini.
  - [cite_start]**Fitur Pre-filled:** Form otomatis terisi harga resmi jika admin sudah update (Ref: Alur Alternatif 3a)[cite: 1, 34].
  - [cite_start]**Validasi:** Mencegah input negatif atau non-numerik (Ref: TC-04, TC-05)[cite: 1, 46, 47].
- [cite_start]**State Management:** Menggunakan GetX untuk transisi antara status *Loading*, *Success*, dan *Error*[cite: 1, 46].

Visualisasi: Gunakan fl_chart untuk menampilkan tren 7 hari historis (garis solid) dan 1 hari prediksi (titik/garis berbeda).

Validasi Ketat (Ref: Tabel 3.6):

Jika input kosong: Tampilkan pesan error "masukan harga hari ini" (TC-07).

Jika input negatif: Cegah proses API dan tampilkan pesan "Harga tidak boleh negatif" (TC-05).