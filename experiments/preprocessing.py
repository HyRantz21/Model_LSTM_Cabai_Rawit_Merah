from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.optimizers import Adam

def build_lstm_model(input_shape, unit_neuron=64, learning_rate=0.001):
    print(f"Membangun arsitektur LSTM ({unit_neuron} neurons, LR: {learning_rate})...")
    model = Sequential()
    
    # Layer 1
    model.add(LSTM(units=unit_neuron, return_sequences=True, input_shape=input_shape))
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