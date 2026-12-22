from django.core.exceptions import ValidationError as DjangoValidationError
from django.test import TestCase
from rest_framework.exceptions import ValidationError

from usuarios.models import Curador

from .models import FonteGuia, Guia, PassoGuia
from .serializers import GuiaSerializer
from .services import GuiaService, normalizar, radicais


def criar_curador(username='cur'):
    return Curador.objects.create_user(
        username=username, email=f'{username}@tevejo.com', password='SenhaForte@123',
        nome='Curadora Teste', especialidade='Terapia ocupacional',
    )


def criar_guia(curador, caminho=Guia.CAMINHO_PREPARAR, passos=2, fontes=1, **extra):
    guia = Guia.objects.create(
        titulo=extra.pop('titulo', 'Guia de teste'), resumo=extra.pop('resumo', 'Resumo do guia de teste.'),
        caminho=caminho, curador=curador, **extra,
    )
    for i in range(passos):
        PassoGuia.objects.create(
            guia=guia, ordem=i + 1, titulo=f'Passo {i + 1}', texto='Texto do passo.',
            ilustracao='onibus',
            tipo=PassoGuia.TIPO_POR_ONDE_COMECAR if i == 0 and caminho == Guia.CAMINHO_ACONTECEU
            else PassoGuia.TIPO_PASSO,
        )
    for i in range(fontes):
        FonteGuia.objects.create(guia=guia, ordem=i + 1, titulo=f'Fonte {i + 1}', tipo=FonteGuia.TIPO_ESTUDO)
    return guia


class GuiaModelTests(TestCase):
    def setUp(self):
        self.curador = criar_curador()

    def test_titulo_curto_invalido(self):
        guia = Guia(titulo='Oi', resumo='Resumo suficiente.', caminho=Guia.CAMINHO_ROTINA, curador=self.curador)
        with self.assertRaises(DjangoValidationError) as erro:
            guia.full_clean()
        self.assertIn('titulo', erro.exception.message_dict)

    def test_foco_so_no_aconteceu_agora(self):
        guia = Guia(
            titulo='Rotina da noite', resumo='Resumo suficiente.', caminho=Guia.CAMINHO_ROTINA,
            foco=Guia.FOCO_SEGURANCA, curador=self.curador,
        )
        with self.assertRaises(DjangoValidationError) as erro:
            guia.full_clean()
        self.assertIn('foco', erro.exception.message_dict)

    def test_ilustracao_fora_da_biblioteca_invalida(self):
        guia = criar_guia(self.curador, passos=0)
        passo = PassoGuia(guia=guia, ordem=1, titulo='Passo', texto='Texto', ilustracao='nao-existe')
        with self.assertRaises(DjangoValidationError) as erro:
            passo.full_clean()
        self.assertIn('ilustracao', erro.exception.message_dict)

    def test_novo_guia_comeca_como_rascunho(self):
        self.assertEqual(criar_guia(self.curador).status, Guia.STATUS_RASCUNHO)


class PublicacaoTests(TestCase):
    def setUp(self):
        self.curador = criar_curador()

    def test_publica_guia_completo(self):
        guia = GuiaService.publicar(criar_guia(self.curador))
        self.assertEqual(guia.status, Guia.STATUS_PUBLICADO)
        self.assertIsNotNone(guia.publicado_em)

    def test_nao_publica_com_um_cartao(self):
        with self.assertRaises(ValidationError):
            GuiaService.publicar(criar_guia(self.curador, passos=1))

    def test_nao_publica_sem_fonte(self):
        with self.assertRaises(ValidationError):
            GuiaService.publicar(criar_guia(self.curador, fontes=0))

    def test_aconteceu_agora_exige_foco(self):
        guia = criar_guia(self.curador, caminho=Guia.CAMINHO_ACONTECEU)
        self.assertTrue(any('foco' in e for e in GuiaService.erros_de_publicacao(guia)))

    def test_aconteceu_agora_comeca_por_onde_comecar(self):
        guia = criar_guia(self.curador, caminho=Guia.CAMINHO_ACONTECEU, foco=Guia.FOCO_SEGURANCA)
        primeiro = guia.passos.first()
        primeiro.tipo = PassoGuia.TIPO_PASSO
        primeiro.save()
        self.assertTrue(any('Por onde começar' in e for e in GuiaService.erros_de_publicacao(guia)))

    def test_saude_e_seguranca_exige_revisao_profissional(self):
        guia = criar_guia(self.curador, envolve_saude_seguranca=True)
        with self.assertRaises(ValidationError):
            GuiaService.publicar(guia)
        guia.revisao_profissional = True
        guia.save()
        self.assertEqual(GuiaService.publicar(guia).status, Guia.STATUS_PUBLICADO)

    def test_despublicar_volta_a_rascunho(self):
        guia = GuiaService.despublicar(GuiaService.publicar(criar_guia(self.curador)))
        self.assertEqual(guia.status, Guia.STATUS_RASCUNHO)


