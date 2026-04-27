import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import logging
logging.getLogger('tensorflow').setLevel(logging.ERROR)

import tkinter as tk
from tkinter import filedialog, messagebox
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import re
from tensorflow.keras.models import load_model

from src.data_handler import load_and_clean_data
from src.preprocessing import prepare_data_lstm

print("=== PROGRAM EVALUASI JURNAL (VERSI DIFFERENCING) ===")

root = tk.Tk()
root.withdraw()
messagebox.showinfo("Langkah 1", "Pilih file DATASET Excel.")
file_dataset = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx *.xls")])
if not file_dataset: exit()

messagebox.showinfo("Langkah 2", "Pilih file MODEL (.keras) dari folder saved_models_diff.")
file_model = filedialog.askopenfilename(filetypes=[("Keras Model", "*.keras"), ("H5 Model", "*.h5")])
if not file_model: exit()

nama_file_model = os.path.basename(file_model)
cocok = re.search(r'ws(\d+)', nama_file_model)
window_size = int(cocok.group(1)) if cocok else int(input("Masukkan Window Size manual: "))

df_final = load_and_clean_data(file_dataset)
X_train, Y_train, Base_train, X_test, Y_test, Base_test, X_val, Y_val, Base_val, scaler = prepare_data_lstm(df_final, window_size)

total_data = len(X_train) + len(X_val) + len(X_test)
train_size = len(X_train)
val_size = len(X_val)

tanggal_val = df_final.index[window_size + train_size : window_size + train_size + val_size]
tanggal_test = df_final.index[window_size + train_size + val_size :]

print("\nMemuat model dan melakukan prediksi...")
model = load_model(file_model)

# --- INVERSE DIFFERENCING ---
pred_test_diff_scaled = model.predict(X_test, verbose=0)
pred_val_diff_scaled = model.predict(X_val, verbose=0)

# 1. Kembalikan ke Selisih Rupiah
pred_test_diff_rp = scaler.inverse_transform(pred_test_diff_scaled)
aktual_test_diff_rp = scaler.inverse_transform(Y_test.reshape(-1, 1))

pred_val_diff_rp = scaler.inverse_transform(pred_val_diff_scaled)
aktual_val_diff_rp = scaler.inverse_transform(Y_val.reshape(-1, 1))

# 2. Harga Mutlak = Base (H-1) + Selisih
pred_test_rp = Base_test.reshape(-1, 1) + pred_test_diff_rp
aktual_test_rp = Base_test.reshape(-1, 1) + aktual_test_diff_rp

pred_val_rp = Base_val.reshape(-1, 1) + pred_val_diff_rp
aktual_val_rp = Base_val.reshape(-1, 1) + aktual_val_diff_rp

# --- 6 MATRIKS JURNAL ---
def hitung_metrik(aktual, prediksi):
    aktual = np.array(aktual).flatten()
    prediksi = np.array(prediksi).flatten()
    
    rmse = np.sqrt(mean_squared_error(aktual, prediksi))
    mae = mean_absolute_error(aktual, prediksi)
    mape = np.mean(np.abs((aktual - prediksi) / aktual)) * 100
    r2 = r2_score(aktual, prediksi)
    
    arah_asli = np.sign(aktual[1:] - aktual[:-1])
    arah_prediksi = np.sign(prediksi[1:] - aktual[:-1])
    mda = np.mean(arah_asli == arah_prediksi) * 100
    
    num = np.sum(np.square((prediksi[1:] - aktual[1:]) / aktual[:-1]))
    den = np.sum(np.square((aktual[1:] - aktual[:-1]) / aktual[:-1]))
    u2 = np.sqrt(num / den) if den != 0 else 0
    
    return rmse, mae, mape, r2, mda, u2

rmse_test, mae_test, mape_test, r2_test, mda_test, u2_test = hitung_metrik(aktual_test_rp, pred_test_rp)
rmse_val, mae_val, mape_val, r2_val, mda_val, u2_val = hitung_metrik(aktual_val_rp, pred_val_rp)

# =========================================================================
# --- VISUALISASI GRAFIK 1: PERBANDINGAN GARIS (PREDIKSI VS AKTUAL) ---
# =========================================================================
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 13))
fig.suptitle(f'Evaluasi Model Jurnal (Teknik Differencing)\nModel: {nama_file_model}', fontsize=16, fontweight='bold')

ax1.plot(tanggal_test, aktual_test_rp, color='blue', label='Harga Aktual')
ax1.plot(tanggal_test, pred_test_rp, color='red', linestyle='dashed', label='Prediksi LSTM (Differencing)')
ax1.set_title('Evaluasi Data Uji (20% Bagian Akhir Dataset)', fontsize=12)
ax1.set_ylabel('Harga (Rp/Kg)', fontsize=11)
ax1.legend(loc='upper right')
ax1.grid(True, linestyle='--', alpha=0.7)

ax2.plot(tanggal_val, aktual_val_rp, color='blue', label='Harga Aktual')
ax2.plot(tanggal_val, pred_val_rp, color='green', linestyle='dashed', label='Prediksi LSTM (Differencing)')
ax2.set_title('Evaluasi Data Validasi (10% Bagian Tengah Dataset)', fontsize=12)
ax2.set_xlabel('Tanggal', fontsize=11)
ax2.set_ylabel('Harga (Rp/Kg)', fontsize=11)
ax2.legend(loc='upper right')
ax2.grid(True, linestyle='--', alpha=0.7)

