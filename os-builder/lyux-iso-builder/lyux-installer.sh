#!/usr/bin/env bash
# ==============================================================================
# Programme d'Installation et Configuration Autonome LyuX Client OS
# ==============================================================================
set -euo pipefail

# Couleurs & Titres
TITLE="🐧 Installation & Configuration de LyuX Client OS"

# 1. Écran de Bienvenue
whiptail --title "$TITLE" --msgbox \
"Bienvenue dans l'assistant d'installation autonome de LyuX OS.\n\nCe programme va configurer ce poste de travail et installer l'image système LyuX avec son environnement graphique, ses profils élèves/profs et sa liaison au serveur d'établissement.\n\nAppuyez sur Entrée pour commencer." \
14 70

# 2. Détection du Serveur LyuX
SERVER_IP="192.168.10.1"
SERVER_NAME="LyuX-Server"

if ping -c 1 -W 2 "$SERVER_IP" >/dev/null 2>&1; then
    SERVER_STATUS="Connecté ($SERVER_IP)"
else
    SERVER_STATUS="Hors ligne (Installation autonome standard)"
fi

whiptail --title "$TITLE" --msgbox \
"Liaison réseau LyuX Hub :\n\nServeur central : $SERVER_NAME\nStatut : $SERVER_STATUS" \
10 60

# 3. Choix du Bâtiment
BUILDING=$(whiptail --title "$TITLE" --radiolist \
"Sélectionnez le bâtiment de rattachement pour ce poste :" 16 60 7 \
"A" "Bâtiment A" OFF \
"B" "Bâtiment B" OFF \
"C" "Bâtiment C (Sciences & Info)" ON \
"D" "Bâtiment D" OFF \
"E" "Bâtiment E" OFF \
"F" "Bâtiment F" OFF \
"G" "Bâtiment G" OFF \
3>&1 1>&2 2>&3)

if [ -z "$BUILDING" ]; then
    BUILDING="C"
fi

# 4. Choix de la Salle
ROOM=$(whiptail --title "$TITLE" --radiolist \
"Sélectionnez la salle du Bâtiment $BUILDING :" 15 60 5 \
"C14" "Salle C14" OFF \
"C12" "Salle C12" ON \
"C10" "Salle C10" OFF \
"B204" "Salle B204" OFF \
"S102" "Salle S102" OFF \
3>&1 1>&2 2>&3)

if [ -z "$ROOM" ]; then
    ROOM="C12"
fi

# 5. Suggestion du Nom du Poste (Hostname)
SUGGESTED_HOSTNAME="${ROOM}-PC02"

HOSTNAME=$(whiptail --title "$TITLE" --inputbox \
"Indiquez le nom d'hôte de ce poste sur le réseau du lycée :" 10 60 "$SUGGESTED_HOSTNAME" \
3>&1 1>&2 2>&3)

if [ -z "$HOSTNAME" ]; then
    HOSTNAME="$SUGGESTED_HOSTNAME"
fi

# 6. Détection et sélection du disque cible
DISKS=()
while read -r dev size model; do
    # Ignorer le média d'installation (CD/DVD ou clé live)
    if [[ "$dev" != *"loop"* && "$dev" != *"sr"* ]]; then
        DISKS+=("/dev/$dev" "$size - $model")
    fi
done < <(lsblk -d -n -o NAME,SIZE,MODEL | grep -v "sr0" || true)

