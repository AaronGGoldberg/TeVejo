from datetime import timedelta
from unittest import mock

from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from principal import servicos_saude as servicos

CENTRO_NATAL = (-5.7945, -35.211)


def _dados(dias_atras=0):
    return {
        'atualizado_em': (servicos._agora() - timedelta(days=dias_atras)).isoformat(),
        'itens': [
            {'id': 'node-1', 'nome': 'Perto', 'lat': -5.7950, 'lng': -35.2110,
             'endereco': '', 'telefone': None, 'horario': None, 'site': None},
            {'id': 'node-2', 'nome': 'Médio', 'lat': -5.8100, 'lng': -35.2110,
             'endereco': '', 'telefone': None, 'horario': None, 'site': None},
            {'id': 'node-3', 'nome': 'Longe', 'lat': -5.9500, 'lng': -35.2110,
             'endereco': '', 'telefone': None, 'horario': None, 'site': None},
        ],
    }


RESPOSTA_OVERPASS = {
    'elements': [
        {'type': 'node', 'id': 7, 'lat': -5.79, 'lon': -35.21,
         'tags': {'name': 'Clínica A', 'addr:street': 'Rua X', 'addr:housenumber': '10', 'phone': '84 0000'}},
        {'type': 'way', 'id': 8, 'center': {'lat': -5.80, 'lon': -35.20}, 'tags': {'name': 'Hospital B'}},
        {'type': 'node', 'id': 9, 'lat': -5.81, 'lon': -35.22, 'tags': {'amenity': 'clinic'}},  # sem nome
    ],
}


@override_settings(SERVICOS_SAUDE_ATUALIZAR_SOZINHO=False)
class ServicosSaudeTests(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.url = reverse('servicos-saude')
        # Nada de rede nos testes: todo site "responde" por padrão.
        responde = mock.patch('principal.sites_saude._responde', return_value=True)
        self.responde = responde.start()
        self.addCleanup(responde.stop)

    def _pedir(self, **params):
        return self.client.get(self.url, params, HTTP_X_FORWARDED_PROTO='https')

    def test_semente_versionada_e_valida(self):
        dados = servicos._ler_semente()
        self.assertGreater(len(dados['itens']), 100)
        for item in dados['itens']:
            self.assertTrue(item['nome'])
            self.assertTrue(servicos.REGIAO[0] <= item['lat'] <= servicos.REGIAO[2])

    def test_sem_cache_usa_a_semente(self):
        resposta = self._pedir(lat=CENTRO_NATAL[0], lng=CENTRO_NATAL[1])

        self.assertEqual(resposta.status_code, 200)
        self.assertGreater(len(resposta.data['servicos']), 0)
        self.assertLessEqual(len(resposta.data['servicos']), servicos.LIMITE_RESULTADOS)
        self.assertIsNotNone(cache.get(servicos.CHAVE))

    def test_cache_anterior_continua_disponivel_ate_renovar_catalogo(self):
        cache.set(servicos.CHAVE_ANTERIOR, _dados(), None)
        with mock.patch.object(servicos, '_agendar_atualizacao') as agendar:
            resposta = self._pedir(lat=CENTRO_NATAL[0], lng=CENTRO_NATAL[1])
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data['servicos'][0]['nome'], 'Perto')
        agendar.assert_called_once()

    def test_normalizar_farmacia_com_tag_amenity(self):
        resposta = {'elements': [{
            'type': 'node', 'id': 10, 'lat': -5.79, 'lon': -35.21,
            'tags': {'name': 'Estabelecimento A', 'amenity': 'pharmacy', 'healthcare': 'yes'},
        }]}
        item, = servicos.normalizar(resposta)
        self.assertIn('pharmacy', item['tipoUnidade'].split(';'))

    def test_filtra_pelo_raio_e_ordena_pela_distancia(self):
        cache.set(servicos.CHAVE, _dados(), None)

        resposta = self._pedir(lat=CENTRO_NATAL[0], lng=CENTRO_NATAL[1], raio=3000)

        nomes = [s['nome'] for s in resposta.data['servicos']]
        self.assertEqual(nomes, ['Perto', 'Médio'])
        self.assertLess(resposta.data['servicos'][0]['distancia_km'], resposta.data['servicos'][1]['distancia_km'])
        self.assertEqual(resposta['Cache-Control'], 'public, max-age=600')

    def test_parametros_invalidos(self):
        for params in ({}, {'lat': 'x', 'lng': 1}, {'lat': 1, 'lng': 1, 'raio': 50}, {'lat': 100, 'lng': 1},
                       {'lat': 'nan', 'lng': 1}):
            with self.subTest(params=params):
                self.assertEqual(self._pedir(**params).status_code, 400)

    def test_lista_velha_agenda_atualizacao_e_continua_respondendo(self):
        cache.set(servicos.CHAVE, _dados(dias_atras=30), None)
        with mock.patch.object(servicos, '_agendar_atualizacao') as agendar:
            resposta = self._pedir(lat=CENTRO_NATAL[0], lng=CENTRO_NATAL[1])
        self.assertEqual(resposta.status_code, 200)
        agendar.assert_called_once()

    def test_lista_nova_nao_agenda(self):
        cache.set(servicos.CHAVE, _dados(dias_atras=1), None)
        with mock.patch.object(servicos, '_agendar_atualizacao') as agendar:
            self._pedir(lat=CENTRO_NATAL[0], lng=CENTRO_NATAL[1])
        agendar.assert_not_called()

    def test_normalizar_ignora_lugar_sem_nome(self):
        itens = servicos.normalizar(RESPOSTA_OVERPASS)
        self.assertEqual([i['id'] for i in itens], ['node-7', 'way-8'])
        self.assertEqual(itens[0]['endereco'], 'Rua X, 10')
        self.assertEqual(itens[0]['telefone'], '84 0000')
        self.assertEqual((itens[1]['lat'], itens[1]['lng']), (-5.8, -35.2))

    def test_overpass_fora_do_ar_mantem_a_lista(self):
        cache.set(servicos.CHAVE, _dados(dias_atras=30), None)
        with mock.patch.object(servicos.urllib.request, 'urlopen', side_effect=OSError('fora do ar')):
            self.assertEqual(servicos.atualizar_agora(), 0)
        self.assertEqual(len(cache.get(servicos.CHAVE)['itens']), 3)

    def test_atualizar_guarda_a_lista_nova(self):
        resposta = mock.MagicMock()
        resposta.__enter__.return_value = resposta
        with mock.patch.object(servicos.urllib.request, 'urlopen', return_value=resposta), \
                mock.patch.object(servicos.json, 'load', return_value=RESPOSTA_OVERPASS):
            self.assertEqual(servicos.atualizar_agora(), 2)
        self.assertEqual(len(cache.get(servicos.CHAVE)['itens']), 2)

    def test_comando_falha_sem_overpass(self):
        from django.core.management.base import CommandError

        with mock.patch.object(servicos, 'baixar_do_overpass', return_value=None):
            with self.assertRaises(CommandError):
                call_command('atualizar_servicos_saude')


