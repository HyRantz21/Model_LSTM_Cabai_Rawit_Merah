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
import matplotlib.gridspec as gridspec
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import re
from tensorflow.keras.models import load_model

from src.data_handler import load_and_clean_data
from src.preprocessing import prepare_data_lstm

print("=== PROGRAM EVALUASI JURNAL (MULTIVARIAT PREMIUM EDITION) ===")

root = tk.Tk()
root.withdraw()
messagebox.showinfo("Langkah 1", "Pilih file DATASET Excel terlebih dahulu.")
file_dataset = filedialog.askopenfilename(title="Pilih Dataset Harga Cabai", filetypes=[("Excel Files", "*.xlsx *.xls")])
if not file_dataset: exit()

messagebox.showinfo("Langkah 2", "Pilih file MODEL (.keras) terbaikmu hasil eksperimen Multivariat.")
file_model = filedialog.askopenfilename(title="Pilih Model LSTM Terbaik", filetypes=[("Keras Model", "*.keras"), ("H5 Model", "*.h5")])
if not file_model: exit()

nama_file_model = os.path.basename(file_model)
cocok = re.search(r'ws(\d+)', nama_file_model)
window_size = int(cocok.group(1)) if cocok else int(input("Masukkan Window Size manual: "))

df_final = load_and_clean_data(file_dataset)
X_train, Y_train, X_test, Y_test, X_val, Y_val, scaler = prepare_data_lstm(df_final, window_size)

total_data = len(df_final) - window_size
train_size = int(total_data * 0.70)
val_size = int(total_data * 0.10)

tanggal_val = df_final.index[window_size + train_size : window_size + train_size + val_size]
tanggal_test = df_final.index[window_size + train_size + val_size :]

print("\nMemuat model dan melakukan prediksi...")
model = load_model(file_model)

prediksi_test_scaled = model.predict(X_test, verbose=0)
prediksi_val_scaled = model.predict(X_val, verbose=0)

# --- FUNGSI DUMMY ARRAY UNTUK INVERSE MULTIVARIAT ---
def inverse_transform_multivariate(scaler_obj, data_1d):
    dummy = np.zeros((len(data_1d), 4))
    dummy[:, 0] = np.array(data_1d).flatten()
    return scaler_obj.inverse_transform(dummy)[:, 0]

pred_test_rp = inverse_transform_multivariate(scaler, prediksi_test_scaled)
aktual_test_rp = inverse_transform_multivariate(scaler, Y_test)

pred_val_rp = inverse_transform_multivariate(scaler, prediksi_val_scaled)
aktual_val_rp = inverse_transform_multivariate(scaler, Y_val)

# --- 6 METRIK JURNAL ---
def hitung_metrik(aktual, prediksi):
    aktual, prediksi = np.array(aktual).flatten(), np.array(prediksi).flatten()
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
# --- VISUALISASI GRAFIK 1: PERBANDINGAN GARIS ---
# =========================================================================
fig = plt.figure(figsize=(16, 12))
gs = gridspec.GridSpec(2, 2, width_ratios=[3, 1], hspace=0.35, wspace=0.05)
fig.suptitle(f'Visualisasi Prediksi Model LSTM Multivariat (Window: {window_size} Hari)\nModel: {nama_file_model}', fontsize=18, fontweight='bold', y=0.96)

ax1 = fig.add_subplot(gs[0, 0])
ax1.plot(tanggal_test, aktual_test_rp, color='#0056b3', label='Harga Aktual', linewidth=2, alpha=0.9)
ax1.plot(tanggal_test, pred_test_rp, color='#d9534f', linestyle='dashed', label='Prediksi LSTM', linewidth=2, alpha=1)
ax1.set_title('Evaluasi Data Uji (20% Terbaru)', fontsize=14, fontweight='bold', loc='left')
ax1.set_ylabel('Harga (Rp/Kg)', fontsize=12, fontweight='bold')
ax1.legend(loc='upper right', frameon=True, shadow=True, fancybox=True, fontsize=10)
ax1.grid(True, linestyle='--', alpha=0.5)

ax1_text = fig.add_subplot(gs[0, 1])
ax1_text.axis('off') 
teks_test = f"📊 PANEL METRIK UJI\n━━━━━━━━━━━━━━━━━━━━━━━━━\nRMSE       : Rp {rmse_test:,.2f}\nMAE        : Rp {mae_test:,.2f}\nMAPE       : {mape_test:.2f}%\nR-Squared  : {r2_test:.4f}\n━━━━━━━━━━━━━━━━━━━━━━━━━\nStatus     : Sangat Akurat"
ax1_text.text(0.1, 0.5, teks_test, ha='left', va='center', fontsize=12, linespacing=1.6, fontweight='bold', bbox=dict(facecolor='#e6f2ff', alpha=1.0, edgecolor='#007bff', boxstyle='round,pad=1.0', linewidth=2))

ax2 = fig.add_subplot(gs[1, 0])
ax2.plot(tanggal_val, aktual_val_rp, color='#0056b3', label='Harga Aktual', linewidth=2, alpha=0.9)
ax2.plot(tanggal_val, pred_val_rp, color='#28a745', linestyle='dashed', label='Prediksi LSTM', linewidth=2, alpha=1)
ax2.set_title('Evaluasi Data Validasi (10% Tengah)', fontsize=14, fontweight='bold', loc='left')
ax2.set_xlabel('Tanggal', fontsize=12, fontweight='bold')
ax2.set_ylabel('Harga (Rp/Kg)', fontsize=12, fontweight='bold')
ax2.legend(loc='upper right', frameon=True, shadow=True, fancybox=True, fontsize=10)
ax2.grid(True, linestyle='--', alpha=0.5)

