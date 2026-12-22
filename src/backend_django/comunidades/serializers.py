from django.db.models import Count, Exists, OuterRef, Prefetch
from django.utils import timezone
from rest_framework import serializers

from config import limites
from config.campos import MAPEAMENTO_IMAGEM_RELATIVA, ImagemUrlRelativa

from .categorias import CATEGORIAS

from .models import AcaoModeracao, ComentarioPostagem, Comunidade, Encontro, DenunciaPostagem, Postagem


class ComunidadeSerializer(serializers.ModelSerializer):
    icone = serializers.SerializerMethodField()
    banner = serializers.SerializerMethodField()
    moderador = serializers.StringRelatedField(read_only=True)
    membros_count = serializers.SerializerMethodField()
    is_membro = serializers.SerializerMethodField()
    is_moderador = serializers.SerializerMethodField()
    minha_restricao = serializers.SerializerMethodField()
    fui_banido = serializers.SerializerMethodField()

    class Meta:
        model = Comunidade
        fields = [
            'id', 'nome', 'descricao', 'categoria', 'regras', 'icone', 'banner',
            'moderador', 'criado_em', 'membros_count',
            'is_membro', 'is_moderador', 'minha_restricao', 'fui_banido',
        ]
        read_only_fields = [
            'id', 'icone', 'banner', 'moderador', 'criado_em',
            'membros_count', 'is_membro', 'is_moderador',
            'minha_restricao', 'fui_banido',
        ]
        extra_kwargs = {
            'nome': {'max_length': limites.COMUNIDADE_NOME},
            'descricao': {'max_length': limites.COMUNIDADE_DESCRICAO},
            'categoria': {'max_length': limites.COMUNIDADE_CATEGORIA},
            'regras': {'max_length': limites.COMUNIDADE_REGRAS},
        }

    @staticmethod
    def preparar(queryset, request):
        """Busca de uma vez o que a lista precisa (membros, papéis e restrição de quem pede).

        Sem isto, cada comunidade faria umas 7 consultas (N+1): poucas no servidor
        local, mas segundos no Azure, onde o banco fica do outro lado da rede.
        Os get_* abaixo usam esses valores quando existem e consultam o banco quando não.
        """
        queryset = queryset.select_related('moderador').annotate(
            _membros_count=Count('membros', distinct=True),
        )
        user = getattr(request, 'user', None)
        if not user or not user.is_authenticated:
            return queryset
        mesma = Comunidade.objects.filter(pk=OuterRef('pk'))
        return queryset.annotate(
            _is_membro=Exists(mesma.filter(membros=user)),
            _co_moderador=Exists(mesma.filter(moderadores=user)),
            _fui_banido=Exists(mesma.filter(banidos=user)),
        ).prefetch_related(
            Prefetch(
                'acoes_moderacao',
                queryset=AcaoModeracao.objects.filter(
                    convivente=user,
                    tipo=AcaoModeracao.TIPO_RESTRINGIR,
                    expira_em__gt=timezone.now(),
                ).order_by('-expira_em'),
                to_attr='_restricoes_ativas',
            ),
        )

    def _media_url(self, arquivo):
        if not arquivo:
            return None
        try:
            return arquivo.url
        except ValueError:
            return None

    def get_icone(self, obj):
        return self._media_url(obj.icone)

    def get_banner(self, obj):
        return self._media_url(obj.banner)

    def validate_categoria(self, value):
        if value not in CATEGORIAS:
            raise serializers.ValidationError('Escolha uma das categorias da lista.')
        return value

    def validate_nome(self, value):
        instance = getattr(self, 'instance', None)
        qs = Comunidade.objects.filter(nome__iexact=value)
        if instance is not None:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Já existe uma comunidade com esse nome.")
        return value

    def get_membros_count(self, obj):
        if hasattr(obj, '_membros_count'):
            return obj._membros_count
        return obj.membros.count()

    def _request_user(self):
        request = self.context.get('request') if hasattr(self, 'context') else None
        if not request:
            return None
        user = getattr(request, 'user', None)
        if user and user.is_authenticated:
            return user
        return None

    def get_is_membro(self, obj):
        user = self._request_user()
        if user is None:
            return False
        if hasattr(obj, '_is_membro'):
            return obj._is_membro
        return obj.membros.filter(pk=user.pk).exists()

    def get_is_moderador(self, obj):
        user = self._request_user()
        if user is None:
            return False
        if hasattr(obj, '_co_moderador'):
            return obj.moderador_id == user.pk or obj._co_moderador
        return obj.eh_moderador(user)

    def get_fui_banido(self, obj):
        user = self._request_user()
        if user is None:
            return False
        if hasattr(obj, '_fui_banido'):
            return obj._fui_banido
        return obj.banidos.filter(pk=user.pk).exists()

    def get_minha_restricao(self, obj):
        user = self._request_user()
        if user is None:
            return None
        if hasattr(obj, '_restricoes_ativas'):
            ativa = obj._restricoes_ativas[0] if obj._restricoes_ativas else None
        else:
            ativa = (
                AcaoModeracao.objects
                .filter(
                    comunidade=obj,
                    convivente=user,
                    tipo=AcaoModeracao.TIPO_RESTRINGIR,
                    expira_em__gt=timezone.now(),
                )
                .order_by('-expira_em')
                .first()
            )
        if not ativa:
            return None
        return {
            'expira_em': ativa.expira_em,
            'duracao_dias': ativa.duracao_dias,
            'justificativa': ativa.justificativa,
        }


