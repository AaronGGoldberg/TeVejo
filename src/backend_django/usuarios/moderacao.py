"""Rotas de denúncia de contas e de sanções (restringir/banir) no site inteiro."""

from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import SancaoUsuario, Usuario
from .perfis import PodeConsultarPerfis
from .permissions import IsAdministrador
from .sancoes import MOTIVO_MAX, SancaoService


class DenunciaUsuarioEntradaSerializer(serializers.Serializer):
    motivo = serializers.CharField(max_length=120)
    detalhe = serializers.CharField(required=False, allow_blank=True, max_length=MOTIVO_MAX)


class SancaoEntradaSerializer(serializers.Serializer):
    tipo = serializers.ChoiceField(choices=SancaoUsuario.TIPO_CHOICES)
    motivo = serializers.CharField(max_length=MOTIVO_MAX)
    duracao_dias = serializers.IntegerField(required=False, min_value=1, max_value=365)


class RevogacaoEntradaSerializer(serializers.Serializer):
    motivo = serializers.CharField(required=False, allow_blank=True, max_length=MOTIVO_MAX)


class DenunciarUsuarioView(APIView):
    """Convivente denuncia uma conta (e não uma postagem). Vai para os administradores."""

    permission_classes = [PodeConsultarPerfis]

    @extend_schema(request=DenunciaUsuarioEntradaSerializer, responses={201: None})
    def post(self, request, pk, *args, **kwargs):
        alvo = get_object_or_404(Usuario, pk=pk, is_active=True)
        dados = DenunciaUsuarioEntradaSerializer(data=request.data)
        dados.is_valid(raise_exception=True)
        SancaoService.denunciar(request.user, alvo, dados.validated_data['motivo'], dados.validated_data.get('detalhe', ''))
        return Response(
            {'mensagem': 'Denúncia enviada. A equipe do TeVejo vai analisar. Obrigado por avisar.'},
            status=status.HTTP_201_CREATED,
        )


class AplicarSancaoView(APIView):
    """Administrador restringe ou bane uma conta, com o motivo registrado no log."""

    permission_classes = [IsAdministrador]

    @extend_schema(request=SancaoEntradaSerializer, responses={201: None})
    def post(self, request, pk, *args, **kwargs):
        alvo = get_object_or_404(Usuario, pk=pk)
        dados = SancaoEntradaSerializer(data=request.data)
        dados.is_valid(raise_exception=True)
        SancaoService.aplicar(
            request.user, alvo, dados.validated_data['tipo'], dados.validated_data['motivo'],
            dados.validated_data.get('duracao_dias'),
        )
        alvo.refresh_from_db()
        return Response(SancaoService.dados_de_administracao(alvo), status=status.HTTP_201_CREATED)


class RevogarSancaoView(APIView):
    """Administrador desfaz uma sanção ainda ativa."""

    permission_classes = [IsAdministrador]

    @extend_schema(request=RevogacaoEntradaSerializer, responses={200: None})
    def post(self, request, pk, *args, **kwargs):
        sancao = get_object_or_404(SancaoUsuario.objects.select_related('usuario'), pk=pk)
        dados = RevogacaoEntradaSerializer(data=request.data)
        dados.is_valid(raise_exception=True)
        SancaoService.revogar(request.user, sancao, dados.validated_data.get('motivo', ''))
        usuario = Usuario.objects.get(pk=sancao.usuario_id)
        return Response(SancaoService.dados_de_administracao(usuario))
