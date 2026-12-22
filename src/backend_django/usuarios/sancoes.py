"""Denúncia de contas e sanções (restringir/banir) aplicadas pelos administradores do site.

Administrador = conta com `is_staff` (as mesmas que entram no painel de administração).
Tudo fica registrado em `SancaoUsuario` (o log): motivo, quem aplicou, quando e, se houver,
quem revogou. Nada daqui é apagado.
"""

from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

from .models import DenunciaUsuario, SancaoUsuario, Usuario

MOTIVO_MIN = 5
MOTIVO_MAX = 500
RESTRICAO_MAX_DIAS = 365
DENUNCIAS_POR_DIA = 10


def _data(momento):
    return timezone.localtime(momento).strftime('%d/%m/%Y')


class SancaoService:
    # ----- consulta -----

    @staticmethod
    def _ativas(usuario):
        # `.all()` aproveita o prefetch da lista (sem uma consulta por pessoa).
        return [s for s in usuario.sancoes.all() if s.ativa]

    @staticmethod
    def ban_ativo(usuario):
        return next((s for s in SancaoService._ativas(usuario) if s.tipo == SancaoUsuario.TIPO_BANIR), None)

    @staticmethod
    def restricao_ativa(usuario):
        restricoes = [s for s in SancaoService._ativas(usuario) if s.tipo == SancaoUsuario.TIPO_RESTRINGIR]
        return max(restricoes, key=lambda s: s.expira_em, default=None)

    @staticmethod
    def situacao(usuario):
        if SancaoService.ban_ativo(usuario):
            return 'banida'
        if SancaoService.restricao_ativa(usuario):
            return 'restrita'
        return 'ativa'

    @staticmethod
    def mensagem_suspensao(usuario):
        """Texto mostrado à pessoa banida quando ela tenta entrar (só depois de acertar a senha)."""
        ban = SancaoService.ban_ativo(usuario)
        if ban is None:
            return None
        return (
            f'Sua conta está suspensa. Motivo: {ban.motivo} '
            'Se você acha que houve um engano, fale com a equipe do TeVejo.'
        )

    @staticmethod
    def validar_sem_restricao(usuario):
        """Pessoa restrita no site lê, mas não publica, comenta nem cria comunidade ou encontro."""
        restricao = SancaoService.restricao_ativa(usuario)
        if restricao is not None:
            raise PermissionDenied(
                f'Sua conta está restrita até {_data(restricao.expira_em)}. Motivo: {restricao.motivo}'
            )

    # ----- denúncia de conta -----

    @staticmethod
    def denunciar(denunciante, alvo, motivo, detalhe=''):
        if denunciante.pk == alvo.pk:
            raise ValidationError('Você não pode denunciar a si mesmo.')
        if DenunciaUsuario.objects.filter(
            denunciante=denunciante, alvo=alvo, status=DenunciaUsuario.STATUS_PENDENTE,
        ).exists():
            raise ValidationError('Você já denunciou esta pessoa. A equipe do TeVejo vai analisar.')
        desde = timezone.now() - timedelta(days=1)
        if DenunciaUsuario.objects.filter(denunciante=denunciante, criado_em__gte=desde).count() >= DENUNCIAS_POR_DIA:
            raise ValidationError('Você fez muitas denúncias hoje. Tente de novo amanhã.')
        return DenunciaUsuario.objects.create(
            denunciante=denunciante, alvo=alvo, motivo=motivo.strip(), detalhe=(detalhe or '').strip(),
        )

    # ----- sanções (só administradores) -----

    @staticmethod
    def _exigir_administrador(administrador):
        if not (administrador and administrador.is_authenticated and administrador.is_staff):
            raise PermissionDenied('Apenas administradores do TeVejo podem fazer isso.')

    @staticmethod
    @transaction.atomic
    def aplicar(administrador, alvo, tipo, motivo, duracao_dias=None):
        SancaoService._exigir_administrador(administrador)
        motivo = (motivo or '').strip()
        if not MOTIVO_MIN <= len(motivo) <= MOTIVO_MAX:
            raise ValidationError(f'Explique o motivo, com {MOTIVO_MIN} a {MOTIVO_MAX} letras.')
        if tipo not in (SancaoUsuario.TIPO_RESTRINGIR, SancaoUsuario.TIPO_BANIR):
            raise ValidationError('Tipo de sanção inválido.')
        if alvo.pk == administrador.pk:
            raise ValidationError('Você não pode aplicar uma sanção a si mesmo.')
        if alvo.is_staff or alvo.is_superuser:
            raise ValidationError('Contas de administradores não podem ser sancionadas por aqui.')

        expira_em = None
        if tipo == SancaoUsuario.TIPO_RESTRINGIR:
            if not duracao_dias or not 1 <= int(duracao_dias) <= RESTRICAO_MAX_DIAS:
                raise ValidationError(f'Informe por quantos dias (de 1 a {RESTRICAO_MAX_DIAS}).')
            if SancaoService.restricao_ativa(alvo):
                raise ValidationError('Esta conta já está restrita. Revogue a restrição antes de aplicar outra.')
            expira_em = timezone.now() + timedelta(days=int(duracao_dias))
        elif SancaoService.ban_ativo(alvo):
            raise ValidationError('Esta conta já está banida.')

        sancao = SancaoUsuario.objects.create(
            usuario=alvo, tipo=tipo, motivo=motivo, aplicada_por=administrador, expira_em=expira_em,
        )

        if tipo == SancaoUsuario.TIPO_BANIR:
            alvo.is_active = False
            alvo.save(update_fields=['is_active'])
            # Derruba as sessões que já estavam abertas.
            for token in OutstandingToken.objects.filter(user=alvo):
                BlacklistedToken.objects.get_or_create(token=token)

        # O que estava pendente contra esta pessoa foi analisado agora.
        alvo.denuncias_recebidas.filter(status=DenunciaUsuario.STATUS_PENDENTE).update(
            status=DenunciaUsuario.STATUS_ANALISADA, analisada_por=administrador, analisada_em=timezone.now(),
        )
        return sancao

    @staticmethod
    @transaction.atomic
    def revogar(administrador, sancao, motivo=''):
        SancaoService._exigir_administrador(administrador)
        if not sancao.ativa:
            raise ValidationError('Esta sanção já terminou ou já foi revogada.')
        sancao.revogada_em = timezone.now()
        sancao.revogada_por = administrador
        sancao.motivo_revogacao = (motivo or '').strip()[:MOTIVO_MAX]
        sancao.save(update_fields=['revogada_em', 'revogada_por', 'motivo_revogacao'])

        alvo = sancao.usuario
        if sancao.tipo == SancaoUsuario.TIPO_BANIR and not SancaoService.ban_ativo(Usuario.objects.get(pk=alvo.pk)):
            alvo.is_active = True
            alvo.save(update_fields=['is_active'])
        return sancao

    # ----- o que o administrador vê no perfil -----

    @staticmethod
    def dados_de_administracao(usuario):
        nome = lambda u: (u.nome or u.username) if u else None  # noqa: E731
        sancoes = list(usuario.sancoes.select_related('aplicada_por', 'revogada_por').order_by('-criada_em', '-pk'))
        denuncias = list(usuario.denuncias_recebidas.select_related('denunciante').order_by('-criado_em')[:20])
        ativa = next((s for s in sancoes if s.ativa), None)
        return {
            'situacao': SancaoService.situacao(usuario),
            'sancao_ativa_id': ativa.pk if ativa else None,
            'sancoes': [
                {
                    'id': s.pk,
                    'tipo': s.tipo,
                    'motivo': s.motivo,
                    'aplicada_por': nome(s.aplicada_por),
                    'criada_em': s.criada_em,
                    'expira_em': s.expira_em,
                    'ativa': s.ativa,
                    'revogada_em': s.revogada_em,
                    'revogada_por': nome(s.revogada_por),
                    'motivo_revogacao': s.motivo_revogacao,
                }
                for s in sancoes
            ],
            'denuncias': [
                {
                    'id': d.pk,
                    'motivo': d.motivo,
                    'detalhe': d.detalhe,
                    'denunciante': nome(d.denunciante),
                    'criado_em': d.criado_em,
                    'status': d.status,
                }
                for d in denuncias
            ],
        }
