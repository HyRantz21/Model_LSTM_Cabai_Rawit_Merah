import os
# Membungkam warning TensorFlow
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import tkinter as tk
from tkinter import filedialog
import numpy as np
import pandas as pd
# pyrefly: ignore [missing-import]
import matplotlib.pyplot as plt # <-- BARU: Untuk menggambar grafik
from tensorflow.keras.callbacks import EarlyStopping, Callback
from tensorflow.keras import backend as K
import joblib

# Panggil dapur bersih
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
            print(f"      [Training] Epoch {epoch + 1}/{self.jumlah_epoch} | Loss: {logs.get('loss', 0):.4f} | Val Loss: {logs.get('val_loss', 0):.4f}")

print("=== PROGRAM TUNING HYPERPARAMETER LSTM (GRID SEARCH) ===")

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

df_final = load_and_clean_data(file_path)

# =========================================================================
# SKENARIO EKSPERIMEN 
# =========================================================================
daftar_window_size = [7, 14]
daftar_neuron = [32, 64, 128]
daftar_epoch = [100]
daftar_batch_size = [16, 32]
daftar_learning_rate = [0.001]

mape_terbaik = 100.0
parameter_terbaik = {}

log_eksperimen = []

total_kombinasi = len(daftar_window_size) * len(daftar_neuron) * len(daftar_epoch) * len(daftar_batch_size) * len(daftar_learning_rate)
print(f"\nMemulai Eksperimen Pencarian Model Terbaik...")
print(f"Total kombinasi yang akan diuji: {total_kombinasi} model")

# LOOPING EKSPERIMEN (GRID SEARCH)
iterasi = 1
for ws in daftar_window_size:
    print(f"\n==========================================")
    print(f"--- Menyiapkan Data Window Size: {ws} ---")
    print(f"==========================================")
    
    X_train, Y_train, X_test, Y_test, X_val, Y_val, scaler = prepare_data_lstm(df_final, ws)
    
    for neuron in daftar_neuron:
        for lr in daftar_learning_rate:
            for batch in daftar_batch_size:
                for ep in daftar_epoch:
                    K.clear_session() # Bersihkan RAM
                    
                    print(f"\n-> [{iterasi}/{total_kombinasi}] Uji Coba: WS={ws}, Neuron={neuron}, LR={lr}, Batch={batch}, Epoch={ep}")
                    
                    model = build_lstm_model(input_shape=(X_train.shape[1], 1), unit_neuron=neuron, learning_rate=lr)
                    
                    early_stop = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
                    pemantau = PantauEpoch(ep)
                    
                    # MULAI TRAINING & SIMPAN HISTORINYA
                    history = model.fit(X_train, Y_train, validation_data=(X_val, Y_val), epochs=ep, batch_size=batch, callbacks=[early_stop, pemantau], verbose=0)
                    
                    # EVALUASI 
                    pred_val_scaled = model.predict(X_val, verbose=0)
                    prediksi_rp = scaler.inverse_transform(pred_val_scaled)
                    aktual_rp = scaler.inverse_transform(Y_val.reshape(-1, 1))
                    
                    mape_saat_ini = hitung_mape(aktual_rp, prediksi_rp)
                    print(f"   Hasil MAPE Validasi: {mape_saat_ini:.2f}%")
                    
                    final_loss = history.history['loss'][-1]
                    final_val_loss = history.history['val_loss'][-1]
                    epoch_berhenti = len(history.history['loss']) 
                    
                    log_eksperimen.append({
                        'No': iterasi,
                        'Window Size': ws,
                        'Neuron': neuron,
                        'Learning Rate': lr,
                        'Batch Size': batch,
                        'Target Epoch': ep,
                        'Berhenti di Epoch': epoch_berhenti,
                        'Training Loss (MSE)': round(final_loss, 5),
                        'Validation Loss (MSE)': round(final_val_loss, 5),
                        'MAPE (%)': round(mape_saat_ini, 2)
                    })

                    # ============================================================
                    # BARU: MENYIMPAN GRAFIK LEARNING CURVE KE FOLDER
                    # ============================================================
                    if not os.path.exists('saved_graphs'):
                        os.makedirs('saved_graphs')

                    # Buat kanvas grafik
                    plt.figure(figsize=(8, 5))
                    plt.plot(history.history['loss'], label='Training Loss', color='blue')
                    plt.plot(history.history['val_loss'], label='Validation Loss', color='red', linestyle='dashed')
                    plt.title(f'Learning Curve - Uji Coba Ke-{iterasi}\nWS:{ws}, Neuron:{neuron}, LR:{lr}, Batch:{batch}', fontsize=12, fontweight='bold')
                    plt.xlabel('Epoch')
                    plt.ylabel('Loss (MSE)')
                    plt.legend(loc='upper right')
                    plt.grid(True, linestyle='--', alpha=0.6)
                    
                    # Beri penanda jika Early Stopping aktif
                    if epoch_berhenti < ep:
                        plt.axvline(x=epoch_berhenti-1, color='gray', linestyle=':')

                    # Simpan sebagai file .png lalu tutup (sangat penting agar RAM tidak bocor)
                    nama_grafik = f"saved_graphs/Curve_Iterasi_{iterasi}_MAPE_{mape_saat_ini:.2f}.png"
                    plt.savefig(nama_grafik, bbox_inches='tight')
                    plt.close()
                    # ============================================================
                    
                    # Simpan jika rekor baru
                    if mape_saat_ini < mape_terbaik:
                        mape_terbaik = mape_saat_ini
                        parameter_terbaik = {'Window Size': ws, 'Neuron': neuron, 'Learning Rate': lr, 'Batch': batch, 'Epoch': ep}
                        
                        nama_file_model = f'model_terbaik_ws{ws}_n{neuron}_b{batch}_mape{mape_terbaik:.2f}.keras'
                        nama_file_scaler = f'scaler_terbaik_ws{ws}_n{neuron}_b{batch}_mape{mape_terbaik:.2f}.pkl'
                        
                        path_simpan_model = os.path.join('saved_models', nama_file_model)
                        path_simpan_scaler = os.path.join('saved_models', nama_file_scaler)
                        
                        if not os.path.exists('saved_models'):
                            os.makedirs('saved_models')
                        
                        model.save(path_simpan_model)
                        joblib.dump(scaler, path_simpan_scaler)
                        
                        print(f"   🌟 [REKOR BARU] Disimpan sebagai: '{nama_file_model}'")
                    
                    iterasi += 1

# MENYIMPAN SELURUH LOG KE DALAM FILE EXCEL UNTUK SKRIPSI
print("\nMenyimpan Log Laporan Eksperimen ke Excel...")
df_log = pd.DataFrame(log_eksperimen)
nama_file_excel = "Laporan_Hasil_Grid_Search.xlsx"
df_log.to_excel(nama_file_excel, index=False)
print(f"✅ BUKTI LAPORAN BERHASIL DISIMPAN: '{nama_file_excel}'")

# KESIMPULAN
print("\n==================================================")
print("             TRAINING SELESAI (GRID SEARCH)")
print("==================================================")
print(f"MAPE Validasi Terendah yang Berhasil Dicapai: {mape_terbaik:.2f}%")
print("Kombinasi Hyperparameter Terbaik:")
for key, value in parameter_terbaik.items():
    print(f" - {key}: {value}")
print(f"Silakan buka folder 'saved_graphs' untuk melihat grafik masing-masing eksperimen.")