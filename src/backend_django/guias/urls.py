from django.urls import path

from .views import (
    FavoritoGuiaView,
    GuiaViewSet,
    MeusFavoritosView,
    ProgressoRotinaView,
    PublicacaoGuiaView,
)

lista = GuiaViewSet.as_view({'get': 'list', 'post': 'create'})
detalhe = GuiaViewSet.as_view({
    'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy',
})

urlpatterns = [
    path('', lista, name='guia-list'),
    # Antes de `<int:pk>/` não há conflito, mas fica explícito que "favoritos" não é um id.
    path('favoritos/', MeusFavoritosView.as_view(), name='guia-favoritos'),
    path('<int:pk>/', detalhe, name='guia-detail'),
    path('<int:pk>/publicar/', PublicacaoGuiaView.as_view(acao='publicar'), name='guia-publicar'),
    path('<int:pk>/despublicar/', PublicacaoGuiaView.as_view(acao='despublicar'), name='guia-despublicar'),
    path('<int:pk>/favorito/', FavoritoGuiaView.as_view(), name='guia-favorito'),
    path('<int:pk>/progresso/', ProgressoRotinaView.as_view(), name='guia-progresso'),
]
