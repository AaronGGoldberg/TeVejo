from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from .models import AcaoModeracao, ComentarioPostagem, Comunidade, DenunciaPostagem, Postagem
from .test_api import ComunidadeApiBase


class ModerarConviventesTests(ComunidadeApiBase):
    """CDU024 - Moderar conviventes."""

    def setUp(self):
        super().setUp()
        self.client.force_authenticate(self.moderador)
        self.url = reverse('comunidades:moderar', args=[self.comunidade.pk])

    def restringir(self, dias):
        return self.client.post(self.url, {
            'convivente_id': self.membro.pk,
            'tipo': 'restringir',
            'duracao_dias': dias,
        }, format='json')

    def banir(self, justificativa):
        return self.client.post(self.url, {
            'convivente_id': self.membro.pk,
            'tipo': 'banir',
            'justificativa': justificativa,
        }, format='json')

    def test_restringir_por_um_ou_dois_dias(self):
        for dias in (1, 2):
            with self.subTest(dias=dias):
                antes = timezone.now()
                resposta = self.restringir(dias)
                depois = timezone.now()

                self.assertEqual(resposta.status_code, 201)
                acao = AcaoModeracao.objects.get(pk=resposta.data['id'])
                self.assertEqual(acao.duracao_dias, dias)
                self.assertEqual(acao.convivente_id, self.membro.pk)
                self.assertEqual(acao.moderador_id, self.moderador.pk)
                self.assertGreaterEqual(acao.expira_em, antes + timedelta(days=dias))
                self.assertLessEqual(acao.expira_em, depois + timedelta(days=dias))

    def test_rejeitar_duracao_invalida(self):
        for dias in (0, -1, None):
            with self.subTest(dias=dias):
                self.assertEqual(self.restringir(dias).status_code, 400)

        self.assertFalse(AcaoModeracao.objects.exists())

    def test_banir_com_justificativa_de_um_caractere(self):
        resposta = self.banir('a')

        self.assertEqual(resposta.status_code, 201)
        self.assertFalse(self.comunidade.membros.filter(pk=self.membro.pk).exists())
        self.assertTrue(self.comunidade.banidos.filter(pk=self.membro.pk).exists())

        url = reverse('comunidades:historico-convivente', args=[self.comunidade.pk, self.membro.pk])
        historico = self.client.get(url)
        self.assertEqual(historico.status_code, 200)
        self.assertEqual(historico.data[0]['id'], resposta.data['id'])
        self.assertEqual(historico.data[0]['justificativa'], 'a')

    def test_rejeitar_banimento_sem_justificativa(self):
        for justificativa in ('', '   '):
            with self.subTest(justificativa=justificativa):
                self.assertEqual(self.banir(justificativa).status_code, 400)

        self.assertFalse(AcaoModeracao.objects.exists())
        self.assertTrue(self.comunidade.membros.filter(pk=self.membro.pk).exists())
        self.assertFalse(self.comunidade.banidos.filter(pk=self.membro.pk).exists())

    def test_rejeitar_tipo_invalido_ou_ausente(self):
        for dados in ({'tipo': 'advertir'}, {}):
            with self.subTest(dados=dados):
                resposta = self.client.post(self.url, {
                    'convivente_id': self.membro.pk, **dados,
                }, format='json')
                self.assertEqual(resposta.status_code, 400)

        self.assertFalse(AcaoModeracao.objects.exists())

    def test_rejeitar_alvo_invalido(self):
        self.comunidade.membros.remove(self.outro)
        for alvo, codigo in ((99999, 404), (self.moderador.pk, 400), (self.outro.pk, 400), (None, 400)):
            with self.subTest(alvo=alvo):
                dados = {'tipo': 'restringir', 'duracao_dias': 1}
                if alvo is not None:
                    dados['convivente_id'] = alvo
                resposta = self.client.post(self.url, dados, format='json')
                self.assertEqual(resposta.status_code, codigo)

        self.assertFalse(AcaoModeracao.objects.exists())

    def test_apenas_moderador_pode_aplicar_acao(self):
        self.client.force_authenticate(self.outro)
        self.assertEqual(self.restringir(1).status_code, 403)
        self.client.force_authenticate(None)
        self.assertEqual(self.restringir(1).status_code, 401)
        self.assertFalse(AcaoModeracao.objects.exists())

    def test_membro_restrito_nao_pode_postar(self):
        self.assertEqual(self.restringir(1).status_code, 201)
        self.client.force_authenticate(self.membro)
        url = reverse('comunidades:postagens', args=[self.comunidade.pk])

        resposta = self.client.post(url, {'titulo': 'Nova postagem', 'conteudo': 'Texto'}, format='json')

        self.assertEqual(resposta.status_code, 403)
        self.assertFalse(Postagem.objects.filter(comunidade=self.comunidade, titulo='Nova postagem').exists())

    def test_membro_banido_nao_pode_voltar(self):
        self.assertEqual(self.banir('a').status_code, 201)
        self.client.force_authenticate(self.membro)
        url = reverse('comunidades:participar', args=[self.comunidade.pk])

        self.assertEqual(self.client.post(url).status_code, 403)
        self.assertFalse(self.comunidade.membros.filter(pk=self.membro.pk).exists())


