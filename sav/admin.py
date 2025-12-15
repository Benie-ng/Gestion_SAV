from django.contrib import admin
from .models import Technicien, Client, Ticket, ImageTicket, Piece, MouvementStock, Notification

@admin.register(Technicien)
class TechnicienAdmin(admin.ModelAdmin):
    list_display = ['user', 'telephone', 'disponible']
    list_filter = ['disponible']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'telephone']

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['nom', 'telephone', 'email', 'ville']
    search_fields = ['nom', 'telephone', 'email']
    list_filter = ['ville']

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['numero', 'client', 'equipement', 'statut', 'priorite', 'technicien', 'date_creation']
    list_filter = ['statut', 'priorite', 'equipement', 'valide_par_superviseur']
    search_fields = ['numero', 'client__nom', 'description_panne']
    readonly_fields = ['numero', 'date_creation']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('numero', 'client', 'date_creation')
        }),
        ('Équipement', {
            'fields': ('equipement', 'marque', 'serie', 'description_panne')
        }),
        ('État et priorité', {
            'fields': ('statut', 'priorite', 'technicien', 'valide_par_superviseur')
        }),
        ('Dates', {
            'fields': ('date_debut', 'date_fin')
        }),
        ('Intervention', {
            'fields': ('rapport_intervention', 'cout_reparation')
        }),
    )

@admin.register(ImageTicket)
class ImageTicketAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'description', 'est_avant', 'date_upload']
    list_filter = ['est_avant', 'date_upload']
    search_fields = ['ticket__numero', 'description']

@admin.register(Piece)
class PieceAdmin(admin.ModelAdmin):
    list_display = ['reference', 'nom', 'categorie', 'quantite', 'seuil_critique', 'prix_unitaire', 'est_critique']
    list_filter = ['categorie']
    search_fields = ['nom', 'reference', 'fournisseur']
    
    def est_critique(self, obj):
        return obj.est_critique
    est_critique.boolean = True
    est_critique.short_description = 'Critique'

@admin.register(MouvementStock)
class MouvementStockAdmin(admin.ModelAdmin):
    list_display = ['piece', 'type_mouvement', 'quantite', 'date', 'ticket']
    list_filter = ['type_mouvement', 'date']
    search_fields = ['piece__nom', 'piece__reference']

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'type_notification', 'titre', 'lue', 'date']
    list_filter = ['type_notification', 'lue', 'date']
    search_fields = ['user__username', 'titre', 'message']
