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
    
    # Normalisasi Min-Max Scaler
    scaler = MinMaxScaler(feature_range=(0, 1))
    harga_scaled = scaler.fit_transform(df_final[['Harga']])

    # Transformasi Sliding Window
    X, Y = create_sliding_window(harga_scaled, window_size)
    X = np.reshape(X, (X.shape[0], X.shape[1], 1))

    # Hitung ukuran masing-masing
    total_data = len(X)
    train_size = int(total_data * 0.70)
    val_size = int(total_data * 0.10)
    # Sisanya (20%) otomatis menjadi Test
    
    # 1. Data Latih (70% Pertama)
    X_train = X[:train_size]
    Y_train = Y[:train_size]
    
    # 2. Data Validasi (10% Tengah) -> Tukar ke tengah!
    X_val = X[train_size : train_size + val_size]
    Y_val = Y[train_size : train_size + val_size]
    
    # 3. Data Uji (20% Paling Akhir/Terbaru) -> Tukar ke akhir!
    X_test = X[train_size + val_size :]
    Y_test = Y[train_size + val_size :]
    
    return X_train, Y_train, X_test, Y_test, X_val, Y_val, scaler