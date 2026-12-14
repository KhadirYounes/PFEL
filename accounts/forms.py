from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm
from .models import User


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for champ in self.fields.values():
            champ.widget.attrs['class'] = 'form-control'


class RegisterForm(UserCreationForm):
    role = forms.ChoiceField(
        label='Je suis',
        choices=[
            (User.Role.ETUDIANT, 'Étudiant'),
            (User.Role.ENSEIGNANT, 'Enseignant'),
        ],
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nom, champ in self.fields.items():
            champ.widget.attrs['class'] = 'form-select' if nom == 'role' else 'form-control'



class ProfilForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'matricule', 'specialite')
        labels = {
            'first_name': 'Prénom',
            'last_name': 'Nom',
            'email': 'Email',
            'matricule': 'Matricule',
            'specialite': 'Spécialité',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.est_etudiant:
            del self.fields['matricule']
        if not self.instance.est_enseignant:
            del self.fields['specialite']
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        for champ in self.fields.values():
            champ.widget.attrs['class'] = 'form-control'


class MotDePasseForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for champ in self.fields.values():
            champ.widget.attrs['class'] = 'form-control'


