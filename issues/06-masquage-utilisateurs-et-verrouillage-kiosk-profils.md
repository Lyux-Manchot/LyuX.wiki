# Issue #6 : Masquage de la liste des utilisateurs & Verrouillage Kiosk des profils élèves

## 📌 Contexte et Besoin Utilisateur
Lorsqu'un élève se connecte sur un poste client (ex. session d'Emma Bernard ou de Lucas Martin), l'application **« Configuration du système »** (KDE System Settings) affiche dans la rubrique **« Utilisateurs »** la liste complète de l'ensemble des comptes du lycée :
- Autres élèves (`Lucas MARTIN`, `Léa THOMAS`, `Hugo DUBOIS`...).
- Enseignants (`Sophie LEROY`...).
- Direction et Administration (`Alain DIRECTION`, `lyux-admin`...).

De plus, le survol des profils fait apparaître des métadonnées (adresses mails fictives ou informations d'annuaire) et offre potentiellement des options d'édition.

### Enjeux de sécurité et de conformité (RGPD / Éducation) :
1. **Confidentialité & RGPD** : Un élève ne doit avoir aucune visibilité sur les noms, identifiants ou rôles des autres usagers du réseau scolaire.
2. **Surface d'attaque & Découverte** : Lister les comptes administratifs (`lyux-admin`) et les identifiants facilite les attaques par force brute ou les tentatives d'usurpation.
3. **Ergonomie scolaire** : Un élève n'a aucune raison administrative d'accéder au panneau de gestion des utilisateurs.

---

## 🛠️ Ce qui doit être réglé dans cette partie

### 1. Masquage du module « Utilisateurs » (`kcm_users`) dans Configuration du système
* **Composant concerné** : Module KCM KDE Plasma (`kcm_users`).
* **Actions requises** :
  * Déployer une règle **KDE Kiosk** dans `/etc/xdg/kdeglobals` ou un profil de configuration ciblant le groupe `eleves`.
  * Verrouiller l'accès au KCM via l'action restriction :
    ```ini
    [KDE Action Restrictions][$i]
    action/users=false
    ```
  * Alternativement / en complément : masquer le raccourci KCM `kcm_users.desktop` pour les comptes non-administrateurs (`NoDisplay=true` dans les surcharges locales du profil élève).

### 2. Restriction d'accès à AccountsService (`org.freedesktop.Accounts`)
* **Composant concerné** : Démon D-Bus `accounts-daemon` qui énumère les comptes du système.
* **Actions requises** :
  * Configurer une règle **Polkit** (`/etc/polkit-1/rules.d/`) interdisant aux utilisateurs non-privilégiés d'interroger la liste complète des utilisateurs (`org.freedesktop.accounts.user-administration`).
  * Marquer les comptes système et administratifs comme masqués (`SystemAccount=true`) dans `/var/lib/AccountsService/users/<username>` pour qu'ils ne soient pas exposés publiquement.

### 3. Nettoyage des métadonnées et adresses emails de profil
* **Composant concerné** : Données de compte (GECOS / LDAP / Samba / `/etc/passwd`).
* **Actions requises** :
  * Supprimer ou normaliser le champ email fictif lors du provisionnement des comptes élèves (`import-siecle` et scripts de création d'utilisateurs).
  * Veiller à ce que seul l'identifiant scolaire officiel (ou l'adresse académique réelle si configurée) apparaisse, sans génération d'adresses factices dans l'interface utilisateur.

### 4. Durcissement Kiosk global pour les sessions élèves
* **Composant concerné** : `/etc/xdg/kdeglobals` & configurations par défaut Plasma.
* **Actions requises** :
  * Masquer ou désactiver pour les élèves :
    * Le module « Utilisateurs ».
    * Le module « Mise à jour des logiciels » (`kcm_updates`).
    * Le module « Sauvegardes ».
  * Ne laisser accessible que les réglages d'accessibilité et de personnalisation élémentaire (fond d'écran, souris/clavier, langue).

---

## 📋 Critères d'Acceptation
- [ ] Dans la session d'un élève (ex. `lucas.martin` ou `emma.bernard`), l'entrée **« Utilisateurs »** est absente ou inaccessible dans Configuration du système.
- [ ] Aucun élève ne peut voir la liste des autres comptes, professeurs ou administrateurs du système.
- [ ] Les infobulles et profils n'affichent aucune adresse email fictive ou inventée.
- [ ] L'administrateur (`lyux-admin`) conserve un accès complet à l'outil de gestion des utilisateurs.
- [ ] Les règles sont pérennisées dans le playbook Ansible (`os-builder/lyux-ansible`) et le script de provisionnement des clients.