fig.subplots_adjust(bottom=0.28, hspace=0.3)
teks_laporan = (
    f"--- KESIMPULAN HASIL EVALUASI KOMPREHENSIF ---\n"
    f"Metode: First-Order Differencing | Window Size = {window_size} Hari\n\n"
    f"[EVALUASI DATA UJI - 20%]\n"
    f"RMSE: Rp {rmse_test:,.2f}   |   MAE: Rp {mae_test:,.2f}   |   MAPE: {mape_test:.2f}%\n"
    f"R-Squared: {r2_test:.4f}   |   MDA (Arah): {mda_test:.2f}%   |   Theil's U2: {u2_test:.4f}\n\n"
    f"[EVALUASI DATA VALIDASI - 10%]\n"
    f"RMSE: Rp {rmse_val:,.2f}   |   MAE: Rp {mae_val:,.2f}   |   MAPE: {mape_val:.2f}%\n"
    f"R-Squared: {r2_val:.4f}   |   MDA (Arah): {mda_val:.2f}%   |   Theil's U2: {u2_val:.4f}"
)

fig.text(0.5, 0.06, teks_laporan, ha='center', va='center', fontsize=11, linespacing=1.5,
         bbox=dict(facecolor='#e9f5ff', alpha=0.9, edgecolor='#007bff', boxstyle='round,pad=1'))

# =========================================================================
# --- VISUALISASI GRAFIK 2: DIAGNOSTIK R2, MDA, THEIL'S U2 ---
# =========================================================================
fig2 = plt.figure(figsize=(16, 5))
fig2.suptitle(f'Diagnostic Plots: R-Squared, MDA, dan Theil\'s U2 (Data Uji 20%)\nModel: {nama_file_model}', fontsize=14, fontweight='bold')

# 1. Scatter Plot R-Squared
ax_r2 = fig2.add_subplot(1, 3, 1)
ax_r2.scatter(aktual_test_rp.flatten(), pred_test_rp.flatten(), alpha=0.6, color='dodgerblue', edgecolor='k')

min_val = min(np.min(aktual_test_rp), np.min(pred_test_rp))
max_val = max(np.max(aktual_test_rp), np.max(pred_test_rp))
ax_r2.plot([min_val, max_val], [min_val, max_val], color='red', linestyle='dashed', linewidth=2, label='Garis Sempurna (y=x)')

ax_r2.set_title(f'Scatter Plot (R-Squared: {r2_test:.4f})', fontsize=12)
ax_r2.set_xlabel('Harga Aktual (Rp)', fontsize=11)
ax_r2.set_ylabel('Harga Prediksi LSTM (Rp)', fontsize=11)
ax_r2.legend()
ax_r2.grid(True, linestyle='--', alpha=0.5)

# 2. Bar Chart MDA
ax_mda = fig2.add_subplot(1, 3, 2)
arah_asli = np.sign(aktual_test_rp[1:] - aktual_test_rp[:-1])
arah_prediksi = np.sign(pred_test_rp[1:] - aktual_test_rp[:-1])

benar = np.sum(arah_asli == arah_prediksi)
salah = len(arah_asli) - benar

bar_mda = ax_mda.bar(['Tebak Arah Benar', 'Tebak Arah Salah'], [benar, salah], color=['#28a745', '#dc3545'], alpha=0.8)
ax_mda.set_title(f'Akurasi Arah Momentum (MDA: {mda_test:.2f}%)', fontsize=12)
ax_mda.set_ylabel('Jumlah Hari', fontsize=11)

for p in bar_mda:
    tinggi = p.get_height()
    ax_mda.text(p.get_x() + p.get_width()/2., tinggi + 0.5, f'{int(tinggi)} Hari', ha='center', va='bottom', fontweight='bold')

# 3. Bar Chart Theil's U2
ax_u2 = fig2.add_subplot(1, 3, 3)
num = np.sum(np.square((pred_test_rp[1:] - aktual_test_rp[1:]) / aktual_test_rp[:-1]))
den = np.sum(np.square((aktual_test_rp[1:] - aktual_test_rp[:-1]) / aktual_test_rp[:-1]))

bar_u2 = ax_u2.bar(['Error LSTM', 'Error Model Naïve\n(Tebak Harga Kemarin)'], [num, den], color=['#007bff', '#fd7e14'], alpha=0.8)
ax_u2.set_title(f'Theil\'s U2 Statistic: {u2_test:.4f}', fontsize=12)
ax_u2.set_ylabel('Total Skor Error', fontsize=11)

for p in bar_u2:
    tinggi = p.get_height()
    ax_u2.text(p.get_x() + p.get_width()/2., tinggi, f'{tinggi:.4f}', ha='center', va='bottom', fontweight='bold')

plt.tight_layout()
fig2.subplots_adjust(top=0.85)

print("\nBerhasil! Menampilkan 2 Jendela Grafik... (Tutup jendela grafik untuk menghentikan program)")
plt.show()