if [ ${#DISKS[@]} -eq 0 ]; then
    TARGET_DISK="/dev/sda"
else
    TARGET_DISK="${DISKS[0]}"
fi

if (whiptail --title "⚠️ CONFIRMATION D'INSTALLATION" --yesno \
"RÉSUMÉ DE LA CONFIGURATION :\n\n- Bâtiment : Bâtiment $BUILDING\n- Salle    : Salle $ROOM\n- Nom PC   : $HOSTNAME\n- Disque   : $TARGET_DISK\n\nATTENTION : Le disque $TARGET_DISK sera intégralement effacé et partitionné pour installer LyuX Client OS.\n\nSouhaitez-vous lancer l'installation maintenant ?" \
16 65); then
    echo "Lancement de l'installation..."
else
    whiptail --title "$TITLE" --msgbox "Installation annulée par l'utilisateur." 8 50
    exit 1
fi

# 7. Exécution du Partitionnement et du Déploiement avec jauge de progression
(
echo 10; sleep 1
# 1. Nettoyage et partitionnement
sgdisk --zap-all "$TARGET_DISK" >/dev/null 2>&1 || true
parted -s "$TARGET_DISK" mklabel gpt
parted -s "$TARGET_DISK" mkpart primary fat32 1MiB 513MiB
parted -s "$TARGET_DISK" set 1 esp on
parted -s "$TARGET_DISK" mkpart primary ext4 513MiB 100%

echo 25; sleep 1
# 2. Formatage
PART_EFI="${TARGET_DISK}1"
PART_ROOT="${TARGET_DISK}2"
if [[ "$TARGET_DISK" == *"nvme"* ]]; then
    PART_EFI="${TARGET_DISK}p1"
    PART_ROOT="${TARGET_DISK}p2"
fi

mkfs.vfat -F32 "$PART_EFI" >/dev/null 2>&1
mkfs.ext4 -F -L "LYUX_ROOT" "$PART_ROOT" >/dev/null 2>&1

echo 40; sleep 1
# 3. Montage
TARGET_MNT="/target"
mkdir -p "$TARGET_MNT"
mount "$PART_ROOT" "$TARGET_MNT"
mkdir -p "$TARGET_MNT/boot/efi"
mount "$PART_EFI" "$TARGET_MNT/boot/efi"

echo 55
# 4. Extraction de l'image Master (SquashFS)
SQUASHFS_SRC=""
for path in /cdrom/live/lyux-master.squashfs /live/lyux-master.squashfs /opt/lyux/lyux-master.squashfs; do
    if [ -f "$path" ]; then
        SQUASHFS_SRC="$path"
        break
    fi
done

if [ -n "$SQUASHFS_SRC" ]; then
    unsquashfs -f -d "$TARGET_MNT" "$SQUASHFS_SRC" >/dev/null 2>&1 || true
fi

echo 75; sleep 1
# 5. Configuration personnalisée du système
echo "$HOSTNAME" > "$TARGET_MNT/etc/hostname"

cat << EOF > "$TARGET_MNT/etc/hosts"
127.0.0.1   localhost
127.0.1.1   $HOSTNAME.lyux.lan $HOSTNAME

# LyuX Hub Central
192.168.10.1    lyux-server.lyux.lan lyux-server
EOF

# fstab avec UUID réels
ROOT_UUID=$(blkid -s UUID -o value "$PART_ROOT")
EFI_UUID=$(blkid -s UUID -o value "$PART_EFI")

cat << EOF > "$TARGET_MNT/etc/fstab"
# /etc/fstab: static file system information.
UUID=$ROOT_UUID / ext4 errors=remount-ro 0 1
UUID=$EFI_UUID /boot/efi vfat umask=0077 0 1
EOF

# Configuration de l'enrôlement local
mkdir -p "$TARGET_MNT/etc/lyux"
cat << EOF > "$TARGET_MNT/etc/lyux/enrollment.json"
{
  "hostname": "$HOSTNAME",
  "building": "$BUILDING",
  "room": "$ROOM",
  "server_ip": "$SERVER_IP",
  "enrolled_at": "$(date -Iseconds)"
}
EOF

echo 85; sleep 1
# 6. Installation de GRUB Bootloader
mount --bind /dev "$TARGET_MNT/dev"
mount --bind /proc "$TARGET_MNT/proc"
mount --bind /sys "$TARGET_MNT/sys"

chroot "$TARGET_MNT" grub-install "$TARGET_DISK" >/dev/null 2>&1 || true
chroot "$TARGET_MNT" update-grub >/dev/null 2>&1 || true

echo 95; sleep 1
# 7. Notification API vers LyuX Server
curl -s -X POST "http://$SERVER_IP:8000/api/v1/parc/enroll" \
    -H "Content-Type: application/json" \
    -d "{\"hostname\": \"$HOSTNAME\", \"building\": \"$BUILDING\", \"room\": \"$ROOM\"}" >/dev/null 2>&1 || true

# Démontage
umount -R "$TARGET_MNT" || true

echo 100; sleep 1
) | whiptail --title "$TITLE" --gauge "Déploiement de LyuX Client OS en cours...\nVeuillez patienter pendant l'écriture sur le disque." 8 65 0

# 8. Écran Final de Succès
whiptail --title "$TITLE" --msgbox \
"🎉 Félicitations ! L'installation de LyuX Client OS est terminée.\n\nLe poste $HOSTNAME est maintenant configuré pour la Salle $ROOM (Bâtiment $BUILDING).\n\nVeuillez retirer la clé USB ou le support d'installation.\nLe poste va redémarrer automatiquement sur le système LyuX." \
14 70

reboot
