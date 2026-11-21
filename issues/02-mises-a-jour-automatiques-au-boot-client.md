# Issue #2 : Mise à jour automatique silencieuse au démarrage du poste client

## 📌 Contexte et Besoin Utilisateur
Pour éviter que les élèves ou enseignants ne soient dérangés par des popups ou des notifications intempestives de mises à jour système au démarrage d'une session, le poste client doit effectuer ses vérifications et mises à niveau de manière automatique, silencieuse et non intrusive.

---

## 🛠️ Architecture & Solution Technique

### 1. Intégration de `unattended-upgrades`
* Configurer le paquet Debian standard `unattended-upgrades` sur le master client :
  * Fichier de configuration : `/etc/apt/apt.conf.d/50unattended-upgrades`
  * Activation des mises à jour de sécurité automatiques :
    ```apt
    Unattended-Upgrade::Allowed-Origins {
        "${distro_id}:${distro_codename}-security";
        "${distro_id}ESMApps:${distro_codename}-apps-security";
    };
    Unattended-Upgrade::AutoFixInterruptedDpkg "true";
    Unattended-Upgrade::MinimalSteps "true";
    Unattended-Upgrade::InstallOnShutdown "false";
    ```

### 2. Service systemd au démarrage (`lyux-boot-update.service`)
* Création d'un service systemd conditionnel exécuté avant l'affichage du gestionnaire d'affichage SDDM :
  ```ini
  [Unit]
  Description=LyuX Silent Boot Updater
  After=network-online.target
  Wants=network-online.target
  Before=sddm.service

  [Service]
  Type=oneshot
  TimeoutStartSec=120
  ExecStart=/usr/local/bin/lyux-silent-update.sh

  [Install]
  WantedBy=multi-user.target
  ```

### 3. Utilisation transparente du Cache Local Serveur
* Dans `/etc/apt/apt.conf.d/01proxy` sur chaque client :
  ```apt
  Acquire::http::Proxy "http://192.168.10.1:3142";
  ```
* Ainsi, dès qu'un PC de la salle a téléchargé un paquet `.deb`, tous les 23 autres postes de la salle le récupèrent instantanément sur le réseau local sans consommer la bande passante Internet du lycée.

---

## 📋 Critères d'Acceptation
- [ ] Aucun popup perturbateur pour les élèves ou enseignants lors de l'ouverture de session.
- [ ] Les correctifs de sécurité critiques sont appliqués au premier démarrage de la journée.
- [ ] Le proxy `apt-cacher-ng` sert les paquets depuis son cache local.
