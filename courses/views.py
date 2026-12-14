from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (CoursForm, DevoirForm, ModuleForm, NoteForm, RessourceForm,
                    SoumissionForm)
from .models import Cours, Devoir, Inscription, Module, Soumission
from .services import stats_etudiant

def enseignant_requis(vue):
    """Réserve une page aux enseignants connectés."""
    @wraps(vue)
    @login_required
    def enveloppe(request, *args, **kwargs):
        if not request.user.est_enseignant:
            raise PermissionDenied
        return vue(request, *args, **kwargs)
    return enveloppe


@enseignant_requis
def nouveau_cours(request):
    form = CoursForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        cours = form.save(commit=False)
        cours.enseignant = request.user
        cours.save()
        messages.success(request, 'Cours créé. Ajoutez maintenant des modules.')
        return redirect('cours-detail', pk=cours.pk)
    return render(request, 'courses/cours_form.html', {'form': form})


@enseignant_requis
def detail_cours(request, pk):
    cours = get_object_or_404(Cours, pk=pk, enseignant=request.user)
    return render(request, 'courses/cours_detail.html', {
        'cours': cours,
        'modules': cours.modules.prefetch_related('ressources'),
        'module_form': ModuleForm(),
        'ressource_form': RessourceForm(),
        'devoirs': cours.devoirs.annotate(nb=Count('soumissions')).order_by('date_limite'),
        'devoir_form': DevoirForm(),
    })


@enseignant_requis
@require_POST
def ajouter_module(request, pk):
    cours = get_object_or_404(Cours, pk=pk, enseignant=request.user)
    form = ModuleForm(request.POST)
    if form.is_valid():
        module = form.save(commit=False)
        module.cours = cours
        module.save()
        messages.success(request, 'Module ajouté.')
    else:
        messages.error(request, 'Vérifiez les champs du module.')
    return redirect('cours-detail', pk=pk)


@enseignant_requis
@require_POST
def ajouter_ressource(request, pk, module_id):
    cours = get_object_or_404(Cours, pk=pk, enseignant=request.user)
    module = get_object_or_404(Module, pk=module_id, cours=cours)
    form = RessourceForm(request.POST)
    if form.is_valid():
        ressource = form.save(commit=False)
        ressource.module = module
        ressource.save()
        messages.success(request, 'Ressource ajoutée.')
    else:
        messages.error(request, 'Vérifiez les champs de la ressource.')
    return redirect('cours-detail', pk=pk)

def etudiant_requis(vue):
    """Réserve une page aux étudiants connectés."""
    @wraps(vue)
    @login_required
    def enveloppe(request, *args, **kwargs):
        if not request.user.est_etudiant:
            raise PermissionDenied
        return vue(request, *args, **kwargs)
    return enveloppe


@etudiant_requis
def catalogue(request):
    cours_liste = Cours.objects.filter(statut='publie').select_related('enseignant', 'categorie')
    inscrits = set(request.user.inscriptions.values_list('cours_id', flat=True))
    return render(request, 'courses/catalogue.html', {
        'cours_liste': cours_liste,
        'inscrits': inscrits,
    })


@etudiant_requis
@require_POST
def sinscrire(request, pk):
    cours = get_object_or_404(Cours, pk=pk, statut='publie')
    Inscription.objects.get_or_create(etudiant=request.user, cours=cours)
    messages.success(request, f'Vous êtes inscrit au cours « {cours.titre} ».')
    return redirect('cours-suivre', pk=pk)


@etudiant_requis
def suivre_cours(request, pk):
    inscription = get_object_or_404(Inscription, etudiant=request.user, cours_id=pk)
    cours = inscription.cours
    rendus = {s.devoir_id: s for s in
              Soumission.objects.filter(etudiant=request.user, devoir__cours=cours)}
    maintenant = timezone.now()
    devoirs = []
    for d in cours.devoirs.order_by('date_limite'):
        s = rendus.get(d.pk)
        ferme = maintenant > d.date_limite
        note_donnee = s is not None and s.note is not None
        devoirs.append({
            'devoir': d,
            'soumission': s,
            'ferme': ferme,
            'peut_rendre': not ferme and not note_donnee,
        })
    return render(request, 'courses/cours_suivre.html', {
        'cours': cours,
        'modules': cours.modules.prefetch_related('ressources'),
        'devoirs': devoirs,
        'soumission_form': SoumissionForm(),
    })

