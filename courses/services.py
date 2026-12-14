from django.contrib.auth import get_user_model
from django.db.models import Avg, Count

from .models import Cours, Inscription, Soumission


def stats_etudiant(etudiant, cours):
    """Progression et moyenne d'un étudiant dans un cours."""
    total = cours.devoirs.count()
    soumissions = Soumission.objects.filter(etudiant=etudiant, devoir__cours=cours)
    rendus = soumissions.count()
    moyenne = soumissions.filter(note__isnull=False).aggregate(m=Avg('note'))['m']
    progression = round(rendus * 100 / total) if total else 0
    return {'total': total, 'rendus': rendus, 'moyenne': moyenne, 'progression': progression}


def statistiques_globales():
    """Chiffres pour le tableau de bord de l'administrateur."""
    User = get_user_model()
    return {
        'nb_etudiants': User.objects.filter(role='etudiant').count(),
        'nb_enseignants': User.objects.filter(role='enseignant').count(),
        'nb_cours': Cours.objects.count(),
        'nb_cours_publies': Cours.objects.filter(statut='publie').count(),
        'nb_inscriptions': Inscription.objects.count(),
        'nb_soumissions': Soumission.objects.count(),
        'cours_stats': (Cours.objects.select_related('enseignant')
                        .annotate(nb_inscrits=Count('inscriptions'))
                        .order_by('-nb_inscrits')),
    }