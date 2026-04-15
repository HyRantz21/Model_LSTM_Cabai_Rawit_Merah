import os
# Membungkam warning TensorFlow
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import logging
logging.getLogger('tensorflow').setLevel(logging.ERROR)

import tkinter as tk
from tkinter import filedialog, messagebox
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import mean_squared_error, r2_score
import re
from tensorflow.keras.models import load_model

# Memanggil fungsi dari "Dapur Bersih"
from src.data_handler import load_and_clean_data
from src.preprocessing import prepare_data_lstm

print("=== PROGRAM EVALUASI MODEL LSTM ===")

# 1. Buka Dialog Windows untuk DATASET
root = tk.Tk()
root.withdraw()
messagebox.showinfo("Langkah 1", "Pilih file DATASET Excel terlebih dahulu.")
file_dataset = filedialog.askopenfilename(
    title="Pilih Dataset Harga Cabai",
    filetypes=[("Excel Files", "*.xlsx *.xls")]
)
if not file_dataset: exit()

# 2. Buka Dialog Windows untuk MODEL
messagebox.showinfo("Langkah 2", "Sekarang, pilih file MODEL (.keras) terbaikmu.")
file_model = filedialog.askopenfilename(
    title="Pilih Model LSTM Terbaik",
    filetypes=[("Keras Model", "*.keras"), ("H5 Model", "*.h5")]
)
if not file_model: exit()

# 3. Deteksi Window Size Otomatis dari Nama File
nama_file_model = os.path.basename(file_model)
cocok = re.search(r'ws(\d+)', nama_file_model)
if cocok:
    window_size = int(cocok.group(1))
    print(f"\n[INFO] Terdeteksi Window Size = {window_size} dari nama model.")
else:
    window_size = int(input("Window Size tidak terdeteksi di nama file. Masukkan angka manual: "))

# 4. Siapkan Data (Panggil Dapur Bersih)
df_final = load_and_clean_data(file_dataset)
X_train, Y_train, X_test, Y_test, X_val, Y_val, scaler = prepare_data_lstm(df_final, window_size)

# Mengambil tanggal untuk sumbu X pada grafik
total_data = len(df_final) - window_size
train_size = int(total_data * 0.70)
val_size = int(total_data * 0.10)

# 1. Tanggal Validasi (10% Tengah)
tanggal_val = df_final.index[window_size + train_size : window_size + train_size + val_size]

# 2. Tanggal Uji (20% Terakhir/Terbaru)
tanggal_test = df_final.index[window_size + train_size + val_size :]

print(f"\n--- RINCIAN POTONGAN DATA ---")
print(f"Total Data (Setelah dipotong Window Size): {len(X_train) + len(X_test) + len(X_val)} baris")
print(f"1. Data Latih (70%)   : {len(X_train)} baris")
print(f"2. Data Uji (20%)     : {len(X_test)} baris")
print(f"3. Data Validasi (10%): {len(X_val)} baris")
print(f"-----------------------------\n")

# 5. Load Model & Prediksi
print("\nMemuat model dan melakukan prediksi...")
model = load_model(file_model)

prediksi_test_scaled = model.predict(X_test, verbose=0)
prediksi_val_scaled = model.predict(X_val, verbose=0)

# Denormalisasi (Kembalikan ke format Rupiah)
pred_test_rp = scaler.inverse_transform(prediksi_test_scaled)
aktual_test_rp = scaler.inverse_transform(Y_test.reshape(-1, 1))

pred_val_rp = scaler.inverse_transform(prediksi_val_scaled)
aktual_val_rp = scaler.inverse_transform(Y_val.reshape(-1, 1))

# 6. Hitung Metrik RMSE, MAPE, dan R-Squared
def hitung_metrik(aktual, prediksi):
    rmse = np.sqrt(mean_squared_error(aktual, prediksi))
    mape = np.mean(np.abs((aktual - prediksi) / aktual)) * 100
    r2 = r2_score(aktual, prediksi)
    return rmse, mape, r2

rmse_test, mape_test, r2_test = hitung_metrik(aktual_test_rp, pred_test_rp)
rmse_val, mape_val, r2_val = hitung_metrik(aktual_val_rp, pred_val_rp)

print("\n=================================================")
print("             LAPORAN EVALUASI MODEL")
print("=================================================")
print(f"Model yang diuji: {nama_file_model}")
print("\n2. DATA UJI (20% Terakhir/Timeline Terbaru):")
print(f"   - RMSE      : Rp {rmse_test:,.2f}")
print(f"   - MAPE      : {mape_test:.2f}%")
print(f"   - R-Squared : {r2_test:.4f}")

print("\n1. DATA VALIDASI (10% Tengah/Masa Transisi):")
print(f"   - RMSE      : Rp {rmse_val:,.2f}")
print(f"   - MAPE      : {mape_val:.2f}%")
print(f"   - R-Squared : {r2_val:.4f}")
print("=================================================\n")

# 7. Visualisasi Grafik Matplotlib untuk Kebutuhan Laporan
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 12))

# Memberikan Judul Utama untuk seluruh gambar
fig.suptitle(f'Laporan Evaluasi Model Prediksi Harga Cabai (Model: {nama_file_model})', 
             fontsize=16, fontweight='bold')

# --- Grafik 1: Data Uji ---
ax1.plot(tanggal_test, aktual_test_rp, color='blue', label='Harga Aktual')
ax1.plot(tanggal_test, pred_test_rp, color='red', linestyle='dashed', label='Prediksi LSTM')
ax1.set_title('Evaluasi Data Uji (20% Bagian Tengah Dataset)', fontsize=12)
ax1.set_ylabel('Harga (Rp/Kg)', fontsize=11)
ax1.legend(loc='upper right')
ax1.grid(True, linestyle='--', alpha=0.7)

# --- Grafik 2: Data Validasi ---
ax2.plot(tanggal_val, aktual_val_rp, color='blue', label='Harga Aktual')
ax2.plot(tanggal_val, pred_val_rp, color='green', linestyle='dashed', label='Prediksi LSTM')
ax2.set_title('Evaluasi Data Validasi (10% Data Terakhir/Terbaru)', fontsize=12)
ax2.set_xlabel('Tanggal', fontsize=11)
ax2.set_ylabel('Harga (Rp/Kg)', fontsize=11)
ax2.legend(loc='upper right')
ax2.grid(True, linestyle='--', alpha=0.7)

# --- MEMBUAT KOTAK TEKS LAPORAN (REPORT BOX) ---
fig.subplots_adjust(bottom=0.25, hspace=0.3)

teks_laporan = (
    f"--- KESIMPULAN HASIL EVALUASI ---\n"
    f"Parameter Model  : Window Size = {window_size} Hari\n\n"
    f"[DATA UJI - 20%]      ->   RMSE: Rp {rmse_test:,.2f}   |   MAPE: {mape_test:.2f}%   |   R-Squared: {r2_test:.4f}\n"
    f"[DATA VALIDASI - 10%] ->   RMSE: Rp {rmse_val:,.2f}   |   MAPE: {mape_val:.2f}%   |   R-Squared: {r2_val:.4f}"
)

fig.text(0.5, 0.05, teks_laporan, ha='center', va='center', fontsize=12,
         bbox=dict(facecolor='#f8f9fa', alpha=0.9, edgecolor='#ced4da', boxstyle='round,pad=1'))

print("Menampilkan laporan grafik... (Silakan save gambar ini untuk skripsimu!)")
plt.show()