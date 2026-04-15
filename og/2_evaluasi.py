import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import load_model
import matplotlib.pyplot as plt
from sklearn.metrics import mean_squared_error

print("=== TAHAP 3: EVALUASI KOMPREHENSIF (TEST & VALIDATION) ===")

# 1. Pra-pemrosesan Data
file_path = r'datasets\Tabel Harga Berdasarkan Daerah 2020-2025.xlsx'
df = pd.read_excel(file_path)
df_melted = df.melt(id_vars=['No', 'Komoditas (Rp)'], var_name='Tanggal', value_name='Harga')

df_melted['Tanggal'] = df_melted['Tanggal'].astype(str).str.replace(' ', '', regex=False)
df_melted['Tanggal'] = pd.to_datetime(df_melted['Tanggal'], format='%d/%m/%Y', errors='coerce')
df_melted['Harga'] = df_melted['Harga'].astype(str).str.replace(r'[^\d]', '', regex=True)
df_melted['Harga'] = pd.to_numeric(df_melted['Harga'].replace('', np.nan), errors='coerce')

df_melted = df_melted.dropna(subset=['Tanggal']).set_index('Tanggal').sort_index()
df_melted = df_melted.groupby(df_melted.index).mean(numeric_only=True)
df_daily = df_melted.asfreq('D')
df_daily['Harga'] = df_daily['Harga'].interpolate(method='linear')
df_final = df_daily.dropna(subset=['Harga'])

scaler = MinMaxScaler(feature_range=(0, 1))
harga_scaled = scaler.fit_transform(df_final[['Harga']])

def create_sliding_window(data, window_size):
    X, Y = [], []
    for i in range(len(data) - window_size):
        X.append(data[i:(i + window_size), 0]) 
        Y.append(data[i + window_size, 0])     
    return np.array(X), np.array(Y)

window_size = 14
X, Y = create_sliding_window(harga_scaled, window_size)
X = np.reshape(X, (X.shape[0], X.shape[1], 1))

total_data = len(X)
train_size = int(total_data * 0.70)
test_size = int(total_data * 0.20)

# =======================================================
# MENGAMBIL DATA UJI (20%) & DATA VALIDASI (10%)
# =======================================================
# Data Uji
X_test = X[train_size : train_size + test_size]
Y_test = Y[train_size : train_size + test_size]
tanggal_test = df_final.index[window_size + train_size : window_size + train_size + test_size]

# Data Validasi
X_val = X[train_size + test_size :]
Y_val = Y[train_size + test_size :]
tanggal_val = df_final.index[window_size + train_size + test_size :]

# 2. Load Model
print("Memuat model 'model_lstm_cabai.h5'...")
model = load_model('saved_models\model_lstm_cabai.h5')

# 3. Proses Prediksi
print("Melakukan prediksi pada Data Uji dan Validasi...")
prediksi_test_scaled = model.predict(X_test, verbose=0)
prediksi_val_scaled = model.predict(X_val, verbose=0)

# 4. Denormalisasi (Kembalikan ke format Rupiah)
prediksi_test_rupiah = scaler.inverse_transform(prediksi_test_scaled)
aktual_test_rupiah = scaler.inverse_transform(Y_test.reshape(-1, 1))

prediksi_val_rupiah = scaler.inverse_transform(prediksi_val_scaled)
aktual_val_rupiah = scaler.inverse_transform(Y_val.reshape(-1, 1))

# 5. Hitung Metrik Evaluasi
# --- Data Uji ---
rmse_test = np.sqrt(mean_squared_error(aktual_test_rupiah, prediksi_test_rupiah))
mape_test = np.mean(np.abs((aktual_test_rupiah - prediksi_test_rupiah) / aktual_test_rupiah)) * 100

# --- Data Validasi ---
rmse_val = np.sqrt(mean_squared_error(aktual_val_rupiah, prediksi_val_rupiah))
mape_val = np.mean(np.abs((aktual_val_rupiah - prediksi_val_rupiah) / aktual_val_rupiah)) * 100

print("\n=================================================")
print("             LAPORAN EVALUASI MODEL")
print("=================================================")
print("1. DATA UJI (20% Tengah):")
print(f"   - RMSE : Rp {rmse_test:,.2f}")
print(f"   - MAPE : {mape_test:.2f}%")

print("\n2. DATA VALIDASI (10% Terakhir):")
print(f"   - RMSE : Rp {rmse_val:,.2f}")
print(f"   - MAPE : {mape_val:.2f}%")
print("=================================================\n")

# 6. Visualisasi Grafik (2 Subplots)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))

# Grafik 1: Data Uji
ax1.plot(tanggal_test, aktual_test_rupiah, color='blue', label='Harga Aktual')
ax1.plot(tanggal_test, prediksi_test_rupiah, color='red', linestyle='dashed', label='Prediksi LSTM')
ax1.set_title('Evaluasi Data Uji (20% Tengah Waktu)')
ax1.set_ylabel('Harga (Rp/Kg)')
ax1.legend()
ax1.grid(True)

# Grafik 2: Data Validasi
ax2.plot(tanggal_val, aktual_val_rupiah, color='blue', label='Harga Aktual')
ax2.plot(tanggal_val, prediksi_val_rupiah, color='green', linestyle='dashed', label='Prediksi LSTM')
ax2.set_title('Evaluasi Data Validasi (10% Terakhir/Terbaru)')
ax2.set_xlabel('Tanggal')
ax2.set_ylabel('Harga (Rp/Kg)')
ax2.legend()
ax2.grid(True)

plt.tight_layout()
print("Menampilkan grafik gabungan...")
plt.show()