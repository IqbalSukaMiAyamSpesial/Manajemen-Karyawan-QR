import os
import qrcode
from io import BytesIO
from pyzbar import pyzbar
import cv2
import numpy as np

# generate QR dari id, simpan di folder qr
def generate_qr(master_file, qr_folder, id_value):
    ensure_qr_folder(qr_folder)
    img = qrcode.make(str(id_value))
    path = os.path.join(qr_folder, f"qr_{id_value}.png")
    img.save(path)
    return path

def ensure_qr_folder(qr_folder):
    if not os.path.exists(qr_folder):
        os.makedirs(qr_folder)

def remove_qr(qr_folder, id_value):
    path = os.path.join(qr_folder, f"qr_{id_value}.png")
    if os.path.exists(path):
        os.remove(path)
        return True
    return False

# scan gambar bytes (uploaded) untuk dapatkan id
def scan_image_decode(image_bytes):
    # menerima bytes dari uploaded file
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        barcodes = pyzbar.decode(img)
        for bc in barcodes:
            data = bc.data.decode('utf-8')
            return data
        return None
    except Exception:
        return None

# scan via webcam — membuka window opencv (offline)
def scan_from_camera(max_frames=1000):
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return None
        found = None
        frames = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            barcodes = pyzbar.decode(frame)
            for bc in barcodes:
                found = bc.data.decode('utf-8')
                # tampilkan kotak di layar
                (x, y, w, h) = bc.rect
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(frame, str(found), (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,255,0), 2)
                break
            cv2.imshow('Scan QR - Tekan q untuk selesai', frame)
            if found:
                break
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            frames += 1
            if frames > max_frames:
                break
        cap.release()
        cv2.destroyAllWindows()
        return found
    except Exception:
        return None