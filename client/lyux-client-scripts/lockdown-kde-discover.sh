#!/bin/bash
# LyuX Client Lockdown: Suppression complète de Discover et AppStream du bureau élève

set -e

# 1. Bloquer l'exécutable plasma-discover
if [ -f /usr/bin/plasma-discover ]; then
    chmod 700 /usr/bin/plasma-discover
fi

# 2. Désactiver le lanceur desktop et le notifieur de Discover
if [ -f /usr/share/applications/org.kde.discover.desktop ]; then
    chmod 000 /usr/share/applications/org.kde.discover.desktop
fi
if [ -f /etc/xdg/autostart/org.kde.discover.notifier.desktop ]; then
    chmod 000 /etc/xdg/autostart/org.kde.discover.notifier.desktop
fi

# 3. Désactiver le module KRunner AppStream (qui suggère "Obtenir <logiciel>..." dans le menu)
if [ -f /usr/lib/x86_64-linux-gnu/qt6/plugins/kf6/krunner/krunner_appstream.so ]; then
    chmod 000 /usr/lib/x86_64-linux-gnu/qt6/plugins/kf6/krunner/krunner_appstream.so
fi

# 4. Supprimer plasma-welcome (Centre de bienvenue)
apt-get remove -y plasma-welcome 2>/dev/null || true

# 5. Nettoyer les templates de barre des tâches KDE
python3 - << 'EOF'
import os
files = [
    "/usr/share/plasma/plasmoids/org.kde.plasma.taskmanager/contents/config/main.xml",
    "/usr/share/plasma/plasmoids/org.kde.plasma.kickoff/contents/config/main.xml",
    "/usr/share/plasma/plasmoids/org.kde.plasma.kicker/contents/config/main.xml"
]
for f in files:
    if os.path.exists(f):
        with open(f, "r", encoding="utf-8") as fp:
            c = fp.read()
        c = c.replace(",applications:org.kde.discover.desktop", "")
        c = c.replace(",org.kde.discover.desktop", "")
        c = c.replace(",org.kde.discover", "")
        c = c.replace("applications:org.kde.discover.desktop,", "")
        c = c.replace("org.kde.discover.desktop,", "")
        with open(f, "w", encoding="utf-8") as fp:
            fp.write(c)
EOF

echo "Verrouillage KDE Discover et AppStream terminé avec succès."
