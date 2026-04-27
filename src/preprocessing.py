import numpy as np
from sklearn.preprocessing import MinMaxScaler

def create_sliding_window(data, window_size):
    X, Y = [], []
    for i in range(len(data) - window_size):
        X.append(data[i:(i + window_size), 0]) 
        Y.append(data[i + window_size, 0])     
    return np.array(X), np.array(Y)

def prepare_data_lstm(df_final, window_size):
    print(f"Membuat Sliding Window dengan ukuran {window_size}...")

    # 1. Ambil data mentah (belum discaling)
    data_harga = df_final[['Harga']].values
    total_rows = len(data_harga)
    total_windows = total_rows - window_size

    # 2. Tentukan ukuran masing-masing set (berdasarkan jumlah window)
    train_size = int(total_windows * 0.70)
    val_size = int(total_windows * 0.10)

    # Hitung batas indeks data asli yang masuk ke Data Latih (Train)
    # Data latih butuh (train_size + window_size) baris dari data awal
    raw_train_end_index = train_size + window_size

    # 3. KUNCI PERBAIKAN LEAKAGE: Fit Scaler HANYA pada data Latih
    # Scaler tidak akan tahu harga tertinggi/terendah di tahun 2025/2026
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaler.fit(data_harga[:raw_train_end_index]) 

    # 4. Transform seluruh data menggunakan aturan dari data latih
    harga_scaled = scaler.transform(data_harga)

    # 5. Transformasi Sliding Window 
    X, Y = create_sliding_window(harga_scaled, window_size)
    X = np.reshape(X, (X.shape[0], X.shape[1], 1))

    # 6. Splitting Data secara berurutan
    # A. Data Latih (70% Pertama)
    X_train = X[:train_size]
    Y_train = Y[:train_size]

    # B. Data Validasi (10% Tengah)
    X_val = X[train_size : train_size + val_size]
    Y_val = Y[train_size : train_size + val_size]

    # C. Data Uji (20% Paling Akhir/Terbaru)
    X_test = X[train_size + val_size :]
    Y_test = Y[train_size + val_size :]

    return X_train, Y_train, X_test, Y_test, X_val, Y_val, scaler