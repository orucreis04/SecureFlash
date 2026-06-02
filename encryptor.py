from cryptography.fernet import Fernet
import os
import base64
import cv2
import numpy as np

KEY_FILE = "secret.key"

def generate_key():
    """Yeni bir şifreleme anahtarı oluştur ve kaydet"""
    try:
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
        print(f"Yeni anahtar oluşturuldu: {KEY_FILE}")
    except Exception as e:
        print(f"Anahtar oluşturma hatası: {e}")
        raise

def load_key():
    """Şifreleme anahtarını yükle veya oluştur"""
    if not os.path.exists(KEY_FILE):
        generate_key()
    try:
        with open(KEY_FILE, "rb") as f:
            return f.read()
    except Exception as e:
        print(f"Anahtar yükleme hatası: {e}")
        raise

def encrypt_file(image_path):
    """Görüntü dosyasını şifrele ve orijinal dosyayı sil"""
    try:
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Görüntü dosyası bulunamadı: {image_path}")
        
        key = load_key()
        fernet = Fernet(key)

        # read image and convert to bytes via base64
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Görüntü okunamadı: {image_path}")
            
        _, buffer = cv2.imencode(".png", image)
        img_bytes = buffer.tobytes()
        encrypted = fernet.encrypt(img_bytes)

        output_path = image_path + ".enc"
        with open(output_path, "wb") as f:
            f.write(encrypted)

        os.remove(image_path)
        print(f"Dosya başarıyla şifrelendi: {output_path}")
    except Exception as e:
        print(f"Şifreleme hatası: {e}")
        raise

def decrypt_file(encrypted_path, output_path):
    """Şifreli dosyayı çöz"""
    try:
        if not os.path.exists(encrypted_path):
            raise FileNotFoundError(f"Şifreli dosya bulunamadı: {encrypted_path}")
        
        key = load_key()
        fernet = Fernet(key)

        with open(encrypted_path, "rb") as f:
            encrypted = f.read()
        decrypted = fernet.decrypt(encrypted)

        # decode from memory (no write needed)
        nparr = np.frombuffer(decrypted, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            raise ValueError("Görüntü çözülemedi")

        cv2.imwrite(output_path, image)
        print(f"Dosya başarıyla çözüldü: {output_path}")
    except Exception as e:
        print(f"Şifre çözme hatası: {e}")
        raise
