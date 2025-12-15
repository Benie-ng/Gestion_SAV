"""
Script pour créer des données de test pour l'application SAV
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'burotop_sav.settings')
django.setup()

from django.contrib.auth.models import User, Group
from sav.models import Technicien, Client, Ticket, Piece, MouvementStock, Notification
from django.utils import timezone
from datetime import timedelta
import random

def create_test_data():
    print("🔧 Création des données de test...")
    
    # Créer le groupe Superviseurs
    superviseurs_group, _ = Group.objects.get_or_create(name='Superviseurs')
    print("✓ Groupe Superviseurs créé")
    
    # Créer des techniciens
    print("\n👥 Création des techniciens...")
    techniciens_data = [
        {'username': 'tech1', 'first_name': 'Ahmed', 'last_name': 'Benali', 'phone': '0612345678', 'specialites': ['Imprimantes', 'Photocopieurs']},
        {'username': 'tech2', 'first_name': 'Fatima', 'last_name': 'Zahra', 'phone': '0623456789', 'specialites': ['Ordinateurs', 'Serveurs']},
        {'username': 'tech3', 'first_name': 'Mohammed', 'last_name': 'Alami', 'phone': '0634567890', 'specialites': ['Scanners', 'Imprimantes']},
        {'username': 'tech4', 'first_name': 'Khadija', 'last_name': 'El Idrissi', 'phone': '0645678901', 'specialites': ['Photocopieurs']},
    ]
    
    for tech_data in techniciens_data:
        user, created = User.objects.get_or_create(
            username=tech_data['username'],
            defaults={
                'first_name': tech_data['first_name'],
                'last_name': tech_data['last_name'],
                'email': f"{tech_data['username']}@burotop.ma"
            }
        )
        if created:
            user.set_password('tech123')
            user.save()
        
        technicien, created = Technicien.objects.get_or_create(
            user=user,
            defaults={
                'telephone': tech_data['phone'],
                'specialites': tech_data['specialites'],
                'disponible': True
            }
        )
        if created:
            print(f"✓ Technicien créé: {user.get_full_name()}")
    
    # Créer un superviseur
    print("\n👔 Création du superviseur...")
    superviseur_user, created = User.objects.get_or_create(
        username='superviseur',
        defaults={
            'first_name': 'Rachid',
            'last_name': 'Bennani',
            'email': 'superviseur@burotop.ma'
        }
    )
    if created:
        superviseur_user.set_password('super123')
        superviseur_user.save()
        superviseur_user.groups.add(superviseurs_group)
        print(f"✓ Superviseur créé: {superviseur_user.get_full_name()}")
    
    # Créer des clients
    print("\n🏢 Création des clients...")
    clients_data = [
        {'nom': 'Société ABC', 'telephone': '0520111111', 'email': 'contact@abc.ma', 'ville': 'Casablanca', 'adresse': 'Bd Zerktouni'},
        {'nom': 'Entreprise XYZ', 'telephone': '0520222222', 'email': 'info@xyz.ma', 'ville': 'Rabat', 'adresse': 'Avenue Hassan II'},
        {'nom': 'Cabinet Médical Dr. Alaoui', 'telephone': '0520333333', 'email': 'dr.alaoui@gmail.com', 'ville': 'Marrakech', 'adresse': 'Guéliz'},
        {'nom': 'Restaurant Le Palais', 'telephone': '0520444444', 'email': 'lepalais@gmail.com', 'ville': 'Fès', 'adresse': 'Médina'},
        {'nom': 'Boutique Mode & Style', 'telephone': '0520555555', 'email': 'mode@style.ma', 'ville': 'Tanger', 'adresse': 'Centre Ville'},
    ]
    
    clients = []
    for client_data in clients_data:
        client, created = Client.objects.get_or_create(
            telephone=client_data['telephone'],
            defaults=client_data
        )
        clients.append(client)
        if created:
            print(f"✓ Client créé: {client.nom}")
    
    # Créer des pièces
    print("\n📦 Création des pièces...")
    pieces_data = [
        {'reference': 'TNR-HP-85A', 'nom': 'Toner HP 85A', 'categorie': 'Toner', 'quantite': 5, 'seuil': 10, 'prix': 450, 'marques': ['HP']},
        {'reference': 'TNR-CANON-737', 'nom': 'Toner Canon 737', 'categorie': 'Toner', 'quantite': 15, 'seuil': 8, 'prix': 380, 'marques': ['Canon']},
        {'reference': 'DRUM-HP-32A', 'nom': 'Tambour HP 32A', 'categorie': 'Tambour', 'quantite': 3, 'seuil': 5, 'prix': 890, 'marques': ['HP']},
        {'reference': 'FUSER-XEROX', 'nom': 'Four Xerox', 'categorie': 'Four', 'quantite': 2, 'seuil': 3, 'prix': 1200, 'marques': ['Xerox']},
        {'reference': 'BELT-RICOH', 'nom': 'Courroie Ricoh', 'categorie': 'Courroie', 'quantite': 8, 'seuil': 5, 'prix': 650, 'marques': ['Ricoh']},
        {'reference': 'ROUL-GENERIQUE', 'nom': 'Rouleau Prise Papier', 'categorie': 'Rouleau', 'quantite': 25, 'seuil': 15, 'prix': 45, 'marques': ['HP', 'Canon', 'Epson']},
    ]
    
    pieces = []
    for piece_data in pieces_data:
        piece, created = Piece.objects.get_or_create(
            reference=piece_data['reference'],
            defaults={
                'nom': piece_data['nom'],
                'categorie': piece_data['categorie'],
                'quantite': piece_data['quantite'],
                'seuil_critique': piece_data['seuil'],
                'prix_unitaire': piece_data['prix'],
                'marques_compatibles': piece_data['marques'],
                'fournisseur': 'Burotop Supply'
            }
        )
        pieces.append(piece)
        if created:
            print(f"✓ Pièce créée: {piece.nom} ({piece.quantite} en stock)")
    
    # Créer des tickets
    print("\n🎫 Création des tickets...")
    techniciens = list(Technicien.objects.all())
    
    tickets_data = [
        {
            'client': clients[0],
            'equipement': 'imprimante',
            'marque': 'HP LaserJet Pro',
            'description': 'L\'imprimante ne s\'allume plus après une coupure de courant',
            'priorite': 'haute',
            'statut': 'en-attente'
        },
        {
            'client': clients[1],
            'equipement': 'photocopieur',
            'marque': 'Canon IR2525',
            'description': 'Bourrages papier fréquents et message erreur E000024',
            'priorite': 'moyenne',
            'statut': 'en-cours',
            'technicien': random.choice(techniciens)
        },
        {
            'client': clients[2],
            'equipement': 'ordinateur',
            'marque': 'Dell Optiplex',
            'description': 'Ordinateur très lent, probable problème de disque dur',
            'priorite': 'normale',
            'statut': 'en-cours',
            'technicien': random.choice(techniciens)
        },
        {
            'client': clients[3],
            'equipement': 'imprimante',
            'marque': 'Epson EcoTank',
            'description': 'Qualité d\'impression médiocre, lignes blanches',
            'priorite': 'normale',
            'statut': 'attente-piece',
            'technicien': random.choice(techniciens)
        },
        {
            'client': clients[4],
            'equipement': 'scanner',
            'marque': 'Canon LiDE 400',
            'description': 'Scanner non reconnu par l\'ordinateur',
            'priorite': 'haute',
            'statut': 'en-attente'
        },
        {
            'client': clients[0],
            'equipement': 'photocopieur',
            'marque': 'Xerox WorkCentre',
            'description': 'Réparation terminée - Remplacement du four',
            'priorite': 'haute',
            'statut': 'termine',
            'technicien': random.choice(techniciens),
            'rapport': 'Four défectueux remplacé. Test effectué avec succès.',
            'cout': 1500
        },
    ]
    
    for i, ticket_data in enumerate(tickets_data):
        technicien = ticket_data.get('technicien')
        ticket = Ticket.objects.create(
            client=ticket_data['client'],
            equipement=ticket_data['equipement'],
            marque=ticket_data['marque'],
            serie=f'SN{random.randint(100000, 999999)}',
            description_panne=ticket_data['description'],
            priorite=ticket_data['priorite'],
            statut=ticket_data['statut'],
            technicien=technicien,
            rapport_intervention=ticket_data.get('rapport', ''),
            cout_reparation=ticket_data.get('cout', 0),
            date_creation=timezone.now() - timedelta(days=random.randint(0, 10))
        )
        
        # Définir les dates selon le statut
        if ticket.statut in ['en-cours', 'attente-piece', 'termine']:
            ticket.date_debut = ticket.date_creation + timedelta(hours=random.randint(1, 24))
        
        if ticket.statut == 'termine':
            ticket.date_fin = ticket.date_debut + timedelta(hours=random.randint(2, 48))
            ticket.valide_par_superviseur = False
        
        ticket.save()
        print(f"✓ Ticket créé: {ticket.numero} - {ticket.client.nom} ({ticket.get_statut_display()})")
        
        # Créer notification pour le technicien
        if technicien and ticket.statut != 'termine':
            Notification.objects.create(
                user=technicien.user,
                type_notification='info',
                titre='Nouveau ticket affecté',
                message=f'Ticket {ticket.numero} vous a été affecté'
            )
    
    print("\n✅ Données de test créées avec succès!")
    print("\n📝 Comptes créés:")
    print("  Admin: admin / admin123")
    print("  Superviseur: superviseur / super123")
    print("  Technicien 1: tech1 / tech123")
    print("  Technicien 2: tech2 / tech123")
    print("  Technicien 3: tech3 / tech123")
    print("  Technicien 4: tech4 / tech123")

if __name__ == '__main__':
    create_test_data()
