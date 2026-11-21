# Issue #4 : Distribution centralisée des logiciels et profils depuis le serveur

## 📌 Contexte et Besoin Utilisateur
Actuellement, une base logicielle standard est déployée sur les postes. Cependant, l'installation et la maintenance des logiciels disciplinaires spécifiques (ex: *Thonny, GeoGebra, VS Code* pour les NSI/Maths en B204, *Avogadro, Tracker, Stellarium* pour les Sciences en S102) doivent être entièrement pilotées et fournies par le **Serveur Central LyuX**, et non installées manuellement ou gravées en dur dans chaque machine.

---

## 🛠️ Architecture & Solution Technique

### 1. Principe de l'Enrôlement Dynamique (`lyux-ansible` + API)
Lorsqu'un poste neuf ou réinitialisé rejoint le réseau de l'établissement :
1. L'assistant de premier démarrage (`lyux-enrollment`) contacte le serveur : `POST /api/v1/enroll/validate-otp`.
2. Le serveur identifie la salle (ex: `B204`) et répond avec le profil logiciel associé (`profile: nsi`).
3. Le client exécute `ansible-pull` pointant vers le dépôt Git local du serveur :
   ```bash
   ansible-pull -U http://192.168.10.1:8000/git/lyux-ansible.git -i localhost, -e "room_profile=nsi"
   ```

### 2. Dépôt Local Flatpak & Paquets Debian sur le Serveur
* Pour garantir l'indépendance vis-à-vis d'Internet et un déploiement ultra-rapide :
  * Le serveur héberge un dépôt Flatpak local ou un miroir de paquets mis en cache.
  * Les postes téléchargent les applications à vitesse réseau local (1000 Mbps) sans impacter la connexion WAN du lycée.

### 3. Changement de profil d'une salle à la volée depuis le Web
* Depuis le LyuX Hub, l'administrateur peut modifier le profil d'une salle :
  * Exemple : Passer temporairement la salle `B204` en profil `"examen"` (désactive les IDEs et navigateurs non autorisés).
  * Le serveur diffuse la commande de re-synchronisation à tous les postes connectés.

---

## 📋 Critères d'Acceptation
- [ ] Les postes reçoivent leur configuration logicielle automatiquement depuis le serveur selon leur salle d'affectation.
- [ ] Le serveur sert de point de distribution centralisé pour les paquets et profils Ansible.
- [ ] Possibilité de changer de profil de salle depuis le tableau de bord LyuX Hub.
