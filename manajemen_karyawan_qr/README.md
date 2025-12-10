##### MANAJEMEN KARYAWAN & ASBSENSI QR CODE #####

Aplikasi ini merupakan sistem manajemen karyawan untuk UMKM yang dilengkapi dengan fitur CRUD data karyawan, generate QR Code, dan absensi menggunakan scan QR Code via webcam.
Aplikasi menggunakan Python + Streamlit sehingga ringan, mudah dijalankan, dan tidak membutuhkan server khusus.

----- Deskripsi Singkat Aplikasi -----
Aplikasi ini membantu UMKM untuk:
- Mengelola data karyawan (Tambah, Lihat, Edit, Hapus)
- Membuat QR Code otomatis untuk setiap karyawan
- Melakukan absensi dengan scan QR Code via kamera
- Menyimpan histori absensi pada file CSV
- Menampilkan grafik kehadiran berdasarkan data aktual
- Menyediakan histori absensi yang terintegrasi dengan data karyawan
Semua data disimpan di folder /data dalam format CSV.

----- Cara Menjalankan Aplikasi -----
1. Masuk ke folder project
cd manajemen_karyawan_qr

2. Buat virtual environment (opsional tapi direkomendasikan)
python -m venv .venv


Aktifkan:
- Windows:
    .venv\Scripts\activate

- MacOS/Linux:
    source .venv/bin/activate

3. Install dependensi
pip install -r requirement.txt

4. Jalankan aplikasi
streamlit run app.py

Aplikasi otomatis terbuka di browser:
http://localhost:8501


----- Struktur Folder -----
.
├── app.py                    
├── requirement.txt            \
│
├── README.md                 
│
├── data/
│   ├── log.csv                
│   ├── master.csv            
│   ├── data_karyawan.csv     
│   └── log_absensi.csv   
│     
├── qr/                        
│   └── <id_karyawan>.png
│ 
└── modules/
    ├── utils.py               
    └── qr_utils.py          


----- Screenshot Aplikasi -----
1. Halaman Data Karyawan

(isi gambar sesuai tampilan kamu)

2. Halaman Scan QR & Absensi

(isi gambar sesuai tampilan kamu)

----- Penjelasan Fitur -----
1. CRUD Data Karyawan
- Tambah data baru
- Edit data karyawan (dengan tampilan minimalis, collapsible form)
- Hapus data
- Validasi input agar tidak boleh kosong
- Notifikasi berhasil tambah/edit/hapus

2. Generate QR Code
- QR Code otomatis dibuat saat data ditambahkan
- File QR tersimpan di folder /qr

Dapat ditampilkan di aplikasi

3. Scan QR Code Via Webcam
- Menggunakan kamera secara realtime
- QR dibaca otomatis
- Absensi dicatat ke data/log_absensi.csv

4. Grafik Absensi (Data Asli, Bukan Dummy)
- Grafik menampilkan:
- Jumlah absensi per hari
- Jumlah absensi per karyawan
- Interaktif menggunakan Streamlit Chart
- Data diambil langsung dari log_absensi.csv

5. Histori Absensi
- Menampilkan seluruh catatan absensi
- Dapat difilter berdasarkan:
    - ID karyawan
    - Nama
    - Tanggal
    - Data otomatis join dengan data_karyawan.csv



----- Pembagian Tugas ----- 
Nama	        Tugas
Anggota 1	    CRUD + QR Generator
Anggota 2	    Scanner + Absensi
Anggota 3	    Grafik + Dokumentasi