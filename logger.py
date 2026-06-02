import json
import os
from datetime import datetime

LOG_FILE = "log.json"

def log_event(user, status, action, disk):
    """Kullanıcı etkinliğini günlüğe kaydet"""
    try:
        log_entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "user": user,
            "status": status,
            "action": action,
            "disk": disk
        }

        logs = []
        if os.path.exists(LOG_FILE):
            try:
                with open(LOG_FILE, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        logs = json.loads(content)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Log dosyası okunurken hata: {e}")
                logs = []

        logs.append(log_entry)

        with open(LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(logs, f, indent=4, ensure_ascii=False)

        print(f"🔏 Loglandı: {log_entry}")
    except Exception as e:
        print(f"Loglanma hatası: {e}")
