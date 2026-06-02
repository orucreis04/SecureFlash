import tkinter as tk
from tkinter import messagebox, scrolledtext, Toplevel, simpledialog
from verify_user import verify_user
from usb_control import (
    get_removable_disks,
    get_usb_control_status,
    is_usb_control_supported,
    load_hidden_volumes,
    process_disks,
    unhide_drive_windows,
)
from logger import log_event
from encryptor import encrypt_file
import threading
import psutil
import time
import json
import os
import re
import tempfile
from PIL import Image, ImageTk
import cv2
import platform


def detect_usb():
    if not is_usb_control_supported():
        return None

    # Takılı olan removable volume'ları `diskpart` ile kontrol et
    volumes = []
    script_path = None

    try:
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            script_path = f.name
            f.write("list volume")

        result = os.popen(f'diskpart /s "{script_path}"').read()
    except Exception as e:
        print(f"USB algılama hatası: {e}")
        return None
    finally:
        if script_path and os.path.exists(script_path):
            try:
                os.remove(script_path)
            except OSError:
                pass

    for line in result.splitlines():
        if "Removable" in line or "Çıkarılabilir" in line:
            parts = line.strip().split()
            if len(parts) >= 3 and parts[0].lower().startswith("volume"):
                letter = parts[2].rstrip(":").upper()
                if re.fullmatch(r"[A-Z]", letter):
                    volumes.append(letter)

    return volumes[0] if volumes else None


def get_internal_disks():
    internal_disks = []
    for part in psutil.disk_partitions(all=False):
        if "cdrom" in part.opts or part.fstype == '':
            continue
        if platform.system() == "Windows":
            device = part.device
            if not device.startswith("\\"):
                internal_disks.append(device)
    return internal_disks


def save_disks_to_file(disk_list, file_name="allowed_disks.json"):
    with open(file_name, "w") as f:
        json.dump(disk_list, f, indent=4)
    print(f"{file_name} dosyasına kaydedildi.")
    messagebox.showinfo("Başarılı", "Dahili diskler başarıyla kaydedildi!")


def save_user_email(user_name, email, file_name="user_emails.json"):
    user_emails = {}
    if os.path.exists(file_name):
        with open(file_name, "r") as f:
            try:
                user_emails = json.load(f)
            except:
                user_emails = {}

    user_emails[user_name] = email
    with open(file_name, "w") as f:
        json.dump(user_emails, f, indent=4)
    print(f"{user_name} için e-posta {file_name} dosyasına kaydedildi.")


