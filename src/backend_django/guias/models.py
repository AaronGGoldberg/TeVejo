from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from config import limites
from usuarios.models import Curador

from .ilustracoes import ILUSTRACAO_CHOICES


class Guia(models.Model):
    """Guia ou rotina visual: uma sequência de cartões ilustrados (issue #343, CDU-033/034)."""

    CAMINHO_PREPARAR = 'preparar'
    CAMINHO_ROTINA = 'rotina'
    CAMINHO_ACONTECEU = 'aconteceu'
    CAMINHO_CHOICES = [
        (CAMINHO_PREPARAR, 'Quero me preparar para uma situação'),
        (CAMINHO_ROTINA, 'Quero organizar uma rotina'),
        (CAMINHO_ACONTECEU, 'Aconteceu agora. O que eu faço?'),
    ]

    # Só no "Aconteceu agora": o que está em jogo muda completamente o passo a passo.
    FOCO_SEGURANCA = 'seguranca'
    FOCO_DESCONFORTO = 'desconforto'
    FOCO_PRESSAO_SOCIAL = 'pressao_social'
    FOCO_CHOICES = [
        (FOCO_SEGURANCA, 'Risco real à segurança'),
        (FOCO_DESCONFORTO, 'Sinal de desconforto'),
        (FOCO_PRESSAO_SOCIAL, 'Reação das pessoas ao redor'),
    ]

    STATUS_RASCUNHO = 'rascunho'
    STATUS_PUBLICADO = 'publicado'
    STATUS_CHOICES = [
        (STATUS_RASCUNHO, 'Rascunho'),
        (STATUS_PUBLICADO, 'Publicado'),
    ]

    titulo = models.CharField(max_length=limites.GUIA_TITULO)
    resumo = models.CharField(max_length=limites.GUIA_RESUMO)
    caminho = models.CharField(max_length=12, choices=CAMINHO_CHOICES)
    foco = models.CharField(max_length=16, choices=FOCO_CHOICES, blank=True, default='')
    para_quem = models.TextField(
        'A quem se aplica e onde adaptar', max_length=limites.GUIA_PARA_QUEM, blank=True, default='',
    )
    frases_busca = models.TextField(
        'Como as pessoas descrevem a situação (uma por linha)',
        max_length=limites.GUIA_FRASES_BUSCA, blank=True, default='',
    )

    # Fontes e revisão
    divergencias = models.TextField(max_length=limites.GUIA_DIVERGENCIAS, blank=True, default='')
    envolve_saude_seguranca = models.BooleanField(default=False)
    revisado_por = models.CharField(max_length=limites.GUIA_REVISAO, blank=True, default='')
    participacao_autista = models.BooleanField(default=False)
    revisao_profissional = models.BooleanField(default=False)
    revisao_profissional_detalhe = models.CharField(
        max_length=limites.GUIA_REVISAO, blank=True, default='',
    )

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_RASCUNHO)
    curador = models.ForeignKey(Curador, on_delete=models.PROTECT, related_name='guias')
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    publicado_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Guia visual'
        verbose_name_plural = 'Guias visuais'
        ordering = ['-publicado_em', '-criado_em']

    def __str__(self):
        return self.titulo

    @property
    def publicado(self):
        return self.status == self.STATUS_PUBLICADO

    def clean(self):
        erros = {}
        if len((self.titulo or '').strip()) < 5:
            erros['titulo'] = 'O título deve ter pelo menos 5 caracteres.'
        if len((self.resumo or '').strip()) < 10:
            erros['resumo'] = 'O resumo deve ter pelo menos 10 caracteres.'
        if self.caminho != self.CAMINHO_ACONTECEU and self.foco:
            erros['foco'] = 'O foco só se aplica ao caminho "Aconteceu agora".'
        if erros:
            raise ValidationError(erros)


