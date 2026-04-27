import pandas as pd
import numpy as np

def load_and_clean_data(file_path):
    print("Membaca dan membersihkan dataset...")
    df = pd.read_excel(file_path)
    
    # Transformasi Data: Unpivot (Melt)
    df_melted = df.melt(id_vars=['No', 'Komoditas (Rp)'], var_name='Tanggal', value_name='Harga')

    # Pembersihan Format Tanggal & Harga
    df_melted['Tanggal'] = df_melted['Tanggal'].astype(str).str.replace(' ', '', regex=False)
    df_melted['Tanggal'] = pd.to_datetime(df_melted['Tanggal'], format='%d/%m/%Y', errors='coerce')
    df_melted['Harga'] = df_melted['Harga'].astype(str).str.replace(r'[^\d]', '', regex=True)
    df_melted['Harga'] = pd.to_numeric(df_melted['Harga'].replace('', np.nan), errors='coerce')

    # Set Index & Urutkan Waktu
    df_melted = df_melted.dropna(subset=['Tanggal'])
    df_melted = df_melted.set_index('Tanggal')
    df_melted = df_melted.sort_index()
    df_melted = df_melted.groupby(df_melted.index).mean(numeric_only=True)

    # Penanganan Waktu Kosong (Resampling & Interpolasi)
    df_daily = df_melted.asfreq('D')
    df_daily['Harga'] = df_daily['Harga'].interpolate(method='linear')
    
    # =======================================================
    # FITUR BARU: INDIKATOR TEKNIKAL (MULTIVARIAT)
    # =======================================================
    # 1. EMA 3 Hari (Tren Sangat Cepat)
    df_daily['EMA_3'] = df_daily['Harga'].ewm(span=3, adjust=False).mean()
    # 2. EMA 7 Hari (Tren Menengah)
    df_daily['EMA_7'] = df_daily['Harga'].ewm(span=7, adjust=False).mean()
    # 3. Momentum (Selisih Harga Hari Ini vs Kemarin) -> Menangkap Arah!
    df_daily['Momentum'] = df_daily['Harga'].diff()
    
    # Membuang baris pertama yang bernilai NaN akibat perhitungan .diff()
    df_final = df_daily.dropna()
    # =======================================================
    
    print("Data bersih & Fitur Teknikal siap digunakan!")
    return df_final