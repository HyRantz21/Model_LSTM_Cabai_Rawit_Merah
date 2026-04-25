import numpy as np
from sklearn.preprocessing import MinMaxScaler

def create_sliding_window_diff(selisih_data, harga_asli, window_size):
    X, Y, Base = [], [], []
    for i in range(len(selisih_data) - window_size):
        X.append(selisih_data[i:(i + window_size), 0]) 
        Y.append(selisih_data[i + window_size, 0])
        # Menyimpan harga asli H-1 (sebelum differencing) untuk titik pijak/Base
        Base.append(harga_asli[i + window_size - 1])
    return np.array(X), np.array(Y), np.array(Base)

def prepare_data_lstm(df_final, window_size):
    print(f"Membuat Sliding Window dengan ukuran {window_size}...")
    
    # Normalisasi Min-Max Scaler (Range -1 sampai 1 karena selisih bisa minus)
    scaler = MinMaxScaler(feature_range=(-1, 1))
    
    # YANG DI-SCALE ADALAH SELISIH HARGA, BUKAN HARGA ABSOLUT
    selisih_scaled = scaler.fit_transform(df_final[['Selisih_Harga']])
    harga_asli = df_final['Harga'].values

    # Transformasi Sliding Window
    X, Y, Base = create_sliding_window_diff(selisih_scaled, harga_asli, window_size)
    X = np.reshape(X, (X.shape[0], X.shape[1], 1))

    total_data = len(X)
    train_size = int(total_data * 0.70)
    val_size = int(total_data * 0.10)
    
    # 1. Data Latih (70%)
    X_train = X[:train_size]
    Y_train = Y[:train_size]
    Base_train = Base[:train_size]
    
    # 2. Data Validasi (10% Tengah)
    X_val = X[train_size : train_size + val_size]
    Y_val = Y[train_size : train_size + val_size]
    Base_val = Base[train_size : train_size + val_size]
    
    # 3. Data Uji (20% Akhir)
    X_test = X[train_size + val_size :]
    Y_test = Y[train_size + val_size :]
    Base_test = Base[train_size + val_size :]
    
    return X_train, Y_train, Base_train, X_test, Y_test, Base_test, X_val, Y_val, Base_val, scaler