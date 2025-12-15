from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.db.models import Q, Count, F
from django.utils import timezone
from .models import Ticket, Client, Technicien, Piece, Notification, MouvementStock
from django.contrib.auth.models import User
import json
from django.conf import settings


def get_marques():
    """Charger la liste des marques depuis le fichier JSON"""
    marques_file = settings.BASE_DIR / 'marques.json'
    if marques_file.exists():
        with open(marques_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return ['HP', 'Canon', 'Epson', 'Brother', 'Samsung']

def login_view(request):
    """Vue de connexion"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Bienvenue {user.get_full_name() or user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    
    return render(request, 'sav/login.html')

@login_required
def logout_view(request):
    """Vue de déconnexion"""
    logout(request)
    messages.info(request, 'Vous avez été déconnecté avec succès.')
    return redirect('login')

@login_required
def dashboard_view(request):
    """Dashboard principal avec routage selon le rôle"""
    user = request.user
    context = {'user': user}
    
    # Déterminer le rôle
    is_admin = user.is_superuser or user.is_staff
    is_technicien = hasattr(user, 'technicien')
    is_superviseur = user.groups.filter(name='Superviseurs').exists()
    is_client = hasattr(user, 'client')
    
    if is_admin:
        # Préparer les stats pour admin
        techniciens_list = []
        for tech in Technicien.objects.all():
            tickets_actifs = tech.tickets.filter(statut__in=['en-attente', 'en-cours']).count()
            tickets_total = tech.tickets.count()
            techniciens_list.append({
                'tech': tech,
                'tickets_actifs': tickets_actifs,
                'tickets_total': tickets_total
            })
        
        context.update({
            'total_tickets': Ticket.objects.count(),
            'tickets_en_attente': Ticket.objects.filter(statut='en-attente').count(),
            'tickets_en_cours': Ticket.objects.filter(statut='en-cours').count(),
            'tickets_termines': Ticket.objects.filter(statut='termine').count(),
            'tickets_urgents': Ticket.objects.filter(priorite='haute').count(),
            'techniciens': techniciens_list,
            'pieces_critiques': Piece.objects.filter(quantite__lte=F('seuil_critique')),
            'tickets_recents': Ticket.objects.all()[:10],
        })
        return render(request, 'sav/dashboard_admin.html', context)
    
    elif is_technicien:
        technicien = user.technicien
        tickets = Ticket.objects.filter(technicien=technicien)
        context.update({
            'technicien': technicien,
            'mes_tickets': tickets,
            'tickets_actifs': tickets.filter(statut__in=['en-attente', 'en-cours']).count(),
            'tickets_attente': tickets.filter(statut='en-attente').count(),
            'tickets_cours': tickets.filter(statut='en-cours').count(),
            'tickets_termines': tickets.filter(statut='termine').count(),
        })
        return render(request, 'sav/dashboard_technicien.html', context)
    
    elif is_superviseur:
        context.update({
            'tickets_validation': Ticket.objects.filter(statut='en-attente', valide_par_superviseur=False),
            'tickets_termines': Ticket.objects.filter(statut='termine', valide_par_superviseur=False),
            'total_validation': Ticket.objects.filter(valide_par_superviseur=False).count(),
        })
        return render(request, 'sav/dashboard_superviseur.html', context)
    
    elif is_client:
        client = user.client
        context.update({
            'client': client,
            'mes_tickets': Ticket.objects.filter(client=client),
        })
        return render(request, 'sav/dashboard_client.html', context)
    
    return render(request, 'sav/dashboard_admin.html', context)

@login_required
def tickets_list_view(request):
    """Liste des tickets"""
    tickets = Ticket.objects.all()
    
    statut = request.GET.get('statut')
    equipement = request.GET.get('equipement')
    search = request.GET.get('search')
    
    if statut:
        tickets = tickets.filter(statut=statut)
    if equipement:
        tickets = tickets.filter(equipement=equipement)
    if search:
        tickets = tickets.filter(
            Q(numero__icontains=search) | 
            Q(client__nom__icontains=search) |
            Q(description_panne__icontains=search)
        )
    
    context = {
        'tickets': tickets,
        'statuts': Ticket.STATUT_CHOICES,
        'equipements': Ticket.EQUIPEMENT_CHOICES,
    }
    
    return render(request, 'sav/tickets_list.html', context)

@login_required
def ticket_detail_view(request, ticket_id):
    """Détail d'un ticket"""
    ticket = get_object_or_404(Ticket, id=ticket_id)
    
    context = {
        'ticket': ticket,
        'images': ticket.images.all(),
    }
    
    return render(request, 'sav/ticket_detail.html', context)

@login_required
def ticket_create_view(request):
    """Créer un nouveau ticket"""
    if request.method == 'POST':
        client_nom = request.POST.get('client_nom')
        client_telephone = request.POST.get('client_telephone')
        client_email = request.POST.get('client_email')
        client_adresse = request.POST.get('client_adresse')
        client_ville = request.POST.get('client_ville')
        
        client, created = Client.objects.get_or_create(
            telephone=client_telephone,
            defaults={
                'nom': client_nom,
                'email': client_email,
                'adresse': client_adresse,
                'ville': client_ville,
            }
        )
        
        ticket = Ticket.objects.create(
            client=client,
            equipement=request.POST.get('equipement'),
            marque=request.POST.get('marque'),
            serie=request.POST.get('serie'),
            description_panne=request.POST.get('description_panne'),
            priorite=request.POST.get('priorite', 'moyenne'),
        )
        
        messages.success(request, f'Ticket {ticket.numero} créé avec succès')
        return redirect('ticket_detail', ticket_id=ticket.id)
    
    context = {
        'equipements': Ticket.EQUIPEMENT_CHOICES,
        'priorites': Ticket.PRIORITE_CHOICES,
        'marques': get_marques(),
    }
    
    return render(request, 'sav/ticket_create.html', context)

@login_required
def techniciens_list_view(request):
    """Liste des techniciens"""
    techniciens = Technicien.objects.all()
    
    context = {
        'techniciens': techniciens,
    }
    
    return render(request, 'sav/techniciens_list.html', context)

@login_required
def inventaire_view(request):
    """Gestion de l'inventaire"""
    pieces = Piece.objects.all()
    pieces_critiques = pieces.filter(quantite__lte=F('seuil_critique'))
    
    # Filtres
    search = request.GET.get('search')
    categorie = request.GET.get('categorie')
    stock = request.GET.get('stock')
    
    if search:
        pieces = pieces.filter(
            Q(nom__icontains=search) | 
            Q(reference__icontains=search) |
            Q(fournisseur__icontains=search)
        )
    
    if categorie:
        pieces = pieces.filter(categorie=categorie)
    
    if stock == 'critique':
        pieces = pieces.filter(quantite__lte=F('seuil_critique'))
    elif stock == 'disponible':
        pieces = pieces.filter(quantite__gt=F('seuil_critique'))
    
    # Catégories uniques
    categories = Piece.objects.values_list('categorie', flat=True).distinct()
    
    # Derniers mouvements
    derniers_mouvements = MouvementStock.objects.all().order_by('-date')[:10]
    
    context = {
        'pieces': pieces,
        'pieces_critiques': pieces_critiques,
        'categories': categories,
        'derniers_mouvements': derniers_mouvements,
    }
    
    return render(request, 'sav/inventaire.html', context)


def landing_view(request):
    """Page d'accueil / Landing page"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'sav/landing.html')


@login_required
def dashboard_superviseur_view(request):
    """Dashboard pour superviseurs"""
    from datetime import timedelta
    
    tickets_en_attente = Ticket.objects.filter(statut='en-attente')
    tickets_en_cours = Ticket.objects.filter(statut='en-cours')
    tickets_a_valider = Ticket.objects.filter(statut='termine', valide_par_superviseur=False)
    tickets_actifs = Ticket.objects.filter(statut__in=['en-attente', 'en-cours', 'attente-piece']).order_by('-date_creation')
    techniciens_disponibles = Technicien.objects.filter(disponible=True)
    
    context = {
        'tickets_en_attente': tickets_en_attente,
        'tickets_en_cours': tickets_en_cours,
        'tickets_a_valider': tickets_a_valider,
        'tickets_actifs': tickets_actifs,
        'techniciens_disponibles': techniciens_disponibles,
        'marques': get_marques(),
    }
    
    return render(request, 'sav/dashboard_superviseur.html', context)


@login_required
def superviseur_create_ticket(request):
    """Créer un ticket et l'affecter à un technicien (Superviseur)"""
    if request.method == 'POST':
        # Créer ou récupérer le client
        client_nom = request.POST.get('client_nom')
        client_telephone = request.POST.get('client_telephone')
        client_email = request.POST.get('client_email')
        client_ville = request.POST.get('client_ville')
        
        client, created = Client.objects.get_or_create(
            telephone=client_telephone,
            defaults={
                'nom': client_nom,
                'email': client_email,
                'ville': client_ville,
                'adresse': request.POST.get('client_adresse', ''),
            }
        )
        
        # Récupérer le technicien
        technicien_id = request.POST.get('technicien_id')
        technicien = get_object_or_404(Technicien, id=technicien_id) if technicien_id else None
        
        # Créer le ticket
        ticket = Ticket.objects.create(
            client=client,
            equipement=request.POST.get('equipement'),
            marque=request.POST.get('marque'),
            serie=request.POST.get('serie', ''),
            description_panne=request.POST.get('description_panne'),
            priorite=request.POST.get('priorite', 'moyenne'),
            technicien=technicien,
            statut='en-attente' if not technicien else 'en-cours',
            date_debut=timezone.now() if technicien else None,
        )
        
        # Créer notification pour le technicien
        if technicien:
            Notification.objects.create(
                user=technicien.user,
                type_notification='info',
                titre='Nouveau ticket affecté',
                message=f'Nouveau ticket {ticket.numero} vous a été affecté par le superviseur.'
            )
        
        messages.success(request, f'Ticket {ticket.numero} créé et affecté avec succès!')
        return redirect('dashboard_superviseur')
    
    return redirect('dashboard_superviseur')


@login_required
def superviseur_valider_ticket(request, ticket_id):
    """Valider un ticket terminé (Superviseur)"""
    if request.method == 'POST':
        ticket = get_object_or_404(Ticket, id=ticket_id)
        ticket.valide_par_superviseur = True
        ticket.save()
        
        # Créer notification pour le technicien
        if ticket.technicien:
            Notification.objects.create(
                user=ticket.technicien.user,
                type_notification='success',
                titre='Ticket validé',
                message=f'Votre travail sur le ticket {ticket.numero} a été validé par le superviseur.'
            )
        
        messages.success(request, f'Ticket {ticket.numero} validé avec succès!')
    
    return redirect('dashboard_superviseur')


@login_required
def monitoring_view(request):
    """Vue monitoring temps réel"""
    from datetime import timedelta
    from django.db.models import Count, Q
    
    # Stats globales
    total_tickets = Ticket.objects.count()
    tickets_en_attente = Ticket.objects.filter(statut='en-attente')
    tickets_en_cours = Ticket.objects.filter(statut='en-cours')
    tickets_attente_piece = Ticket.objects.filter(statut='attente-piece')
    
    # Tickets terminés dans les dernières 24h
    hier = timezone.now() - timedelta(hours=24)
    tickets_termines = Ticket.objects.filter(statut='termine', date_fin__gte=hier)
    
    tickets_urgents = Ticket.objects.filter(priorite='haute', statut__in=['en-attente', 'en-cours'])
    
    # Activité des techniciens
    techniciens_data = []
    for tech in Technicien.objects.all():
        tickets_en_cours_count = tech.tickets.filter(statut='en-cours').count()
        tickets_termines_aujourdhui = tech.tickets.filter(
            statut='termine',
            date_fin__date=timezone.now().date()
        ).count()
        
        tech_data = tech
        tech_data.tickets_en_cours = tickets_en_cours_count
        tech_data.tickets_termines_aujourdhui = tickets_termines_aujourdhui
        techniciens_data.append(tech_data)
    
    context = {
        'total_tickets': total_tickets,
        'tickets_en_attente': tickets_en_attente,
        'tickets_en_cours': tickets_en_cours,
        'tickets_attente_piece': tickets_attente_piece,
        'tickets_termines': tickets_termines,
        'tickets_urgents': tickets_urgents,
        'techniciens': techniciens_data,
    }
    
    return render(request, 'sav/monitoring.html', context)


@login_required
def techniciens_manage_view(request):
    """Gestion des techniciens (CRUD)"""
    techniciens = Technicien.objects.all()
    context = {'techniciens': techniciens}
    return render(request, 'sav/techniciens_manage.html', context)


@login_required
def technicien_create(request):
    """Créer un nouveau technicien"""
    if request.method == 'POST':
        try:
            # Créer l'utilisateur
            user = User.objects.create_user(
                username=request.POST.get('username'),
                email=request.POST.get('email'),
                password=request.POST.get('password'),
                first_name=request.POST.get('first_name'),
                last_name=request.POST.get('last_name')
            )
            
            # Créer le technicien
            specialites = [s.strip() for s in request.POST.get('specialites', '').split(',') if s.strip()]
            technicien = Technicien.objects.create(
                user=user,
                telephone=request.POST.get('telephone'),
                specialites=specialites,
                disponible=request.POST.get('disponible') == 'on'
            )
            
            messages.success(request, f'Technicien {user.get_full_name()} créé avec succès!')
        except Exception as e:
            messages.error(request, f'Erreur lors de la création: {str(e)}')
    
    return redirect('techniciens_manage')


@login_required
def technicien_edit(request, tech_id):
    """Modifier un technicien existant"""
    if request.method == 'POST':
        try:
            technicien = get_object_or_404(Technicien, id=tech_id)
            user = technicien.user
            
            # Mettre à jour l'utilisateur
            user.first_name = request.POST.get('first_name')
            user.last_name = request.POST.get('last_name')
            user.email = request.POST.get('email')
            user.save()
            
            # Mettre à jour le technicien
            technicien.telephone = request.POST.get('telephone')
            specialites = [s.strip() for s in request.POST.get('specialites', '').split(',') if s.strip()]
            technicien.specialites = specialites
            technicien.disponible = request.POST.get('disponible') == 'on'
            technicien.save()
            
            messages.success(request, f'Technicien {user.get_full_name()} modifié avec succès!')
        except Exception as e:
            messages.error(request, f'Erreur lors de la modification: {str(e)}')
    
    return redirect('techniciens_manage')


@login_required
def configuration_view(request):
    """Configuration des équipements et marques"""
    import json
    from django.conf import settings
    
    # Charger les équipements depuis le modèle
    equipements = list(Ticket.EQUIPEMENT_CHOICES)
    
    # Charger les marques depuis un fichier ou base
    marques_file = settings.BASE_DIR / 'marques.json'
    if marques_file.exists():
        with open(marques_file, 'r', encoding='utf-8') as f:
            marques = json.load(f)
    else:
        marques = ['HP', 'Canon', 'Epson', 'Brother', 'Samsung', 'Xerox', 'Ricoh', 'Kyocera', 'Dell', 'Lenovo']
        with open(marques_file, 'w', encoding='utf-8') as f:
            json.dump(marques, f, ensure_ascii=False, indent=2)
    
    context = {
        'equipements': [{'value': e[0], 'label': e[1]} for e in equipements],
        'marques': sorted(marques)
    }
    
    return render(request, 'sav/configuration.html', context)


@login_required
def config_add(request):
    """Ajouter un équipement ou une marque"""
    if request.method == 'POST':
        import json
        from django.conf import settings
        
        config_type = request.POST.get('type')
        value = request.POST.get('value', '').strip()
        
        if config_type == 'marque' and value:
            marques_file = settings.BASE_DIR / 'marques.json'
            if marques_file.exists():
                with open(marques_file, 'r', encoding='utf-8') as f:
                    marques = json.load(f)
            else:
                marques = []
            
            if value not in marques:
                marques.append(value)
                with open(marques_file, 'w', encoding='utf-8') as f:
                    json.dump(sorted(marques), f, ensure_ascii=False, indent=2)
                messages.success(request, f'Marque "{value}" ajoutée avec succès!')
            else:
                messages.warning(request, f'La marque "{value}" existe déjà!')
        
        elif config_type == 'equipement':
            messages.info(request, 'Les équipements doivent être ajoutés dans le fichier models.py')
    
    return redirect('configuration')


@login_required
def config_delete(request):
    """Supprimer un équipement ou une marque"""
    if request.method == 'POST':
        import json
        from django.conf import settings
        
        config_type = request.POST.get('type')
        value = request.POST.get('value', '').strip()
        
        if config_type == 'marque' and value:
            marques_file = settings.BASE_DIR / 'marques.json'
            if marques_file.exists():
                with open(marques_file, 'r', encoding='utf-8') as f:
                    marques = json.load(f)
                
                if value in marques:
                    marques.remove(value)
                    with open(marques_file, 'w', encoding='utf-8') as f:
                        json.dump(sorted(marques), f, ensure_ascii=False, indent=2)
                    messages.success(request, f'Marque "{value}" supprimée!')
    
    return redirect('configuration')


@login_required
def ticket_edit_view(request, ticket_id):
    """Modifier un ticket existant"""
    ticket = get_object_or_404(Ticket, id=ticket_id)
    
    if request.method == 'POST':
        try:
            # Mettre à jour le client
            ticket.client.nom = request.POST.get('client_nom')
            ticket.client.telephone = request.POST.get('client_telephone')
            ticket.client.email = request.POST.get('client_email')
            ticket.client.ville = request.POST.get('client_ville')
            ticket.client.save()
            
            # Mettre à jour le ticket
            ticket.equipement = request.POST.get('equipement')
            ticket.marque = request.POST.get('marque')
            ticket.serie = request.POST.get('serie', '')
            ticket.description_panne = request.POST.get('description_panne')
            ticket.statut = request.POST.get('statut')
            ticket.priorite = request.POST.get('priorite')
            ticket.rapport_intervention = request.POST.get('rapport_intervention', '')
            ticket.cout_reparation = request.POST.get('cout_reparation') or 0
            
            # Gérer le technicien
            technicien_id = request.POST.get('technicien_id')
            if technicien_id:
                ticket.technicien = Technicien.objects.get(id=technicien_id)
            else:
                ticket.technicien = None
            
            ticket.save()
            messages.success(request, f'Ticket {ticket.numero} modifié avec succès!')
            return redirect('ticket_detail', ticket_id=ticket.id)
            
        except Exception as e:
            messages.error(request, f'Erreur lors de la modification: {str(e)}')
    
    context = {
        'ticket': ticket,
        'equipements': Ticket.EQUIPEMENT_CHOICES,
        'statuts': Ticket.STATUT_CHOICES,
        'priorites': Ticket.PRIORITE_CHOICES,
        'techniciens': Technicien.objects.all(),
        'marques': get_marques(),
    }
    
    return render(request, 'sav/ticket_edit.html', context)


@login_required
def ticket_delete_view(request, ticket_id):
    """Supprimer un ticket"""
    if request.method == 'POST':
        ticket = get_object_or_404(Ticket, id=ticket_id)
        numero = ticket.numero
        ticket.delete()
        messages.success(request, f'Ticket {numero} supprimé avec succès!')
        return redirect('tickets_list')
    return redirect('tickets_list')


@login_required
def rapports_view(request):
    """Vue de la page des rapports"""
    from django.db.models import Sum
    
    stats = {
        'total_tickets': Ticket.objects.count(),
        'tickets_termines': Ticket.objects.filter(statut='termine').count(),
        'tickets_en_cours': Ticket.objects.filter(statut='en-cours').count(),
        'revenu_total': Ticket.objects.filter(statut='termine').aggregate(Sum('cout_reparation'))['cout_reparation__sum'] or 0,
    }
    
    return render(request, 'sav/rapports.html', {'stats': stats})


@login_required
def rapport_journalier(request):
    """Générer un rapport journalier"""
    from datetime import datetime, timedelta
    from django.http import HttpResponse
    import csv
    
    format_type = request.GET.get('format', 'excel')
    aujourd_hui = timezone.now().date()
    
    tickets = Ticket.objects.filter(date_creation__date=aujourd_hui)
    
    if format_type == 'excel':
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="rapport_journalier_{aujourd_hui}.csv"'
        response.write('\ufeff')  # BOM UTF-8
        
        writer = csv.writer(response)
        writer.writerow(['Numéro', 'Client', 'Équipement', 'Marque', 'Statut', 'Priorité', 'Technicien', 'Coût', 'Date Création'])
        
        for ticket in tickets:
            writer.writerow([
                ticket.numero,
                ticket.client.nom,
                ticket.get_equipement_display(),
                ticket.marque,
                ticket.get_statut_display(),
                ticket.get_priorite_display(),
                ticket.technicien.user.get_full_name() if ticket.technicien else '-',
                f"{ticket.cout_reparation} DH",
                ticket.date_creation.strftime('%d/%m/%Y %H:%M')
            ])
        
        return response
    
    # Format PDF (simplifié - texte)
    response = HttpResponse(content_type='text/plain; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="rapport_journalier_{aujourd_hui}.txt"'
    
    response.write(f"RAPPORT JOURNALIER - {aujourd_hui.strftime('%d/%m/%Y')}\n")
    response.write("=" * 80 + "\n\n")
    response.write(f"Nombre total de tickets: {tickets.count()}\n")
    response.write(f"Tickets terminés: {tickets.filter(statut='termine').count()}\n")
    response.write(f"Tickets en cours: {tickets.filter(statut='en-cours').count()}\n\n")
    response.write("LISTE DES TICKETS\n")
    response.write("-" * 80 + "\n")
    
    for ticket in tickets:
        response.write(f"\n{ticket.numero} - {ticket.client.nom}\n")
        response.write(f"  Équipement: {ticket.get_equipement_display()} ({ticket.marque})\n")
        response.write(f"  Statut: {ticket.get_statut_display()} | Priorité: {ticket.get_priorite_display()}\n")
        if ticket.technicien:
            response.write(f"  Technicien: {ticket.technicien.user.get_full_name()}\n")
    
    return response


@login_required
def rapport_hebdomadaire(request):
    """Générer un rapport hebdomadaire"""
    from datetime import timedelta
    from django.http import HttpResponse
    from django.db.models import Sum, Count
    import csv
    
    format_type = request.GET.get('format', 'excel')
    aujourd_hui = timezone.now().date()
    debut_semaine = aujourd_hui - timedelta(days=7)
    
    tickets = Ticket.objects.filter(date_creation__date__gte=debut_semaine)
    
    if format_type == 'excel':
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="rapport_hebdomadaire_{aujourd_hui}.csv"'
        response.write('\ufeff')
        
        writer = csv.writer(response)
        writer.writerow(['RAPPORT HEBDOMADAIRE', f'{debut_semaine} au {aujourd_hui}'])
        writer.writerow([])
        writer.writerow(['Numéro', 'Client', 'Équipement', 'Statut', 'Technicien', 'Coût', 'Date'])
        
        for ticket in tickets:
            writer.writerow([
                ticket.numero,
                ticket.client.nom,
                ticket.get_equipement_display(),
                ticket.get_statut_display(),
                ticket.technicien.user.get_full_name() if ticket.technicien else '-',
                f"{ticket.cout_reparation} DH",
                ticket.date_creation.strftime('%d/%m/%Y')
            ])
        
        writer.writerow([])
        writer.writerow(['STATISTIQUES'])
        writer.writerow(['Total tickets', tickets.count()])
        writer.writerow(['Terminés', tickets.filter(statut='termine').count()])
        writer.writerow(['En cours', tickets.filter(statut='en-cours').count()])
        writer.writerow(['Revenu total', f"{tickets.filter(statut='termine').aggregate(Sum('cout_reparation'))['cout_reparation__sum'] or 0} DH"])
        
        return response
    
    # Format texte
    response = HttpResponse(content_type='text/plain; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="rapport_hebdomadaire_{aujourd_hui}.txt"'
    
    response.write(f"RAPPORT HEBDOMADAIRE\n")
    response.write(f"Du {debut_semaine.strftime('%d/%m/%Y')} au {aujourd_hui.strftime('%d/%m/%Y')}\n")
    response.write("=" * 80 + "\n\n")
    response.write(f"Total tickets: {tickets.count()}\n")
    response.write(f"Terminés: {tickets.filter(statut='termine').count()}\n")
    response.write(f"En cours: {tickets.filter(statut='en-cours').count()}\n\n")
    
    return response


@login_required
def rapport_mensuel(request):
    """Générer un rapport mensuel"""
    from datetime import timedelta
    from django.http import HttpResponse
    from django.db.models import Sum
    import csv
    
    format_type = request.GET.get('format', 'excel')
    aujourd_hui = timezone.now().date()
    debut_mois = aujourd_hui - timedelta(days=30)
    
    tickets = Ticket.objects.filter(date_creation__date__gte=debut_mois)
    
    if format_type == 'excel':
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="rapport_mensuel_{aujourd_hui}.csv"'
        response.write('\ufeff')
        
        writer = csv.writer(response)
        writer.writerow(['RAPPORT MENSUEL', f'{debut_mois} au {aujourd_hui}'])
        writer.writerow([])
        writer.writerow(['Numéro', 'Client', 'Équipement', 'Statut', 'Technicien', 'Coût', 'Date'])
        
        for ticket in tickets:
            writer.writerow([
                ticket.numero,
                ticket.client.nom,
                ticket.get_equipement_display(),
                ticket.get_statut_display(),
                ticket.technicien.user.get_full_name() if ticket.technicien else '-',
                f"{ticket.cout_reparation} DH",
                ticket.date_creation.strftime('%d/%m/%Y')
            ])
        
        writer.writerow([])
        writer.writerow(['STATISTIQUES MENSUELLES'])
        writer.writerow(['Total tickets', tickets.count()])
        writer.writerow(['Terminés', tickets.filter(statut='termine').count()])
        writer.writerow(['Revenu total', f"{tickets.filter(statut='termine').aggregate(Sum('cout_reparation'))['cout_reparation__sum'] or 0} DH"])
        
        return response
    
    response = HttpResponse(content_type='text/plain; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="rapport_mensuel_{aujourd_hui}.txt"'
    response.write(f"RAPPORT MENSUEL - 30 derniers jours\n")
    response.write("=" * 80 + "\n")
    return response
