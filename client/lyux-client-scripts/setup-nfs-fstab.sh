#!/bin/bash
set -e

mkdir -p /srv/samba/homes

if ! grep -q '/srv/samba/homes' /etc/fstab; then
    echo "192.168.10.1:/srv/samba/homes /srv/samba/homes nfs rw,sync,nosuid,nodev,_netdev 0 0" >> /etc/fstab
    echo "Added NFS mount to /etc/fstab"
fi

mount -a

# Créer des liens symboliques pour que /home/<user> pointe vers /srv/samba/homes/<user>
for d in /srv/samba/homes/*; do
    if [ -d "$d" ]; then
        uname=$(basename "$d")
        if [ "$uname" != "lyux-admin" ] && [ -d "/srv/samba/homes/$uname" ]; then
            # Si /home/<user> existe et n'est pas un symlink, déplacer les fichiers éventuels et créer le symlink
            if [ -d "/home/$uname" ] && [ ! -L "/home/$uname" ]; then
                # Déplacer fichiers locaux s'il y en a vers le serveur
                cp -rn "/home/$uname/." "/srv/samba/homes/$uname/" 2>/dev/null || true
                rm -rf "/home/$uname"
            fi
            if [ ! -e "/home/$uname" ]; then
                ln -s "/srv/samba/homes/$uname" "/home/$uname"
                echo "Linked /home/$uname -> /srv/samba/homes/$uname"
            fi
        fi
    fi
done

echo "NFS roaming homes configured successfully."
