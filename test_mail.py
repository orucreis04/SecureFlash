import smtplib
import os
from email.mime.text import MIMEText

sender_email = os.getenv("SENDER_EMAIL")
sender_password = os.getenv("SENDER_PASSWORD")
recipient_email = os.getenv("TEST_RECIPIENT_EMAIL", sender_email)

if not sender_email or not sender_password or not recipient_email:
    raise SystemExit(
        "SENDER_EMAIL, SENDER_PASSWORD ve isteğe bağlı TEST_RECIPIENT_EMAIL ortam değişkenlerini ayarlayın."
    )

msg = MIMEText("Bu bir test e-postasıdır.")
msg["Subject"] = "Test"
msg["From"] = sender_email
msg["To"] = recipient_email

try:
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(sender_email, sender_password)
    server.sendmail(sender_email, recipient_email, msg.as_string())
    server.quit()
    print("✅ E-posta gönderildi!")
except Exception as e:
    print("❌ Hata:", e)