@enseignant_requis
@require_POST
def ajouter_devoir(request, pk):
    cours = get_object_or_404(Cours, pk=pk, enseignant=request.user)
    form = DevoirForm(request.POST)
    if form.is_valid():
        devoir = form.save(commit=False)
        devoir.cours = cours
        devoir.save()
        messages.success(request, 'Devoir ajouté.')
    else:
        messages.error(request, 'Vérifiez la consigne et la date limite.')
    return redirect('cours-detail', pk=pk)


@enseignant_requis
def soumissions_devoir(request, pk, devoir_id):
    cours = get_object_or_404(Cours, pk=pk, enseignant=request.user)
    devoir = get_object_or_404(Devoir, pk=devoir_id, cours=cours)
    lignes = [(s, NoteForm(instance=s))
              for s in devoir.soumissions.select_related('etudiant')]
    return render(request, 'courses/devoir_soumissions.html', {
        'cours': cours, 'devoir': devoir, 'lignes': lignes,
    })



@enseignant_requis
@require_POST
def ajouter_ressource(request, pk, module_id):
    cours = get_object_or_404(Cours, pk=pk, enseignant=request.user)
    module = get_object_or_404(Module, pk=module_id, cours=cours)

    form = RessourceForm(request.POST, request.FILES)

    if form.is_valid():
        ressource = form.save(commit=False)
        ressource.module = module
        ressource.save()
        messages.success(request, 'Ressource ajoutée.')
    else:
        messages.error(request, 'Vérifiez les champs de la ressource.')

    return redirect('cours-detail', pk=pk)

@enseignant_requis
@require_POST
def noter_soumission(request, pk, devoir_id, soumission_id):
    cours = get_object_or_404(Cours, pk=pk, enseignant=request.user)
    soumission = get_object_or_404(
        Soumission,
        pk=soumission_id,
        devoir_id=devoir_id,
        devoir__cours=cours
    )

    form = NoteForm(request.POST, instance=soumission)

    if form.is_valid():
        form.save()
        messages.success(request, 'Note enregistrée.')
    else:
        messages.error(request, 'La note doit être comprise entre 0 et 20.')

    return redirect('devoir-soumissions', pk=pk, devoir_id=devoir_id)

@etudiant_requis
@require_POST
def rendre_devoir(request, pk, devoir_id):
    get_object_or_404(Inscription, etudiant=request.user, cours_id=pk)
    devoir = get_object_or_404(Devoir, pk=devoir_id, cours_id=pk)
    if timezone.now() > devoir.date_limite:
        messages.error(request, 'La date limite est dépassée.')
        return redirect('cours-suivre', pk=pk)
    existante = Soumission.objects.filter(devoir=devoir, etudiant=request.user).first()
    if existante and existante.note is not None:
        messages.error(request, 'Ce devoir est déjà noté.')
        return redirect('cours-suivre', pk=pk)
    form = SoumissionForm(request.POST, request.FILES, instance=existante)
    if form.is_valid():
        soumission = form.save(commit=False)
        soumission.devoir = devoir
        soumission.etudiant = request.user
        soumission.save()
        messages.success(request, 'Devoir envoyé.')
    else:
        messages.error(request, 'Choisissez un fichier.')
    return redirect('cours-suivre', pk=pk)

@enseignant_requis
def suivi_cours(request, pk):
    cours = get_object_or_404(Cours, pk=pk, enseignant=request.user)
    lignes = []
    for inscription in cours.inscriptions.select_related('etudiant'):
        lignes.append({'etudiant': inscription.etudiant,
                       **stats_etudiant(inscription.etudiant, cours)})
    return render(request, 'courses/cours_suivi.html', {'cours': cours, 'lignes': lignes})

def admin_requis(vue):
    """Réserve une page aux administrateurs connectés."""
    @wraps(vue)
    @login_required
    def enveloppe(request, *args, **kwargs):
        if not request.user.est_admin:
            raise PermissionDenied
        return vue(request, *args, **kwargs)
    return enveloppe


@admin_requis
@require_POST
def supprimer_cours(request, pk):
    cours = get_object_or_404(Cours, pk=pk)
    titre = cours.titre
    cours.delete()
    messages.success(request, f'Le cours « {titre} » a été supprimé.')
    return redirect('tableau-de-bord')