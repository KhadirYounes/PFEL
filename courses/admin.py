from django.contrib import admin
from . import models


@admin.register(models.Cours)
class CoursAdmin(admin.ModelAdmin):
    list_display = ('titre', 'enseignant', 'statut', 'categorie')
    list_filter = ('statut', 'categorie')
    search_fields = ('titre', 'description', 'enseignant__username','enseignant__first_name', 'enseignant__last_name')

for modele in [models.Categorie, models.Module, models.Ressource,
               models.Inscription, models.Devoir, models.Soumission, models.Quiz,
               models.Question, models.Tentative, models.Annonce, models.Message]:
    admin.site.register(modele)