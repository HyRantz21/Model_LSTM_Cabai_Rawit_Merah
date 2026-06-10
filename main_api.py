import os
import tkinter as tk
from tkinter import filedialog
import time # <-- Baru: Import modul waktu

os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

# pyrefly: ignore [missing-import]
from fastapi import FastAPI, HTTPException, Request # <-- Baru: Tambahkan Request
import numpy as np
import joblib
import tensorflow as tf
# pyrefly: ignore [missing-import]
from pydantic import BaseModel
# pyrefly: ignore [missing-import]
import mysql.connector 

def pilih_file_windows(title, filetypes):
    """Fungsi untuk memunculkan Dialog Box Windows"""
    root = tk.Tk()
    root.withdraw() 
    root.attributes('-topmost', True) 
    
    file_path = filedialog.askopenfilename(title=title, filetypes=filetypes)
    root.destroy()
    return file_path

print("Membuka dialog untuk memilih Model LSTM...")
MODEL_PATH = pilih_file_windows("Pilih File Model (.keras)", [("Keras Model", "*.keras"), ("All Files", "*.*")])

print("Membuka dialog untuk memilih Scaler...")
SCALER_PATH = pilih_file_windows("Pilih File Scaler (.pkl)", [("Pickle Scaler", "*.pkl"), ("All Files", "*.*")])

if not MODEL_PATH:
    MODEL_PATH = "saved_models/model_terbaik_ws7_n128_b32_mape3.29.keras"
    print(f"[WARNING] Pemilihan model dibatalkan, menggunakan default: {MODEL_PATH}")

if not SCALER_PATH:
    SCALER_PATH = "saved_models/scaler_terbaik_ws7_n128_b32_mape3.29.pkl"
    print(f"[WARNING] Pemilihan scaler dibatalkan, menggunakan default: {SCALER_PATH}")

class PredictionRequest(BaseModel):
    harga_hari_ini: int

# Inisialisasi aplikasi FastAPI
app = FastAPI(
    title="Prediksi Harga Cabai API",
    description="API dengan fitur pemilih model via Windows Dialog Box.",
    version="5.0.0"
)

# =========================================================
# BARU: MIDDLEWARE UNTUK MENCATAT LATENSI PROSES (WAKTU AI)
# =========================================================
@app.middleware("http")
async def catat_waktu_proses(request: Request, call_next):
    waktu_mulai = time.time()
    response = await call_next(request)
    waktu_selesai = time.time()
    
    waktu_proses_ms = (waktu_selesai - waktu_mulai) * 1000
    print(f"⚙️ [AI ENGINE] Endpoint {request.url.path} dieksekusi dalam {waktu_proses_ms:.2f} ms")
    
    return response

# Global Variables untuk Model & Scaler
global_model = None
global_scaler = None

# Konfigurasi Database Laragon (Default)
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'db_prediksi_cabai'
}

def get_recent_prices_from_db(limit=7):
    """
    Fungsi untuk mengambil data harga terbaru dari database MySQL
    """
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        query = "SELECT harga_per_kg FROM data_harga_historis ORDER BY tanggal DESC LIMIT %s"
        cursor.execute(query, (limit,))
        results = cursor.fetchall()
        
        # Ekstrak nilai harganya saja
        prices = [float(row['harga_per_kg']) for row in results]
        prices.reverse()
        
        cursor.close()
        conn.close()
        return prices
    except Exception as e:
        print(f"[DB ERROR] Terjadi kesalahan saat akses database: {e}")
        raise HTTPException(status_code=500, detail="Gagal mengambil data dari database historis.")

@app.on_event("startup")
async def startup_event():
    """ Muat model .keras dan scaler (.pkl) ke memori di awal """
    global global_model, global_scaler
    
    try:
        if not os.path.exists(MODEL_PATH):
            import glob
            possible_models = glob.glob("saved_models/*.keras")
            if possible_models:
                actual_model_path = possible_models[0]
                print(f"[WARNING] Model {MODEL_PATH} tidak ditemukan. Memuat: {actual_model_path}")
                global_model = tf.keras.models.load_model(actual_model_path)
            else:
                print(f"[ERROR] Tidak dapat menemukan model keras di folder saved_models.")
        else:
            global_model = tf.keras.models.load_model(MODEL_PATH)
            print("[INFO] Model berhasil dimuat.")
    except Exception as e:
        print(f"[ERROR] Gagal memuat model: {e}")

    try:
        if os.path.exists(SCALER_PATH):
            global_scaler = joblib.load(SCALER_PATH)
            print("[INFO] Scaler berhasil dimuat.")
        else:
            print(f"[ERROR] Scaler tidak ditemukan di path: {SCALER_PATH}")
    except Exception as e:
        print(f"[ERROR] Gagal memuat scaler: {e}")

@app.get("/api/history")
async def get_history():
    """
    Mengambil 7 data historis terakhir dari MySQL untuk kebutuhan chart Flutter.
    """
    histori_terbaru = get_recent_prices_from_db(limit=7)
    return {
        "status": "success",
        "data": {
            "histori_harga": histori_terbaru
        }
    }

@app.post("/api/predict/interactive")
async def predict_price_interactive(request: PredictionRequest):
    """
    Endpoint interaktif sesuai Blueprint Fase 1 (Tabel 3.3).
    Menggabungkan data DB dan input user secara in-memory.
    """
    if global_model is None or global_scaler is None:
        raise HTTPException(
            status_code=500, 
            detail="Sedang mempersiapkan model. Coba sesaat lagi."
        )
    
    try:
        # 1. Ambil 6 harga terakhir dari tabel data_harga_historis di MySQL
        histori_6_hari = get_recent_prices_from_db(limit=6)
        
        # 2. Gabungkan dengan harga input sementara dari pengguna
        histori_7_hari = histori_6_hari + [float(request.harga_hari_ini)]

        # 3. Normalisasi menggunakan Scaler
        input_array = np.array(histori_7_hari).reshape(-1, 1)
        scaled_input = global_scaler.transform(input_array)
        
        # 4. Reshape matriks ke (1, 7, 1) untuk Stacked LSTM
        lstm_input = np.reshape(scaled_input, (1, 7, 1))
        
        # 5. Eksekusi Prediksi
        scaled_prediction = global_model.predict(lstm_input, verbose=0)
        
        # 6. Inverse-transform ke angka Rupiah
        rupiah_prediction = global_scaler.inverse_transform(scaled_prediction)
        final_price = float(rupiah_prediction[0][0])
        
        return {
            "status": "success",
            "message": "Prediksi berhasil dihitung dengan data historis real.",
            "data": {
                "histori_harga": histori_7_hari,
                "prediksi_besok": round(final_price, 2)
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Terjadi kesalahan saat memproses prediksi: {str(e)}"
        )

@app.get("/")
async def root():
    return {"message": "Server FastAPI Berjalan dan Terkoneksi ke MySQL."}