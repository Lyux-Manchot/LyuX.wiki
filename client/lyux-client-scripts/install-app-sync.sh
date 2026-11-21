#!/bin/bash
set -e
cp /tmp/lyux-app-sync.py /usr/local/bin/lyux-app-sync
chmod 755 /usr/local/bin/lyux-app-sync
cp /tmp/lyux-app-sync.service /etc/systemd/system/lyux-app-sync.service
cp /tmp/lyux-app-sync.timer /etc/systemd/system/lyux-app-sync.timer
systemctl daemon-reload
systemctl enable --now lyux-app-sync.timer
echo "App sync service and timer installed and started."
