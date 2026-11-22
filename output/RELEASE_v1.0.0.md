# Release Note : LyuX Client OS v1.0.0 (Autonomous Installer ISO)

**Date** : 22 Novembre 2026  
**Édition** : LyuX Client OS (Poste Élève / Salle de classe)  
**Version** : `1.0.0`  
**Build** : `20261122`  
**Base** : Debian GNU/Linux 13 (Trixie) + KDE Plasma 6  

---

## 1. Fichiers de la Release
| Fichier | Taille | Empreinte SHA-256 | Description |
|---------|--------|-------------------|-------------|
| `lyux-client-autonomous-installer.iso` | 3,4 Go (3 646 717 952 octets) | `9CFD04335AC928373C6A9B3F393C92C49446E8197DE150E3A57FA6893EBD40FF` | ISO bootable hybride (MBR/UEFI) d'installation automatisée |
| `lyux-installer.sh` | 24 Ko | Script principal de déploiement guidé sous Whiptail |
| `create-overlay-iso.sh` | 6 Ko | Script de génération de l'overlay live et recompilation |

---

## 2. Nouveautés & Fonctionnalités Majeures

### Déploiement Autonome & Détection Réseau
- **Détection dynamique du serveur LyuX** : Scanne le réseau local pour localiser le serveur central (port 8000). Saisie manuelle possible en cas de sous-réseau spécifique.
- **Métadonnées centralisées** : L'installateur interroge l'API du serveur pour lister les bâtiments (`/api/v1/buildings`) et les salles (`/api/v1/rooms`). Si le serveur n'est pas joignable, l'installation est sécurisée et bloquée.
- **Suggestion automatique du nom d'hôte** : Requête sur `/api/v1/enroll/suggest-hostname` selon la salle choisie (ex: `C12-PC02`).
- **Configuration réseau personnalisée** : Prise en charge intégrale de l'IP Statique (IP, masque, passerelle, DNS) ou DHCP automatique, avec injection directe dans NetworkManager (`lyux-lan.nmconnection`).

### Robustesse Matérielle & Disque
- **Correction de la concurrence d'E/S de bloc (`fsconfig Can't open blockdev`)** : Synchronisation noyau explicite (`sync`, `udevadm settle`, `partprobe`) et boucle de détection avant partitionnement et formatage.
- **Extraction SquashFS haute performance** : Décompression directe par `unsquashfs` multithreadé depuis le média live.
- **Amorçage GRUB MBR universel** : Installation directe via `grub-install` et mise à jour dynamique des UUIDs disques.

### Intégration Système & Versioning
- **Identification officielle** : Fichier dédié `/etc/lyux/version` et branding dans `/etc/os-release`.
- **Enrôlement automatique** : Notification `POST /api/v1/parc/enroll` au serveur dès la fin du déploiement avec les coordonnées complètes de la machine.
- **Outil d'administration locale** : Commande CLI `/usr/local/bin/lyux-info`.

---

## 3. Gestion Centralisée du Parc & Mises à Jour (Admin Panel Cockpit)
- **Détection d'état réel par ping** : Fin des faux états "en ligne". L'état d'un poste (Allumé / Éteint) et sa session sont audités en direct sur le sous-réseau.
- **Suivi des versions & Builds** : Visualisation claire de la version déployée (`1.0.0`), du statut de mise à jour (*À jour* / *Mise à jour requise*) et de l'activation des mises à jour automatiques au démarrage.
- **Diffusion centralisée** : Déclenchement d'ordres de mise à jour du parc depuis le Cockpit (`/api/v1/apps/deploy`) exploitant le proxy de cache APT local (port 3142).
