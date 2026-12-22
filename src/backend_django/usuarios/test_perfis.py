from django.conf import settings
from django.urls import reverse
from rest_framework.test import APITestCase

from comunidades.models import ComentarioPostagem, Comunidade, Postagem

from .models import Convivente, Curador, DenunciaUsuario, Usuario


class ConsultaPerfisTests(APITestCase):
    """CDU-013: a lista (aba "Pessoas") é só dos administradores; abrir uma pessoa é de conviventes e administradores."""

    @classmethod
    def setUpTestData(cls):
        cls.leitor = Convivente.objects.create(
            username='leitor', nome='Leitor', email='leitor@example.com',
            termo_versao_aceita=settings.TERMO_CONSENTIMENTO_VERSAO,
        )
        cls.ana = Convivente.objects.create(
            username='ana', nome='Ana Lima', email='ana@example.com', biografia='Professora',
            foto='usuarios/fotos/ana.jpg',
        )
        cls.curador = Curador.objects.create(
            username='bruno', nome='Bruno Lima', email='bruno@example.com', especialidade='Educação',
        )
        cls.inativa = Convivente.objects.create(
            username='inativa', nome='Inativa', email='inativa@example.com', is_active=False,
        )
        cls.interno = Usuario.objects.create(username='interno', email='interno@example.com', is_staff=True)
        cls.admin = Usuario.objects.create(username='adm', nome='Admin', email='adm@example.com', is_staff=True)
        cls.lista = reverse('usuarios:lista-perfis')

    def setUp(self):
        # Quem abre perfis no dia a dia: um convivente. A lista exige trocar para o administrador.
        self.client.force_authenticate(self.leitor)

    def como_admin(self):
        self.client.force_authenticate(self.admin)

    def detalhe(self, pk):
        return reverse('usuarios:detalhe-perfil', args=[pk])

    # ----- a lista: só administradores -----

    def test_lista_exibe_campos_de_consulta_mais_a_situacao_e_as_denuncias(self):
        self.como_admin()
        resp = self.client.get(self.lista)
        self.assertEqual(resp.status_code, 200)
        perfis = resp.data['results']
        self.assertEqual([p['id'] for p in perfis], [self.ana.pk, self.curador.pk, self.inativa.pk, self.leitor.pk])
        self.assertEqual(
            set(perfis[0]), {'id', 'nome', 'biografia', 'foto', 'situacao', 'denuncias_pendentes'},
        )
        self.assertTrue(perfis[0]['foto'].endswith('/media/usuarios/fotos/ana.jpg'))
        self.assertIsNone(perfis[1]['foto'])
        self.assertEqual((perfis[0]['situacao'], perfis[0]['denuncias_pendentes']), ('ativa', 0))

    def test_convivente_nao_lista_pessoas(self):
        self.assertEqual(self.client.get(self.lista).status_code, 403)

    def test_lista_do_administrador_traz_contas_banidas_e_nao_traz_outros_administradores(self):
        self.como_admin()
        ids = [p['id'] for p in self.client.get(self.lista).data['results']]
        self.assertIn(self.inativa.pk, ids)
        self.assertNotIn(self.interno.pk, ids)
        self.assertNotIn(self.admin.pk, ids)

    def test_denunciadas_vem_primeiro_e_o_filtro_so_traz_denunciadas(self):
        DenunciaUsuario.objects.create(denunciante=self.leitor, alvo=self.curador, motivo='Ofensa')
        DenunciaUsuario.objects.create(denunciante=self.ana, alvo=self.curador, motivo='Spam')
        self.como_admin()

        ordem = self.client.get(self.lista).data['results']
        denunciadas = self.client.get(self.lista, {'denunciadas': '1'}).data['results']

        self.assertEqual(ordem[0]['id'], self.curador.pk)
        self.assertEqual(ordem[0]['denuncias_pendentes'], 2)
        self.assertEqual([p['id'] for p in denunciadas], [self.curador.pk])

    def test_busca_pelo_nome_e_pagina_vazia(self):
        self.como_admin()
        resp = self.client.get(self.lista, {'search': 'ANA'})
        self.assertEqual([p['id'] for p in resp.data['results']], [self.ana.pk])
        self.assertEqual(self.client.get(self.lista, {'search': 'ausente'}).data['count'], 0)

    def test_paginacao_com_nomes_iguais(self):
        for i in range(19):
            Convivente.objects.create(nome='Zélia', email=f'z{i}@example.com', username=f'z{i}')
        self.como_admin()
        primeira = self.client.get(self.lista).data
        segunda = self.client.get(self.lista, {'page': 2}).data
        ids = [p['id'] for p in primeira['results'] + segunda['results']]
        self.assertEqual(len(primeira['results']), 20)
        self.assertEqual(len(set(ids)), 23)
        self.assertIsNone(segunda['next'])

    # ----- abrir uma pessoa -----

    def test_detalhe_exibe_comunidades_e_postagens_e_nao_a_administracao_para_convivente(self):
        resp = self.client.get(self.detalhe(self.ana.pk))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(set(resp.data), {'id', 'nome', 'biografia', 'foto', 'comunidades', 'postagens'})
        self.assertNotIn('administracao', resp.data)

    def test_detalhe_traz_as_comunidades_onde_a_pessoa_participa_ou_modera(self):
        apoio = Comunidade.objects.create(nome='Apoio TEA', descricao='d', categoria='Apoio', moderador=self.curador)
        Comunidade.objects.create(nome='Escola', descricao='d', categoria='Educação', moderador=self.ana)
        Comunidade.objects.create(nome='Outra', descricao='d', categoria='Lazer', moderador=self.curador)
        apoio.membros.add(self.ana)

        resp = self.client.get(self.detalhe(self.ana.pk))

        self.assertEqual([c['nome'] for c in resp.data['comunidades']], ['Apoio TEA', 'Escola'])
        self.assertEqual(set(resp.data['comunidades'][0]), {'id', 'nome', 'categoria', 'icone'})

    def test_detalhe_traz_as_5_ultimas_postagens_com_as_contagens(self):
        comunidade = Comunidade.objects.create(nome='Apoio TEA', descricao='d', categoria='Apoio', moderador=self.curador)
        for i in range(7):
            Postagem.objects.create(comunidade=comunidade, autor=self.ana, titulo=f'Post {i}', conteudo='texto')
        Postagem.objects.create(comunidade=comunidade, autor=self.curador, titulo='De outra pessoa', conteudo='texto')
        ultima = Postagem.objects.get(titulo='Post 6')
        ultima.curtidas.add(self.leitor)
        ComentarioPostagem.objects.create(postagem=ultima, autor=self.leitor, conteudo='Oi')

        postagens = self.client.get(self.detalhe(self.ana.pk)).data['postagens']

        self.assertEqual([p['titulo'] for p in postagens], ['Post 6', 'Post 5', 'Post 4', 'Post 3', 'Post 2'])
        self.assertEqual(postagens[0]['comunidade'], 'Apoio TEA')
        self.assertEqual(postagens[0]['comunidade_id'], comunidade.pk)
        self.assertEqual((postagens[0]['curtidas'], postagens[0]['comentarios']), (1, 1))
        self.assertEqual((postagens[1]['curtidas'], postagens[1]['comentarios']), (0, 0))

    def test_pessoa_sem_comunidades_nem_postagens_devolve_listas_vazias(self):
        resp = self.client.get(self.detalhe(self.curador.pk))

        self.assertEqual((resp.data['comunidades'], resp.data['postagens']), ([], []))

    def test_foto_vem_como_caminho_relativo_e_nao_com_o_host_interno(self):
        # Atrás do nginx o Host do backend é interno ("backend"): um endereço absoluto quebraria a foto.
        resp = self.client.get(self.detalhe(self.ana.pk), HTTP_HOST='backend')
        self.assertEqual(resp.data['foto'], '/media/usuarios/fotos/ana.jpg')

    def test_perfil_proprio_inativo_interno_e_excluido_retornam_404(self):
        removido = self.ana.pk
        self.ana.delete()
        for pk in (self.leitor.pk, self.inativa.pk, self.interno.pk, removido):
            with self.subTest(pk=pk):
                self.assertEqual(self.client.get(self.detalhe(pk)).status_code, 404)

    def test_administrador_abre_ate_a_conta_banida(self):
        self.como_admin()
        resp = self.client.get(self.detalhe(self.inativa.pk))
        self.assertEqual(resp.status_code, 200)
        self.assertIn('administracao', resp.data)

    def test_detalhe_exige_convivente_com_termo_ou_administrador(self):
        for usuario, codigo in [(None, 401), (self.curador, 403), (self.ana, 403), (self.leitor, 200), (self.admin, 200)]:
            self.client.force_authenticate(usuario)
            with self.subTest(usuario=usuario):
                self.assertEqual(self.client.get(self.detalhe(self.curador.pk)).status_code, codigo)

    def test_lista_exige_administrador(self):
        for usuario, codigo in [(None, 401), (self.curador, 403), (self.ana, 403), (self.leitor, 403), (self.admin, 200)]:
            self.client.force_authenticate(usuario)
            with self.subTest(usuario=usuario):
                self.assertEqual(self.client.get(self.lista).status_code, codigo)

    def test_consulta_sem_operacoes_de_edicao(self):
        self.assertEqual(self.client.post(self.lista, {}).status_code, 405)
        url = self.detalhe(self.ana.pk)
        for metodo in [self.client.put, self.client.patch, self.client.delete]:
            self.assertEqual(metodo(url).status_code, 405)
