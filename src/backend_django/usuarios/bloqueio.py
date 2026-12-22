"""Bloqueio de login por conta (contra adivinhação de senha).

Depois de `LOGIN_MAX_FALHAS` senhas erradas para o mesmo e-mail/usuário, a conta
não aceita login por `LOGIN_BLOQUEIO_MINUTOS`, venha de onde vier. O contador fica
no cache em banco, compartilhado entre os workers.
"""

import hashlib

from django.conf import settings
from django.core.cache import cache


def _chave(identificador):
    resumo = hashlib.sha256(identificador.strip().lower().encode('utf-8')).hexdigest()[:32]
    return f'login-falhas:{resumo}'


def _ativo():
    return getattr(settings, 'THROTTLING_ATIVO', True)


def esta_bloqueado(identificador):
    if not identificador or not _ativo():
        return False
    return cache.get(_chave(identificador), 0) >= settings.LOGIN_MAX_FALHAS


def registrar_falha(identificador):
    if not identificador or not _ativo():
        return
    chave = _chave(identificador)
    tempo = settings.LOGIN_BLOQUEIO_MINUTOS * 60
    try:
        cache.incr(chave)
    except ValueError:
        cache.set(chave, 1, tempo)


def limpar(identificador):
    if identificador:
        cache.delete(_chave(identificador))
