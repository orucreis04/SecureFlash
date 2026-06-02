# SecureFlash

SecureFlash, yüz doğrulama ile USB erişim güvenliği sağlamayı hedefleyen Python tabanlı bir masaüstü uygulamasıdır.

## Platform Desteği

- Windows: Yüz doğrulama, loglama, e-posta bildirimi ve `diskpart` üzerinden USB gizleme/gösterme.
- Fedora/Linux: Yüz doğrulama, loglama, e-posta bildirimi ve takılı medya listeleme. USB gizleme Windows'a özeldir ve Linux'ta pasif kalır.

## Fedora Kurulum

Sistem paketleri:

```sh
sudo dnf install python3 python3-pip python3-tkinter
```

Sanal ortam:

```sh
python3 -m venv .venv-linux
source .venv-linux/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

Uygulamayı çalıştırma:

```sh
python main.py
```

## E-posta Bildirimi

E-posta göndermek için ortam değişkenlerini ayarlayın:

```sh
export SENDER_EMAIL="adresiniz@example.com"
export SENDER_PASSWORD="uygulama-sifreniz"
export SMTP_SERVER="smtp.gmail.com"
export SMTP_PORT="587"
```

İsterseniz `.env.example` dosyasını şablon olarak kullanabilirsiniz. Gerçek `.env` dosyası GitHub'a yüklenmemelidir.

## Güvenlik ve GitHub'a Hazırlık

Bu proje çalışma sırasında biyometrik yüz verisi, tanınmayan yüz ekran görüntüleri, cihaz listeleri, loglar ve şifreleme anahtarı üretir. Bu dosyalar kişisel veri sayılabileceği için GitHub'a yüklenmez.

Git dışında bırakılan başlıca dosyalar:

- `encrypted_faces/`
- `screenshots/`
- `secret.key`
- `log.json`
- `allowed_disks.json`
- `hidden_volumes.json`
- `user_emails.json`
- `.env`
- `build/`
- `dist/`

Yayın öncesi kontrol:

```sh
git status --short
git ls-files | rg 'secret.key|log.json|user_emails.json|allowed_disks.json|hidden_volumes.json|encrypted_faces/.+|screenshots/.+|\.env'
```

## Notlar

- DeepFace ilk kullanımda model dosyalarını indirebilir.
- Kamera erişimi için Fedora'da uygulamayı normal kullanıcı oturumunda çalıştırın.
- Windows'ta USB gizleme işlemleri yönetici yetkisi gerektirebilir.