class PassoGuia(models.Model):
    """Um cartão do guia: uma ação, uma frase curta e uma ilustração."""

    TIPO_PASSO = 'passo'
    TIPO_POR_ONDE_COMECAR = 'por_onde_comecar'
    TIPO_PODE_MUDAR = 'pode_mudar'
    TIPO_COMUNICAR = 'comunicar'
    TIPO_APOIO = 'apoio'
    TIPO_EVITAR = 'evitar'
    TIPO_PROCURAR_AJUDA = 'procurar_ajuda'
    TIPO_CHOICES = [
        (TIPO_PASSO, 'Passo'),
        (TIPO_POR_ONDE_COMECAR, 'Por onde começar'),
        (TIPO_PODE_MUDAR, 'O que pode mudar'),
        (TIPO_COMUNICAR, 'Comunicar uma necessidade'),
        (TIPO_APOIO, 'Opção de apoio'),
        (TIPO_EVITAR, 'O que evitar'),
        (TIPO_PROCURAR_AJUDA, 'Quando procurar ajuda'),
    ]

    guia = models.ForeignKey(Guia, on_delete=models.CASCADE, related_name='passos')
    ordem = models.PositiveSmallIntegerField()
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default=TIPO_PASSO)
    titulo = models.CharField(max_length=limites.PASSO_TITULO)
    texto = models.CharField(max_length=limites.PASSO_TEXTO)
    ilustracao = models.CharField(max_length=40, choices=ILUSTRACAO_CHOICES)

    class Meta:
        verbose_name = 'Cartão do guia'
        verbose_name_plural = 'Cartões do guia'
        ordering = ['guia', 'ordem']

    def __str__(self):
        return f'{self.ordem}. {self.titulo}'

    def clean(self):
        if len((self.titulo or '').strip()) < 2:
            raise ValidationError({'titulo': 'Dê um título curto ao cartão.'})


class FonteGuia(models.Model):
    """Referência que sustenta as orientações do guia ("Fontes e revisão")."""

    TIPO_ORGAO_PUBLICO = 'orgao_publico'
    TIPO_UNIVERSIDADE = 'universidade'
    TIPO_PROGRAMA_TEA = 'programa_tea'
    TIPO_ESTUDO = 'estudo'
    TIPO_ORGANIZACAO_AUTISTA = 'organizacao_autista'
    TIPO_ACESSIBILIDADE = 'acessibilidade'
    TIPO_RELATO = 'relato'
    TIPO_CHOICES = [
        (TIPO_ORGAO_PUBLICO, 'Órgão público de saúde ou educação'),
        (TIPO_UNIVERSIDADE, 'Universidade'),
        (TIPO_PROGRAMA_TEA, 'Programa especializado em TEA'),
        (TIPO_ESTUDO, 'Estudo científico'),
        (TIPO_ORGANIZACAO_AUTISTA, 'Organização liderada por pessoas autistas'),
        (TIPO_ACESSIBILIDADE, 'Acessibilidade e comunicação'),
        (TIPO_RELATO, 'Relato de experiência'),
    ]

    guia = models.ForeignKey(Guia, on_delete=models.CASCADE, related_name='fontes')
    ordem = models.PositiveSmallIntegerField(default=0)
    titulo = models.CharField(max_length=limites.FONTE_TITULO)
    organizacao = models.CharField(max_length=limites.FONTE_ORGANIZACAO, blank=True, default='')
    url = models.URLField(max_length=500, blank=True, default='')
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    o_que_sustenta = models.CharField(max_length=limites.FONTE_O_QUE_SUSTENTA, blank=True, default='')

    class Meta:
        verbose_name = 'Fonte do guia'
        verbose_name_plural = 'Fontes do guia'
        ordering = ['guia', 'ordem', 'id']

    def __str__(self):
        return self.titulo


class FavoritoGuia(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='guias_favoritos',
    )
    guia = models.ForeignKey(Guia, on_delete=models.CASCADE, related_name='favoritos')
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Guia favorito'
        verbose_name_plural = 'Guias favoritos'
        ordering = ['-criado_em']
        constraints = [
            models.UniqueConstraint(fields=['usuario', 'guia'], name='guia_favorito_unico'),
        ]

    def __str__(self):
        return f'{self.usuario} ★ {self.guia}'


class ProgressoRotina(models.Model):
    """Onde a pessoa parou numa rotina e quais cartões já marcou como feitos."""

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='progressos_rotina',
    )
    guia = models.ForeignKey(Guia, on_delete=models.CASCADE, related_name='progressos')
    passos_concluidos = models.JSONField(default=list, blank=True)
    passo_atual = models.PositiveSmallIntegerField(default=0)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Progresso de rotina'
        verbose_name_plural = 'Progressos de rotina'
        constraints = [
            models.UniqueConstraint(fields=['usuario', 'guia'], name='progresso_rotina_unico'),
        ]

    def __str__(self):
        return f'{self.usuario} em {self.guia}'
