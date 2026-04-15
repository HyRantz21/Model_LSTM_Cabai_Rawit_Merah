from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Input # <-- Tambahkan 'Input' di sini
from tensorflow.keras.optimizers import Adam

def build_lstm_model(input_shape, unit_neuron=64, learning_rate=0.001):
    model = Sequential()
    
    # Cara Baru Keras: Definisikan pintu masuk secara eksplisit
    model.add(Input(shape=input_shape))
    
    # Layer 1 (Hapus parameter input_shape di sini)
    model.add(LSTM(units=unit_neuron, return_sequences=True))
    model.add(Dropout(0.2))

    # Layer 2
    model.add(LSTM(units=unit_neuron, return_sequences=False))
    model.add(Dropout(0.2))

    # Output Layer
    model.add(Dense(units=1))

    # Kompilasi Model
    optimizer = Adam(learning_rate=learning_rate)
    model.compile(optimizer=optimizer, loss='mean_squared_error')
    
    return model