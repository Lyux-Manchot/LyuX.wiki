#!/usr/bin/env python3
"""
LyuX Client Storage & User Retention Manager
Gère intelligemment le stockage disque du client, protège les comptes réguliers
et rapporte les statistiques d'utilisation au serveur central.
"""

import sys
import os
import json
import time
import datetime
import shutil
import subprocess
import urllib.request
import urllib.error
import pwd

SERVER_REPORT_URL = "http://192.168.10.1:8000/api/v1/clients/storage-report"
STATS_FILE = "/var/lib/lyux/client-user-stats.json"
HOSTNAME = subprocess.run(["hostname"], capture_output=True, text=True).stdout.strip() or "LyuX-C14-PC02"

DISK_THRESHOLD_PERCENT = 80
DISK_MIN_FREE_GB = 4.0

def log(msg):
    print(f"[lyux-storage] {msg}", flush=True)

def load_user_stats():
    os.makedirs("/var/lib/lyux", exist_ok=True)
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as fp:
                return json.load(fp)
        except Exception:
            pass
    return {}

def save_user_stats(stats):
    try:
        with open(STATS_FILE, "w", encoding="utf-8") as fp:
            json.dump(stats, fp, indent=2, ensure_ascii=False)
    except Exception as e:
        log(f"Erreur sauvegarde stats : {e}")

def get_disk_info():
    usage = shutil.disk_usage("/")
    total_gb = round(usage.total / (1024 ** 3), 1)
    used_gb = round(usage.used / (1024 ** 3), 1)
    free_gb = round(usage.free / (1024 ** 3), 1)
    percent = int((usage.used / usage.total) * 100)
    return total_gb, used_gb, free_gb, percent

def update_user_activity(stats):
    """Analyse les connexions SDDM et /usr/bin/last pour mettre à jour les statistiques de fréquence."""
    found_users = set()

    # 1. Analyser la sortie de 'last'
    try:
        res = subprocess.run(["last", "-w"], capture_output=True, text=True)
        if res.returncode == 0:
            for line in res.stdout.splitlines():
                parts = line.split()
                if not parts:
                    continue
                username = parts[0]
                if username in ["reboot", "wtmp", "root", "lyux-admin"]:
                    continue

                try:
                    p = pwd.getpwnam(username)
                    if p.pw_uid >= 1000:
                        found_users.add(username)
                except KeyError:
                    pass
    except Exception as e:
        log(f"Erreur last : {e}")

    # 2. Vérifier tous les comptes utilisateurs du lycée enregistrés
    try:
        for p in pwd.getpwall():
            if 1001 <= p.pw_uid <= 60000:
                uname = p.pw_name
                # Si l'utilisateur a un dossier ou a été vu
                home_path = f"/home/{uname}"
                if uname in found_users or os.path.exists(home_path):
                    if uname not in stats:
                        stats[uname] = {
                            "username": uname,
                            "login_count": 1 if uname in found_users else 0,
                            "last_login": datetime.datetime.now().isoformat() if uname in found_users else None,
                            "is_frequent": True if uname in found_users else False,
                            "local_cache_mb": 0.0
                        }
                    elif uname in found_users:
                        stats[uname]["login_count"] = stats[uname].get("login_count", 0) + 1
                        stats[uname]["last_login"] = datetime.datetime.now().isoformat()
                        stats[uname]["is_frequent"] = True
    except Exception as e:
        log(f"Erreur pwd.getpwall : {e}")

    # 3. Mesurer les caches locaux
    for uname, data in stats.items():
        cache_dir = f"/home/{uname}/.cache"
        size_mb = 0.0
        if os.path.exists(cache_dir):
            try:
                du_res = subprocess.run(["du", "-sm", cache_dir], capture_output=True, text=True)
                if du_res.returncode == 0:
                    size_mb = float(du_res.stdout.split()[0])
            except Exception:
                pass
        data["local_cache_mb"] = round(size_mb, 1)

    return stats

def perform_smart_cleanup(stats, total_gb, used_gb, free_gb, percent):
    cleaned_mb = 0.0
    needs_cleanup = (percent >= DISK_THRESHOLD_PERCENT) or (free_gb < DISK_MIN_FREE_GB)

    if not needs_cleanup:
        log(f"Espace disque sain : {percent}% utilisé ({free_gb} Go libres). Aucun nettoyage requis.")
        return 0.0

    log(f"Espace disque faible ({percent}% utilisé, {free_gb} Go libres). Déclenchement du nettoyage intelligent...")

    # Niveau 1 : Nettoyage système
    try:
        subprocess.run(["apt-get", "clean"], capture_output=True)
        subprocess.run(["journalctl", "--vacuum-time=3d"], capture_output=True)
        log("Nettoyage apt et journalctl effectué.")
    except Exception as e:
        log(f"Erreur nettoyage système : {e}")

    # Niveau 2 : Nettoyage des caches UNIQUEMENT pour les comptes NON fréquents
    for username, data in stats.items():
        is_frequent = data.get("is_frequent", False)
        if is_frequent:
            log(f"Compte régulier protégé : '{username}' (conservé sans altération).")
            continue

        user_cache = f"/home/{username}/.cache"
        if os.path.exists(user_cache):
            for sub in ["thumbnails", "mozilla", "chromium", "google-chrome"]:
                target = os.path.join(user_cache, sub)
                if os.path.exists(target):
                    try:
                        shutil.rmtree(target, ignore_errors=True)
                        log(f"Cache purgé pour compte inactif '{username}' : {sub}")
                        cleaned_mb += 120.0
                    except Exception:
                        pass

    return cleaned_mb

def send_report_to_server(total_gb, used_gb, free_gb, percent, stats, cleaned_mb):
    users_list = []
    for u in stats.values():
        users_list.append({
            "username": u.get("username"),
            "login_count": u.get("login_count", 0),
            "last_login": u.get("last_login"),
            "is_frequent": u.get("is_frequent", False),
            "local_cache_mb": u.get("local_cache_mb", 0.0)
        })

    payload = {
        "hostname": HOSTNAME,
        "disk_total_gb": total_gb,
        "disk_used_gb": used_gb,
        "disk_free_gb": free_gb,
        "disk_percent": percent,
        "users": users_list,
        "cleaned_space_mb": cleaned_mb,
        "last_check": datetime.datetime.now().isoformat()
    }

    try:
        req = urllib.request.Request(
            SERVER_REPORT_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": "LyuX-StorageManager/1.0"}
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            if resp.status == 200:
                log("Rapport de stockage et statistiques envoyé au serveur LyuX.")
    except Exception as e:
        log(f"Impossible d'envoyer le rapport au serveur : {e}")

def main():
    stats = load_user_stats()
    stats = update_user_activity(stats)
    save_user_stats(stats)

    total_gb, used_gb, free_gb, percent = get_disk_info()
    cleaned_mb = perform_smart_cleanup(stats, total_gb, used_gb, free_gb, percent)

    send_report_to_server(total_gb, used_gb, free_gb, percent, stats, cleaned_mb)

if __name__ == "__main__":
    main()