class BuscaTests(TestCase):
    def setUp(self):
        curador = criar_curador()
        self.onibus = criar_guia(
            curador, caminho=Guia.CAMINHO_ACONTECEU, titulo='Movimento no ônibus andando',
            foco=Guia.FOCO_SEGURANCA, frases_busca='meu filho começou a pular no ônibus em movimento',
        )
        self.barulho = criar_guia(
            curador, caminho=Guia.CAMINHO_ACONTECEU, titulo='Incomodado com o barulho',
            foco=Guia.FOCO_DESCONFORTO, frases_busca='minha filha está muito incomodada com o barulho',
        )

    def test_normalizar_tira_acentos(self):
        self.assertEqual(normalizar('Ônibus, AÇÃO!'), 'onibus acao')

    def test_radicais_ignoram_palavras_vazias(self):
        self.assertEqual(radicais('Meu filho está pulando no ônibus'), {'pula', 'onib'})

    def test_busca_sem_acento_e_com_outra_flexao(self):
        resultado = GuiaService.buscar(Guia.objects.all(), 'ele ta pulando no onibus')
        self.assertEqual(resultado[0], self.onibus)
        self.assertNotIn(self.barulho, resultado)

    def test_busca_por_barulho(self):
        resultado = GuiaService.buscar(Guia.objects.all(), 'Muito BARULHO aqui')
        self.assertEqual(resultado, [self.barulho])

    def test_busca_sem_relacao_volta_vazia(self):
        self.assertEqual(GuiaService.buscar(Guia.objects.all(), 'xyzw qwerty'), [])


class GuiaSerializerTests(TestCase):
    def setUp(self):
        self.curador = criar_curador()

    def dados(self, **extra):
        base = {
            'titulo': 'Arrumar a mochila', 'resumo': 'Sequência para arrumar a mochila.',
            'caminho': Guia.CAMINHO_ROTINA,
            'passos': [
                {'tipo': 'passo', 'titulo': 'Caderno', 'texto': 'Coloque o caderno.', 'ilustracao': 'mochila'},
                {'tipo': 'passo', 'titulo': 'Lanche', 'texto': 'Coloque o lanche.', 'ilustracao': 'lanche'},
            ],
            'fontes': [{'titulo': 'Apoios visuais', 'tipo': 'estudo'}],
        }
        base.update(extra)
        return base

    def test_cria_guia_com_cartoes_em_ordem(self):
        serializer = GuiaSerializer(data=self.dados())
        self.assertTrue(serializer.is_valid(), serializer.errors)
        guia = serializer.save(curador=self.curador)
        self.assertEqual([p.ordem for p in guia.passos.all()], [1, 2])
        self.assertEqual(guia.fontes.count(), 1)

    def test_rejeita_foco_fora_do_aconteceu(self):
        serializer = GuiaSerializer(data=self.dados(foco='seguranca'))
        self.assertFalse(serializer.is_valid())
        self.assertIn('foco', serializer.errors)

    def test_rejeita_sem_cartoes(self):
        serializer = GuiaSerializer(data=self.dados(passos=[]))
        self.assertFalse(serializer.is_valid())
        self.assertIn('passos', serializer.errors)

    def test_texto_do_cartao_tem_limite(self):
        passos = self.dados()['passos']
        passos[0]['texto'] = 'x' * 300
        serializer = GuiaSerializer(data=self.dados(passos=passos))
        self.assertFalse(serializer.is_valid())
