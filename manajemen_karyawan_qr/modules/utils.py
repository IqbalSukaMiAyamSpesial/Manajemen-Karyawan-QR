import os
import pandas as pd
from datetime import datetime
import io
import zipfile
import matplotlib.pyplot as plt
import streamlit as st

# ----------------- Utility filesystem -----------------
def ensure_folder(path):
    if not os.path.exists(path):
        os.makedirs(path)

def ensure_master_exists(path):
    if not os.path.exists(path):
        df = pd.DataFrame(columns=["id","nama","posisi"])
        df.to_csv(path, index=False)

def ensure_log_exists(path):
    if not os.path.exists(path):
        df = pd.DataFrame(columns=["timestamp","id"])
        df.to_csv(path, index=False)

# ----------------- CSV Load/Save -----------------
def load_csv(path):
    try:
        return pd.read_csv(path, dtype=str)
    except Exception:
        return pd.DataFrame()

def save_csv(path, df):
    df.to_csv(path, index=False)

# ----------------- CRUD Functions -----------------
def tambah_data(path, row_dict):
    df = load_csv(path)
    df = df.append(row_dict, ignore_index=True)
    save_csv(path, df)

def read_data(path):
    return load_csv(path)

def update_data(path, id_value, updates:dict):
    df = load_csv(path)
    idx = df.index[df['id'].astype(str) == str(id_value)].tolist()
    if not idx:
        return False
    for k,v in updates.items():
        df.loc[idx[0], k] = v
    save_csv(path, df)
    return True

def delete_data(path, id_value):
    df = load_csv(path)
    df = df[df['id'].astype(str) != str(id_value)]
    save_csv(path, df)
    return True

def id_exists(path, id_value):
    df = load_csv(path)
    return (df['id'].astype(str) == str(id_value)).any()

# ----------------- Helper Data Ops -----------------
def get_row_by_id(df, id_value):
    if df is None or df.empty:
        return None
    try:
        row = df[df['id'].astype(str) == str(id_value)].iloc[0]
        return row.to_dict()
    except Exception:
        return None

def search_df(df, keyword):
    if keyword is None or keyword.strip() == "":
        return df
    kw = str(keyword).lower()
    mask = df.apply(lambda row: row.astype(str).str.lower().str.contains(kw).any(), axis=1)
    return df[mask]

# ----------------- Logging -----------------
def log_entry(filename, id_value):
    df = pd.read_csv(filename)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    new_row = pd.DataFrame([{
        "timestamp": now,
        "id": id_value
    }])

    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(filename, index=False)


# ----------------- Summary & Chart -----------------
def summary_stats(master_df, log_df):
    total_karyawan = 0 if master_df is None or master_df.empty else len(master_df)
    total_log = 0 if log_df is None or log_df.empty else len(log_df)
    last_scan = None
    if log_df is not None and not log_df.empty:
        last_scan = log_df.iloc[-1].to_dict()
    return {"total_karyawan": total_karyawan, "total_log": total_log, "last_scan": last_scan}


def plot_attendance_chart(log_df):
    if log_df is None or log_df.empty:
        st.info("Belum ada data log untuk grafik.")
        return
    df = log_df.copy()
    df['date'] = pd.to_datetime(df['timestamp']).dt.date
    counts = df.groupby('date').size()
    fig, ax = plt.subplots()
    counts.plot(kind='bar', ax=ax)
    ax.set_xlabel('Tanggal')
    ax.set_ylabel('Jumlah Scan')
    ax.set_title('Kehadiran per Hari')
    st.pyplot(fig)

# ----------------- Export / Backup -----------------
def export_report_to_excel(master_file, log_file, output_name="laporan.xlsx"):
    m = load_csv(master_file)
    l = load_csv(log_file)
    with pd.ExcelWriter(output_name) as writer:
        m.to_excel(writer, sheet_name='master', index=False)
        l.to_excel(writer, sheet_name='log', index=False)
    return os.path.abspath(output_name)


def backup_data_zip(data_dir, out_name=None):
    if out_name is None:
        out_name = f"backup_data_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
    with zipfile.ZipFile(out_name, 'w') as z:
        for folder, _, files in os.walk(data_dir):
            for f in files:
                z.write(os.path.join(folder, f), arcname=os.path.relpath(os.path.join(folder, f), data_dir))
    return os.path.abspath(out_name)

# ----------------- Small helpers -----------------
def sample_csv_text(master_file):
    df = load_csv(master_file)
    if df.empty:
        return "id,nama,posisi\n001,Andi,Kasir"
    return df.head().to_csv(index=False)