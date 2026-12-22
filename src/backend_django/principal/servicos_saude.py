"""Serviços de saúde da Grande Natal (CDU009), servidos pelo próprio backend.

Antes, cada navegador consultava direto os servidores públicos do Overpass
(OpenStreetMap). Eles vivem sobrecarregados: a página ficava em "Procurando
serviços..." por 10-20 s e muitas vezes terminava em erro.

Agora a lista da região inteira fica guardada no cache do Django (em banco,
compartilhado entre as réplicas). A busca por distância é feita aqui, em
milissegundos. A lista:
  - começa com a cópia versionada em `dados/servicos_saude.json`;
  - é renovada em segundo plano quando passa de VALIDADE (sem atrasar ninguém);
  - se o Overpass estiver fora do ar, a lista anterior continua valendo.

Para renovar à mão: `python manage.py atualizar_servicos_saude`.
"""

import json
import logging
import math
import threading
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone as tz
from pathlib import Path

from django.conf import settings
from django.core.cache import cache

from .sites_saude import verificar_sites

logger = logging.getLogger(__name__)

# Grande Natal (Natal, Parnamirim, São Gonçalo do Amarante, Macaíba, Extremoz...).
# Formato do Overpass: sul, oeste, norte, leste.
REGIAO = (-6.05, -35.50, -5.55, -35.05)

# Mesmos filtros que o frontend usava ao consultar o Overpass direto.
CONSULTA = (
    '[out:json][timeout:90];('
    'nwr["healthcare"]({s},{o},{n},{l});'
    'nwr["amenity"~"^(clinic|doctors|hospital|dentist|pharmacy)$"]({s},{o},{n},{l});'
    'nwr["shop"="drugstore"]({s},{o},{n},{l});'
    ');out center tags;'
).format(s=REGIAO[0], o=REGIAO[1], n=REGIAO[2], l=REGIAO[3])

SERVIDORES = [
    'https://overpass-api.de/api/interpreter',
    'https://overpass.private.coffee/api/interpreter',
    'https://overpass.kumi.systems/api/interpreter',
    'https://maps.mail.ru/osm/tools/overpass/api/interpreter',
]
# Os servidores públicos recusam (406) pedidos sem identificação.
AGENTE = 'TeVejo/1.0 (plataforma academica sobre TEA; mapa de servicos de saude)'
TEMPO_POR_SERVIDOR = 100  # segundos: a consulta da região inteira é pesada

VALIDADE = timedelta(days=7)
CHAVE = 'servicos_saude:v2'
CHAVE_ANTERIOR = 'servicos_saude:v1'
CHAVE_TRAVA = 'servicos_saude:atualizando'
SEMENTE = Path(__file__).resolve().parent / 'dados' / 'servicos_saude.json'
LIMITE_RESULTADOS = 40


def _endereco(tags):
    rua = ', '.join(p for p in (tags.get('addr:street'), tags.get('addr:housenumber')) if p)
    return ' - '.join(p for p in (rua, tags.get('addr:suburb'), tags.get('addr:city')) if p)


def normalizar(resposta_overpass):
    """Resposta crua do Overpass -> lista enxuta (só lugares com nome e coordenada)."""
    itens = []
    for el in resposta_overpass.get('elements', []):
        tags = el.get('tags') or {}
        lat = el.get('lat', (el.get('center') or {}).get('lat'))
        lng = el.get('lon', (el.get('center') or {}).get('lon'))
        if lat is None or lng is None or not tags.get('name'):
            continue
        itens.append({
            'id': f"{el['type']}-{el['id']}",
            'nome': tags['name'],
            'lat': round(lat, 6),
            'lng': round(lng, 6),
            'endereco': _endereco(tags),
            'telefone': tags.get('phone') or tags.get('contact:phone'),
            'horario': tags.get('opening_hours'),
            'tipoUnidade': ';'.join(filter(None, (tags.get('healthcare'), tags.get('amenity'), tags.get('shop')))) or None,
            'especialidade': tags.get('healthcare:speciality') or tags.get('healthcare'),
            'email': tags.get('contact:email') or tags.get('email'),
            'whatsapp': tags.get('contact:whatsapp') or tags.get('whatsapp'),
            'site': tags.get('website') or tags.get('contact:website'),
        })
    itens.sort(key=lambda i: i['id'])
    return itens


