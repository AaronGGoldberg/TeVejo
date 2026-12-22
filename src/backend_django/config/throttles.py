"""Limites de tentativas nas rotas de autenticação (contra força bruta).

As taxas vêm de `settings` na hora de cada requisição (e não na importação), então
podem ser trocadas por variável de ambiente ou por `override_settings` nos testes.
"""

from django.conf import settings
from rest_framework.throttling import SimpleRateThrottle


def ip_do_cliente(request):
    """IP de quem acessa, como o nginx resolveu (header X-Real-IP).

    O nginx sempre sobrescreve esse header com o IP real; o Django só é alcançado por
    ele. Sem o header (desenvolvimento, sem nginx), usa o IP da própria conexão.
    """
    return request.META.get('HTTP_X_REAL_IP') or request.META.get('REMOTE_ADDR', '')


class _LimitePorIP(SimpleRateThrottle):
    nome_da_taxa = ''

    def get_ident(self, request):
        return ip_do_cliente(request)

    def get_rate(self):
        return getattr(settings, self.nome_da_taxa)

    def get_cache_key(self, request, view):
        return self.cache_format % {'scope': self.scope, 'ident': self.get_ident(request)}

    def allow_request(self, request, view):
        if not getattr(settings, 'THROTTLING_ATIVO', True):
            return True
        return super().allow_request(request, view)


class LoginThrottle(_LimitePorIP):
    scope = 'login'
    nome_da_taxa = 'THROTTLE_LOGIN'


class CadastroThrottle(_LimitePorIP):
    scope = 'cadastro'
    nome_da_taxa = 'THROTTLE_CADASTRO'


class RefreshThrottle(_LimitePorIP):
    scope = 'refresh'
    nome_da_taxa = 'THROTTLE_REFRESH'


class ContatoThrottle(_LimitePorIP):
    scope = 'contato'

    def get_rate(self):
        return '5/hour'
