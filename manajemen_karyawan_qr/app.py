import streamlit as st
import pandas as pd
import os
import cv2
import numpy as np
from pyzbar.pyzbar import decode
from modules import utils, qr_utils

st.set_page_config(page_title="Manajemen Karyawan UMKM", layout="wide")

DATA_DIR = "data"
QR_DIR = "qr"
MASTER_FILE = os.path.join(DATA_DIR, "master.csv")
LOG_FILE = os.path.join(DATA_DIR, "log.csv")

utils.ensure_folder(DATA_DIR)
utils.ensure_folder(QR_DIR)
utils.ensure_master_exists(MASTER_FILE)
utils.ensure_log_exists(LOG_FILE)

master = utils.load_csv(MASTER_FILE)
log = utils.load_csv(LOG_FILE)

# ================= SIDEBAR MENU =================
st.sidebar.title("Menu")

menu = st.sidebar.selectbox(
    "Pilih Menu",
    [
        "Dashboard",
        "Data Master (CRUD)",
        "Scan QR",
        "Grafik / Laporan",
        "Tentang Aplikasi"
    ],
    key="menu_utama"
)

# ================= DASHBOARD =================
if menu == "Dashboard":
    st.title("Dashboard")

    col1, col2 = st.columns(2)
    col1.metric("Total Karyawan", len(master))
    col2.metric("Total Scan", len(log))

    st.subheader("Grafik Kehadiran")
    utils.plot_attendance_chart(log)

    st.subheader("Log Terakhir")
    st.dataframe(log.tail(10))

# ================= DATA MASTER =================
elif menu == "Data Master (CRUD)":
    st.title("Data Master Karyawan")

    # ========== TAMBAH ==========
    st.subheader("Tambah Karyawan + Generate QR")
    with st.form("form_tambah"):
        id_karyawan = st.text_input("ID")
        nama = st.text_input("Nama")
        posisi = st.text_input("Posisi")
        simpan = st.form_submit_button("Simpan & Generate QR")

        if simpan:
            if not id_karyawan or not nama or not posisi:
                st.error("Semua field wajib diisi!")
            elif utils.id_exists(MASTER_FILE, id_karyawan):
                st.error("ID sudah digunakan!")
            else:
                utils.tambah_data(
                    MASTER_FILE,
                    {"id": id_karyawan, "nama": nama, "posisi": posisi}
                )
                qr_path = qr_utils.generate_qr(MASTER_FILE, QR_DIR, id_karyawan)
                st.success("Data & QR berhasil dibuat!")
                st.image(qr_path, width=200)

    # ========== GENERATE QR MANUAL ==========
    st.divider()
    st.subheader("Generate QR Ulang")
    if not master.empty:
        pilihan_qr = st.selectbox(
            "Pilih Karyawan",
            master["id"] + " - " + master["nama"],
            key="qr_manual"
        )
        if st.button("Generate QR"):
            selected_id = pilihan_qr.split(" - ")[0]
            qr_path = qr_utils.generate_qr(MASTER_FILE, QR_DIR, selected_id)
            st.success("QR berhasil dibuat!")
            st.image(qr_path, width=200)

    # ========== TABEL ==========
    st.divider()
    st.subheader("Tabel Data Karyawan")
    st.dataframe(master)

    # ========== EDIT / HAPUS MINIMALIS ==========
    st.divider()
    st.subheader("Edit / Hapus Data")

    if not master.empty:
        pilihan2 = st.selectbox(
            "Pilih Karyawan",
            master["id"] + " - " + master["nama"],
            key="edit_select"
        )

        aksi = st.selectbox(
            "Pilih Aksi",
            ["-", "Edit Data", "Hapus Data"],
            key="aksi_select"
        )

        selected_id2 = pilihan2.split(" - ")[0]
        row = utils.get_row_by_id(master, selected_id2)

        # ===== FORM EDIT =====
        if aksi == "Edit Data":
            with st.form("form_edit"):
                nama_edit = st.text_input("Nama", value=row["nama"])
                posisi_edit = st.text_input("Posisi", value=row["posisi"])
                simpan_edit = st.form_submit_button("Simpan Perubahan")

                if simpan_edit:
                    utils.update_data(
                        MASTER_FILE,
                        selected_id2,
                        {"nama": nama_edit, "posisi": posisi_edit}
                    )
                    st.success("Data berhasil diperbarui!")
                    st.rerun()

        # ===== KONFIRMASI HAPUS =====
        elif aksi == "Hapus Data":
            st.warning(f"Yakin hapus ID: {selected_id2}?")

            colA, colB = st.columns(2)
            if colA.button("Ya, Hapus"):
                utils.delete_data(MASTER_FILE, selected_id2)
                qr_utils.remove_qr(QR_DIR, selected_id2)
                st.success("Data berhasil dihapus!")
                st.rerun()

            if colB.button("Batal"):
                st.info("Penghapusan dibatalkan.")

# ================= SCAN QR =================
elif menu == "Scan QR":
    st.title("Scan QR Karyawan")

    st.subheader("Scan via Webcam")
    if st.button("Mulai Scan Webcam"):
        hasil = qr_utils.scan_from_camera()
        if hasil:
            detail = utils.get_row_by_id(master, hasil)
            if detail:
                utils.log_entry(LOG_FILE, hasil)
                st.success(f"Scan berhasil: {detail['nama']}")
            else:
                st.error("ID tidak terdaftar!")
        else:
            st.error("QR tidak terbaca!")

    st.divider()
    st.subheader("Scan dari Gambar")
    uploaded_file = st.file_uploader(
        "Upload gambar QR",
        type=["jpg", "png", "jpeg"],
        key="upload_qr"
    )

    if uploaded_file:
        file_bytes = uploaded_file.read()
        image = cv2.imdecode(
            np.frombuffer(file_bytes, np.uint8),
            cv2.IMREAD_COLOR
        )

        qr_result = decode(image)
        if qr_result:
            qr_text = qr_result[0].data.decode("utf-8")
            detail = utils.get_row_by_id(master, qr_text)
            if detail:
                utils.log_entry(LOG_FILE, qr_text)
                st.success(f"Scan berhasil: {detail['nama']}")
            else:
                st.error("ID tidak ditemukan!")
        else:
            st.error("Gambar tidak mengandung QR!")

# ================= GRAFIK =================
elif menu == "Grafik / Laporan":
    st.title("Grafik & Laporan")
    utils.plot_attendance_chart(log)

# ================= TENTANG =================
elif menu == "Tentang Aplikasi":
    st.title("Tentang Aplikasi")
    st.info("Aplikasi Manajemen Karyawan UMKM berbasis QR (Offline)")
