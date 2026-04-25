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
    df_final = df_daily.dropna(subset=['Harga']).copy()
    
    # --- TEKNIK DIFFERENCING (KHUSUS JURNAL) ---
    # Menghitung selisih harga hari ini dengan hari kemarin
    df_final['Selisih_Harga'] = df_final['Harga'].diff()
    # Hapus baris pertama karena pasti kosong (tidak ada hari sebelum hari pertama)
    df_final = df_final.dropna()
    
    print("Data bersih dan Differencing siap digunakan!")
    return df_final