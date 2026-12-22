from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from usuarios.models import Convivente

from .models import FavoritoGuia, Guia, ProgressoRotina
from .services import GuiaService
from .tests import criar_curador, criar_guia


def payload(**extra):
    base = {
        'titulo': 'Ir a uma consulta', 'resumo': 'O que acontece numa consulta médica.',
        'caminho': 'preparar',
        'passos': [
            {'tipo': 'passo', 'titulo': 'Chegar', 'texto': 'Chegue e avise na recepção.', 'ilustracao': 'sala-espera'},
            {'tipo': 'comunicar', 'titulo': 'Pedir pausa', 'texto': 'Mostre o cartão de pausa.', 'ilustracao': 'cartao-pausa'},
        ],
        'fontes': [{'titulo': 'Linha de cuidado', 'organizacao': 'Ministério da Saúde', 'tipo': 'orgao_publico'}],
    }
    base.update(extra)
    return base


class GuiaApiBase(APITestCase):
    def setUp(self):
        self.autor = criar_curador('autora')
        self.outro_curador = criar_curador('outro')
        self.convivente = Convivente.objects.create_user(
            username='ana', email='ana@tevejo.com', password='SenhaForte@123', nome='Ana Lima',
        )
        self.publicado = GuiaService.publicar(criar_guia(self.autor, titulo='Guia publicado'))
        self.rascunho = criar_guia(self.autor, titulo='Guia em rascunho')
        self.rotina = GuiaService.publicar(criar_guia(self.autor, caminho=Guia.CAMINHO_ROTINA, passos=3))


class ConsultaTests(GuiaApiBase):
    def test_visitante_ve_so_publicados(self):
        resposta = self.client.get(reverse('guia-list'))
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        ids = {g['id'] for g in resposta.data}
        self.assertEqual(ids, {self.publicado.id, self.rotina.id})

    def test_lista_traz_primeiro_cartao(self):
        resposta = self.client.get(reverse('guia-list'), {'caminho': 'preparar'})
        self.assertEqual(resposta.data[0]['primeiro_passo']['titulo'], 'Passo 1')
        self.assertEqual(resposta.data[0]['total_passos'], 2)

    def test_rascunho_nao_vaza_para_visitante_nem_outro_curador(self):
        url = reverse('guia-detail', args=[self.rascunho.id])
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)
        self.client.force_authenticate(self.outro_curador)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)

    def test_autor_ve_os_proprios_rascunhos(self):
        self.client.force_authenticate(self.autor)
        resposta = self.client.get(reverse('guia-list'), {'meus': '1'})
        self.assertIn(self.rascunho.id, {g['id'] for g in resposta.data})
        self.assertEqual(self.client.get(reverse('guia-detail', args=[self.rascunho.id])).status_code, 200)

    def test_busca_em_linguagem_comum(self):
        guia = criar_guia(
            self.autor, caminho=Guia.CAMINHO_ACONTECEU, foco=Guia.FOCO_DESCONFORTO,
            titulo='Incomodada com barulho', frases_busca='minha filha está muito incomodada com o barulho',
        )
        GuiaService.publicar(guia)
        resposta = self.client.get(reverse('guia-list'), {'busca': 'muito barulho, ela tá incomodada'})
        self.assertEqual(resposta.data[0]['id'], guia.id)