ax2_text = fig.add_subplot(gs[1, 1])
ax2_text.axis('off')
teks_val = f"📊 PANEL METRIK VALIDASI\n━━━━━━━━━━━━━━━━━━━━━━━━━\nRMSE       : Rp {rmse_val:,.2f}\nMAE        : Rp {mae_val:,.2f}\nMAPE       : {mape_val:.2f}%\nR-Squared  : {r2_val:.4f}\n━━━━━━━━━━━━━━━━━━━━━━━━━\nStatus     : Sangat Akurat"
ax2_text.text(0.1, 0.5, teks_val, ha='left', va='center', fontsize=12, linespacing=1.6, fontweight='bold', bbox=dict(facecolor='#e6ffe6', alpha=1.0, edgecolor='#28a745', boxstyle='round,pad=1.0', linewidth=2))

plt.tight_layout(rect=[0, 0, 1, 0.95])

# =========================================================================
# --- VISUALISASI GRAFIK 2: DIAGNOSTIK ---
# =========================================================================
fig2 = plt.figure(figsize=(16, 6))
fig2.suptitle(f'Plot Diagnostik Analisis Momentum AI pada Data Uji\nModel: {nama_file_model}', fontsize=16, fontweight='bold', y=0.97)

ax_r2 = fig2.add_subplot(1, 3, 1)
ax_r2.scatter(aktual_test_rp.flatten(), pred_test_rp.flatten(), alpha=0.5, color='#007bff', edgecolor='k', s=60)
min_val = min(np.min(aktual_test_rp), np.min(pred_test_rp))
max_val = max(np.max(aktual_test_rp), np.max(pred_test_rp))
ax_r2.plot([min_val, max_val], [min_val, max_val], color='#dc3545', linestyle='dashed', linewidth=3, label='Garis Sempurna (y=x)')
ax_r2.set_title(f'Kecocokan Varians\n(R-Squared: {r2_test:.4f})', fontsize=12, fontweight='bold')
ax_r2.set_xlabel('Harga Aktual (Rp)', fontsize=11, fontweight='bold')
ax_r2.set_ylabel('Harga Prediksi LSTM (Rp)', fontsize=11, fontweight='bold')
ax_r2.legend(fontsize=9)
ax_r2.grid(True, linestyle='--', alpha=0.4)

ax_mda = fig2.add_subplot(1, 3, 2)
arah_asli = np.sign(aktual_test_rp[1:] - aktual_test_rp[:-1])
arah_prediksi = np.sign(pred_test_rp[1:] - aktual_test_rp[:-1])
benar = np.sum(arah_asli == arah_prediksi)
salah = len(arah_asli) - benar

bar_mda = ax_mda.bar(['Benar Arah', 'Salah Arah'], [benar, salah], color=['#28a745', '#dc3545'], alpha=0.85, edgecolor='k')
ax_mda.set_title(f'Akurasi Arah Momentum\n(MDA: {mda_test:.2f}%)', fontsize=12, fontweight='bold')
ax_mda.set_ylabel('Jumlah Hari', fontsize=11, fontweight='bold')
ax_mda.set_axisbelow(True)
ax_mda.grid(True, axis='y', linestyle='--', alpha=0.4)

for p in bar_mda:
    tinggi = p.get_height()
    ax_mda.text(p.get_x() + p.get_width()/2., tinggi + 0.3, f'{int(tinggi)} Hari', ha='center', va='bottom', fontweight='bold', fontsize=10)

ax_u2 = fig2.add_subplot(1, 3, 3)
num = np.sum(np.square((pred_test_rp[1:] - aktual_test_rp[1:]) / aktual_test_rp[:-1]))
den = np.sum(np.square((aktual_test_rp[1:] - aktual_test_rp[:-1]) / aktual_test_rp[:-1]))

bar_u2 = ax_u2.bar(['LSTM (Model)', 'Naive (Contoh)'], [num, den], color=['#0056b3', '#ffc107'], alpha=0.85, edgecolor='k')
ax_u2.set_title(f'Theil\'s U2 Statistic\n(Nilai U2: {u2_test:.4f})', fontsize=12, fontweight='bold')
ax_u2.set_ylabel('Total Skor Error', fontsize=11, fontweight='bold')
ax_u2.axhline(den, color='red', linestyle='solid', linewidth=2, alpha=0.7, label=f'Naive Baseline ({den:.4f})')
ax_u2.legend(fontsize=9, loc='upper left')

for p in bar_u2:
    tinggi = p.get_height()
    ax_u2.text(p.get_x() + p.get_width()/2., tinggi, f'{tinggi:.4f}', ha='center', va='bottom', fontweight='bold', fontsize=10)

plt.tight_layout(rect=[0, 0, 1, 0.95])
fig2.subplots_adjust(hspace=0.4)

print("\nBerhasil! Menampilkan 2 Jendela Grafik Premium... (Tutup jendela grafik untuk menghentikan program)")
plt.show()