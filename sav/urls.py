from django.urls import path
from . import views

urlpatterns = [
    # Landing & Auth
    path('', views.landing_view, name='landing'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    # Tickets
    path('tickets/', views.tickets_list_view, name='tickets_list'),
    path('tickets/<int:ticket_id>/', views.ticket_detail_view, name='ticket_detail'),
    path('tickets/nouveau/', views.ticket_create_view, name='ticket_create'),
    path('tickets/edit/<int:ticket_id>/', views.ticket_edit_view, name='ticket_edit'),
    path('tickets/delete/<int:ticket_id>/', views.ticket_delete_view, name='ticket_delete'),
    
    # Techniciens
    path('techniciens/', views.techniciens_list_view, name='techniciens_list'),
    
    # Inventaire
    path('inventaire/', views.inventaire_view, name='inventaire'),
    
    # Superviseur
    path('superviseur/', views.dashboard_superviseur_view, name='dashboard_superviseur'),
    path('superviseur/creer-ticket/', views.superviseur_create_ticket, name='superviseur_create_ticket'),
    path('superviseur/valider/<int:ticket_id>/', views.superviseur_valider_ticket, name='superviseur_valider_ticket'),
    
    # Monitoring
    path('monitoring/', views.monitoring_view, name='monitoring'),
    
    # Gestion Techniciens
    path('techniciens/manage/', views.techniciens_manage_view, name='techniciens_manage'),
    path('techniciens/create/', views.technicien_create, name='technicien_create'),
    path('techniciens/edit/<int:tech_id>/', views.technicien_edit, name='technicien_edit'),
    
    # Configuration
    path('configuration/', views.configuration_view, name='configuration'),
    path('configuration/add/', views.config_add, name='config_add'),
    path('configuration/delete/', views.config_delete, name='config_delete'),
    
    # Rapports
    path('rapports/', views.rapports_view, name='rapports'),
    path('rapports/journalier/', views.rapport_journalier, name='rapport_journalier'),
    path('rapports/hebdomadaire/', views.rapport_hebdomadaire, name='rapport_hebdomadaire'),
    path('rapports/mensuel/', views.rapport_mensuel, name='rapport_mensuel'),
]