class AnalisarDenunciasTests(ComunidadeApiBase):
    """CDU025 - Analisar denúncias."""

    def setUp(self):
        super().setUp()
        self.client.force_authenticate(self.moderador)
        self.denuncia = DenunciaPostagem.objects.create(
            comunidade=self.comunidade, postagem=self.postagem,
            denunciante=self.outro, motivo='Spam',
        )
        self.fila = reverse('comunidades:moderacao', args=[self.comunidade.pk])

    def analisar(self, denuncia_id, acao):
        url = reverse('comunidades:analisar-denuncia', args=[self.comunidade.pk, denuncia_id, acao])
        return self.client.post(url)

    def verificar_decisao(self, resposta, estado):
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data['denuncia']['status'], estado)
        self.denuncia.refresh_from_db()
        self.assertEqual(self.denuncia.status, estado)
        self.assertEqual(self.denuncia.analisado_por_id, self.moderador.pk)
        self.assertIsNotNone(self.denuncia.analisado_em)

    def test_listar_apenas_denuncias_pendentes(self):
        DenunciaPostagem.objects.create(
            comunidade=self.comunidade, postagem=self.postagem, denunciante=self.moderador,
            motivo='Ofensivo', status='reprovada',
        )

        resposta = self.client.get(self.fila)

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual([item['id'] for item in resposta.data['pendentes']], [self.denuncia.pk])
        self.assertEqual(resposta.data['analisadas_count'], 1)

    def test_aprovar_denuncia_remove_postagem(self):
        resposta = self.analisar(self.denuncia.pk, 'aprovar')

        self.verificar_decisao(resposta, 'aprovada')
        self.assertFalse(Postagem.objects.filter(pk=self.postagem.pk).exists())

    def test_aprovar_denuncia_remove_comentario(self):
        comentario = ComentarioPostagem.objects.create(
            postagem=self.postagem, autor=self.membro, conteudo='Comentário denunciado',
        )
        self.denuncia.comentario = comentario
        self.denuncia.save(update_fields=['comentario'])

        resposta = self.analisar(self.denuncia.pk, 'aprovar')

        self.verificar_decisao(resposta, 'aprovada')
        self.assertFalse(ComentarioPostagem.objects.filter(pk=comentario.pk).exists())
        self.assertTrue(Postagem.objects.filter(pk=self.postagem.pk).exists())

    def test_reprovar_denuncia_mantem_postagem(self):
        resposta = self.analisar(self.denuncia.pk, 'reprovar')

        self.verificar_decisao(resposta, 'reprovada')
        self.assertTrue(Postagem.objects.filter(pk=self.postagem.pk).exists())

    def test_rejeitar_nova_analise_de_denuncia_decidida(self):
        for estado, nova_acao in (('aprovada', 'reprovar'), ('reprovada', 'aprovar')):
            with self.subTest(estado=estado):
                self.denuncia.status = estado
                self.denuncia.analisado_por = self.moderador
                self.denuncia.analisado_em = timezone.now()
                self.denuncia.save()
                data_da_decisao = self.denuncia.analisado_em

                self.assertEqual(self.analisar(self.denuncia.pk, nova_acao).status_code, 400)
                self.denuncia.refresh_from_db()
                self.assertEqual(self.denuncia.status, estado)
                self.assertEqual(self.denuncia.analisado_em, data_da_decisao)

    def test_rejeitar_id_invalido_ou_de_outra_comunidade(self):
        outra = Comunidade.objects.create(
            nome='Outra comunidade', descricao='Descrição', categoria='Apoio', moderador=self.moderador,
        )
        postagem = Postagem.objects.create(
            comunidade=outra, autor=self.membro, titulo='Outra postagem', conteudo='Texto',
        )
        denuncia = DenunciaPostagem.objects.create(
            comunidade=outra, postagem=postagem, denunciante=self.outro, motivo='Spam',
        )

        for denuncia_id in (0, 99999, denuncia.pk):
            with self.subTest(denuncia_id=denuncia_id):
                self.assertEqual(self.analisar(denuncia_id, 'aprovar').status_code, 404)

    def test_rejeitar_acao_invalida(self):
        self.assertEqual(self.analisar(self.denuncia.pk, 'arquivar').status_code, 400)
        self.denuncia.refresh_from_db()
        self.assertEqual(self.denuncia.status, 'pendente')

    def test_apenas_moderador_pode_listar_e_analisar(self):
        for usuario, codigo in ((self.outro, 403), (None, 401)):
            with self.subTest(codigo=codigo):
                self.client.force_authenticate(usuario)
                self.assertEqual(self.client.get(self.fila).status_code, codigo)
                self.assertEqual(self.analisar(self.denuncia.pk, 'aprovar').status_code, codigo)

        self.denuncia.refresh_from_db()
        self.assertEqual(self.denuncia.status, 'pendente')
