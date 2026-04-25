import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import tkinter as tk
from tkinter import filedialog
import numpy as np
from tensorflow.keras.callbacks import EarlyStopping, Callback
from tensorflow.keras import backend as K
import joblib 

from src.data_handler import load_and_clean_data
from src.preprocessing import prepare_data_lstm
from src.model_builder import build_lstm_model

def hitung_mape(aktual, prediksi):
    aktual, prediksi = np.array(aktual), np.array(prediksi)
    return np.mean(np.abs((aktual - prediksi) / aktual)) * 100

class PantauEpoch(Callback):
    def __init__(self, jumlah_epoch):
        super().__init__()
        self.jumlah_epoch = jumlah_epoch

    def on_epoch_end(self, epoch, logs=None):
        if (epoch + 1) % 10 == 0:
            print(f"      [Training] Epoch {epoch + 1}/{self.jumlah_epoch} | Loss: {logs['loss']:.4f} | Val Loss: {logs['val_loss']:.4f}")

print("=== PROGRAM TUNING HYPERPARAMETER LSTM (VERSI DIFFERENCING) ===")

root = tk.Tk()
root.withdraw()
print("Silakan pilih file dataset Excel...")
file_path = filedialog.askopenfilename(
    title="Pilih Dataset Harga Cabai",
    filetypes=[("Excel Files", "*.xlsx *.xls")]
)

if not file_path: exit()

df_final = load_and_clean_data(file_path)

# SKENARIO EKSPERIMEN (Kita pakai window 14 juga agar momentum terbaca lebih baik)
daftar_window_size = [7, 14]
daftar_neuron = [16, 32, 64, 128]
daftar_batch_size = [8, 16, 32]
learning_rate = 0.001
jumlah_epoch = 200

mape_terbaik = 100.0
parameter_terbaik = {}

print("\nMemulai Eksperimen Pencarian Model Terbaik...")

for ws in daftar_window_size:
    print(f"\n==========================================")
    print(f"--- Menggunakan Window Size: {ws} ---")
    print(f"==========================================")
    
    # Unpack 10 Variabel!
    X_train, Y_train, Base_train, X_test, Y_test, Base_test, X_val, Y_val, Base_val, scaler = prepare_data_lstm(df_final, ws)
    
    for neuron in daftar_neuron:
        for batch in daftar_batch_size:
            K.clear_session()
            print(f"\n-> Uji Coba: {neuron} Neuron, Batch Size {batch}")
            
            model = build_lstm_model(input_shape=(X_train.shape[1], 1), unit_neuron=neuron, learning_rate=learning_rate)
            early_stop = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
            pemantau = PantauEpoch(jumlah_epoch)
            
            model.fit(X_train, Y_train, validation_data=(X_val, Y_val), epochs=jumlah_epoch, batch_size=batch, callbacks=[early_stop, pemantau], verbose=0)
            
            # --- EVALUASI INVERSE DIFFERENCING ---
            pred_val_diff_scaled = model.predict(X_val, verbose=0)
            
            # Kembalikan skala ke Selisih Rupiah (cth: -2000, +5000)
            pred_val_diff_rp = scaler.inverse_transform(pred_val_diff_scaled)
            aktual_val_diff_rp = scaler.inverse_transform(Y_val.reshape(-1, 1))
            
            # HARGA MUTLAK = HARGA KEMARIN (BASE) + SELISIH
            prediksi_rp = Base_val.reshape(-1, 1) + pred_val_diff_rp
            aktual_rp = Base_val.reshape(-1, 1) + aktual_val_diff_rp
            
            mape_saat_ini = hitung_mape(aktual_rp, prediksi_rp)
            print(f"   Hasil MAPE Validasi: {mape_saat_ini:.2f}%")
            
            if mape_saat_ini < mape_terbaik:
                mape_terbaik = mape_saat_ini
                parameter_terbaik = {'Window Size': ws, 'Neuron': neuron, 'Batch': batch}
                
                nama_file_model = f'model_diff_ws{ws}_n{neuron}_b{batch}_mape{mape_terbaik:.2f}.keras'
                nama_file_scaler = f'scaler_diff_ws{ws}_n{neuron}_b{batch}_mape{mape_terbaik:.2f}.pkl'
                
                if not os.path.exists('saved_models_diff'):
                    os.makedirs('saved_models_diff')
                
                path_simpan_model = os.path.join('saved_models_diff', nama_file_model)
                path_simpan_scaler = os.path.join('saved_models_diff', nama_file_scaler)
                
                model.save(path_simpan_model)
                joblib.dump(scaler, path_simpan_scaler)
                
                print(f"   🌟 [REKOR BARU] Disimpan di folder 'saved_models_diff'")

print("\n==================================================")
print("             TRAINNING SELESAI")
print("==================================================")
print(f"MAPE Terendah: {mape_terbaik:.2f}%")
print(f"Parameter Terbaik: {parameter_terbaik}")