class EdicaoTests(GuiaApiBase):
    def test_convivente_nao_cria_guia(self):
        self.client.force_authenticate(self.convivente)
        resposta = self.client.post(reverse('guia-list'), payload(), format='json')
        self.assertEqual(resposta.status_code, status.HTTP_403_FORBIDDEN)

    def test_curador_cria_rascunho(self):
        self.client.force_authenticate(self.autor)
        resposta = self.client.post(reverse('guia-list'), payload(), format='json')
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED, resposta.data)
        self.assertEqual(resposta.data['status'], 'rascunho')
        self.assertEqual(len(resposta.data['passos']), 2)
        self.assertTrue(resposta.data['sou_autor'])

    def test_outro_curador_nao_edita(self):
        self.client.force_authenticate(self.outro_curador)
        url = reverse('guia-detail', args=[self.publicado.id])
        resposta = self.client.patch(url, {'titulo': 'Título trocado'}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_403_FORBIDDEN)

    def test_autor_substitui_cartoes(self):
        self.client.force_authenticate(self.autor)
        url = reverse('guia-detail', args=[self.publicado.id])
        passos = payload()['passos'] + [
            {'tipo': 'apoio', 'titulo': 'Fone', 'texto': 'Use o fone abafador.', 'ilustracao': 'fone-abafador'},
        ]
        resposta = self.client.patch(url, {'passos': passos}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK, resposta.data)
        self.assertEqual([p['titulo'] for p in resposta.data['passos']], ['Chegar', 'Pedir pausa', 'Fone'])

    def test_guia_publicado_nao_fica_fora_das_regras(self):
        self.client.force_authenticate(self.autor)
        url = reverse('guia-detail', args=[self.publicado.id])
        resposta = self.client.patch(url, {'passos': payload()['passos'][:1]}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(self.publicado.passos.count(), 2)  # a transação foi desfeita

    def test_publicar_e_despublicar(self):
        self.client.force_authenticate(self.autor)
        resposta = self.client.post(reverse('guia-publicar', args=[self.rascunho.id]))
        self.assertEqual(resposta.data['status'], 'publicado')
        resposta = self.client.post(reverse('guia-despublicar', args=[self.rascunho.id]))
        self.assertEqual(resposta.data['status'], 'rascunho')

    def test_publicar_incompleto_explica_o_que_falta(self):
        incompleto = criar_guia(self.autor, fontes=0)
        self.client.force_authenticate(self.autor)
        resposta = self.client.post(reverse('guia-publicar', args=[incompleto.id]))
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('publicacao', resposta.data)

    def test_outro_curador_nao_publica(self):
        self.client.force_authenticate(self.outro_curador)
        resposta = self.client.post(reverse('guia-publicar', args=[self.rascunho.id]))
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)


class FavoritoTests(GuiaApiBase):
    def test_visitante_nao_favorita(self):
        resposta = self.client.put(reverse('guia-favorito', args=[self.publicado.id]))
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_favoritar_e_idempotente(self):
        self.client.force_authenticate(self.convivente)
        url = reverse('guia-favorito', args=[self.publicado.id])
        self.client.put(url)
        self.client.put(url)
        self.assertEqual(FavoritoGuia.objects.filter(usuario=self.convivente).count(), 1)
        lista = self.client.get(reverse('guia-favoritos')).data
        self.assertEqual([g['id'] for g in lista], [self.publicado.id])
        self.assertTrue(lista[0]['favoritado_por_mim'])
        self.client.delete(url)
        self.client.delete(url)
        self.assertFalse(FavoritoGuia.objects.exists())

    def test_nao_favorita_rascunho_alheio(self):
        self.client.force_authenticate(self.convivente)
        resposta = self.client.put(reverse('guia-favorito', args=[self.rascunho.id]))
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)


class ProgressoTests(GuiaApiBase):
    def test_salva_e_retoma_progresso(self):
        self.client.force_authenticate(self.convivente)
        ids = list(self.rotina.passos.values_list('id', flat=True))
        url = reverse('guia-progresso', args=[self.rotina.id])
        resposta = self.client.put(url, {'passos_concluidos': ids[:2], 'passo_atual': 2}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK, resposta.data)
        self.client.put(url, {'passos_concluidos': ids[:2], 'passo_atual': 2}, format='json')
        self.assertEqual(ProgressoRotina.objects.count(), 1)
        detalhe = self.client.get(reverse('guia-detail', args=[self.rotina.id])).data
        self.assertEqual(detalhe['meu_progresso']['passos_concluidos'], ids[:2])
        self.assertEqual(detalhe['meu_progresso']['passo_atual'], 2)

    def test_rejeita_cartao_de_outro_guia(self):
        self.client.force_authenticate(self.convivente)
        alheio = self.publicado.passos.first().id
        resposta = self.client.put(
            reverse('guia-progresso', args=[self.rotina.id]),
            {'passos_concluidos': [alheio], 'passo_atual': 0}, format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_so_rotina_guarda_progresso(self):
        self.client.force_authenticate(self.convivente)
        resposta = self.client.put(
            reverse('guia-progresso', args=[self.publicado.id]),
            {'passos_concluidos': [], 'passo_atual': 0}, format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_editar_cartoes_zera_progresso(self):
        ids = list(self.rotina.passos.values_list('id', flat=True))
        ProgressoRotina.objects.create(usuario=self.convivente, guia=self.rotina, passos_concluidos=ids[:1])
        self.client.force_authenticate(self.autor)
        self.client.patch(
            reverse('guia-detail', args=[self.rotina.id]), {'passos': payload()['passos']}, format='json',
        )
        self.assertFalse(ProgressoRotina.objects.exists())
