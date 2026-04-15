import os
# Membungkam warning TensorFlow seperti sebelumnya
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
# Membisukan pesan info oneDNN dari TensorFlow
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import tkinter as tk
from tkinter import filedialog
import numpy as np
from tensorflow.keras.callbacks import EarlyStopping, Callback
from tensorflow.keras import backend as K
import joblib # <-- Tambahkan ini

# 1. Memanggil fungsi dari "Dapur Bersih"
from src.data_handler import load_and_clean_data
from src.preprocessing import prepare_data_lstm
from src.model_builder import build_lstm_model

# Alat untuk menghitung error
def hitung_mape(aktual, prediksi):
    aktual, prediksi = np.array(aktual), np.array(prediksi)
    return np.mean(np.abs((aktual - prediksi) / aktual)) * 100

# Alat untuk melapor ke terminal setiap 10 epoch
class PantauEpoch(Callback):
    def __init__(self, jumlah_epoch):
        super().__init__()
        self.jumlah_epoch = jumlah_epoch

    def on_epoch_end(self, epoch, logs=None):
        if (epoch + 1) % 10 == 0:
            print(f"      [Training] Epoch {epoch + 1}/{self.jumlah_epoch} | Loss: {logs['loss']:.4f} | Val Loss: {logs['val_loss']:.4f}")

print("=== PROGRAM TUNING HYPERPARAMETER LSTM ===")

# 2. Buka Dialog Windows
root = tk.Tk()
root.withdraw()
print("Silakan pilih file dataset Excel pada jendela dialog yang muncul...")
file_path = filedialog.askopenfilename(
    title="Pilih Dataset Harga Cabai",
    filetypes=[("Excel Files", "*.xlsx *.xls")]
)

if not file_path:
    print("Pemilihan dibatalkan. Program berhenti.")
    exit()

# 3. Bersihkan Data
df_final = load_and_clean_data(file_path)

# 4. SKENARIO EKSPERIMEN
daftar_window_size = [7, 14]
daftar_neuron = [16, 32, 64, 128]
daftar_batch_size = [8, 16, 32]
learning_rate = 0.001
jumlah_epoch = 200

mape_terbaik = 100.0
parameter_terbaik = {}

print("\nMemulai Eksperimen Pencarian Model Terbaik...")

# 5. LOOPING EKSPERIMEN
for ws in daftar_window_size:
    print(f"\n==========================================")
    print(f"--- Menggunakan Window Size: {ws} ---")
    print(f"==========================================")
    
    X_train, Y_train, X_test, Y_test, X_val, Y_val, scaler = prepare_data_lstm(df_final, ws)
    
    for neuron in daftar_neuron:
        for batch in daftar_batch_size:
            # BERSIHKAN MEMORI TENSORFLOW agar tidak berat dan error 'retracing'
            K.clear_session()
            
            print(f"\n-> Uji Coba: {neuron} Neuron, Batch Size {batch}")
            
            # Bangun model
            model = build_lstm_model(input_shape=(X_train.shape[1], 1), unit_neuron=neuron, learning_rate=learning_rate)
            
            # Siapkan alarm & pemantau
            early_stop = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
            pemantau = PantauEpoch(jumlah_epoch)
            
            # Mulai Training
            model.fit(X_train, Y_train, validation_data=(X_val, Y_val), epochs=jumlah_epoch, batch_size=batch, callbacks=[early_stop, pemantau], verbose=0)
            
            # 6. Evaluasi Data Validasi
            pred_val_scaled = model.predict(X_val, verbose=0)
            
            prediksi_rp = scaler.inverse_transform(pred_val_scaled)
            aktual_rp = scaler.inverse_transform(Y_val.reshape(-1, 1))
            
            mape_saat_ini = hitung_mape(aktual_rp, prediksi_rp)
            print(f"   Hasil MAPE Validasi: {mape_saat_ini:.2f}%")
            
            # 7. Simpan jika rekor baru
            if mape_saat_ini < mape_terbaik:
                mape_terbaik = mape_saat_ini
                parameter_terbaik = {'Window Size': ws, 'Neuron': neuron, 'Batch': batch}
                
                # --- NAMA FILE DIBUAT KEMBAR (MODEL & SCALER) ---
                nama_file_model = f'model_terbaik_ws{ws}_n{neuron}_b{batch}_mape{mape_terbaik:.2f}.keras'
                nama_file_scaler = f'scaler_terbaik_ws{ws}_n{neuron}_b{batch}_mape{mape_terbaik:.2f}.pkl'
                
                path_simpan_model = os.path.join('saved_models', nama_file_model)
                path_simpan_scaler = os.path.join('saved_models', nama_file_scaler)
                
                # Cek folder
                if not os.path.exists('saved_models'):
                    os.makedirs('saved_models')
                
                # Simpan Model
                model.save(path_simpan_model)
                
                # Simpan Scaler
                joblib.dump(scaler, path_simpan_scaler)
                
                print(f"   🌟 [REKOR BARU] Disimpan sebagai: '{nama_file_model}'")
                print(f"   💾 Scaler kembarannya disimpan sebagai: '{nama_file_scaler}'")

# 8. KESIMPULAN
print("\n==================================================")
print("             TRAINNING SELESAI")
print("==================================================")
print(f"MAPE Terendah yang Berhasil Dicapai: {mape_terbaik:.2f}%")
print("Kombinasi Hyperparameter Terbaik:")
for key, value in parameter_terbaik.items():
    print(f" - {key}: {value}")
print("Silakan cek folder 'saved_models/' untuk melihat hasilnya.")