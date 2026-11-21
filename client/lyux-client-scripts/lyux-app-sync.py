#!/usr/bin/env python3
"""
LyuX Client Software Distribution Agent
Synchronise les applications du poste client avec le catalogue LyuX-Server (Discover)
"""

import sys
import os
import json
import subprocess
import urllib.request
import urllib.error
import shutil
from pathlib import Path

SERVER_API_URL = "http://192.168.10.1:8000/api/v1/apps/client"
BIN_DIRS = ["/usr/bin", "/usr/local/bin", "/usr/games"]
APPLICATIONS_DIR = "/usr/share/applications"

def log(msg):
    print(f"[lyux-app-sync] {msg}", flush=True)

def fetch_catalog():
    try:
        req = urllib.request.Request(SERVER_API_URL, headers={"User-Agent": "LyuX-AppSync/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode('utf-8'))
    except Exception as e:
        log(f"Erreur connexion serveur ({SERVER_API_URL}) : {e}")
    return None

def is_pkg_installed(pkg_name):
    res = subprocess.run(["dpkg-query", "-W", "-f=${Status}", pkg_name], capture_output=True, text=True)
    return "install ok installed" in res.stdout

def find_app_binary(pkg_name):
    res = subprocess.run(["dpkg", "-L", pkg_name], capture_output=True, text=True)
    if res.returncode == 0:
        binaries = []
        for line in res.stdout.splitlines():
            p = line.strip()
            for bdir in BIN_DIRS:
                if p.startswith(bdir + "/") and os.path.isfile(p) and os.access(p, os.X_OK):
                    binaries.append(p)
        if binaries:
            for b in binaries:
                if os.path.basename(b).lower() == pkg_name.lower():
                    return b
            return binaries[0]
    return shutil.which(pkg_name)

def find_desktop_files(pkg_name):
    res = subprocess.run(["dpkg", "-L", pkg_name], capture_output=True, text=True)
    desktops = []
    if res.returncode == 0:
        for line in res.stdout.splitlines():
            p = line.strip()
            if p.startswith(APPLICATIONS_DIR) and p.endswith(".desktop") and os.path.isfile(p):
                desktops.append(p)
    return desktops

def apply_group_acl(file_path, allowed_groups, is_executable=True):
    if not os.path.exists(file_path):
        return

    # Si allowed_groups contient 'eleves' et 'enseignants' ou est vide -> ouvert à tous
    open_to_all = ("eleves" in allowed_groups and "enseignants" in allowed_groups) or ("all" in allowed_groups) or not allowed_groups

    if open_to_all:
        if is_executable:
            os.chmod(file_path, 0o755)
        else:
            os.chmod(file_path, 0o644)
        subprocess.run(["setfacl", "-b", file_path], capture_output=True)
        return

    # Nettoyer les ACL existantes
    subprocess.run(["setfacl", "-b", file_path], capture_output=True)

    perm_exec = "rx" if is_executable else "r"
    acl_parts = [
        f"u::{'rwx' if is_executable else 'rw-'}",
        "u:root:rwx" if is_executable else "u:root:rw-",
        "u:lyux-admin:rwx" if is_executable else "u:lyux-admin:rw-",
        "g::---",
        "o::---"
    ]

    for grp in allowed_groups:
        acl_parts.append(f"g:{grp}:{perm_exec}")

    acl_parts.append(f"m::{perm_exec}")
    acl_spec = ",".join(acl_parts)

    subprocess.run(["setfacl", "-m", acl_spec, file_path], capture_output=True)

def sync_applications():
    os.makedirs("/var/lib/lyux", exist_ok=True)
    catalog = fetch_catalog()
    if not catalog or "apps" not in catalog:
        log("Catalogue non disponible ou vide.")
        return

    apps = catalog["apps"]
    log(f"Synchronisation de {len(apps)} logiciels déclarés sur le serveur...")

    pkgs_to_install = []
    pkgs_to_remove = []

    for app in apps:
        pkg = app.get("package")
        deployed = app.get("deployed", False)
        if not pkg:
            continue

        installed = is_pkg_installed(pkg)
        if deployed and not installed:
            pkgs_to_install.append(pkg)
        elif not deployed and installed:
            pkgs_to_remove.append(pkg)

    if pkgs_to_install:
        log(f"Installation requise : {pkgs_to_install}")
        env = os.environ.copy()
        env["DEBIAN_FRONTEND"] = "noninteractive"
        cmd = ["apt-get", "install", "-y", "--no-install-recommends"] + pkgs_to_install
        res = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if res.returncode == 0:
            log(f"Installation réussie pour : {pkgs_to_install}")
        else:
            log(f"Erreur d'installation : {res.stderr[:200]}")

    for app in apps:
        pkg = app.get("package")
        deployed = app.get("deployed", False)
        allowed_groups = app.get("allowed_groups", [])

        if not deployed or not is_pkg_installed(pkg):
            continue

        binary = find_app_binary(pkg)
        if binary:
            apply_group_acl(binary, allowed_groups, is_executable=True)

        desktops = find_desktop_files(pkg)
        for d in desktops:
            apply_group_acl(d, allowed_groups, is_executable=False)

    log("Synchronisation des applications et droits terminée avec succès.")

if __name__ == "__main__":
    sync_applications()
