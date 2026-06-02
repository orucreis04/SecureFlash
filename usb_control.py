import psutil
import json
import os
import platform
import re
import subprocess
import tempfile
from logger import log_event

SUPPORTED_USB_CONTROL_PLATFORM = "Windows"


def is_usb_control_supported():
    return platform.system() == SUPPORTED_USB_CONTROL_PLATFORM


def get_usb_control_status():
    if is_usb_control_supported():
        return "USB kilitleme aktif."
    return "USB kilitleme bu işletim sisteminde pasif; yüz tanıma ve loglama kullanılabilir."


def get_removable_disks():
    """Takılı taşınabilir diskleri platforma uygun şekilde listele."""
    disks = []
    for part in psutil.disk_partitions(all=False):
        device = part.device
        mountpoint = part.mountpoint

        if platform.system() == "Windows":
            if part.fstype and re.match(r"^[D-Z]:\\?$", device, re.IGNORECASE):
                disks.append(device)
        else:
            if mountpoint.startswith(("/media/", "/run/media/", "/mnt/")):
                disks.append(mountpoint)

    return disks


def load_allowed_disks():
    """İzin verilen diskleri yükle"""
    try:
        with open("allowed_disks.json", "r", encoding="utf-8") as f:
            content = f.read().strip()
            return json.loads(content) if content else []
    except FileNotFoundError:
        print("allowed_disks.json dosyası bulunamadı.")
        return []
    except (json.JSONDecodeError, OSError) as e:
        print(f"Disk yükleme hatası: {e}")
        return []

def load_hidden_volumes():
    """Gizli birimleri yükle"""
    if os.path.exists("hidden_volumes.json"):
        try:
            with open("hidden_volumes.json", "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content == "":
                    return []
                return json.loads(content)
        except Exception as e:
            print(f"Gizli birim yükleme hatası: {e}")
            return []
    return []

def save_hidden_volumes(hidden_list):
    """Gizli birimleri kaydet"""
    try:
        with open("hidden_volumes.json", "w", encoding="utf-8") as f:
            json.dump(hidden_list, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"Gizli birim kayıt hatası: {e}")

def get_removable_volumes():
    """Çıkarılabilir birimleri listele"""
    if not is_usb_control_supported():
        return []

    volumes = []
    output_path = None
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as script:
            script.write("list volume")
            script_path = script.name

        output_file = tempfile.NamedTemporaryFile("r", suffix=".txt", delete=False, encoding="utf-8")
        output_path = output_file.name
        output_file.close()

        with open(output_path, "w", encoding="utf-8") as output:
            subprocess.run(["diskpart", "/s", script_path], stdout=output, stderr=subprocess.STDOUT, check=False)

        with open(output_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()

        for line in lines:
            if "Removable" in line or "Çıkarılabilir" in line:
                parts = line.strip().split()
                if len(parts) >= 2 and parts[0].lower().startswith("volume") and parts[1].isdigit():
                    volumes.append(parts[1])
    except Exception as e:
        print(f"Birim listesi hatası: {e}")
    finally:
        for path in (locals().get("script_path"), output_path):
            if path and os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass

    return volumes

def hide_drive_windows(letter):
    """Windows'ta USB sürücüsünü gizle"""
    if not is_usb_control_supported():
        return

    try:
        letter = letter.rstrip(":\\").upper()
        if not re.fullmatch(r"[A-Z]", letter):
            print(f"Geçersiz sürücü harfi: {letter}")
            return

        print(f"{letter}: USB sürücüsü gizleniyor...")
        script = f"""
select volume {letter}
remove letter={letter}
"""
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            script_path = f.name
            f.write(script)

        result = subprocess.run(["diskpart", "/s", script_path], check=False).returncode

        if os.path.exists(script_path):
            os.remove(script_path)

        if result == 0:
            hidden = load_hidden_volumes()
            if letter not in hidden:
                hidden.append(letter)
                save_hidden_volumes(hidden)
            print(f"{letter}: erişim engellendi.")
        else:
            print(f"{letter}: erişim engellenemedi.")
    except Exception as e:
        print(f"Sürücü gizleme hatası: {e}")

def unhide_drive_windows(letter):
    """Windows'ta USB sürücüsünü geri göster"""
    if not is_usb_control_supported():
        return

    try:
        letter = letter.rstrip(":\\").upper()
        if not re.fullmatch(r"[A-Z]", letter):
            print(f"Geçersiz sürücü harfi: {letter}")
            return

        print(f"{letter}: USB sürücüsü aranıyor...")

        volumes = get_removable_volumes()
        for volume_num in volumes:
            script = f"""
select volume {volume_num}
assign letter={letter}
"""
            with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
                script_path = f.name
                f.write(script)

            result = subprocess.run(["diskpart", "/s", script_path], check=False).returncode

            if os.path.exists(script_path):
                os.remove(script_path)

            if result == 0:
                print(f"{letter}: USB sürücüsü başarıyla geri bağlandı.")
                hidden = load_hidden_volumes()
                if letter in hidden:
                    hidden.remove(letter)
                    save_hidden_volumes(hidden)
                return

        print(f"{letter}: USB sürücüsü bulunamadı.")
    except Exception as e:
        print(f"Sürücü gösterme hatası: {e}")

def process_disks(user_verified):
    """USB disklerini işle (gizle veya göster)"""
    if not is_usb_control_supported():
        return

    try:
        allowed_disks = load_allowed_disks()
        partitions = psutil.disk_partitions()
        hidden = load_hidden_volumes()

        if user_verified:
            for letter in hidden:
                unhide_drive_windows(letter)
            return

        for part in partitions:
            disk = part.device
            if len(disk) > 0:
                letter = disk.rstrip(":\\").upper()
                if disk not in allowed_disks:
                    hide_drive_windows(letter)
    except Exception as e:
        print(f"Disk işleme hatası: {e}")

