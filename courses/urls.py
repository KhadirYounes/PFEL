from django.urls import path

from . import views

urlpatterns = [
    path('cours/nouveau/', views.nouveau_cours, name='cours-nouveau'),
    path('cours/<int:pk>/', views.detail_cours, name='cours-detail'),
    path('cours/<int:pk>/module/ajouter/', views.ajouter_module, name='module-ajouter'),
    path('cours/<int:pk>/module/<int:module_id>/ressource/ajouter/',
         views.ajouter_ressource, name='ressource-ajouter'),
    path('catalogue/', views.catalogue, name='catalogue'),
    path('cours/<int:pk>/inscription/', views.sinscrire, name='cours-inscription'),
    path('suivre/<int:pk>/', views.suivre_cours, name='cours-suivre'),
    path('cours/<int:pk>/devoir/ajouter/', views.ajouter_devoir, name='devoir-ajouter'),
    path('cours/<int:pk>/supprimer/', views.supprimer_cours, name='cours-supprimer'),
    path('cours/<int:pk>/devoir/<int:devoir_id>/', views.soumissions_devoir, name='devoir-soumissions'),
    path('cours/<int:pk>/devoir/<int:devoir_id>/noter/<int:soumission_id>/',
         views.noter_soumission, name='soumission-noter'),
    path('suivre/<int:pk>/devoir/<int:devoir_id>/rendre/', views.rendre_devoir, name='devoir-rendre'),
    path('cours/<int:pk>/suivi/', views.suivi_cours, name='cours-suivi'),
]