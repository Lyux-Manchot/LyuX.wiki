# Issue 09 : Affichage de la version LyuX dans le Centre d'informations KDE (kinfocenter / About Distro)

**Statut** : Ouvert  
**Date d'ouverture** : 2026-11-22  
**Composants impactés** : `LyuX Client OS`, `/etc/os-release`, `kinfocenter` (KDE Plasma 6 / KF6)

---

## 1. Description du problème
Sur les postes clients LyuX, dans le menu des Paramètres Système de KDE Plasma (page *« À propos de ce système »* / `kinfocenter`), le nom affiché en en-tête reste sous la forme :
```text
LyuX Client OS 13
```
au lieu de la version applicative semver attendue :
```text
LyuX Client OS 1.0.0
```

## 2. Analyse technique
- Le module `kcm_about-distro.so` de KDE Plasma 6 s'appuie sur `KOSRelease` (fourni par `libKF6CoreAddons.so.6`).
- Selon la version de KDE Plasma 6 sous Debian 13 (Trixie), `kcm_about-distro` formate le titre avec la chaîne `@label %1 is the distro name, %2 is the version`.
- Dans le packaging Debian, `%1` correspond à `NAME` et `%2` peut se replier sur `VERSION_CODENAME` ou la détection interne Debian (`/etc/debian_version` valant `13.x`), ou ignorer `VERSION_ID` si la session est déjà en cache / D-Bus non redémarré.
- En parallèle, l'identification exacte en arrière-plan (scripts d'enrôlement, services systemd, API du serveur central, `/etc/lyux/version`, `/etc/os-release`) est correctement gérée en base et en API avec `1.0.0`.

## 3. Pistes de résolution
1. Harmoniser `/etc/debian_version` ou fournir un lien symbolique adapté si `KOSRelease` s'y réfère en fallback.
2. Définir des variables explicites dans `/etc/os-release` :
   - `NAME="LyuX Client OS"`
   - `VERSION="1.0.0 (Trixie)"`
   - `VERSION_ID="1.0.0"`
   - `PRETTY_NAME="LyuX Client OS 1.0.0"`
   - `DISTRIB_RELEASE="1.0.0"` (compatibilité lsb-release)
3. Intégrer un patch/hook lors de l'application des paquets LyuX pour s'assurer que le cache Plasma/D-Bus recharge les valeurs dès l'enrôlement.

---
**Priorité** : Moyenne / Cosmétique (le backend et l'API de gestion du parc gèrent déjà la version exacte `1.0.0`).
