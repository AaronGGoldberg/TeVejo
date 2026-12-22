"""Confere os sites do catálogo em segundo plano, com cache por endereço."""
import hashlib
import ipaddress
import socket
from concurrent.futures import ThreadPoolExecutor, wait
from urllib.parse import urljoin, urlsplit

import urllib3
from django.core.cache import cache

_verificadores = ThreadPoolExecutor(max_workers=8)


def _responde(url):
    for _ in range(5):
        partes = urlsplit(url)
        host = partes.hostname
        if not host or partes.username is not None or partes.password is not None:
            return False
        if partes.scheme not in ('http', 'https') or partes.port not in (None, 80, 443):
            return False
        https = partes.scheme == 'https'
        porta = partes.port or (443 if https else 80)
        # Conecta ao mesmo IP público que foi validado, inclusive após redirecionamentos.
        ips = socket.getaddrinfo(host, porta, type=socket.SOCK_STREAM)
        enderecos = [ipaddress.ip_address(info[4][0]) for info in ips]
        if not enderecos or any(not ip.is_global or ip.is_multicast or
                                getattr(ip, 'ipv4_mapped', None) for ip in enderecos):
            return False
        ip = str(enderecos[0])
        pool = (urllib3.HTTPSConnectionPool(ip, porta, server_hostname=host,
                                            assert_hostname=host, cert_reqs='CERT_REQUIRED')
                if https else urllib3.HTTPConnectionPool(ip, porta))
        caminho = partes.path or '/'
        if partes.query:
            caminho += '?' + partes.query
        with pool:
            resposta = pool.urlopen('GET', caminho, headers={'Host': partes.netloc},
                                    redirect=False, retries=False, preload_content=False,
                                    timeout=urllib3.Timeout(connect=3, read=4))
            try:
                if resposta.status in (301, 302, 303, 307, 308):
                    destino = resposta.headers.get('Location')
                    if not destino:
                        return False
                    url = urljoin(url, destino)
                    continue
                return 200 <= resposta.status < 300
            finally:
                resposta.close()
    return False


def _verificar(url):
    try:
        return _responde(url)
    except (ValueError, OSError, UnicodeError, urllib3.exceptions.HTTPError):
        return False


def _guardar(chave, disponivel):
    cache.set(chave, disponivel, timeout=3600 if disponivel else 600)


def _chave(url):
    return 'site-saude:' + hashlib.sha256(url.encode()).hexdigest()


def verificar_sites(urls, espera=4.0):
    """Devolve {url: True | False | None}; None quando a verificação ainda não terminou.

    Sites sem resultado em cache são conferidos agora, esperando no máximo `espera`
    segundos no total, para que quem fez a busca já receba os links confirmados.
    """
    estados, futuros = {}, {}
    for url in set(urls):
        if not url or not isinstance(url, str) or len(url) > 2048:
            continue
        chave = _chave(url)
        estado = cache.get(chave)
        if estado is True or estado is False:
            estados[url] = estado
            continue
        estados[url] = None
        if estado is None and cache.add(chave, 'pendente', timeout=120):
            futuros[url] = _verificadores.submit(_verificar, url)
    if futuros:
        wait(futuros.values(), timeout=espera)
        for url, futuro in futuros.items():
            chave = _chave(url)
            if futuro.done():
                estados[url] = futuro.result()
                _guardar(chave, estados[url])
            else:
                # Terminou depois do prazo: grava quando sair, para o próximo pedido.
                futuro.add_done_callback(lambda f, c=chave: _guardar(c, f.result()))
    return estados
