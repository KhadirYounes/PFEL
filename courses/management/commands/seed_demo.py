import random
from datetime import timedelta
from decimal import Decimal

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from courses.models import (Categorie, Cours, Devoir, Inscription, Module,
                            Ressource, Soumission)

MOT_DE_PASSE = 'demo1234'

ENSEIGNANTS = [
    ('prof_amina', 'Amina', 'Benali', 'Informatique'),
    ('prof_karim', 'Karim', 'Haddad', 'Mathématiques'),
    ('prof_sara', 'Sara', 'Mansouri', 'Langues'),
]

ETUDIANTS = [
    ('etu_yacine', 'Yacine', 'Boudiaf'),
    ('etu_lina', 'Lina', 'Cherif'),
    ('etu_omar', 'Omar', 'Belkacem'),
    ('etu_meriem', 'Meriem', 'Saidi'),
    ('etu_anis', 'Anis', 'Rahmani'),
    ('etu_ines', 'Inès', 'Khelifi'),
    ('etu_walid', 'Walid', 'Taleb'),
    ('etu_nour', 'Nour', 'Bensaid'),
]

COURS = [
    ('Introduction à Python',
     'Les bases de la programmation : variables, boucles et fonctions.',
     'Informatique', 'prof_amina', ['Premiers pas', 'Structures de contrôle']),
    ('Bases de données SQL',
     'Concevoir une base de données et écrire des requêtes SQL.',
     'Informatique', 'prof_amina', ['Modèle relationnel', 'Requêtes SQL']),
    ('Développement web avec Django',
     'Créer une application web avec modèles, vues et templates.',
     'Informatique', 'prof_amina', ['Modèles et vues', 'Templates']),
    ('Algèbre linéaire',
     'Matrices, systèmes linéaires et espaces vectoriels.',
     'Mathématiques', 'prof_karim', ['Matrices', 'Espaces vectoriels']),
    ('Probabilités et statistiques',
     'Les notions de base des probabilités et de la statistique.',
     'Mathématiques', 'prof_karim', ['Probabilités', 'Variables aléatoires']),
    ('English for Beginners',
     'Learn simple English for everyday situations.',
     'Langues', 'prof_sara', ['Greetings', 'Daily life']),
]


class Command(BaseCommand):
    help = 'Crée des données de démonstration (enseignants, étudiants, cours).'

    def handle(self, *args, **options):
        random.seed(1)
        maintenant = timezone.now()

        profs = {}
        for username, prenom, nom, spec in ENSEIGNANTS:
            u, cree = User.objects.get_or_create(username=username, defaults=dict(
                first_name=prenom, last_name=nom, email=f'{username}@demo.dz',
                role=User.Role.ENSEIGNANT, specialite=spec))
            if cree:
                u.set_password(MOT_DE_PASSE)
                u.save()
            profs[username] = u

        etudiants = []
        for i, (username, prenom, nom) in enumerate(ETUDIANTS, start=1):
            u, cree = User.objects.get_or_create(username=username, defaults=dict(
                first_name=prenom, last_name=nom, email=f'{username}@demo.dz',
                role=User.Role.ETUDIANT, matricule=f'2026{i:03d}'))
            if cree:
                u.set_password(MOT_DE_PASSE)
                u.save()
            etudiants.append(u)

        cours_crees = []
        for titre, desc, cat, prof, modules in COURS:
            categorie, _ = Categorie.objects.get_or_create(nom=cat)
            cours, _ = Cours.objects.get_or_create(titre=titre, defaults=dict(
                description=desc, statut=Cours.Statut.PUBLIE,
                categorie=categorie, enseignant=profs[prof]))
            for ordre, titre_module in enumerate(modules, start=1):
                module, _ = Module.objects.get_or_create(
                    cours=cours, titre=titre_module, defaults={'ordre': ordre})
                Ressource.objects.get_or_create(
                    module=module, titre=f'Support : {titre_module}',
                    defaults=dict(type='pdf', url='https://example.com/support.pdf'))
                Ressource.objects.get_or_create(
                    module=module, titre=f'Vidéo : {titre_module}',
                    defaults=dict(type='video', url='https://www.youtube.com'))
            passe, _ = Devoir.objects.get_or_create(
                cours=cours, consigne=f'Exercices sur « {modules[0]} ».',
                defaults={'date_limite': maintenant - timedelta(days=5)})
            futur, _ = Devoir.objects.get_or_create(
                cours=cours, consigne=f'Mini-projet : {titre}.',
                defaults={'date_limite': maintenant + timedelta(days=10)})
            cours_crees.append((cours, passe, futur))

        for etudiant in etudiants:
            for cours, passe, futur in random.sample(cours_crees, 3):
                Inscription.objects.get_or_create(etudiant=etudiant, cours=cours)
                if random.random() < 0.8:
                    self.rendre(etudiant, passe, avec_note=random.random() < 0.7)
                if random.random() < 0.3:
                    self.rendre(etudiant, futur, avec_note=False)

        self.stdout.write(self.style.SUCCESS(
            f'Données de démonstration prêtes. Mot de passe de tous les comptes : {MOT_DE_PASSE}'))

    def rendre(self, etudiant, devoir, avec_note):
        if Soumission.objects.filter(devoir=devoir, etudiant=etudiant).exists():
            return
        s = Soumission(devoir=devoir, etudiant=etudiant)
        if avec_note:
            s.note = Decimal(random.choice(['9', '10.5', '12', '13.5', '15', '16.5', '18']))
            s.commentaire = random.choice(
                ['Bon travail.', 'Peut mieux faire.', 'Très bien.', 'Travail correct.'])
        s.fichier.save(f'demo_{etudiant.username}_{devoir.pk}.txt',
                       ContentFile('Devoir de démonstration'.encode()), save=False)
        s.save()