class ComunidadeDetalheSerializer(ComunidadeSerializer):
    co_moderadores = serializers.SerializerMethodField()

    class Meta(ComunidadeSerializer.Meta):
        fields = [*ComunidadeSerializer.Meta.fields, 'co_moderadores']

    def get_co_moderadores(self, obj) -> list[dict]:
        moderadores = obj.moderadores.exclude(pk=obj.moderador_id).order_by('nome', 'username', 'pk')
        return [{'id': pessoa.pk, 'nome': str(pessoa)} for pessoa in moderadores]


class EditarComunidadeSerializer(serializers.Serializer):
    """Documenta (Swagger) o PATCH de comunidade (CDU012). Todos os campos são opcionais."""

    nome = serializers.CharField(required=False, max_length=limites.COMUNIDADE_NOME)
    descricao = serializers.CharField(required=False, max_length=limites.COMUNIDADE_DESCRICAO)
    categoria = serializers.ChoiceField(required=False, choices=CATEGORIAS)
    regras = serializers.CharField(required=False, allow_blank=True, max_length=limites.COMUNIDADE_REGRAS)
    icone = serializers.ImageField(required=False)
    banner = serializers.ImageField(required=False)
    remover_icone = serializers.BooleanField(required=False)
    remover_banner = serializers.BooleanField(required=False)


class AcaoModeracaoSerializer(serializers.ModelSerializer):
    moderador = serializers.StringRelatedField(read_only=True)
    convivente = serializers.StringRelatedField(read_only=True)
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)

    class Meta:
        model = AcaoModeracao
        fields = [
            'id', 'tipo', 'tipo_display', 'justificativa', 'duracao_dias',
            'expira_em', 'criado_em', 'moderador', 'convivente',
        ]


