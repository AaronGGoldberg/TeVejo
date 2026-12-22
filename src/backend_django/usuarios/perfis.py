from django.db.models import Count, Q
from rest_framework.filters import SearchFilter
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ReadOnlyModelViewSet

from .models import DenunciaUsuario, Usuario
from .permissions import IsAdministrador, IsConvivente
from .serializers import PerfilAdminListaSerializer, PerfilDetalheSerializer, precisa_aceitar_termo


class PodeConsultarPerfis(IsConvivente):
    """Convivente com o termo de consentimento aceito."""

    def has_permission(self, request, view):
        return super().has_permission(request, view) and not precisa_aceitar_termo(request.user)


class PodeAbrirPerfil(IsAuthenticated):
    """Quem pode abrir o perfil de uma pessoa: conviventes (com o termo aceito) e administradores."""

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        if request.user.is_staff:
            return True
        return hasattr(request.user, 'convivente') and not precisa_aceitar_termo(request.user)


class PaginacaoPerfis(PageNumberPagination):
    page_size = 20


class PerfilConsultaViewSet(ReadOnlyModelViewSet):
    """Perfis dos participantes do TeVejo.

    - `retrieve` (abrir uma pessoa): conviventes e administradores. É o que o nome de quem postou
      na comunidade abre.
    - `list` (a aba "Pessoas", com busca e denúncias pendentes): **só administradores**.
    """

    permission_classes = [PodeAbrirPerfil]
    pagination_class = PaginacaoPerfis
    filter_backends = [SearchFilter]
    search_fields = ['nome']

    def get_permissions(self):
        if self.action == 'list':
            return [IsAdministrador()]
        return [PodeAbrirPerfil()]

    def get_serializer_class(self):
        return PerfilAdminListaSerializer if self.action == 'list' else PerfilDetalheSerializer

    def get_queryset(self):
        eh_admin = self.request.user.is_staff
        perfis = (
            Usuario.objects.filter(Q(convivente__isnull=False) | Q(curador__isnull=False))
            .exclude(pk=self.request.user.pk)
        )
        if not eh_admin:
            perfis = perfis.filter(is_active=True)  # conta banida some para quem não é administrador
        campos = ('id', 'nome', 'biografia', 'foto', 'is_active')

        if self.action != 'list':
            return perfis.only(*campos).order_by('nome', 'pk')

        perfis = perfis.annotate(
            denuncias_pendentes=Count(
                'denuncias_recebidas',
                filter=Q(denuncias_recebidas__status=DenunciaUsuario.STATUS_PENDENTE),
                distinct=True,
            ),
        ).prefetch_related('sancoes')
        if self.request.query_params.get('denunciadas') in ('1', 'true'):
            perfis = perfis.filter(denuncias_pendentes__gt=0)
        # Quem tem denúncia pendente vem primeiro.
        return perfis.only(*campos).order_by('-denuncias_pendentes', 'nome', 'pk')
