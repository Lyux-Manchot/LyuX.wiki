# Issue #1 : Système de mise à jour centralisée par salle & inventaire des versions dans LyuX Hub

## 📌 Contexte et Besoin Utilisateur
Actuellement, les postes clients affichent des notifications de mise à jour système au démarrage, et l'administrateur ou l'enseignant n'a pas de vue globale des versions Debian et paquets en attente dans chaque salle.
L'objectif est d'ajouter au **LyuX Hub** :
1. Un tableau de bord d'inventaire affichant la version de l'OS (`Debian 12/13`), la version du noyau et le nombre de paquets en attente par machine et par salle (B204, S102, CDI, etc.).
2. Un bouton d'action **"Mettre à jour toute la salle"** permettant de déclencher à distance la mise à jour séquentielle ou parallèle de tous les postes d'une salle sans saturer le réseau.

---

## 🛠️ Spécifications Techniques & Implémentation

### 1. Collecte des versions (Heartbeat & API)
* **Endpoint API à créer** : `POST /api/v1/telemetry/heartbeat`
  * Payload envoyé par chaque client :
    ```json
    {
      "hostname": "b204-pc01",
      "room": "B204",
      "os_version": "Debian GNU/Linux 13.7",
      "kernel": "6.12.107",
      "updates_available": 14,
      "security_updates": 2,
      "last_update_check": "2026-11-21T12:00:00Z"
    }
    ```
* **Affichage dans l'onglet "Supervision des Salles"** :
  * Badge de couleur : 
    * 🟢 **À jour** (0 mise à jour)
    * 🟡 **Mises à jour mineures** (logiciels/outils)
    * 🔴 **Mises à jour de sécurité critiques**

### 2. Déclenchement de la mise à jour à distance
* **Endpoint API** : `POST /api/v1/control/update-room`
  * Payload : `{"room_id": "B204", "type": "security" | "full"}`
* **Exécution** :
  * Déclenchement via Ansible Runner ou appel direct au service local de la machine.
  * Utilisation obligatoire du proxy de cache local **Apt-Cacher-NG** (`http://192.168.10.1:3142`) pour que les paquets ne soient téléchargés qu'une seule fois depuis Internet et diffusés localement à 1 Gbit/s.

---

## 📋 Critères d'Acceptation
- [ ] L'API stocke et affiche la version d'OS et le nombre de mises à jour de chaque PC.
- [ ] Le bouton "Mettre à jour la salle B204" envoie l'ordre à tous les postes en ligne.
- [ ] Une barre de progression de mise à jour s'affiche en direct dans le LyuX Hub.
- [ ] Le trafic réseau passe par le cache local du serveur (Apt-Cacher-NG).