@override_settings(SERVICOS_SAUDE_ATUALIZAR_SOZINHO=False)
class SitesVerificadosTests(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        dados = _dados()
        dados['itens'][0]['site'] = 'https://ok.example'
        dados['itens'][1]['site'] = 'https://fora.example'
        self.dados = dados

    def _perto(self, **kwargs):
        estado = {}
        itens = servicos.perto_de(CENTRO_NATAL[0], CENTRO_NATAL[1], 5000, self.dados, estado, **kwargs)
        return {i['id']: i['site'] for i in itens}, estado

    def test_mostra_so_sites_que_responderam(self):
        with mock.patch('principal.sites_saude._responde',
                        side_effect=lambda url: url == 'https://ok.example'):
            sites, estado = self._perto()

        self.assertEqual(sites['node-1'], 'https://ok.example')
        self.assertIsNone(sites['node-2'])
        self.assertFalse(estado['pendente'])

    def test_resultado_fica_em_cache(self):
        with mock.patch('principal.sites_saude._responde', return_value=True) as responde:
            self._perto()
            self._perto()

        self.assertEqual(responde.call_count, 2)  # uma vez por site, não por pedido

    def test_verificacao_lenta_marca_pendente(self):
        with mock.patch('principal.sites_saude.wait'),                 mock.patch('principal.sites_saude._responde', return_value=True):
            from principal import sites_saude
            with mock.patch.object(sites_saude._verificadores, 'submit') as submit:
                submit.return_value.done.return_value = False
                sites, estado = self._perto()

        self.assertIsNone(sites['node-1'])
        self.assertTrue(estado['pendente'])
