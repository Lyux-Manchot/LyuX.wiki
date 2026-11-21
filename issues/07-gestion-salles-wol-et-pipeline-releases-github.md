# Issue #7 : Gestion des Salles & Cartographie des PC, Réveil Wake-on-LAN et Déploiement des Releases GitHub

## 📌 Contexte et Besoin Utilisateur
Au fil des évolutions (corrections graphiques, verrouillage Kiosk, gestion des profils et stockage), certains postes (ex. `LyuX-C14-PC02`) ont été mis à jour tandis que les autres machines du parc (`LyuX-C14-PC01`, `LyuX-C12-PC01`...) accusent un retard de version.

Pour éviter de devoir intervenir manuellement sur chaque machine d'un établissement, l'administrateur a besoin depuis l'**Admin Panel (LyuX Hub)** de :
1. **Cartographier les Salles et les Machines** : associer chaque ordinateur à une salle de cours avec son nom, son adresse IP, son adresse MAC et son profil pédagogique.
2. **Visualiser l'obsolescence en direct** : repérer d'un coup d'œil les postes dont l'OS, l'API ou les applications LyuX ne sont pas à jour.
3. **Réveiller les machines éteintes (Wake-on-LAN)** : démarrer à distance un PC ou l'ensemble d'une salle pour lancer les opérations de maintenance en dehors des heures de cours.
4. **Déployer les Releases GitHub à pleine vitesse** : synchroniser les versions stables publiées sur GitHub via le serveur local (cache/miroir 1 Gbit/s) sans saturer l'accès Internet du lycée.
5. **Gérer les canaux de diffusion** : choisir de récupérer systématiquement la version `Stable` en production, tout en gardant la possibilité d'assigner une salle pilote au canal `Bêta/Dev`.

---

## 🛠️ Spécifications Techniques & Implémentation

### 1. Module « Gestion des Salles & des PC » (Admin Panel)
* **Modèle de données** :
  ```json
  {
    "rooms": [
      {
        "id": "C14",
        "name": "Salle Informatique C14",
        "subnet": "192.168.10.0/24",
        "broadcast": "192.168.10.255",
        "computers": [
          {
            "hostname": "LyuX-C14-PC01",
            "ip": "192.168.10.13",
            "mac": "08:00:27:f0:45:15",
            "channel": "stable",
            "status": "offline",
            "current_version": "v1.1.0",
            "target_version": "v1.2.0"
          },
          {
            "hostname": "LyuX-C14-PC02",
            "ip": "192.168.10.14",
            "mac": "08:00:27:f0:45:16",
            "channel": "stable",
            "status": "online",
            "current_version": "v1.2.0",
            "target_version": "v1.2.0"
          }
        ]
      }
    ]
  }
  ```
* **Endpoints API Serveur** :
  * `GET /api/v1/rooms` : liste des salles et de leurs postes.
  * `POST /api/v1/rooms` : création/modification d'une salle.
  * `POST /api/v1/rooms/{room_id}/computers` : enregistrement / appairage d'une machine.

### 2. Réveil réseau Wake-on-LAN (WOL)
* **Endpoint API Serveur** : `POST /api/v1/control/wake`
  * Paramètres : `{"target": "computer", "id": "LyuX-C14-PC01"}` ou `{"target": "room", "id": "C14"}`.
* **Fonctionnement** :
  * L'API génère le *Magic Packet* UDP (6 octets `0xFF` suivis de 16 répétitions de l'adresse MAC du client) et l'émet sur le port UDP 9 en broadcast sur le réseau local.
  * Les postes éteints s'allument automatiquement en quelques secondes.

### 3. Pipeline de Releases GitHub & Relais Local
* **Source de vérité** : Dépôt GitHub officiel avec Tags Git (`v1.2.0-stable`, `v1.2.1-beta`).
* **Relais Serveur LyuX** :
  * Le serveur central interroge périodiquement l'API GitHub (`GET /repos/.../releases/latest`) pour détecter une nouvelle version stable.
  * Le serveur télécharge une seule fois les artefacts (paquets `.deb`, scripts de mise à jour, configuration) et les stocke dans son cache local.
* **Mise à jour ultra-rapide des clients** :
  * Les clients téléchargent les nouveaux paquets depuis le serveur local à 1 Gbit/s.
  * Temps de mise à jour moyen : 15 à 30 secondes par machine.

### 4. Télémétrie et Vue d'État du Parc
* Badges d'état dans le tableau de bord :
  * 🟢 **À jour** : version cliente = version serveur cible.
  * 🟡 **En retard** : mise à jour disponible (action "Mettre à jour" activable).
  * 🔵 **Mise à jour en cours** : barre de progression dynamique.
  * ⚪ **Éteint / Hors-ligne** : bouton "Réveiller (WOL)" disponible.
* **Actions groupées** :
  * Bouton *« Réveiller la salle »*.
  * Bouton *« Mettre à jour la salle »*.
  * Bouton *« Éteindre la salle »*.

---

## 📋 Critères d'Acceptation
- [ ] L'Admin Panel dispose d'une interface permettant de créer des salles et d'y affecter des machines (Nom, IP, MAC).
- [ ] Le clic sur "Réveiller" envoie un paquet Wake-on-LAN et démarre le PC éteint.
- [ ] Le serveur détecte les nouvelles releases GitHub et sert de cache de distribution local.
- [ ] L'état des versions de chaque PC s'affiche clairement (badge vert/jaune).
- [ ] Une mise à jour complète d'une salle peut être déclenchée à distance depuis l'interface sans intervention manuelle.
