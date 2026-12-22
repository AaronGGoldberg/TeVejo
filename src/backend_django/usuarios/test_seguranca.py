"""Testes das proteções de segurança (ver doc/seguranca/README.md).

Cobrem: limite de tentativas de login (força bruta), bloqueio de conta, rotação e
invalidação do refresh token e a validação das configurações de produção.
"""

import os
import subprocess
import sys
from pathlib import Path

from django.conf import settings
from django.core.cache import cache
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from usuarios.models import Convivente

BACKEND = Path(__file__).resolve().parent.parent
SENHA = 'SenhaForte@123'


class _Base(APITestCase):
    def setUp(self):
        cache.clear()
        self.usuario = Convivente.objects.create_user(
            username='ana', email='ana@tevejo.com', password=SENHA, nome='Ana',
        )
        self.url_login = reverse('usuarios:login')

    def _login(self, senha=SENHA, email='ana@tevejo.com'):
        return self.client.post(self.url_login, {'email': email, 'password': senha}, format='json')


@override_settings(THROTTLING_ATIVO=True, THROTTLE_LOGIN='3/min', LOGIN_MAX_FALHAS=100)
class LimiteDeLoginPorIPTests(_Base):
    def test_bloqueia_depois_do_limite_de_tentativas(self):
        for _ in range(3):
            self.assertEqual(self._login('errada').status_code, status.HTTP_400_BAD_REQUEST)

        self.assertEqual(self._login('errada').status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_tentativas_validas_tambem_contam(self):
        for _ in range(3):
            self.assertEqual(self._login().status_code, status.HTTP_200_OK)

        self.assertEqual(self._login().status_code, status.HTTP_429_TOO_MANY_REQUESTS)


@override_settings(THROTTLING_ATIVO=True, THROTTLE_CADASTRO='2/hour')
class LimiteDeCadastroTests(_Base):
    def test_limita_cadastros_em_massa_do_mesmo_ip(self):
        url = reverse('usuarios:cadastro')
        codigos = []
        for i in range(3):
            resposta = self.client.post(url, {
                'nome': f'Pessoa {i}', 'email': f'p{i}@tevejo.com', 'username': f'p{i}',
                'password': SENHA, 'confirmar_senha': SENHA,
            }, format='json')
            codigos.append(resposta.status_code)

        self.assertEqual(codigos[-1], status.HTTP_429_TOO_MANY_REQUESTS)


@override_settings(THROTTLING_ATIVO=True, THROTTLE_LOGIN='1000/min', LOGIN_MAX_FALHAS=3, LOGIN_BLOQUEIO_MINUTOS=15)
class BloqueioDeContaTests(_Base):
    def test_conta_bloqueada_depois_de_varias_senhas_erradas(self):
        for _ in range(3):
            self._login('errada')

        # Nem a senha certa entra enquanto a conta estiver bloqueada.
        resposta = self._login()
        self.assertEqual(resposta.status_code, status.HTTP_429_TOO_MANY_REQUESTS)
        self.assertIn('Muitas tentativas', resposta.data['non_field_errors'][0])

    def test_bloqueio_vale_para_o_e_mail_em_qualquer_caixa(self):
        for _ in range(3):
            self._login('errada', email='ANA@tevejo.com')

        self.assertEqual(self._login().status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_login_certo_zera_a_contagem(self):
        self._login('errada')
        self._login('errada')
        self.assertEqual(self._login().status_code, status.HTTP_200_OK)

        # Contou de novo do zero: duas erradas não bloqueiam.
        self._login('errada')
        self._login('errada')
        self.assertEqual(self._login().status_code, status.HTTP_200_OK)

    def test_bloqueio_de_uma_conta_nao_afeta_outra(self):
        Convivente.objects.create_user(username='bia', email='bia@tevejo.com', password=SENHA, nome='Bia')
        for _ in range(3):
            self._login('errada')

        self.assertEqual(self._login(email='bia@tevejo.com').status_code, status.HTTP_200_OK)


class RefreshTokenTests(_Base):
    def _tokens(self):
        return self._login().data

    def test_renovar_devolve_novo_refresh_e_invalida_o_antigo(self):
        antigo = self._tokens()['refresh']
        url = reverse('api_token_refresh')

        primeira = self.client.post(url, {'refresh': antigo}, format='json')
        self.assertEqual(primeira.status_code, status.HTTP_200_OK)
        self.assertNotEqual(primeira.data['refresh'], antigo)

        # O refresh antigo já foi usado: roubado, não serve mais.
        reuso = self.client.post(url, {'refresh': antigo}, format='json')
        self.assertEqual(reuso.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_logout_invalida_o_refresh(self):
        refresh = self._tokens()['refresh']

        saida = self.client.post(reverse('usuarios:logout'), {'refresh': refresh}, format='json')
        self.assertEqual(saida.status_code, status.HTTP_204_NO_CONTENT)

        resposta = self.client.post(reverse('api_token_refresh'), {'refresh': refresh}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_logout_com_token_invalido_nao_estoura(self):
        saida = self.client.post(reverse('usuarios:logout'), {'refresh': 'lixo'}, format='json')

        self.assertEqual(saida.status_code, status.HTTP_204_NO_CONTENT)


class ConfiguracaoDeProducaoTests(APITestCase):
    """Sobe o Django num processo à parte, como em produção (DEBUG desligado)."""

    def _rodar(self, codigo, **env):
        ambiente = {k: v for k, v in os.environ.items() if not k.startswith('DJANGO_')}
        ambiente.update({'DJANGO_DEBUG': 'False', 'DJANGO_SETTINGS_MODULE': 'config.settings'}, **env)
        return subprocess.run(
            [sys.executable, '-c', 'import django; django.setup(); ' + codigo],
            cwd=BACKEND, env=ambiente, capture_output=True, text=True, timeout=120,
        )

    def test_recusa_subir_sem_chave_secreta(self):
        resultado = self._rodar('', DJANGO_ALLOWED_HOSTS='tevejo.exemplo')

        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn('DJANGO_SECRET_KEY', resultado.stderr)

    def test_recusa_chave_curta_ou_de_exemplo(self):
        for chave in ('curta', 'troque-esta-chave-por-uma-longa-e-aleatoria', 'django-insecure-' + 'x' * 60):
            resultado = self._rodar('', DJANGO_SECRET_KEY=chave, DJANGO_ALLOWED_HOSTS='tevejo.exemplo')
            self.assertNotEqual(resultado.returncode, 0, chave)

    def test_recusa_hosts_com_curinga(self):
        resultado = self._rodar('', DJANGO_SECRET_KEY='k' * 64, DJANGO_ALLOWED_HOSTS='*')

        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn('ALLOWED_HOSTS', resultado.stderr)

    def test_producao_esconde_swagger_e_admin_padrao(self):
        codigo = (
            "from django.urls import reverse, NoReverseMatch, resolve\n"
            "from django.urls.exceptions import Resolver404\n"
            "ok = []\n"
            "for nome in ('swagger-ui', 'schema'):\n"
            "    try:\n"
            "        reverse(nome); ok.append('EXPOSTO ' + nome)\n"
            "    except NoReverseMatch:\n"
            "        pass\n"
            "try:\n"
            "    resolve('/admin/'); ok.append('EXPOSTO /admin/')\n"
            "except Resolver404:\n"
            "    pass\n"
            "resolve('/painel-secreto-x1/')\n"
            "print('RESULTADO:' + ','.join(ok))\n"
        )
        resultado = self._rodar(
            codigo, DJANGO_SECRET_KEY='k' * 64, DJANGO_ALLOWED_HOSTS='tevejo.exemplo',
            DJANGO_ADMIN_URL='painel-secreto-x1',
        )

        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn('RESULTADO:', resultado.stdout)
        self.assertNotIn('EXPOSTO', resultado.stdout)

    def test_producao_so_responde_json(self):
        codigo = (
            "from django.conf import settings\n"
            "print('RENDERERS:' + ','.join(settings.REST_FRAMEWORK['DEFAULT_RENDERER_CLASSES']))\n"
        )
        resultado = self._rodar(codigo, DJANGO_SECRET_KEY='k' * 64, DJANGO_ALLOWED_HOSTS='tevejo.exemplo')

        self.assertIn('JSONRenderer', resultado.stdout)
        self.assertNotIn('Browsable', resultado.stdout)


class PaginasDeErroTests(APITestCase):
    """404 e 403 têm página própria, no padrão do TeVejo (e não a tela padrão do Django)."""

    def test_pagina_404_personalizada(self):
        resposta = self.client.get('/uma-pagina-que-nao-existe/')

        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)
        self.assertContains(resposta, 'Não encontramos esta página', status_code=404)
        self.assertContains(resposta, 'Voltar ao início', status_code=404)

    def test_pagina_404_nao_vaza_detalhes_tecnicos(self):
        resposta = self.client.get('/api/rota-inventada/')

        self.assertNotContains(resposta, 'URLconf', status_code=404)
        self.assertNotContains(resposta, 'django', status_code=404)

    def test_pagina_403_personalizada(self):
        from django.template.loader import render_to_string

        html = render_to_string('403.html')

        self.assertIn('Você não tem acesso a esta página', html)
        self.assertIn('/static/admin/img/logo.svg', html)

    def test_pagina_de_falha_csrf_personalizada(self):
        from django.test import Client

        cliente = Client(enforce_csrf_checks=True)
        resposta = cliente.post(f'/{settings.ADMIN_URL}/login/', {'username': 'x', 'password': 'y'})

        self.assertEqual(resposta.status_code, status.HTTP_403_FORBIDDEN)
        self.assertContains(resposta, 'Não foi possível confirmar', status_code=403)


class UploadEmVolumeDeRedeTests(APITestCase):
    """Troca de foto em volume de rede (Azure Files): o chmod de um processo sem privilégios falha."""

    def test_trocar_foto_nao_depende_de_chmod(self):
        import io
        import tempfile
        from unittest import mock

        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from PIL import Image

        usuario = Convivente.objects.create_user(
            username='fotos', email='fotos@tevejo.com', password=SENHA, nome='Fotos',
        )
        self.client.force_authenticate(usuario)
        buffer = io.BytesIO()
        Image.new('RGB', (40, 40), (99, 90, 224)).save(buffer, 'PNG')
        foto = SimpleUploadedFile('foto.png', buffer.getvalue(), content_type='image/png')

        with tempfile.TemporaryDirectory() as pasta, override_settings(MEDIA_ROOT=pasta):
            # No Azure Files todo arquivo é do root: o chmod do worker sem root dá "Operation not permitted".
            with mock.patch('os.chmod', side_effect=PermissionError(1, 'Operation not permitted')):
                resposta = self.client.patch(reverse('usuarios:me'), {'foto': foto}, format='multipart')

        self.assertEqual(resposta.status_code, status.HTTP_200_OK, resposta.content)
        self.assertTrue(resposta.data['foto'])

    def test_configuracao_nao_forca_permissao_de_arquivo(self):
        self.assertIsNone(settings.FILE_UPLOAD_PERMISSIONS)
