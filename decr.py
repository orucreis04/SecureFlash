from encryptor import decrypt_file
import sys

def main():
    if len(sys.argv) < 3:
        print("Kullanım: python decr.py <şifreli_dosya_yolu> <çıktı_dosyası_yolu>")
        print("Örnek: python decr.py encrypted_faces/user/image.png.enc output.png")
        sys.exit(1)
    
    enc_path = sys.argv[1]
    output_path = sys.argv[2]
    
    try:
        decrypt_file(enc_path, output_path)
        print(f"Dosya başarıyla çözüldü: {output_path}")
    except FileNotFoundError:
        print(f"Hata: {enc_path} dosyası bulunamadı.")
        sys.exit(1)
    except Exception as e:
        print(f"Çözme hatası: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
