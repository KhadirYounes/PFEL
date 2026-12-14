from django import forms

from .models import Cours, Devoir, Module, Ressource, Soumission

class BootstrapMixin:
    """Ajoute le style Bootstrap à tous les champs."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for champ in self.fields.values():
            if isinstance(champ.widget, forms.Select):
                champ.widget.attrs['class'] = 'form-select'
            else:
                champ.widget.attrs['class'] = 'form-control'


class CoursForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Cours
        fields = ['titre', 'description', 'categorie', 'statut']
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}


class ModuleForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Module
        fields = ['titre', 'ordre']



class RessourceForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Ressource
        fields = ['titre', 'type', 'url', 'fichier']
        widgets = {
            'url': forms.TextInput(
                attrs={'placeholder': 'https://...'}
            ),
            'fichier': forms.ClearableFileInput(
                attrs={'class': 'form-control'}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        url = cleaned_data.get('url')
        fichier = cleaned_data.get('fichier')

        if not url and not fichier:
            raise forms.ValidationError(
                "Veuillez ajouter un lien ou un fichier."
            )

        return cleaned_data


class DevoirForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Devoir
        fields = ['consigne', 'date_limite']
        widgets = {
            'consigne': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Consigne du devoir'}),
            'date_limite': forms.DateTimeInput(attrs={'type': 'datetime-local'},
                                               format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['date_limite'].input_formats = ['%Y-%m-%dT%H:%M']


class SoumissionForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Soumission
        fields = ['fichier']


class NoteForm(BootstrapMixin, forms.ModelForm):
    note = forms.DecimalField(
        min_value=0, max_value=20, max_digits=4, decimal_places=2,
        widget=forms.NumberInput(attrs={'step': '0.25', 'placeholder': 'Note /20'}),
    )

    class Meta:
        model = Soumission
        fields = ['note', 'commentaire']
        widgets = {'commentaire': forms.TextInput(attrs={'placeholder': 'Commentaire'})}