from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ETUDIANT = 'etudiant', 'Étudiant'
        ENSEIGNANT = 'enseignant', 'Enseignant'
        ADMIN = 'admin', 'Administrateur'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.ETUDIANT)
    matricule = models.CharField(max_length=30, blank=True)
    specialite = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'utilisateur'

    @property
    def est_etudiant(self):
        return self.role == self.Role.ETUDIANT

    @property
    def est_enseignant(self):
        return self.role == self.Role.ENSEIGNANT

    @property
    def est_admin(self):
        return self.role == self.Role.ADMIN