class MembroComunidadeSerializer(serializers.Serializer):
    """Representa um membro com seu status atual de moderação."""

    id = serializers.IntegerField()
    username = serializers.CharField()
    nome = serializers.CharField()
    is_moderador = serializers.SerializerMethodField()
    is_criador = serializers.SerializerMethodField()
    restricao_ativa = serializers.SerializerMethodField()
    acoes_count = serializers.SerializerMethodField()  # total de ações sofridas no histórico

    def get_is_moderador(self, obj):
        comunidade = self.context.get('comunidade')
        return bool(comunidade and comunidade.eh_moderador(obj))

    def get_is_criador(self, obj):
        comunidade = self.context.get('comunidade')
        return bool(comunidade and comunidade.moderador_id == obj.pk)

    def get_restricao_ativa(self, obj):
        comunidade = self.context.get('comunidade')
        if not comunidade:
            return None
        ativa = (
            AcaoModeracao.objects
            .filter(
                comunidade=comunidade,
                convivente=obj,
                tipo=AcaoModeracao.TIPO_RESTRINGIR,
                expira_em__gt=timezone.now(),
            )
            .order_by('-expira_em')
            .first()
        )
        if not ativa:
            return None
        return {
            'expira_em': ativa.expira_em,
            'duracao_dias': ativa.duracao_dias,
            'justificativa': ativa.justificativa,
        }

    def get_acoes_count(self, obj):
        comunidade = self.context.get('comunidade')
        if not comunidade:
            return 0
        return AcaoModeracao.objects.filter(
            comunidade=comunidade, convivente=obj,
        ).count()


class AplicarAcaoModeracaoSerializer(serializers.Serializer):
    convivente_id = serializers.IntegerField()
    tipo = serializers.ChoiceField(choices=AcaoModeracao.TIPO_CHOICES)
    justificativa = serializers.CharField(
        required=False, allow_blank=True, default='', max_length=limites.JUSTIFICATIVA,
    )
    duracao_dias = serializers.IntegerField(required=False, allow_null=True, min_value=1)


class ComentarioPostagemSerializer(serializers.ModelSerializer):
    autor = serializers.StringRelatedField(read_only=True)
    autor_username = serializers.CharField(source='autor.username', read_only=True)
    autor_foto = ImagemUrlRelativa(source='autor.foto', read_only=True)
    autor_id = serializers.IntegerField(read_only=True)
    curtidas_count = serializers.SerializerMethodField()
    curtido_por_mim = serializers.SerializerMethodField()
    respostas_count = serializers.SerializerMethodField()
    respostas = serializers.SerializerMethodField()

    class Meta:
        model = ComentarioPostagem
        fields = [
            'id', 'postagem', 'parent', 'autor', 'autor_username', 'autor_foto', 'autor_id', 'conteudo', 'criado_em',
            'curtidas_count', 'curtido_por_mim', 'respostas_count', 'respostas',
        ]
        read_only_fields = [
            'id', 'postagem', 'parent', 'autor', 'autor_username', 'autor_foto', 'autor_id', 'criado_em',
            'curtidas_count', 'curtido_por_mim', 'respostas_count', 'respostas',
        ]
        extra_kwargs = {
            'conteudo': {'max_length': limites.COMENTARIO},
        }

    def validate_conteudo(self, value):
        conteudo = value.strip() if value else ''
        if not conteudo:
            raise serializers.ValidationError('Não foi possível publicar seu comentário. Verifique o conteúdo e tente novamente.')
        return conteudo

    def _request_user(self):
        request = self.context.get('request') if hasattr(self, 'context') else None
        user = getattr(request, 'user', None) if request else None
        if user and user.is_authenticated:
            return user
        return None

    # Os métodos abaixo usam `.all()` de propósito: aproveitam o prefetch_related da
    # view. `.count()`, `.filter()` ou um queryset novo fariam uma consulta por
    # comentário (centenas por página, segundos no Azure, onde o banco fica na rede).
    def get_curtidas_count(self, obj):
        return len(obj.curtidas.all())

    def get_curtido_por_mim(self, obj):
        user = self._request_user()
        if user is None:
            return False
        return any(u.pk == user.pk for u in obj.curtidas.all())

    def get_respostas_count(self, obj):
        # 1 nível de aninhamento: só comentários-raiz têm respostas.
        if obj.parent_id is not None:
            return 0
        return len(obj.respostas.all())

    def get_respostas(self, obj):
        if obj.parent_id is not None:
            return []
        return ComentarioPostagemSerializer(obj.respostas.all(), many=True, context=self.context).data


