from django.contrib import messages
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.db.models import Q
from courses.models import Inscription
from courses.services import stats_etudiant, statistiques_globales
from .models import User
from .forms import MotDePasseForm, ProfilForm, RegisterForm

def accueil(request):
    if request.user.is_authenticated:
        return redirect('tableau-de-bord')
    return redirect('login')


def inscription(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('tableau-de-bord')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def tableau_de_bord(request):
    contexte = {}
    utilisateur = request.user
    if utilisateur.est_enseignant:
        contexte['mes_cours'] = utilisateur.cours_crees.all()
    elif utilisateur.est_etudiant:
        contexte['suivi'] = [
            {'cours': i.cours, **stats_etudiant(utilisateur, i.cours)}
            for i in utilisateur.inscriptions.select_related('cours__enseignant')
        ]
    else:
        contexte.update(statistiques_globales())
        q = request.GET.get('q', '').strip()
        if q:
            contexte['cours_stats'] = contexte['cours_stats'].filter(
                Q(titre__icontains=q)
                | Q(enseignant__username__icontains=q)
                | Q(enseignant__first_name__icontains=q)
                | Q(enseignant__last_name__icontains=q)
            )
            contexte['utilisateurs_trouves'] = User.objects.filter(
                Q(username__icontains=q)
                | Q(first_name__icontains=q)
                | Q(last_name__icontains=q)
                | Q(email__icontains=q)
            )
        contexte['q'] = q
    return render(request, 'accounts/dashboard.html', contexte)

@login_required
def profil(request):
    utilisateur = request.user
    form_infos = ProfilForm(instance=utilisateur)
    form_mdp = MotDePasseForm(utilisateur)

    if request.method == 'POST':
        if 'enregistrer_infos' in request.POST:
            form_infos = ProfilForm(request.POST, instance=utilisateur)
            if form_infos.is_valid():
                form_infos.save()
                messages.success(request, 'Profil mis à jour.')
                return redirect('profil')
        elif 'changer_mdp' in request.POST:
            form_mdp = MotDePasseForm(utilisateur, request.POST)
            if form_mdp.is_valid():
                user = form_mdp.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Mot de passe modifié.')
                return redirect('profil')

    if utilisateur.est_enseignant:
        stats = [
            ('Cours créés', utilisateur.cours_crees.count()),
            ('Étudiants inscrits', Inscription.objects.filter(cours__enseignant=utilisateur).count()),
        ]
    elif utilisateur.est_etudiant:
        stats = [
            ('Cours suivis', utilisateur.inscriptions.count()),
            ('Devoirs rendus', utilisateur.soumissions.count()),
        ]
    else:
        stats = []

    return render(request, 'accounts/profile.html', {
        'form_infos': form_infos,
        'form_mdp': form_mdp,
        'stats': stats,
    })