import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import os

# Memanggil library Deep Learning
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping

print("=== TAHAP 1: Pra-pemrosesan Data ===")

# 1. Memuat Dataset
file_path = r'datasets\Tabel Harga Berdasarkan Daerah 2020-2025.xlsx'
try:
    df = pd.read_excel(file_path)
    print("Dataset berhasil dimuat!")
except Exception as e:
    print(f"Gagal membaca file. Error: {e}")
    exit()

# 2. Transformasi Data: Unpivot (Melt)
df_melted = df.melt(id_vars=['No', 'Komoditas (Rp)'], var_name='Tanggal', value_name='Harga')

# 3. Pembersihan Format Tanggal
df_melted['Tanggal'] = df_melted['Tanggal'].astype(str).str.replace(' ', '', regex=False)
df_melted['Tanggal'] = pd.to_datetime(df_melted['Tanggal'], format='%d/%m/%Y', errors='coerce')

# 4. Pembersihan Format Harga
df_melted['Harga'] = df_melted['Harga'].astype(str).str.replace(r'[^\d]', '', regex=True)
df_melted['Harga'] = pd.to_numeric(df_melted['Harga'].replace('', np.nan), errors='coerce')

# 5. Set Index & Urutkan Waktu
df_melted = df_melted.dropna(subset=['Tanggal'])
df_melted = df_melted.set_index('Tanggal')
df_melted = df_melted.sort_index()
df_melted = df_melted.groupby(df_melted.index).mean(numeric_only=True)

# 6. Penanganan Waktu Kosong (Resampling & Interpolasi)
df_daily = df_melted.asfreq('D')
df_daily['Harga'] = df_daily['Harga'].interpolate(method='linear')
df_final = df_daily.dropna(subset=['Harga'])

# =========================================================
# KODE BARU: EKSPOR DATA BERSIH KE EXCEL
# =========================================================
nama_file_ekspor = 'dataset_cabai_bersih_interpolasi.xlsx'
df_final.to_excel(nama_file_ekspor)
print(f"-> Data bersih berhasil diekspor menjadi file: {nama_file_ekspor}")
# =========================================================

# 7. Normalisasi Min-Max Scaler
scaler = MinMaxScaler(feature_range=(0, 1))
harga_scaled = scaler.fit_transform(df_final[['Harga']])

# 8. Transformasi Sliding Window
def create_sliding_window(data, window_size):
    X, Y = [], []
    for i in range(len(data) - window_size):
        X.append(data[i:(i + window_size), 0]) 
        Y.append(data[i + window_size, 0])     
    return np.array(X), np.array(Y)

window_size = 14
X, Y = create_sliding_window(harga_scaled, window_size)
X = np.reshape(X, (X.shape[0], X.shape[1], 1))

# 9. Pembagian Data Sesuai Revisi Penguji (70% Train, 20% Test, 10% Val)
total_data = len(X)
train_size = int(total_data * 0.70)
test_size = int(total_data * 0.20)

X_train = X[:train_size]
Y_train = Y[:train_size]
X_test = X[train_size : train_size + test_size]
Y_test = Y[train_size : train_size + test_size]
X_val = X[train_size + test_size :]
Y_val = Y[train_size + test_size :]

print(f"Data Latih siap: X={X_train.shape}, Y={Y_train.shape}")


print("\n=== TAHAP 2: Membangun & Melatih Model Stacked LSTM ===")

# 1. Konfigurasi Parameter
unit_neuron = 64
learning_rate = 0.001
jumlah_epoch = 50
ukuran_batch = 32

# 2. Arsitektur Stacked LSTM
model = Sequential()
model.add(LSTM(units=unit_neuron, return_sequences=True, input_shape=(X_train.shape[1], 1)))
model.add(Dropout(0.2))

model.add(LSTM(units=unit_neuron, return_sequences=False))
model.add(Dropout(0.2))

model.add(Dense(units=1))

# 3. Kompilasi Model
optimizer = Adam(learning_rate=learning_rate)
model.compile(optimizer=optimizer, loss='mean_squared_error')
print("Model berhasil dikompilasi!")

# 4. Early Stopping
early_stop = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)

# 5. Proses Training
print("\nMemulai proses pelatihan model (Training)...")
history = model.fit(
    X_train, Y_train,
    validation_data=(X_val, Y_val),
    epochs=jumlah_epoch,
    batch_size=ukuran_batch,
    callbacks=[early_stop],
    verbose=1
)

# 6. Menyimpan Model (Penamaan Otomatis Berdasarkan Parameter)
nama_file_model = f'model_lstm_cabai_ws{window_size}_n{unit_neuron}_b{ukuran_batch}.h5'

model.save(nama_file_model)
print(f"\nSELESAI! Model eksperimen berhasil disimpan sebagai '{nama_file_model}'")