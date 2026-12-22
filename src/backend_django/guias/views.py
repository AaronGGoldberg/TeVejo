from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from usuarios.permissions import IsCurador

from .models import FavoritoGuia, Guia
from .permissions import IsAutorDoGuia
from .serializers import (
    GuiaResumoSerializer,
    GuiaSerializer,
    ProgressoSerializer,
    SalvarProgressoSerializer,
)
from .services import FavoritoService, GuiaService, ProgressoService


def guias_visiveis(user):
    """Publicados para todos; rascunhos só para o curador que os escreveu."""
    visiveis = Q(status=Guia.STATUS_PUBLICADO)
    curador = getattr(user, 'curador', None) if user and user.is_authenticated else None
    if curador is not None:
        visiveis |= Q(curador=curador)
    return Guia.objects.filter(visiveis).select_related('curador').prefetch_related('passos', 'fontes')


def ids_favoritos(user):
    if not user or not user.is_authenticated:
        return set()
    return set(FavoritoGuia.objects.filter(usuario=user).values_list('guia_id', flat=True))


class GuiaViewSet(viewsets.ModelViewSet):
    """Guias e Rotinas Visuais (CDU-033 consultar, CDU-034 manter)."""

    serializer_class = GuiaSerializer

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsCurador(), IsAutorDoGuia()]
        if self.action == 'create':
            return [IsCurador()]
        return [AllowAny()]

    def get_queryset(self):
        return guias_visiveis(self.request.user)

    def get_serializer_class(self):
        return GuiaResumoSerializer if self.action == 'list' else GuiaSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        if self.action == 'list':
            ctx['favoritos'] = ids_favoritos(self.request.user)
        return ctx

    @extend_schema(parameters=[
        OpenApiParameter('caminho', str, enum=[c for c, _ in Guia.CAMINHO_CHOICES]),
        OpenApiParameter('busca', str, description='Situação descrita em linguagem comum.'),
        OpenApiParameter('meus', bool, description='Curador: só os próprios guias, inclusive rascunhos.'),
    ])
    def list(self, request, *args, **kwargs):
        guias = self.get_queryset()
        curador = getattr(request.user, 'curador', None) if request.user.is_authenticated else None
        if request.query_params.get('meus') in ('1', 'true') and curador is not None:
            guias = guias.filter(curador=curador).order_by('-atualizado_em')
        else:
            guias = guias.filter(status=Guia.STATUS_PUBLICADO)

        caminho = request.query_params.get('caminho')
        if caminho:
            guias = guias.filter(caminho=caminho)

        busca = (request.query_params.get('busca') or '').strip()[:200]
        lista = GuiaService.buscar(guias, busca) if busca else list(guias)

        serializer = self.get_serializer(lista, many=True)
        return Response(serializer.data)

    def perform_create(self, serializer):
        serializer.save(curador=self.request.user.curador)


class PublicacaoGuiaView(APIView):
    """Publicar ou voltar a rascunho. Só o autor."""

    permission_classes = [IsCurador]
    acao = 'publicar'

    @extend_schema(request=None, responses={200: GuiaSerializer})
    def post(self, request, pk):
        guia = get_object_or_404(Guia, pk=pk, curador=request.user.curador)
        if self.acao == 'publicar':
            GuiaService.publicar(guia)
        else:
            GuiaService.despublicar(guia)
        return Response(GuiaSerializer(guia, context={'request': request}).data)


class FavoritoGuiaView(APIView):
    """PUT adiciona e DELETE remove (idempotentes: a sincronização pode repetir)."""

    permission_classes = [IsAuthenticated]

    def _guia(self, request, pk):
        return get_object_or_404(guias_visiveis(request.user), pk=pk)

    @extend_schema(request=None, responses={204: None})
    def put(self, request, pk):
        FavoritoService.adicionar(request.user, self._guia(request, pk))
        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(request=None, responses={204: None})
    def delete(self, request, pk):
        FavoritoService.remover(request.user, self._guia(request, pk))
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeusFavoritosView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: GuiaResumoSerializer(many=True)})
    def get(self, request):
        guias = guias_visiveis(request.user).filter(
            status=Guia.STATUS_PUBLICADO, favoritos__usuario=request.user,
        ).order_by('-favoritos__criado_em')
        contexto = {'request': request, 'favoritos': {g.pk for g in guias}}
        return Response(GuiaResumoSerializer(guias, many=True, context=contexto).data)


class ProgressoRotinaView(APIView):
    """Cartões marcados e onde a pessoa parou numa rotina."""

    permission_classes = [IsAuthenticated]

    def _guia(self, request, pk):
        return get_object_or_404(guias_visiveis(request.user), pk=pk)

    @extend_schema(responses={200: ProgressoSerializer})
    def get(self, request, pk):
        progresso = ProgressoService.obter(request.user, self._guia(request, pk))
        if progresso is None:
            return Response({'passos_concluidos': [], 'passo_atual': 0, 'atualizado_em': None})
        return Response(ProgressoSerializer(progresso).data)

    @extend_schema(request=SalvarProgressoSerializer, responses={200: ProgressoSerializer})
    def put(self, request, pk):
        guia = self._guia(request, pk)
        entrada = SalvarProgressoSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        progresso = ProgressoService.salvar(
            request.user, guia,
            entrada.validated_data['passos_concluidos'],
            entrada.validated_data['passo_atual'],
        )
        return Response(ProgressoSerializer(progresso).data)
