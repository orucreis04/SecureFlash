import cv2
import os

def create_user_folder(user_name):
    """Kullanıcı için klasör oluştur"""
    try:
        folder_path = os.path.join("encrypted_faces", user_name)
        os.makedirs(folder_path, exist_ok=True)
        return folder_path
    except Exception as e:
        print(f"Klasör oluşturma hatası: {e}")
        raise

def capture_face(user_name):
    """Kameradan yüz fotoğrafları çek ve kaydet"""
    try:
        folder = create_user_folder(user_name)
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            raise RuntimeError("Kamera açılamadı. Cihazda kamera olduğundan emin olun.")
        
        cv2.namedWindow("Yüzünüzü Ortalayın ve SPACE'e Basın", cv2.WINDOW_NORMAL)

        img_counter = 1

        while True:
            ret, frame = cap.read()
            if not ret:
                print("Kamera açılamadı veya frame alınamadı.")
                break

            cv2.imshow("Yüzünüzü Ortalayın ve SPACE'e Basın", frame)
            key = cv2.waitKey(1)

            if key % 256 == 27:  # ESC tuşu
                print("Çıkılıyor.")
                break
            elif key % 256 == 32:  # SPACE tuşu
                img_name = f"{folder}/face{img_counter}.jpg"
                cv2.imwrite(img_name, frame)
                print(f"{img_name} kaydedildi.")
                img_counter += 1

        cap.release()
        cv2.destroyAllWindows()
    except Exception as e:
        print(f"Yüz yakalama hatası: {e}")
        raise

if __name__ == "__main__":
    try:
        name = input("Kullanıcı adını girin: ")
        if not name:
            print("Geçerli bir kullanıcı adı girin.")
            exit(1)
        capture_face(name)
    except KeyboardInterrupt:
        print("\nİşlem iptal edildi.")
    except Exception as e:
        print(f"Hata: {e}")
