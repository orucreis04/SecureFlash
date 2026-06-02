import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from datetime import datetime

def send_email(recipient_email, user_name, image_path=None):
    # Ortam değişkenlerinden kimlik bilgilerini oku
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    
    # Kimlik bilgileri eksikse hata ver
    if not sender_email or not sender_password:
        print("Hata: Ortam değişkenleri ayarlanmamış.")
        print("Lütfen SENDER_EMAIL ve SENDER_PASSWORD değişkenlerini ayarlayın.")
        return

    subject = "Flaş Belleğe İzinsiz Giriş Uyarısı"
    body = f"""
    Sayın {user_name},

    Flaş belleğinize izinsiz bir erişim denemesi tespit edildi.
    Tarih ve Saat: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    Tanınmayan yüzün ekran görüntüsü ektedir.

    Lütfen güvenlik ayarlarınızı kontrol edin veya bu sizin girişiminiz değilse yöneticiyle iletişime geçin.

    Saygılarımızla,
    Biyometrik USB Güvenlik Sistemi
    """

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    # 📎 Ekran görüntüsü ekleniyor
    if image_path and os.path.exists(image_path):
        try:
            with open(image_path, "rb") as f:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename="{os.path.basename(image_path)}"')
                msg.attach(part)
            print(f"Ekran görüntüsü eklendi: {image_path}")
        except Exception as e:
            print(f"Ekran görüntüsü eklenemedi: {e}")

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, recipient_email, msg.as_string())
        server.quit()
        print(f"{recipient_email} adresine izinsiz erişim için e-posta gönderildi.")
    except Exception as e:
        print(f"{recipient_email} adresine e-posta gönderilemedi: {e}")