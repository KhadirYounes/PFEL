from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views
from .forms import LoginForm

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('connexion/', LoginView.as_view(authentication_form=LoginForm), name='login'),
    path('deconnexion/', LogoutView.as_view(), name='logout'),
    path('inscription/', views.inscription, name='inscription'),
    path('tableau-de-bord/', views.tableau_de_bord, name='tableau-de-bord'),
    path('profil/', views.profil, name='profil'),
]