class PostagemSerializer(serializers.ModelSerializer):
    autor = serializers.StringRelatedField(read_only=True)
    # `autor` é o nome de exibição; o username identifica o autor sem ambiguidade.
    autor_username = serializers.CharField(source='autor.username', read_only=True)
    autor_foto = ImagemUrlRelativa(source='autor.foto', read_only=True)
    autor_id = serializers.IntegerField(read_only=True)
    curtidas_count = serializers.SerializerMethodField()
    comentarios_count = serializers.SerializerMethodField()
    curtido_por_mim = serializers.SerializerMethodField()
    comentarios = serializers.SerializerMethodField()

    class Meta:
        model = Postagem
        fields = [
            'id', 'comunidade', 'autor', 'autor_username', 'autor_foto', 'autor_id', 'titulo', 'conteudo', 'criado_em',
            'curtidas_count', 'comentarios_count', 'curtido_por_mim', 'comentarios',
        ]
        read_only_fields = [
            'id', 'comunidade', 'autor', 'autor_username', 'autor_foto', 'criado_em', 'curtidas_count',
            'comentarios_count', 'curtido_por_mim', 'comentarios',
        ]
        extra_kwargs = {
            'titulo': {'max_length': limites.POSTAGEM_TITULO},
            'conteudo': {'max_length': limites.POSTAGEM_CONTEUDO},
        }

    def validate_titulo(self, value):
        titulo = value.strip() if value else ''
        if not titulo:
            raise serializers.ValidationError('O título da postagem é obrigatório.')
        return titulo

    def validate_conteudo(self, value):
        conteudo = value.strip() if value else ''
        if not conteudo:
            raise serializers.ValidationError('O conteúdo da postagem não pode estar vazio')
        return conteudo

    # `.all()` aproveita o prefetch_related da view (ver ComentarioPostagemSerializer).
    def get_curtidas_count(self, obj):
        return len(obj.curtidas.all())

    def get_comentarios_count(self, obj):
        return len(obj.comentarios.all())

    def get_comentarios(self, obj):
        raiz = [c for c in obj.comentarios.all() if c.parent_id is None]
        return ComentarioPostagemSerializer(raiz, many=True, context=self.context).data

    def get_curtido_por_mim(self, obj):
        request = self.context.get('request') if hasattr(self, 'context') else None
        user = getattr(request, 'user', None) if request else None
        if not user or not user.is_authenticated:
            return False
        return any(u.pk == user.pk for u in obj.curtidas.all())


