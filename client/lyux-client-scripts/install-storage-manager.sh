#!/bin/bash
set -e
cp /tmp/lyux-storage-manager.py /usr/local/bin/lyux-storage-manager
chmod 755 /usr/local/bin/lyux-storage-manager
cp /tmp/lyux-storage-manager.service /etc/systemd/system/lyux-storage-manager.service
cp /tmp/lyux-storage-manager.timer /etc/systemd/system/lyux-storage-manager.timer
systemctl daemon-reload
systemctl enable --now lyux-storage-manager.timer
/usr/local/bin/lyux-storage-manager
echo "Storage manager installed and executed."
