# Issue #3 : Intégration de Veyon Master dans le LyuX Hub (Contrôle distant au double-clic web)

## 📌 Contexte et Besoin Utilisateur
Le logiciel open-source de gestion de classe est **Veyon** (Veyon Master / Veyon Service).
L'objectif est d'interconnecter directement le tableau de bord web **LyuX Hub** avec Veyon afin que les enseignants et administrateurs puissent :
1. Voir en temps réel la mosaïque des écrans de la salle de classe dans le navigateur.
2. **Double-cliquer sur une miniature de PC dans la page web** pour ouvrir automatiquement la prise de contrôle à distance (télécommande ou observation d'écran) de ce poste précis.

---

## 🛠️ Architecture & Solution Technique

### 1. Protocole d'URL personnalisé `veyon://`
* L'application enseignante `Veyon Master` sur les postes de travail enregistre un gestionnaire d'URI dans le système d'exploitation (`veyon://`).
* Au double-clic sur un poste dans l'interface web LyuX Hub :
  ```javascript
  function openVeyonRemoteControl(hostname, ip) {
      // Déclenche l'application Veyon Master native sur le poste enseignant
      window.location.href = `veyon://control?host=${ip}&name=${hostname}`;
  }
  ```

### 2. Alternative Web-First : Passerelle Veyon Web / Guacamole
* Pour les professeurs utilisant une tablette ou un navigateur sans application installée en local :
  * Intégration d'un module passerelle VNC / WebSockets (noVNC ou Apache Guacamole conteneurisé).
  * Le double-clic ouvre un onglet ou une modale plein écran dans le LyuX Hub affichant directement le bureau en direct de l'élève avec contrôle souris/clavier et diffusion de message.

### 3. Actions Rapides de Salle depuis le Web
* Dans la barre d'outils de chaque classe (ex. Salle B204 NSI) :
  * 🔒 **Verrouiller tous les écrans** (Mode attention professeur).
  * 🔓 **Déverrouiller les écrans**.
  * 📢 **Diffuser un message** ("Le TP commence, ouvrez Thonny IDE").
  * 🛑 **Restreindre l'accès Internet** (Mode examen).

---

## 📋 Critères d'Acceptation
- [ ] Mosaïque visuelle des postes de la classe avec statut en ligne / hors ligne dans l'onglet "Supervision des Classes".
- [ ] Le double-clic sur un poste ouvre la session de télécommande (via `veyon://` ou visionneuse web intégrée).
- [ ] Le verrouillage global de classe fonctionne instantanément sur tous les postes de la salle.
