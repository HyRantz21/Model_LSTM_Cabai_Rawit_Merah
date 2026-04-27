import numpy as np
from sklearn.preprocessing import MinMaxScaler

def create_sliding_window_multivariate(data, window_size):
    X, Y = [], []
    for i in range(len(data) - window_size):
        # Mengambil SEMUA kolom (fitur) sepanjang window_size
        X.append(data[i:(i + window_size), :]) 
        # Target (Y) HANYA mengambil kolom ke-0 (Harga) pada hari ke-(window_size)
        Y.append(data[i + window_size, 0])     
    return np.array(X), np.array(Y)

def prepare_data_lstm(df_final, window_size):
    print(f"Membuat Sliding Window Multivariat dengan ukuran {window_size}...")
    
    # 1. Ambil 4 Fitur Sekaligus (Harga, EMA_3, EMA_7, Momentum)
    # Posisi Harga HARUS di index 0 agar Y-nya tidak salah ambil
    fitur = ['Harga', 'EMA_3', 'EMA_7', 'Momentum']
    data_mentah = df_final[fitur].values
    
    total_windows = len(data_mentah) - window_size
    train_size = int(total_windows * 0.70)
    val_size = int(total_windows * 0.10)
    
    # 2. BLIND DATA STRATEGY (ANTI-LEAKAGE)
    raw_train_end_index = train_size + window_size
    
    # 3. Fit Scaler pada SEMUA FITUR (4 Kolom) di data Latih
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaler.fit(data_mentah[:raw_train_end_index]) 
    
    # 4. Transform seluruh data
    data_scaled = scaler.transform(data_mentah)

    # 5. Transformasi Sliding Window Multivariat
    X, Y = create_sliding_window_multivariate(data_scaled, window_size)
    
    # Shape X sekarang menjadi: (Samples, TimeSteps, 4 Features)
    # Tidak perlu np.reshape manual lagi karena X sudah 3D secara alami
    
    # 6. Splitting Data
    X_train = X[:train_size]
    Y_train = Y[:train_size]
    
    X_val = X[train_size : train_size + val_size]
    Y_val = Y[train_size : train_size + val_size]
    
    X_test = X[train_size + val_size :]
    Y_test = Y[train_size + val_size :]
    
    return X_train, Y_train, X_test, Y_test, X_val, Y_val, scaler