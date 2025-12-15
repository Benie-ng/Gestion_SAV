from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import datetime

class Technicien(models.Model):
    """Modèle pour les techniciens SAV"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='technicien')
    telephone = models.CharField(max_length=20)
    specialites = models.JSONField(default=list, blank=True)
    disponible = models.BooleanField(default=True)
    photo = models.ImageField(upload_to='techniciens/', blank=True, null=True)
    
    class Meta:
        verbose_name = "Technicien"
        verbose_name_plural = "Techniciens"
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.telephone}"

class Client(models.Model):
    """Modèle pour les clients"""
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='client')
    nom = models.CharField(max_length=200)
    telephone = models.CharField(max_length=20, unique=True)
    email = models.EmailField()
    adresse = models.TextField()
    ville = models.CharField(max_length=100)
    code_postal = models.CharField(max_length=10, blank=True)
    
    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"
    
    def __str__(self):
        return f"{self.nom} - {self.telephone}"

class Ticket(models.Model):
    """Modèle pour les tickets SAV"""
    STATUT_CHOICES = [
        ('en-attente', 'En attente'),
        ('en-cours', 'En cours'),
        ('termine', 'Terminé'),
        ('attente-piece', 'Attente pièce'),
        ('annule', 'Annulé'),
    ]
    
    PRIORITE_CHOICES = [
        ('basse', 'Basse'),
        ('moyenne', 'Moyenne'),
        ('haute', 'Haute'),
    ]
    
    EQUIPEMENT_CHOICES = [
        ('imprimante', 'Imprimante'),
        ('photocopieur', 'Photocopieur'),
        ('ordinateur', 'Ordinateur'),
        ('scanner', 'Scanner'),
        ('fax', 'Fax'),
        ('autre', 'Autre'),
    ]
    
    numero = models.CharField(max_length=50, unique=True, editable=False)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='tickets')
    equipement = models.CharField(max_length=50, choices=EQUIPEMENT_CHOICES)
    marque = models.CharField(max_length=100)
    serie = models.CharField(max_length=100, blank=True)
    description_panne = models.TextField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en-attente')
    priorite = models.CharField(max_length=10, choices=PRIORITE_CHOICES, default='moyenne')
    technicien = models.ForeignKey(Technicien, on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_debut = models.DateTimeField(null=True, blank=True)
    date_fin = models.DateTimeField(null=True, blank=True)
    rapport_intervention = models.TextField(blank=True)
    cout_reparation = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    valide_par_superviseur = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Ticket"
        verbose_name_plural = "Tickets"
        ordering = ['-date_creation']
    
    def save(self, *args, **kwargs):
        if not self.numero:
            year = datetime.datetime.now().year
            count = Ticket.objects.filter(date_creation__year=year).count() + 1
            self.numero = f"SAV-{year}-{count:05d}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.numero} - {self.client.nom}"

class ImageTicket(models.Model):
    """Images associées à un ticket"""
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='tickets/')
    description = models.CharField(max_length=200, blank=True)
    est_avant = models.BooleanField(default=True, help_text="Photo avant intervention")
    date_upload = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Image Ticket"
        verbose_name_plural = "Images Tickets"
    
    def __str__(self):
        return f"Image {self.ticket.numero} - {'Avant' if self.est_avant else 'Après'}"

class Piece(models.Model):
    """Pièces détachées en stock"""
    nom = models.CharField(max_length=200)
    reference = models.CharField(max_length=100, unique=True)
    categorie = models.CharField(max_length=100)
    marques_compatibles = models.JSONField(default=list)
    quantite = models.IntegerField(default=0)
    seuil_critique = models.IntegerField(default=5)
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)
    fournisseur = models.CharField(max_length=200, blank=True)
    
    class Meta:
        verbose_name = "Pièce"
        verbose_name_plural = "Pièces"
    
    @property
    def est_critique(self):
        return self.quantite <= self.seuil_critique
    
    @property
    def valeur_stock(self):
        return self.quantite * self.prix_unitaire
    
    def __str__(self):
        return f"{self.nom} ({self.reference})"

class MouvementStock(models.Model):
    """Historique des mouvements de stock"""
    TYPE_CHOICES = [
        ('entree', 'Entrée'),
        ('sortie', 'Sortie'),
    ]
    
    piece = models.ForeignKey(Piece, on_delete=models.CASCADE, related_name='mouvements')
    type_mouvement = models.CharField(max_length=10, choices=TYPE_CHOICES)
    quantite = models.IntegerField()
    date = models.DateTimeField(auto_now_add=True)
    ticket = models.ForeignKey(Ticket, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        verbose_name = "Mouvement Stock"
        verbose_name_plural = "Mouvements Stock"
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.get_type_mouvement_display()} - {self.piece.nom} x{self.quantite}"

class Notification(models.Model):
    """Notifications pour les utilisateurs"""
    TYPE_CHOICES = [
        ('info', 'Information'),
        ('success', 'Succès'),
        ('warning', 'Avertissement'),
        ('error', 'Erreur'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    type_notification = models.CharField(max_length=10, choices=TYPE_CHOICES, default='info')
    titre = models.CharField(max_length=200)
    message = models.TextField()
    lue = models.BooleanField(default=False)
    date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.titre} - {self.user.username}"
