from django.conf import settings
from django.db import models

User = settings.AUTH_USER_MODEL


class Categorie(models.Model):
    nom = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = 'categorie'

    def __str__(self):
        return self.nom


class Cours(models.Model):
    class Statut(models.TextChoices):
        BROUILLON = 'brouillon', 'Brouillon'
        PUBLIE = 'publie', 'Publié'
        ARCHIVE = 'archive', 'Archivé'

    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.BROUILLON)
    categorie = models.ForeignKey(Categorie, null=True, blank=True, on_delete=models.SET_NULL)
    enseignant = models.ForeignKey(User, on_delete=models.PROTECT, related_name='cours_crees',
                                   limit_choices_to={'role': 'enseignant'})
    etudiants = models.ManyToManyField(User, through='Inscription', related_name='cours_suivis')

    class Meta:
        db_table = 'cours'

    def __str__(self):
        return self.titre


class Module(models.Model):
    titre = models.CharField(max_length=200)
    ordre = models.PositiveIntegerField(default=1)
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name='modules')

    class Meta:
        db_table = 'module'
        ordering = ['ordre']

    def __str__(self):
        return self.titre



class Ressource(models.Model):
    class Type(models.TextChoices):
        PDF = 'pdf', 'PDF'
        VIDEO = 'video', 'Vidéo'
        LIEN = 'lien', 'Lien'
        FICHIER = 'fichier', 'Fichier'

    titre = models.CharField(max_length=200)
    type = models.CharField(max_length=20, choices=Type.choices)

    # Existing external link support
    url = models.CharField(max_length=500, blank=True, default='')

    # New file upload support
    fichier = models.FileField(
        upload_to='ressources/',
        blank=True,
        null=True
    )

    module = models.ForeignKey(
        Module,
        on_delete=models.CASCADE,
        related_name='ressources'
    )

    class Meta:
        db_table = 'ressource'

    def __str__(self):
        return self.titre



class Inscription(models.Model):
    etudiant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inscriptions',
                                 limit_choices_to={'role': 'etudiant'})
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name='inscriptions')
    date_inscription = models.DateTimeField(auto_now_add=True)
    progression = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    class Meta:
        db_table = 'inscription'
        constraints = [
            models.UniqueConstraint(fields=['etudiant', 'cours'], name='inscription_unique'),
        ]


class Devoir(models.Model):
    consigne = models.TextField()
    date_limite = models.DateTimeField()
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name='devoirs')

    class Meta:
        db_table = 'devoir'


class Soumission(models.Model):
    fichier = models.FileField(upload_to='soumissions/')
    date_depot = models.DateTimeField(auto_now_add=True)
    note = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    commentaire = models.TextField(blank=True)
    devoir = models.ForeignKey(Devoir, on_delete=models.CASCADE, related_name='soumissions')
    etudiant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='soumissions')

    class Meta:
        db_table = 'soumission'
        constraints = [
            models.UniqueConstraint(fields=['devoir', 'etudiant'], name='soumission_unique'),
        ]


class Quiz(models.Model):
    titre = models.CharField(max_length=200)
    duree = models.PositiveIntegerField(null=True, blank=True, help_text='Durée en minutes')
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name='quiz')

    class Meta:
        db_table = 'quiz'

    def __str__(self):
        return self.titre


class Question(models.Model):
    enonce = models.TextField()
    bonne_reponse = models.CharField(max_length=255)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')

    class Meta:
        db_table = 'question'


class Tentative(models.Model):
    score = models.DecimalField(max_digits=5, decimal_places=2)
    date_passage = models.DateTimeField(auto_now_add=True)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='tentatives')
    etudiant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tentatives')

    class Meta:
        db_table = 'tentative'


class Annonce(models.Model):
    titre = models.CharField(max_length=200)
    contenu = models.TextField()
    date_publication = models.DateTimeField(auto_now_add=True)
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name='annonces')

    class Meta:
        db_table = 'annonce'
        ordering = ['-date_publication']


class Message(models.Model):
    contenu = models.TextField()
    date_envoi = models.DateTimeField(auto_now_add=True)
    expediteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages_envoyes')
    destinataire = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages_recus')

    class Meta:
        db_table = 'message'
        ordering = ['-date_envoi']