from deepface import DeepFace
import os
import cv2
import time
import json
import tempfile
from encryptor import decrypt_file
from email_notifier import send_email

def load_user_emails(file_name="user_emails.json"):
    """Kayıtlı kullanıcı e-postalarını yükle"""
    if os.path.exists(file_name):
        try:
            with open(file_name, "r", encoding="utf-8") as f:
                user_emails = json.load(f)
                print(f"user_emails.json dosyası okundu: {user_emails}")
                return user_emails
        except Exception as e:
            print(f"user_emails.json dosyası okunamadı: {e}")
            return {}
    else:
        print(f"user_emails.json dosyası bulunamadı.")
        return {}

def verify_user():
    """Kameradan yüz tanıması yap ve kullanıcıyı doğrula"""
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Kamera açılamadı.")
        return None
    
    cv2.namedWindow("Kameraya Bakın - SPACE: Çek / ESC: Çık", cv2.WINDOW_NORMAL)

    frame = None
    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        cv2.imshow("Kameraya Bakın - SPACE: Çek / ESC: Çık", frame)
        key = cv2.waitKey(1)

        if key == 27:  # ESC
            print("Kullanıcı işlemi iptal etti.")
            cap.release()
            cv2.destroyAllWindows()
            return None

        elif key == 32:  # SPACE
            for _ in range(5):
                ret, frame = cap.read()
            temp_image = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
            img_path = temp_image.name
            temp_image.close()
            try:
                if not cv2.imwrite(img_path, frame, [int(cv2.IMWRITE_PNG_COMPRESSION), 0]):
                    raise RuntimeError("Fotoğraf dosyaya yazılamadı.")
                print("Fotoğraf çekildi, doğrulama başlıyor...")
                break
            except Exception as e:
                print(f"Fotoğraf kaydı hatası: {e}")
                if os.path.exists(img_path):
                    os.remove(img_path)
                continue

    cap.release()
    cv2.destroyAllWindows()

    # Yüz tanıma işlemi
    dataset_path = "encrypted_faces"
    user_emails = load_user_emails()

    try:
        if not os.path.isdir(dataset_path):
            print(f"Yüz veri klasörü bulunamadı: {dataset_path}")
            if os.path.exists(img_path):
                os.remove(img_path)
            return None

        for user in os.listdir(dataset_path):
            user_folder = os.path.join(dataset_path, user)
            if not os.path.isdir(user_folder):
                continue
                
            match_count = 0  # başarılı eşleşme sayısı

            for enc_file in os.listdir(user_folder):
                if not enc_file.endswith(".enc"):
                    continue

                enc_path = os.path.join(user_folder, enc_file)
                decrypted_file = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
                temp_decrypted_path = decrypted_file.name
                decrypted_file.close()

                try:
                    decrypt_file(enc_path, temp_decrypted_path)

                    result = DeepFace.verify(
                        img1_path=img_path,
                        img2_path=temp_decrypted_path,
                        model_name="Facenet512",
                        distance_metric="cosine",
                        enforce_detection=True
                    )
                    
                    if os.path.exists(temp_decrypted_path):
                        os.remove(temp_decrypted_path)

                    if result["verified"] or result["distance"] < 0.45:
                        match_count += 1
                        if match_count >= 2:  # 2 eşleşme yeterli
                            print(f"Kullanıcı tanındı: {user}")
                            if os.path.exists(img_path):
                                os.remove(img_path)
                            return user

                except Exception as e:
                    print(f"Doğrulama hatası: {e}")
                    if os.path.exists(temp_decrypted_path):
                        try:
                            os.remove(temp_decrypted_path)
                        except:
                            pass
                    continue

        # Tanınmazsa
        if os.path.exists(img_path):
            os.remove(img_path)
        print("Kullanıcı tanınmadı.")
        os.makedirs("screenshots", exist_ok=True)
        
        if frame is not None:
            screenshot_path = os.path.join("screenshots", f"{int(time.time() * 1000)}.jpg")
            try:
                cv2.imwrite(screenshot_path, frame)
                print(f"Tanınmayan yüz kaydedildi: {screenshot_path}")

                # Kullanıcılara e-posta gönder
                if user_emails:
                    for user, email in user_emails.items():
                        print(f"{email} adresine e-posta gönderiliyor...")
                        try:
                            send_email(email, user, screenshot_path)
                        except Exception as e:
                            print(f"E-posta gönderme hatası ({email}): {e}")
                else:
                    print("E-posta gönderilemedi: Kayıtlı kullanıcı e-postası bulunamadı.")
            except Exception as e:
                print(f"Screenshot kaydı hatası: {e}")

        return None
    except Exception as e:
        print(f"Yüz tanıma hatası: {e}")
        if os.path.exists(img_path):
            try:
                os.remove(img_path)
            except:
                pass
        return None
