# Issue #8 : Choix et Configuration du Mode Réseau (IP Statique vs DHCP) dans l'Installateur Client LyuX

## 📌 Contexte et Besoin Utilisateur
Lors du déploiement d'un poste client via l'ISO autonome d'installation LyuX, l'installateur actuel utilise la configuration réseau automatique obtenue en Live (via DHCP) sans proposer à l'administrateur de personnaliser l'adressage IP du poste.

Dans les établissements scolaires et les infrastructures académiques :
1. **Plan d'adressage rigoureux par salle** : Les postes d'une même salle disposent souvent d'une plage d'adresses IP fixes attribuées manuellement ou semi-statiquement (ex. Salle C12 : `192.168.10.100` à `192.168.10.130`).
2. **Besoin d'autonomie hors serveur DHCP** : Dans certains segments réseau de laboratoire ou sous-réseaux isolés, aucun serveur DHCP n'est actif, obligeant à configurer une adresse IP fixe pour joindre le serveur central `LyuX-Server`.
3. **Liberté de choix pour l'administrateur** : L'administrateur doit pouvoir choisir explicitement à l'installation s'il souhaite laisser la machine en **DHCP dynamique** ou lui fixer une **IP statique**.

---

## 🛠️ Spécifications Fonctionnelles & Techniques

### 1. Nouvelle Étape dans l'Assistant `lyux-installer.sh` (Whiptail)

Après la saisie du **Nom du Poste (Hostname)**, une nouvelle étape réseau interactive est intercalée :

1. **Choix du mode d'adressage** :
   ```text
   Mode réseau pour le poste [C12-PC02] :
   (•) DHCP (Attribution automatique par le serveur)
   ( ) IP Statique (Configuration manuelle de l'adresse IP)
   ```

2. **Formulaire de saisie IP Statique (si sélectionné)** :
   - **Adresse IP** : pré-remplie intelligemment avec l'IP actuelle du bail Live ou suggérée (ex. `192.168.10.22`).
   - **Masque de sous-réseau** : pré-rempli avec `255.255.255.0` (ou préfixe CIDR `/24`).
   - **Passerelle par défaut (Gateway)** : pré-remplie avec l'IP du serveur LyuX (`192.168.10.1`).
   - **Serveur DNS** : pré-rempli avec `192.168.10.1` (DNS local LyuX Hub) et un DNS de secours.

3. **Validation & Contrôle de cohérence** :
   - Vérification de la syntaxe IPv4 valide (`^([0-9]{1,3}\.){3}[0-9]{1,3}$`).
   - Test de non-conflit ARP / ping rapide pour avertir si l'IP choisie est déjà occupée sur le réseau local.

---

### 2. Application sur le Système Installé (`/target`)

L'environnement client LyuX utilisant `NetworkManager`, la configuration retenue est générée directement dans `/target/etc/NetworkManager/system-connections/lyux-ethernet.nmconnection` :

#### Cas A : Mode DHCP
```ini
[connection]
id=LyuX Ethernet
uuid=...
type=ethernet
interface-name=eth0

[ipv4]
method=auto

[ipv6]
method=ignore
```

#### Cas B : Mode IP Statique
```ini
[connection]
id=LyuX Ethernet
uuid=...
type=ethernet
interface-name=eth0

[ipv4]
method=manual
address1=192.168.10.22/24,192.168.10.1
dns=192.168.10.1;1.1.1.1;

[ipv6]
method=ignore
```
*Permissions requises sur le profil NetworkManager : `chmod 600`*.

---

### 3. Enrôlement et Transmission au LyuX Hub

Le fichier d'enrôlement `/target/etc/lyux/enrollment.json` et la requête API `POST /api/v1/parc/enroll` intègrent l'adresse IP et le mode choisis :
```json
{
  "hostname": "C12-PC02",
  "building": "C",
  "room": "C12",
  "network_mode": "static",
  "ip_address": "192.168.10.22",
  "gateway": "192.168.10.1",
  "dns": ["192.168.10.1", "1.1.1.1"],
  "server_ip": "192.168.10.1",
  "enrolled_at": "2026-11-21T23:30:00+01:00"
}
```

---

## 🎯 Critères d'Acceptation
- [ ] L'installateur propose un menu clair `DHCP` vs `IP Statique`.
- [ ] En mode `DHCP`, aucune saisie supplémentaire n'est demandée et le bail est appliqué automatiquement.
- [ ] En mode `IP Statique`, les champs IP, masque, passerelle et DNS sont éditables avec des valeurs par défaut pertinentes.
- [ ] Au redémarrage sur le disque dur, le poste monte son interface réseau directement avec la configuration choisie.
- [ ] La cartographie du LyuX Hub (`/parc`) reflète immédiatement l'adresse IP configurée.