class EncontroSerializer(serializers.ModelSerializer):
    serializer_field_mapping = MAPEAMENTO_IMAGEM_RELATIVA
    comunidade = serializers.StringRelatedField(read_only=True)
    comunidade_id = serializers.IntegerField(read_only=True)
    criado_por = serializers.StringRelatedField(read_only=True)
    presencas = serializers.SerializerMethodField()
    eu_vou = serializers.SerializerMethodField()

    class Meta:
        model = Encontro
        fields = [
            'id', 'comunidade', 'comunidade_id', 'titulo', 'descricao', 'data_hr_encontro',
            'endereco', 'latitude', 'longitude', 'tags', 'img', 'criado_por', 'criado_em',
            'presencas', 'eu_vou',
        ]
        read_only_fields = [
            'id', 'comunidade', 'comunidade_id', 'criado_por', 'criado_em', 'presencas', 'eu_vou',
        ]
        extra_kwargs = {
            'titulo': {'max_length': limites.ENCONTRO_TITULO},
            'descricao': {'max_length': limites.ENCONTRO_DESCRICAO},
            'endereco': {'max_length': limites.ENCONTRO_ENDERECO},
            'tags': {'max_length': limites.ENCONTRO_TAGS},
        }

    def get_presencas(self, obj):
        return obj.confirmados.count()

    def get_eu_vou(self, obj):
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        if not user or not user.is_authenticated:
            return False
        return obj.confirmados.filter(pk=user.pk).exists()

    def to_representation(self, instance):
        dados = super().to_representation(instance)
        # URL relativa, igual às demais mídias (ícone, banner, foto).
        dados['img'] = instance.img.url if instance.img else None
        return dados

    def validate_titulo(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("O título é obrigatório.")
        return value.strip()

    def validate_endereco(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("O endereço é obrigatório.")
        return value.strip()

    def validate_latitude(self, value):
        if value is not None and not -90 <= value <= 90:
            raise serializers.ValidationError("Latitude inválida.")
        return value

    def validate_longitude(self, value):
        if value is not None and not -180 <= value <= 180:
            raise serializers.ValidationError("Longitude inválida.")
        return value

    def validate(self, attrs):
        # Ao criar, o ponto no mapa é obrigatório: evita encontro com endereço que ninguém acha.
        # Na edição, só exige que latitude e longitude venham juntas.
        # Encontro on-line (endereço é um link) não tem ponto no mapa.
        online = str(attrs.get('endereco', '')).lower().startswith(('http://', 'https://'))
        if self.instance is None:
            if not online and (attrs.get('latitude') is None or attrs.get('longitude') is None):
                raise serializers.ValidationError(
                    {"latitude": "Marque no mapa onde será o encontro."}
                )
        elif ('latitude' in attrs) != ('longitude' in attrs):
            raise serializers.ValidationError(
                {"latitude": "Informe latitude e longitude juntas."}
            )
        return attrs


class DenunciaPostagemSerializer(serializers.ModelSerializer):
    denunciante = serializers.StringRelatedField(read_only=True)
    alvo_tipo = serializers.SerializerMethodField()
    postagem_titulo = serializers.SerializerMethodField()
    postagem_conteudo = serializers.SerializerMethodField()
    postagem_autor = serializers.SerializerMethodField()
    postagem_criado_em = serializers.SerializerMethodField()
    comentario_conteudo = serializers.SerializerMethodField()
    comentario_autor = serializers.SerializerMethodField()

    class Meta:
        model = DenunciaPostagem
        fields = [
            'id', 'comunidade', 'alvo_tipo', 'postagem', 'postagem_titulo', 'postagem_conteudo',
            'postagem_autor', 'postagem_criado_em', 'comentario', 'comentario_conteudo',
            'comentario_autor', 'denunciante', 'motivo', 'detalhe',
            'status', 'criado_em', 'analisado_por', 'analisado_em', 'acao_registrada',
        ]
        read_only_fields = fields

    def get_alvo_tipo(self, obj):
        return 'comentario' if obj.comentario_id else 'postagem'

    def get_postagem_titulo(self, obj):
        return obj.postagem.titulo if obj.postagem else 'Postagem removida'

    def get_postagem_conteudo(self, obj):
        return obj.postagem.conteudo if obj.postagem else ''

    def get_postagem_autor(self, obj):
        return str(obj.postagem.autor) if obj.postagem else 'Autor indisponível'

    def get_postagem_criado_em(self, obj):
        return obj.postagem.criado_em if obj.postagem else None

    def get_comentario_conteudo(self, obj):
        return obj.comentario.conteudo if obj.comentario else 'Comentário removido'

    def get_comentario_autor(self, obj):
        return str(obj.comentario.autor) if obj.comentario else 'Autor indisponível'


class ModeradorComunidadeSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    nome = serializers.CharField()
    is_criador = serializers.SerializerMethodField()

    def get_is_criador(self, obj):
        comunidade = self.context.get('comunidade')
        return bool(comunidade and comunidade.moderador_id == obj.pk)


class AdicionarModeradorSerializer(serializers.Serializer):
    usuario_id = serializers.IntegerField()


class EditarModeradoresSerializer(serializers.Serializer):
    moderadores_ids = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=True,
    )
