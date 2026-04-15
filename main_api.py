import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import numpy as np
import joblib
import tensorflow as tf

# Inisialisasi aplikasi FastAPI
app = FastAPI(
    title="Prediksi Harga Cabai API",
    description="API untuk memprediksi harga Cabai Rawit Merah menggunakan model Stacked LSTM.",
    version="1.0.0"
)

# Konfigurasi Path Sesuai Blueprint
MODEL_PATH = "saved_models/model_terbaik_ws7_n128_b16_mape3.29.keras"
SCALER_PATH = "saved_models/scaler_terbaik_ws7_n128_b16_mape3.29.pkl"

# Global Variables untuk Model & Scaler
global_model = None
global_scaler = None

# Model Input Schema
class PredictRequest(BaseModel):
    prices: list[float] = Field(
        ..., 
        min_length=7, 
        max_length=7, 
        description="List yang berisi tepat 7 harga historis berurutan untuk diprediksi (Window Size = 7)"
    )

@app.on_event("startup")
async def startup_event():
    """
    Sesuai Blueprint Fase 1 (Poin 2):
    Saat startup, muat model .keras dan scaler (joblib) ke dalam memori.
    """
    global global_model, global_scaler
    
    # 1. Load Model
    try:
        # Gunakan best effort jika nama file di blueprint dan file asli berbeda
        if not os.path.exists(MODEL_PATH):
            # Mencoba mencari alternatif jika file yang disebutkan tidak ada
            import glob
            possible_models = glob.glob("saved_models/*.keras")
            if possible_models:
                actual_model_path = possible_models[0]
                print(f"[WARNING] Model {MODEL_PATH} tidak ditemukan. Memuat alternatif: {actual_model_path}")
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

@app.post("/api/predict")
async def predict_price(payload: PredictRequest):
    """
    Sesuai Blueprint Fase 1 (Poin 3 & 4):
    Menerima payload JSON tepat 7 harga, proses LSTM, dan kembalikan harga besok.
    """
    if global_model is None or global_scaler is None:
        raise HTTPException(
            status_code=500, 
            detail="Internal Server Error: Model atau Scaler belum dimuat ke memori."
        )
    
    if len(payload.prices) != 7:
        raise HTTPException(
            status_code=400, 
            detail="Bad Request: Memerlukan tepat 7 data harga harian (Window Size = 7)."
        )

    try:
        # 1. Normalisasi input menggunakan scaler
        # MinMaxScaler butuh bentuk 2D array: (jumlah_sampel, jumlah_fitur)
        input_array = np.array(payload.prices).reshape(-1, 1)
        scaled_input = global_scaler.transform(input_array)
        
        # 2. Ubah bentuk matriks menjadi (1, 7, 1) untuk LSTM
        lstm_input = np.reshape(scaled_input, (1, 7, 1))
        
        # 3. Lakukan prediksi
        scaled_prediction = global_model.predict(lstm_input, verbose=0)
        
        # 4. Inverse-transform hasil prediksi kembali ke wujud Rupiah murni
        rupiah_prediction = global_scaler.inverse_transform(scaled_prediction)
        
        # Extraksi nilai prediksi dari bentuk array 2D
        final_price = float(rupiah_prediction[0][0])
        
        # 5. Kembalikan respons JSON yang rapi berisi tebakan harga besok
        return {
            "status": "success",
            "message": "Prediksi harga dari model LSTM berhasil dieksekusi.",
            "data": {
                "input_prices": payload.prices,
                "predicted_price": round(final_price, 2)
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Terjadi kesalahan saat memproses prediksi: {str(e)}"
        )

@app.get("/")
async def root():
    return {"message": "Selamat datang di API Prediksi Harga Cabai. Akses /docs untuk dokumentasi."}
