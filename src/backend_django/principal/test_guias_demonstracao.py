from django.test import TestCase

from guias.models import Guia
from guias.services import GuiaService
from usuarios.models import Curador

from .guias_demonstracao import GUIAS, criar_guias_demonstracao


class GuiasDemonstracaoTests(TestCase):
    def setUp(self):
        self.curadores = {
            username: Curador.objects.create_user(
                username=username, email=f'{username}@tevejo.com', password=None, nome=username,
                especialidade='Demonstração',
            )
            for username in {g['curador'] for g in GUIAS}
        }

    def test_cria_cinco_guias_publicados_por_caminho(self):
        self.assertEqual(criar_guias_demonstracao(self.curadores), 16)
        for caminho, _ in Guia.CAMINHO_CHOICES:
            self.assertEqual(Guia.objects.filter(caminho=caminho, status=Guia.STATUS_PUBLICADO).count(), 5)

    def test_guia_de_seguranca_espera_revisao_profissional(self):
        criar_guias_demonstracao(self.curadores)
        seguranca = Guia.objects.get(foco=Guia.FOCO_SEGURANCA)
        self.assertEqual(seguranca.status, Guia.STATUS_RASCUNHO)
        self.assertEqual(Guia.objects.filter(status=Guia.STATUS_PUBLICADO).count(), 15)

    def test_todos_avisam_que_sao_demonstracao(self):
        criar_guias_demonstracao(self.curadores)
        for guia in Guia.objects.all():
            self.assertIn('demonstração', guia.revisado_por)
            self.assertFalse(guia.participacao_autista)

    def test_rodar_de_novo_nao_duplica(self):
        criar_guias_demonstracao(self.curadores)
        self.assertEqual(criar_guias_demonstracao(self.curadores), 0)
        self.assertEqual(Guia.objects.count(), 16)

    def test_busca_do_exemplo_da_issue_acha_o_guia(self):
        criar_guias_demonstracao(self.curadores)
        resultado = GuiaService.buscar(Guia.objects.all(), 'Meu filho começou a pular no ônibus em movimento')
        self.assertEqual(resultado[0].foco, Guia.FOCO_SEGURANCA)
        resultado = GuiaService.buscar(Guia.objects.all(), 'Minha filha está muito incomodada com o barulho')
        self.assertEqual(resultado[0].foco, Guia.FOCO_DESCONFORTO)
