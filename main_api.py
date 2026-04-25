import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

from fastapi import FastAPI, HTTPException
import numpy as np
import joblib
import tensorflow as tf
from pydantic import BaseModel

class PredictionRequest(BaseModel):
    harga_hari_ini: int

# Inisialisasi aplikasi FastAPI
app = FastAPI(
    title="Prediksi Harga Cabai API (Automated)",
    description="API untuk memprediksi harga Cabai Rawit Merah dengan sistem otomatis sesuai Blueprint Phase 1.",
    version="2.0.0"
)

# Konfigurasi Path Sesuai Blueprint
MODEL_PATH = "saved_models/model_terbaik_ws7_n128_b32_mape3.29.keras"
SCALER_PATH = "saved_models/scaler_terbaik_ws7_n128_b32_mape3.29.pkl"

# Global Variables untuk Model & Scaler
global_model = None
global_scaler = None

# Simulasi Database Sesuai Instruksi Fase 1
DATABASE_SIMULASI_HARGA = [45000.0, 46000.0, 45500.0, 47000.0, 48000.0, 49000.0, 48500.0]

@app.on_event("startup")
async def startup_event():
    """
    Sesuai Blueprint: Muat model .keras dan scaler (.pkl) ke memori di awal.
    """
    global global_model, global_scaler
    
    # 1. Load Model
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

    # 2. Load Scaler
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
    Endpoint untuk mengambil data history dari database simulasi.
    """
    return {
        "status": "success",
        "data": {
            "histori_harga": DATABASE_SIMULASI_HARGA
        }
    }

@app.post("/api/predict/interactive")
async def predict_price_interactive(request: PredictionRequest):
    """
    Sesuai Blueprint Fase 1 (Tabel 3.3):
    Endpoint POST interaktif yang menerima input harga hari ini dari user, 
    mengambil 6 data harga terakhir dari database, menggabungkan menjadi 7 data, 
    memprediksi, dan mengembalikan hasilnya.
    """
    if global_model is None or global_scaler is None:
        raise HTTPException(
            status_code=500, 
            detail="Sedang mempersiapkan model. Coba sesaat lagi."
        )
    
    try:
        # Ambil 6 harga terakhir dari "Simulasi Database"
        histori_6_hari = DATABASE_SIMULASI_HARGA[-6:]
        
        # Gabungkan dengan harga input dari pengguna
        histori_7_hari = histori_6_hari + [float(request.harga_hari_ini)]

        # 1. Normalisasi
        input_array = np.array(histori_7_hari).reshape(-1, 1)
        scaled_input = global_scaler.transform(input_array)
        
        # 2. Reshape matriks ke (1, 7, 1) untuk Stacked LSTM
        lstm_input = np.reshape(scaled_input, (1, 7, 1))
        
        # 3. Eksekusi Model
        scaled_prediction = global_model.predict(lstm_input, verbose=0)
        
        # 4. Inverse-transform ke angka Rupiah
        rupiah_prediction = global_scaler.inverse_transform(scaled_prediction)
        final_price = float(rupiah_prediction[0][0])
        
        # 5. Return JSON Respon Bersih
        return {
            "status": "success",
            "message": "Prediksi interaktif berhasil dilakukan.",
            "data": {
                "histori_harga": histori_7_hari,
                "prediksi_besok": round(final_price, 2)
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Terjadi kesalahan model: {str(e)}"
        )

@app.get("/")
async def root():
    return {"message": "Server FastAPI Berjalan."}
