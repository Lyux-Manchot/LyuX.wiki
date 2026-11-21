#!/usr/bin/env python3
import re
import os

files = [
    "/usr/share/plasma/plasmoids/org.kde.plasma.taskmanager/contents/config/main.xml",
    "/usr/share/plasma/plasmoids/org.kde.plasma.kickoff/contents/config/main.xml",
    "/usr/share/plasma/plasmoids/org.kde.plasma.kicker/contents/config/main.xml"
]

for f in files:
    if os.path.exists(f):
        with open(f, "r", encoding="utf-8") as fp:
            content = fp.read()
        
        new_content = content.replace(",applications:org.kde.discover.desktop", "")
        new_content = new_content.replace(",org.kde.discover.desktop", "")
        new_content = new_content.replace(",org.kde.discover", "")
        new_content = new_content.replace("applications:org.kde.discover.desktop,", "")
        new_content = new_content.replace("org.kde.discover.desktop,", "")

        if new_content != content:
            with open(f, "w", encoding="utf-8") as fp:
                fp.write(new_content)
            print(f"Patched {f}")

print("Done.")
