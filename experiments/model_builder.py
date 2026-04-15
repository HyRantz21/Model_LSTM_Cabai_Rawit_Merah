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

    # Pembagian Data (70% Train, 20% Test, 10% Val)
    total_data = len(X)
    train_size = int(total_data * 0.70)
    test_size = int(total_data * 0.20)

    X_train = X[:train_size]
    Y_train = Y[:train_size]
    
    X_test = X[train_size : train_size + test_size]
    Y_test = Y[train_size : train_size + test_size]
    
    X_val = X[train_size + test_size :]
    Y_val = Y[train_size + test_size :]

    return X_train, Y_train, X_test, Y_test, X_val, Y_val, scaler