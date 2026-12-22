from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from config import limites
from conteudos.serializers import CuradorSerializer

from .models import FonteGuia, Guia, PassoGuia, ProgressoRotina
from .services import GuiaService, ProgressoService


def _usuario(serializer):
    request = serializer.context.get('request')
    user = getattr(request, 'user', None)
    return user if user is not None and user.is_authenticated else None


class PassoGuiaSerializer(serializers.ModelSerializer):
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)

    class Meta:
        model = PassoGuia
        fields = ['id', 'ordem', 'tipo', 'tipo_display', 'titulo', 'texto', 'ilustracao']
        read_only_fields = ['id', 'ordem']

    def validate_titulo(self, valor):
        if len(valor.strip()) < 2:
            raise serializers.ValidationError('Dê um título curto ao cartão.')
        return valor.strip()

    def validate_texto(self, valor):
        if len(valor.strip()) < 3:
            raise serializers.ValidationError('Escreva o que fazer neste cartão.')
        return valor.strip()


class FonteGuiaSerializer(serializers.ModelSerializer):
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)

    class Meta:
        model = FonteGuia
        fields = ['id', 'titulo', 'organizacao', 'url', 'tipo', 'tipo_display', 'o_que_sustenta']
        read_only_fields = ['id']

    def validate_titulo(self, valor):
        if len(valor.strip()) < 3:
            raise serializers.ValidationError('Informe o título da fonte.')
        return valor.strip()


class ProgressoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgressoRotina
        fields = ['passos_concluidos', 'passo_atual', 'atualizado_em']
        read_only_fields = ['atualizado_em']


class SalvarProgressoSerializer(serializers.Serializer):
    passos_concluidos = serializers.ListField(
        child=serializers.IntegerField(min_value=1), allow_empty=True, max_length=limites.GUIA_MAX_PASSOS,
    )
    passo_atual = serializers.IntegerField(min_value=0)


class _GuiaBaseSerializer(serializers.ModelSerializer):
    curador = CuradorSerializer(read_only=True)
    caminho_display = serializers.CharField(source='get_caminho_display', read_only=True)
    foco_display = serializers.CharField(source='get_foco_display', read_only=True)
    favoritado_por_mim = serializers.SerializerMethodField()
    sou_autor = serializers.SerializerMethodField()

    @extend_schema_field(serializers.BooleanField())
    def get_favoritado_por_mim(self, obj):
        user = _usuario(self)
        if not user:
            return False
        favoritos = self.context.get('favoritos')
        if favoritos is not None:
            return obj.pk in favoritos
        return obj.favoritos.filter(usuario=user).exists()

    @extend_schema_field(serializers.BooleanField())
    def get_sou_autor(self, obj):
        user = _usuario(self)
        curador = getattr(user, 'curador', None) if user else None
        return curador is not None and obj.curador_id == curador.pk


class GuiaResumoSerializer(_GuiaBaseSerializer):
    """Versão leve para a lista: sem cartões, mas com o primeiro (busca do "Aconteceu agora")."""

    primeiro_passo = serializers.SerializerMethodField()
    total_passos = serializers.SerializerMethodField()

    class Meta:
        model = Guia
        fields = [
            'id', 'titulo', 'resumo', 'caminho', 'caminho_display', 'foco', 'foco_display',
            'status', 'curador', 'primeiro_passo', 'total_passos',
            'favoritado_por_mim', 'sou_autor', 'publicado_em', 'atualizado_em',
        ]
        read_only_fields = fields

    @extend_schema_field(PassoGuiaSerializer(allow_null=True))
    def get_primeiro_passo(self, obj):
        passos = list(obj.passos.all())
        return PassoGuiaSerializer(passos[0]).data if passos else None

    @extend_schema_field(serializers.IntegerField())
    def get_total_passos(self, obj):
        return len(obj.passos.all())


class GuiaSerializer(_GuiaBaseSerializer):
    """Guia completo: leitura do detalhe e escrita pelo editor do curador."""

    passos = PassoGuiaSerializer(many=True)
    fontes = FonteGuiaSerializer(many=True, required=False)
    meu_progresso = serializers.SerializerMethodField()

    class Meta:
        model = Guia
        fields = [
            'id', 'titulo', 'resumo', 'caminho', 'caminho_display', 'foco', 'foco_display',
            'para_quem', 'frases_busca', 'passos', 'fontes', 'divergencias',
            'envolve_saude_seguranca', 'revisado_por', 'participacao_autista',
            'revisao_profissional', 'revisao_profissional_detalhe',
            'status', 'curador', 'favoritado_por_mim', 'sou_autor', 'meu_progresso',
            'criado_em', 'atualizado_em', 'publicado_em',
        ]
        read_only_fields = ['id', 'status', 'criado_em', 'atualizado_em', 'publicado_em']

    @extend_schema_field(ProgressoSerializer(allow_null=True))
    def get_meu_progresso(self, obj):
        user = _usuario(self)
        if not user or obj.caminho != Guia.CAMINHO_ROTINA:
            return None
        progresso = ProgressoService.obter(user, obj)
        return ProgressoSerializer(progresso).data if progresso else None

    def validate_titulo(self, valor):
        if len(valor.strip()) < 5:
            raise serializers.ValidationError('O título deve ter pelo menos 5 caracteres.')
        return valor.strip()

    def validate_resumo(self, valor):
        if len(valor.strip()) < 10:
            raise serializers.ValidationError('O resumo deve ter pelo menos 10 caracteres.')
        return valor.strip()

    def validate_passos(self, passos):
        if not passos:
            raise serializers.ValidationError('Adicione pelo menos 1 cartão.')
        if len(passos) > limites.GUIA_MAX_PASSOS:
            raise serializers.ValidationError(f'Use no máximo {limites.GUIA_MAX_PASSOS} cartões.')
        return passos

    def validate_fontes(self, fontes):
        if len(fontes) > limites.GUIA_MAX_FONTES:
            raise serializers.ValidationError(f'Use no máximo {limites.GUIA_MAX_FONTES} fontes.')
        return fontes

    def validate(self, dados):
        caminho = dados.get('caminho', getattr(self.instance, 'caminho', None))
        foco = dados.get('foco', '')
        if foco and caminho != Guia.CAMINHO_ACONTECEU:
            raise serializers.ValidationError({'foco': 'O foco só se aplica ao caminho "Aconteceu agora".'})
        return dados

    def create(self, validated_data):
        passos = validated_data.pop('passos')
        fontes = validated_data.pop('fontes', [])
        guia = Guia(curador=validated_data.pop('curador'))
        return GuiaService.salvar(guia, validated_data, passos=passos, fontes=fontes)

    def update(self, instance, validated_data):
        passos = validated_data.pop('passos', None)
        fontes = validated_data.pop('fontes', None)
        return GuiaService.salvar(instance, validated_data, passos=passos, fontes=fontes)
