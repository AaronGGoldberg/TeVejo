import logging
import os

from django.db import connection
from django.db.utils import OperationalError
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

logger = logging.getLogger(__name__)


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def health(request):
    """Saúde do backend: responde 200 se a API e o banco estão de pé, 503 se o banco caiu.

    Usado pelo HEALTHCHECK do Docker, pelo pipeline de CD e pelo teste ponta a ponta (Playwright),
    que chama esta rota passando pelo nginx do frontend.
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
        banco = 'ok'
    except OperationalError as erro:
        banco = 'indisponivel'
        # Só no log do servidor (nunca na resposta pública): diz por que o banco não respondeu.
        logger.error('Healthcheck: banco indisponível (%s): %s', type(erro).__name__, erro)

    ok = banco == 'ok'
    return Response(
        {
            'status': 'ok' if ok else 'erro',
            'banco': banco,
            'engine': connection.vendor,
            'versao': os.environ.get('APP_VERSION', 'dev'),
        },
        status=200 if ok else 503,
    )


def _numero(valor, minimo, maximo):
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return None
    return numero if minimo <= numero <= maximo and numero == numero else None


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def servicos_saude(request):
    """Serviços de saúde perto de um ponto (CDU009), da lista guardada no servidor.

    Parâmetros: lat, lng e raio (em metros, 100 a 10000; padrão 3000).
    Dados abertos do OpenStreetMap: ver principal/servicos_saude.py.
    """
    from principal import servicos_saude as servicos

    lat = _numero(request.query_params.get('lat'), -90, 90)
    lng = _numero(request.query_params.get('lng'), -180, 180)
    raio = _numero(request.query_params.get('raio', 3000), 100, 10000)
    if lat is None or lng is None or raio is None:
        return Response(
            {'erro': 'Informe lat, lng e raio (100 a 10000 metros).'},
            status=400,
        )
    dados = servicos.lista_atual()
    estado_sites = {}
    resposta = Response({
        'atualizado_em': dados['atualizado_em'],
        'servicos': servicos.perto_de(lat, lng, raio, dados, estado_sites),
    })
    # Dados públicos que mudam pouco: o navegador pode guardar por 10 minutos,
    # exceto enquanto algum site ainda está sendo conferido.
    if estado_sites.get('pendente'):
        resposta['Cache-Control'] = 'no-store'
    else:
        resposta['Cache-Control'] = 'public, max-age=600'
    return resposta
