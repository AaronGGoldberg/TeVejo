from django.urls import path

from . import views
from .moderacao import AplicarSancaoView, DenunciarUsuarioView, RevogarSancaoView
from .perfis import PerfilConsultaViewSet

app_name = 'usuarios'

urlpatterns = [
    path('perfis/', PerfilConsultaViewSet.as_view({'get': 'list'}), name='lista-perfis'),
    path('perfis/<int:pk>/', PerfilConsultaViewSet.as_view({'get': 'retrieve'}), name='detalhe-perfil'),
    path('perfis/<int:pk>/denunciar/', DenunciarUsuarioView.as_view(), name='denunciar-usuario'),
    path('perfis/<int:pk>/sancoes/', AplicarSancaoView.as_view(), name='aplicar-sancao'),
    path('sancoes/<int:pk>/revogar/', RevogarSancaoView.as_view(), name='revogar-sancao'),
    path('me/', views.UsuarioMeView.as_view(), name='me'),
    path('me/aceitar-termo/', views.AceitarTermoView.as_view(), name='aceitar-termo'),
    path('me/excluir/', views.ExcluirContaView.as_view(), name='excluir-conta'),
    path('me/guia/', views.ResponderConviteGuiaView.as_view(), name='responder-guia'),
    path('cadastro/', views.CadastroConviventeView.as_view(), name='cadastro'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('login/google/', views.GoogleLoginView.as_view(), name='login-google'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
]