# --- Ana Uygulama ---
class USBAccessApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Biyometrik USB Güvenlik Sistemi")
        self.root.geometry("500x460")
        self.root.configure(bg="#f0f0f0")
        self.root.resizable(False, False)

        self.title_label = tk.Label(root, text="USB Erişim Kontrol", font=("Segoe UI", 18, "bold"), bg="#f0f0f0",
                                    fg="#2c3e50")
        self.title_label.pack(pady=10)

        self.status_label = tk.Label(root, text="USB bekleniyor...", font=("Segoe UI", 14), bg="#f0f0f0", fg="#34495e")
        self.status_label.pack(pady=10)

        self.retry_button = tk.Button(root, text="Yüz Tanıma Başlat", font=("Segoe UI", 12),
                                      command=self.start_verification, state="disabled", bg="#3498db", fg="white",
                                      padx=10, pady=5)
        self.retry_button.pack(pady=10)

        self.log_button = tk.Button(root, text="Logları Görüntüle", font=("Segoe UI", 10), command=self.show_logs,
                                    bg="#2ecc71", fg="white", padx=8, pady=4)
        self.log_button.pack(pady=5)

        self.screenshot_button = tk.Button(root, text="Tanınmayan Yüzler", font=("Segoe UI", 10),
                                           command=self.show_screenshots, bg="#e67e22", fg="white", padx=8, pady=4)
        self.screenshot_button.pack(pady=5)

        self.admin_button = tk.Button(root, text="Yeni Kullanıcı Ekle", font=("Segoe UI", 10),
                                      command=self.add_new_user, bg="#9b59b6", fg="white", padx=8, pady=4)
        self.admin_button.pack(pady=5)

        self.disk_button = tk.Button(root, text="Dahili Diskleri Kaydet", font=("Segoe UI", 10),
                                     command=self.save_internal_disks, bg="#34495e", fg="white", padx=8, pady=4)
        self.disk_button.pack(pady=5)

        self.start_usb_thread()

    def update_status(self, text, fg):
        self.root.after(0, lambda: self.status_label.config(text=text, fg=fg))

    def set_retry_enabled(self, enabled):
        state = "normal" if enabled else "disabled"
        self.root.after(0, lambda: self.retry_button.config(state=state))

    def save_internal_disks(self):
        disks = get_internal_disks()
        save_disks_to_file(disks)

    def start_usb_thread(self):
        thread = threading.Thread(target=self.wait_for_usb)
        thread.daemon = True
        thread.start()

    def wait_for_usb(self):
        if not is_usb_control_supported():
            self.update_status(get_usb_control_status(), "#8e44ad")
            self.set_retry_enabled(True)
            return

        while True:
            usb_letter = detect_usb()
            if usb_letter:
                break
            time.sleep(2)

        self.update_status("USB tespit edildi.\nYüz tanıma başlatılıyor...", "#2980b9")
        self.root.after(0, self.start_verification)

    def start_verification(self):
        usb_disks = get_removable_disks()
        hidden = load_hidden_volumes()

        if is_usb_control_supported() and not usb_disks and not hidden:
            self.update_status("USB takılı değil. Tanıma başlatılamaz.", "red")
            self.set_retry_enabled(True)
            return

        self.update_status("Kameraya bakın, tanıma başlıyor...", "#e67e22")
        self.set_retry_enabled(False)

        def run_verification():
            user = verify_user()
            if user:
                self.update_status(f"Erişim verildi: {user}", "#27ae60")

                if is_usb_control_supported():
                    for hidden_letter in load_hidden_volumes():
                        unhide_drive_windows(hidden_letter)

                    process_disks(user_verified=True)
                for disk in get_removable_disks():
                    action = "usb_unlocked" if is_usb_control_supported() else "identity_verified"
                    log_event(user, "verified", action, disk)
                if not get_removable_disks():
                    log_event(user, "verified", "identity_verified", platform.system())
            else:
                self.update_status("Tanınmayan kullanıcı, erişim reddedildi.", "#c0392b")
                if is_usb_control_supported():
                    process_disks(user_verified=False)
                for disk in get_removable_disks():
                    action = "usb_hidden" if is_usb_control_supported() else "identity_denied"
                    log_event("unknown", "denied", action, disk)
                if not get_removable_disks():
                    log_event("unknown", "denied", "identity_denied", platform.system())

            self.set_retry_enabled(True)

        threading.Thread(target=run_verification).start()

    def show_logs(self):
        log_win = Toplevel(self.root)
        log_win.title("Log Kayıtları")
        log_win.geometry("600x400")
        log_win.configure(bg="#ffffff")
        text_area = scrolledtext.ScrolledText(log_win, wrap=tk.WORD, font=("Segoe UI", 10))
        text_area.pack(expand=True, fill='both', padx=10, pady=10)
        try:
            with open("log.json", "r", encoding="utf-8") as f:
                logs = json.load(f)
                for entry in logs:
                    line = f"[{entry.get('timestamp', 'N/A')}] {entry.get('user', 'N/A')} - {entry.get('status', 'N/A')} - {entry.get('action', 'N/A')} ({entry.get('disk', 'N/A')})\n"
                    text_area.insert(tk.END, line)
        except FileNotFoundError:
            text_area.insert(tk.END, "Log dosyası bulunamadı.")
        except json.JSONDecodeError:
            text_area.insert(tk.END, "Log dosyası okunamadı (geçersiz JSON).")
        except Exception as e:
            text_area.insert(tk.END, f"Log dosyası okunamadı: {e}")

    def show_screenshots(self):
        ss_win = Toplevel(self.root)
        ss_win.title("Tanınmayan Yüzler")
        ss_win.geometry("620x500")
        ss_win.configure(bg="#ffffff")
        canvas = tk.Canvas(ss_win, bg="#ffffff")
        canvas.pack(expand=True, fill="both")
        row = 0
        col = 0
        path = "screenshots"
        if not os.path.exists(path):
            tk.Label(canvas, text="Hiç tanınmayan yüz kaydı bulunamadı.", font=("Segoe UI", 12), bg="#ffffff").pack(
                pady=20)
            return
        try:
            for filename in sorted(os.listdir(path), reverse=True):
                if filename.endswith(".jpg"):
                    try:
                        img_path = os.path.join(path, filename)
                        img = Image.open(img_path)
                        img = img.resize((140, 140))
                        img_tk = ImageTk.PhotoImage(img)
                        panel = tk.Label(canvas, image=img_tk)
                        panel.image = img_tk
                        panel.grid(row=row, column=col, padx=10, pady=10)
                        label = tk.Label(canvas, text=filename, font=("Segoe UI", 8), bg="#ffffff")
                        label.grid(row=row + 1, column=col)
                        col += 1
                        if col > 3:
                            col = 0
                            row += 2
                    except Exception as e:
                        print(f"Görüntü yükleme hatası ({filename}): {e}")
                        continue
        except Exception as e:
            print(f"Screenshot klasörü okuma hatası: {e}")

    def add_new_user(self):
        name = simpledialog.askstring("Yeni Kullanıcı", "Kullanıcı adını girin:")
        if not name or not name.strip():
            messagebox.showerror("Hata", "Geçerli bir kullanıcı adı girin.")
            return

        email = simpledialog.askstring("Yeni Kullanıcı", "Kullanıcı e-posta adresini girin:")
        if not email or "@" not in email:
            messagebox.showerror("Hata", "Geçerli bir e-posta adresi girin.")
            return

        try:
            save_user_email(name, email)

            folder_path = os.path.join("encrypted_faces", name)
            os.makedirs(folder_path, exist_ok=True)

            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                messagebox.showerror("Hata", "Kamera açılamadı.")
                return

            messagebox.showinfo("Bilgilendirme",
                                "Yüzünüzü kameraya gösterin.\nHer SPACE basışta bir fotoğraf çekilecek.\nESC ile kayıt işlemi bitecek.")

            photo_count = 0

            while True:
                ret, frame = cap.read()
                if not ret:
                    continue

                cv2.imshow("Yeni Kullanıcı Kaydı - SPACE: Çek / ESC: Çık", frame)
                key = cv2.waitKey(1)

                if key == 27:
                    break

                elif key == 32:
                    timestamp = int(time.time() * 1000)
                    temp_path = os.path.join(folder_path, f"{timestamp}.png")
                    try:
                        cv2.imwrite(temp_path, frame, [int(cv2.IMWRITE_PNG_COMPRESSION), 0])
                        encrypt_file(temp_path)
                        photo_count += 1
                        print(f"{name} için {photo_count}. fotoğraf kaydedildi.")
                    except Exception as e:
                        print("Şifreleme hatası:", e)
                        messagebox.showerror("Hata", f"Fotoğraf şifrelenemedi: {e}")

            cap.release()
            cv2.destroyAllWindows()
            messagebox.showinfo("Kayıt Tamamlandı", 
                              f"{name} adlı kullanıcı için toplam {photo_count} fotoğraf kaydedildi.")
        except Exception as e:
            print(f"Kullanıcı ekleme hatası: {e}")
            messagebox.showerror("Hata", f"Kullanıcı eklenirken hata oluştu: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = USBAccessApp(root)
    root.mainloop()
