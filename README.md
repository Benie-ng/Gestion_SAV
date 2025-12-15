# Application SAV - Burotop Iris

## 📋 Description

Application de gestion de Service Après-Vente (SAV) complète développée avec **Django 6.0**, **Python 3.13** et **Tailwind CSS**. 

Cette application professionnelle permet de gérer l'ensemble du cycle de vie des tickets SAV, de la réception à la clôture, avec un suivi détaillé des interventions techniques.

## 🎨 Design

- **Couleur principale**: Bleu foncé (#0A1A2F) - Représentant Burotop Iris
- **Couleur secondaire**: Bleu clair (#1F5F99)
- **Design**: Professionnel, épuré et moderne avec Tailwind CSS

## 👥 Rôles Utilisateurs

L'application gère **4 types d'utilisateurs** avec des interfaces dédiées :

### 1. **Administrateur**
- Vue d'ensemble complète du système
- Statistiques en temps réel (tickets, techniciens, pièces)
- Gestion des utilisateurs et techniciens
- Alertes pour tickets urgents et pièces critiques

### 2. **Technicien**
- Consultation des tickets assignés
- Gestion du statut des interventions (commencer, suspendre, terminer)
- Upload de photos avant/après
- Rédaction de rapports d'intervention
- Gestion des pièces utilisées

### 3. **Superviseur**
- Validation des nouveaux tickets
- Attribution des techniciens
- Validation des interventions terminées
- Génération de devis et factures
- Contrôle qualité

### 4. **Client**
- Création de tickets SAV
- Suivi de l'état de ses demandes
- Consultation des rapports d'intervention
- Téléchargement de factures

## 🚀 Fonctionnalités Principales

### Gestion des Tickets
- Création de tickets avec informations client et équipement
- Numérotation automatique (format: SAV-YYYY-XXXXX)
- Système de priorités (Basse, Moyenne, Haute)
- Statuts multiples : En attente, En cours, Terminé, Attente pièce, Annulé
- Upload d'images avant/après intervention
- Rapport d'intervention détaillé
- Coût de réparation

### Gestion des Techniciens
- Profils techniciens avec spécialités
- Photos de profil
- Indicateur de disponibilité
- Suivi des tickets actifs par technicien
- Statistiques de performance

### Gestion de l'Inventaire
- Catalogue de pièces détachées
- Références et catégories
- Compatibilité avec marques
- Alertes stock critique
- Historique des mouvements (entrées/sorties)
- Valeur du stock en temps réel
- Filtres avancés (recherche, catégorie, stock)

### Système de Notifications
- Notifications en temps réel
- Types: Info, Succès, Avertissement, Erreur
- Badge compteur dans la barre de navigation

## 📦 Structure du Projet

```
burotop_sav/
├── manage.py                      # Commande Django
├── db.sqlite3                     # Base de données SQLite
├── burotop_sav/
│   ├── settings.py               # Configuration Django
│   ├── urls.py                   # URLs principales
│   └── wsgi.py                   # Configuration WSGI
├── sav/
│   ├── models.py                 # 7 modèles (Ticket, Client, Technicien, etc.)
│   ├── views.py                  # Toutes les vues de l'application
│   ├── urls.py                   # Routes de l'application SAV
│   ├── admin.py                  # Configuration admin Django
│   ├── templates/sav/
│   │   ├── base.html            # Template de base avec Tailwind
│   │   ├── login.html           # Page de connexion
│   │   ├── base_dashboard.html  # Layout dashboard avec sidebar
│   │   ├── dashboard_admin.html # Dashboard administrateur
│   │   ├── dashboard_technicien.html
│   │   ├── dashboard_superviseur.html
│   │   ├── dashboard_client.html
│   │   ├── tickets_list.html    # Liste complète des tickets
│   │   ├── ticket_detail.html   # Détail d'un ticket
│   │   ├── ticket_create.html   # Formulaire création ticket
│   │   ├── techniciens_list.html # Liste des techniciens
│   │   └── inventaire.html      # Gestion inventaire
│   └── migrations/
└── sav-django-env/              # Environnement virtuel Python
```

## 🗄️ Modèles de Données

### 1. **Technicien**
- Lié à User (OneToOne)
- Téléphone, spécialités (JSON), disponibilité
- Photo de profil

### 2. **Client**
- Nom, téléphone, email
- Adresse complète (adresse, ville, code postal)
- Lien optionnel avec User

### 3. **Ticket**
- Numéro auto-généré unique
- Client, équipement, marque, série
- Description panne, statut, priorité
- Technicien assigné
- Dates (création, début, fin)
- Rapport intervention, coût réparation
- Validation superviseur

### 4. **ImageTicket**
- Photos liées à un ticket
- Indication avant/après
- Description

### 5. **Piece**
- Nom, référence, catégorie
- Marques compatibles (JSON)
- Quantité, seuil critique
- Prix unitaire, fournisseur

### 6. **MouvementStock**
- Type (entrée/sortie)
- Quantité, date
- Lié optionnellement à un ticket

### 7. **Notification**
- Utilisateur, type, titre, message
- État lu/non lu, date

## 🛠️ Technologies Utilisées

- **Backend**: Django 6.0, Python 3.13
- **Base de données**: SQLite
- **Frontend**: Tailwind CSS (via CDN)
- **Images**: Pillow 12.0.0
- **Authentification**: Django Auth intégré

## 📝 Installation et Démarrage

### 1. Activer l'environnement virtuel
```bash
# Windows
sav-django-env\Scripts\activate

# Linux/Mac
source sav-django-env/bin/activate
```

### 2. Installer les dépendances (si nécessaire)
```bash
pip install django pillow
```

### 3. Appliquer les migrations
```bash
python manage.py migrate
```

### 4. Créer un superutilisateur
```bash
python manage.py createsuperuser
```

### 5. Lancer le serveur
```bash
python manage.py runserver
```

### 6. Accéder à l'application
- **Application**: http://127.0.0.1:8000/
- **Admin Django**: http://127.0.0.1:8000/admin/

## 🔐 Comptes de Test

### Administrateur
- Via l'admin Django: `/admin/`
- Créer via: `python manage.py createsuperuser`

### Créer des utilisateurs avec rôles
1. Aller dans l'admin Django
2. Créer un User
3. Créer l'objet associé (Technicien, Client, etc.)
4. Pour Superviseur: Ajouter au groupe "Superviseurs"

## 🎯 Workflow Typique

### Processus de Gestion d'un Ticket

1. **Client** dépose un ticket SAV (via formulaire ou superviseur)
2. **Superviseur** valide le ticket et vérifie les informations
3. **Système** attribue automatiquement un technicien disponible (ou manuel)
4. **Technicien** reçoit une notification et commence l'intervention
5. **Technicien** prend des photos avant, diagnostique la panne
6. **Technicien** commande les pièces si nécessaire (statut: Attente pièce)
7. **Technicien** effectue la réparation avec photos après
8. **Technicien** rédige le rapport et indique le coût
9. **Technicien** marque le ticket comme terminé
10. **Superviseur** valide le travail et génère devis/facture
11. **Client** reçoit la facture et peut la télécharger

## 🔔 Système de Notifications

Les notifications sont générées pour :
- Nouveau ticket créé
- Ticket assigné à un technicien
- Changement de statut
- Ticket terminé
- Stock critique
- Validation requise

## 📊 Statistiques et Rapports

### Dashboard Administrateur
- Total tickets (par statut)
- Tickets urgents
- Pièces en stock critique
- Performance des techniciens

### Dashboard Technicien
- Tickets actifs, en attente, en cours, terminés
- Historique personnel

### Dashboard Superviseur
- Tickets à valider
- Interventions terminées à approuver

## 🎨 Personnalisation

### Modifier les couleurs
Dans `base.html`, section `<script>` Tailwind config :
```javascript
tailwind.config = {
    theme: {
        extend: {
            colors: {
                primary: '#0A1A2F',    // Modifier ici
                secondary: '#1F5F99',  // Modifier ici
            }
        }
    }
}
```

### Ajouter de nouveaux types d'équipements
Dans `sav/models.py`, classe `Ticket` :
```python
EQUIPEMENT_CHOICES = [
    ('imprimante', 'Imprimante'),
    ('photocopieur', 'Photocopieur'),
    # Ajouter ici
]
```

## 📈 Évolutions Futures Possibles

- [ ] Génération PDF automatique (devis, factures, rapports)
- [ ] Envoi d'emails automatiques aux clients
- [ ] Planning visuel des interventions
- [ ] Application mobile pour techniciens
- [ ] Signature électronique client
- [ ] Intégration SMS pour notifications
- [ ] Export Excel des statistiques
- [ ] API REST pour intégration externe
- [ ] Chat en temps réel superviseur-technicien
- [ ] Géolocalisation des interventions

## 🐛 Dépannage

### Erreur "Template not found"
- Vérifier que tous les templates sont dans `sav/templates/sav/`
- Vérifier que `'sav'` est dans `INSTALLED_APPS` (settings.py)

### Erreur de base de données
```bash
python manage.py migrate --run-syncdb
```

### Problème de permissions
- S'assurer que l'utilisateur a un rôle approprié
- Vérifier les groupes Django dans l'admin

## 📞 Support

Pour toute question ou problème :
- Consulter la documentation Django : https://docs.djangoproject.com/
- Vérifier les logs dans la console du serveur

## 📄 Licence

Application développée pour **Burotop Iris** - Tous droits réservés.

---

**Version**: 1.0.0  
**Date**: 2025  
**Développé avec**: Django 6.0 + Python 3.13 + Tailwind CSS