def _agora():
    return datetime.now(tz.utc)


def _ler_semente():
    with open(SEMENTE, encoding='utf-8') as arquivo:
        return json.load(arquivo)


def baixar_do_overpass():
    """Tenta os servidores um a um. Devolve a lista normalizada ou None se todos falharem."""
    corpo = urllib.parse.urlencode({'data': CONSULTA}).encode()
    for servidor in SERVIDORES:
        pedido = urllib.request.Request(servidor, data=corpo, headers={'User-Agent': AGENTE})
        try:
            with urllib.request.urlopen(pedido, timeout=TEMPO_POR_SERVIDOR) as resposta:
                itens = normalizar(json.load(resposta))
        except Exception as erro:  # rede, HTTP 4xx/5xx, JSON inválido...
            logger.warning('Serviços de saúde: %s falhou (%s)', servidor, erro)
            continue
        if itens:
            return itens
        logger.warning('Serviços de saúde: %s respondeu sem nenhum lugar', servidor)
    return None


def atualizar_agora():
    """Baixa a lista nova e guarda. Devolve quantos lugares vieram (0 se não deu)."""
    itens = baixar_do_overpass()
    if not itens:
        return 0
    cache.set(CHAVE, {'atualizado_em': _agora().isoformat(), 'itens': itens}, None)
    logger.info('Serviços de saúde atualizados: %d lugares', len(itens))
    return len(itens)


def _atualizar_e_soltar_trava():
    try:
        atualizar_agora()
    finally:
        cache.delete(CHAVE_TRAVA)


def _agendar_atualizacao():
    """Renova em segundo plano. A trava no cache garante uma só atualização por vez."""
    if not getattr(settings, 'SERVICOS_SAUDE_ATUALIZAR_SOZINHO', True):
        return
    if cache.add(CHAVE_TRAVA, 1, timeout=30 * 60):
        threading.Thread(target=_atualizar_e_soltar_trava, daemon=True).start()


def lista_atual():
    """A lista guardada (ou a cópia versionada, na primeira vez). Agenda renovação se velha."""
    dados = cache.get(CHAVE)
    if dados is None:
        anterior = cache.get(CHAVE_ANTERIOR) or _ler_semente()
        # Mostra o catálogo anterior enquanto o Overpass carrega as novas categorias.
        dados = {**anterior, 'atualizado_em': None}
        cache.add(CHAVE, dados, None)
    try:
        idade = _agora() - datetime.fromisoformat(dados['atualizado_em'])
    except (KeyError, TypeError, ValueError):
        idade = VALIDADE
    if idade >= VALIDADE:
        _agendar_atualizacao()
    return dados


def distancia_km(lat1, lng1, lat2, lng2):
    rad = math.radians
    d_lat = rad(lat2 - lat1)
    d_lng = rad(lng2 - lng1)
    h = math.sin(d_lat / 2) ** 2 + math.cos(rad(lat1)) * math.cos(rad(lat2)) * math.sin(d_lng / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def perto_de(lat, lng, raio_metros, dados=None, estado_sites=None):
    """Lugares no raio, do mais perto ao mais longe (no máximo LIMITE_RESULTADOS)."""
    dados = dados if dados is not None else lista_atual()
    raio_km = raio_metros / 1000
    achados = []
    for item in dados['itens']:
        km = distancia_km(lat, lng, item['lat'], item['lng'])
        if km <= raio_km:
            achados.append({**item, 'distancia_km': round(km, 3)})
    achados.sort(key=lambda i: i['distancia_km'])
    resultado = achados[:LIMITE_RESULTADOS]
    estados = verificar_sites(item.get('site') for item in resultado)
    for item in resultado:
        item['site'] = item.get('site') if estados.get(item.get('site')) else None
    if estado_sites is not None:
        # Avisa quem chamou se algum site ficou sem resposta a tempo.
        estado_sites['pendente'] = any(v is None for v in estados.values())
    return resultado

