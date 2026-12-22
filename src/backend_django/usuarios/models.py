from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Usuario(AbstractUser):
    """Custom user model usado como AUTH_USER_MODEL.

    Mantemos a compatibilidade com os campos de autenticação do Django e
    adicionamos campos de domínio: `nome` e `biografia`.
    """

    email = models.EmailField('email address', unique=True)
    nome = models.CharField(max_length=100, blank=True)
    biografia = models.TextField(blank=True, null=True)
    foto = models.ImageField(upload_to='usuarios/fotos/', blank=True, null=True)
    # CDU019 - versão do Termo de Consentimento aceita (0 = nunca aceitou).
    termo_versao_aceita = models.PositiveIntegerField(default=0)
    termo_aceito_em = models.DateTimeField(blank=True, null=True)
    # CDU026 - Guia Condutor: o convite do guia aparece só até a pessoa responder.
    guia_respondido_em = models.DateTimeField(blank=True, null=True)

    def clean(self):
        erros = {}
        nome_limpo = self.nome.strip() if self.nome else (self.username.strip() if self.username else "")

        if len(nome_limpo) < 3:
            erros['nome'] = 'O nome deve ter pelo menos 3 caracteres.'

        if erros:
            raise ValidationError(erros)

    def save(self, *args, **kwargs):
        if self.nome:
            self.nome = self.nome.strip()
        else:
            self.nome = self.username

        super().save(*args, **kwargs)

    def __str__(self):
        return self.nome or self.username


class Curador(Usuario):
    """Usuário especializado em curação de conteúdo educacional."""
    especialidade = models.CharField(max_length=100)

    class Meta:
        verbose_name = 'Curador'
        verbose_name_plural = 'Curadores'

    def __str__(self):
        return f"{self.nome} - {self.especialidade}"

    def clean(self):
        super().clean()
        erros = {}
        if len(self.especialidade) < 3:
            erros['especialidade'] = 'A especialidade deve ter pelo menos 3 caracteres.'
        if erros:
            raise ValidationError(erros)


class Convivente(Usuario):
    """Usuário que convive com o TEA e pode criar/participar de comunidades."""
    data_cadastro = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = 'Convivente'
        verbose_name_plural = 'Conviventes'

    def __str__(self):
        return self.nome or self.username


class DenunciaUsuario(models.Model):
    """Denúncia contra uma conta (e não contra uma postagem): vai para os administradores do site."""

    STATUS_PENDENTE = 'pendente'
    STATUS_ANALISADA = 'analisada'
    STATUS_CHOICES = [(STATUS_PENDENTE, 'Pendente'), (STATUS_ANALISADA, 'Analisada')]

    denunciante = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='denuncias_de_usuarios_feitas',
    )
    alvo = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='denuncias_recebidas',
    )
    motivo = models.CharField(max_length=120)
    detalhe = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDENTE)
    criado_em = models.DateTimeField(auto_now_add=True)
    analisada_em = models.DateTimeField(blank=True, null=True)
    analisada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True,
        related_name='denuncias_de_usuarios_analisadas',
    )

    class Meta:
        verbose_name = 'Denúncia de usuário'
        verbose_name_plural = 'Denúncias de usuários'
        ordering = ['-criado_em']

    def __str__(self):
        return f'{self.denunciante_id} denunciou {self.alvo_id}: {self.motivo}'


class SancaoUsuario(models.Model):
    """Restrição ou banimento de uma conta no site inteiro. É o log: nada daqui é apagado."""

    TIPO_RESTRINGIR = 'restringir'
    TIPO_BANIR = 'banir'
    TIPO_CHOICES = [(TIPO_RESTRINGIR, 'Restringir'), (TIPO_BANIR, 'Banir')]

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sancoes')
    tipo = models.CharField(max_length=12, choices=TIPO_CHOICES)
    motivo = models.TextField()
    aplicada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True,
        related_name='sancoes_aplicadas',
    )
    criada_em = models.DateTimeField(auto_now_add=True)
    # Só a restrição vence sozinha; o banimento vale até um administrador revogar.
    expira_em = models.DateTimeField(blank=True, null=True)
    revogada_em = models.DateTimeField(blank=True, null=True)
    revogada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True,
        related_name='sancoes_revogadas',
    )
    motivo_revogacao = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Sanção de usuário'
        verbose_name_plural = 'Sanções de usuários'
        ordering = ['-criada_em', '-pk']

    @property
    def ativa(self):
        if self.revogada_em is not None:
            return False
        return self.expira_em is None or self.expira_em > timezone.now()

    def __str__(self):
        return f'{self.get_tipo_display()} de {self.usuario_id}'
