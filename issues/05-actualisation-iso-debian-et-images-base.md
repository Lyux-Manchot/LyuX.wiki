# Issue #5 : Actualisation de l'ISO source Debian et rafraîchissement des paquets de base

## 📌 Contexte et Besoin Utilisateur
L'ISO actuelle `debian-netinst.iso` (utilisée pour créer les postes et le serveur) télécharge des paquets qui ont déjà été mis à jour par les dépôts Debian officiels (Debian 12 Bookworm / 13 Trixie). Dès le premier démarrage, les postes détectent donc des dizaines de mises à jour système en attente.

---

## 🛠️ Architecture & Solution Technique

### 1. Mise à jour de l'ISO d'installation officielle
* Télécharger la dernière image officielle Debian stable `netinst` (ex: Debian 12.8.x / 13) dans `os-builder/lyux-lab-vm/iso/`.
* Mettre à jour le script de construction d'image `os-builder/lyux-iso-builder/build-iso.sh` pour intégrer directement la dernière révision.

### 2. Intégration du cache local pendant l'installation
* Dans les fichiers `preseed` (`debian_preseed_auto.cfg` et `debian_server_preseed_auto.cfg`) :
  * Configurer la directive `d-i mirror/http/proxy string http://192.168.10.1:3142/`
  * Ainsi, même lors de l'installation initiale d'un nouveau poste, tous les paquets à jour sont servis depuis le cache local du serveur central au lieu d'être re-téléchargés depuis Internet.

### 3. Image disque « Master Dorée » (Golden Master)
* Pour un déploiement massif d'une flotte de 100+ PC en lycée sans devoir installer chaque machine par le réseau :
  * Préparer une image disque master compressée (`.qcow2` ou clone Clonezilla) déjà 100% à jour.
  * L'installation se fait alors par simple clonage multicast en moins de 4 minutes par salle.

---

## 📋 Critères d'Acceptation
- [ ] L'ISO Debian source est mise à jour avec la dernière révision officielle.
- [ ] Une nouvelle machine déployée ne présente aucune mise à jour en attente dès son premier démarrage.
- [ ] Les scripts `build-iso.sh` et de preseed utilisent automatiquement le proxy local APT.
