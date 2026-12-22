from unittest import mock

from django.core.management import call_command
from django.db.utils import OperationalError
from django.test import TestCase
from rest_framework.test import APIClient


class HealthTests(TestCase):
    def test_health_publico_retorna_ok_com_banco(self):
        resposta = APIClient().get('/api/health/')

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()['status'], 'ok')
        self.assertEqual(resposta.json()['banco'], 'ok')
        self.assertIn('versao', resposta.json())

    def test_health_com_banco_fora_responde_503_e_registra_o_motivo_no_log(self):
        erro = OperationalError('connection failed: motivo de teste')
        with mock.patch('principal.views.connection.cursor', side_effect=erro):
            with self.assertLogs('principal.views', level='ERROR') as log:
                resposta = APIClient().get('/api/health/')

        self.assertEqual(resposta.status_code, 503)
        self.assertEqual(resposta.json()['banco'], 'indisponivel')
        self.assertIn('motivo de teste', log.output[0])
        # O motivo fica só no log do servidor, nunca na resposta pública.
        self.assertNotIn('motivo de teste', resposta.content.decode())

    def test_aguardar_banco_retorna_quando_banco_disponivel(self):
        call_command('aguardar_banco', timeout=5)
