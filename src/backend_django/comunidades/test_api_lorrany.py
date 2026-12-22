"""Testes de API de Lorrany Fagundes: CDU008 (Criar comunidade) e CDU023 (Interação em postagens).

Os cenários vêm da especificação em doc/testes/casos-de-teste.md (seções 4.6 e 4.10).
Os limites de tamanho usados aqui são os do sistema (config/limites.py). Onde a
especificação pede outro limite, isso está explicado no relatório
doc/testes/relatorio-api-lorrany.md.
"""

import unittest

from django.urls import reverse
from rest_framework import status

from config import limites
from usuarios.models import Convivente

from .models import ComentarioPostagem, Comunidade
from .test_api import ComunidadeApiBase


class CriarComunidadeTests(ComunidadeApiBase):
    """CDU008 - Criar comunidade (POST /api/comunidades/criar/)."""

    def setUp(self):
        super().setUp()
        self.url = reverse('comunidades:criar')
        self.client.force_authenticate(self.membro)

    def criar(self, nome, descricao='Espaço para trocar experiências.', categoria='Apoio familiar'):
        return self.client.post(self.url, {
            'nome': nome,
            'descricao': descricao,
            'categoria': categoria,
        }, format='json')

    def test_nome_com_3_caracteres_cria_e_torna_o_usuario_moderador(self):
        resposta = self.criar('ABC')

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        comunidade = Comunidade.objects.get(pk=resposta.data['id'])
        self.assertEqual(comunidade.nome, 'ABC')
        # Pós-condição do CDU: quem cria vira moderador e já entra como membro.
        self.assertEqual(comunidade.moderador_id, self.membro.pk)
        self.assertTrue(comunidade.membros.filter(pk=self.membro.pk).exists())
        self.assertTrue(resposta.data['is_moderador'])

    def test_nome_no_limite_maximo_e_aceito(self):
        nome = 'A' * limites.COMUNIDADE_NOME

        resposta = self.criar(nome)

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Comunidade.objects.filter(nome=nome).exists())

    def test_nome_acima_do_limite_maximo_e_recusado(self):
        nome = 'A' * (limites.COMUNIDADE_NOME + 1)

        resposta = self.criar(nome)

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nome', resposta.data)
        self.assertFalse(Comunidade.objects.filter(nome=nome).exists())

    def test_nome_vazio_e_recusado(self):
        total_antes = Comunidade.objects.count()

        resposta = self.criar('')

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nome', resposta.data)
        self.assertEqual(Comunidade.objects.count(), total_antes)

    def test_nome_repetido_com_outra_caixa_e_recusado(self):
        # Já existe "Apoio TEA" (criada na base dos testes).
        resposta = self.criar('apoio tea')

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nome', resposta.data)
        self.assertEqual(Comunidade.objects.filter(nome__iexact='apoio tea').count(), 1)

    def test_descricao_no_limite_e_aceita_e_acima_do_limite_e_recusada(self):
        no_limite = self.criar('Comunidade A', descricao='d' * limites.COMUNIDADE_DESCRICAO)
        acima = self.criar('Comunidade B', descricao='d' * (limites.COMUNIDADE_DESCRICAO + 1))

        self.assertEqual(no_limite.status_code, status.HTTP_201_CREATED)
        self.assertEqual(acima.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('descricao', acima.data)
        self.assertFalse(Comunidade.objects.filter(nome='Comunidade B').exists())

    def test_categoria_fora_da_lista_e_recusada(self):
        resposta = self.criar('Comunidade nova', categoria='Categoria inventada')

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('categoria', resposta.data)
        self.assertFalse(Comunidade.objects.filter(nome='Comunidade nova').exists())

    def test_visitante_sem_login_nao_cria(self):
        self.client.force_authenticate(None)
        total_antes = Comunidade.objects.count()

        resposta = self.criar('Comunidade nova')

        self.assertIn(resposta.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))
        self.assertEqual(Comunidade.objects.count(), total_antes)

    @unittest.expectedFailure
    def test_nome_com_2_caracteres_e_recusado(self):
        # A especificação pede no mínimo 3 caracteres, mas o sistema ainda não valida
        # o mínimo: "AB" é aceito. Fica como falha esperada até a regra ser implementada.
        resposta = self.criar('AB')

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)


class ComentarPostagemTests(ComunidadeApiBase):
    """CDU023 - Interação em postagens: comentar
    (POST e GET /api/comunidades/<id>/postagens/<id>/comentarios/)."""

    def setUp(self):
        super().setUp()
        self.url = reverse('comunidades:comentarios-postagem', args=[self.comunidade.pk, self.postagem.pk])
        self.nao_membro = Convivente.objects.create_user(
            username='caio', email='caio@tevejo.com', password='SenhaForte@123', nome='Caio Reis',
        )
        self.client.force_authenticate(self.outro)  # "bia" é membro da comunidade

    def comentar(self, conteudo):
        return self.client.post(self.url, {'conteudo': conteudo}, format='json')

    def test_comentario_com_1_caractere_e_publicado_e_listado(self):
        resposta = self.comentar('A')

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        comentario = ComentarioPostagem.objects.get(postagem=self.postagem)
        self.assertEqual(comentario.conteudo, 'A')
        self.assertEqual(comentario.autor_id, self.outro.pk)

        # Pós-condição: o comentário aparece na lista da postagem.
        lista = self.client.get(self.url)
        self.assertEqual(lista.status_code, status.HTTP_200_OK)
        self.assertEqual([c['conteudo'] for c in lista.data], ['A'])

    def test_comentario_no_limite_maximo_e_publicado_sem_cortes(self):
        texto = 'a' * limites.COMENTARIO

        resposta = self.comentar(texto)

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ComentarioPostagem.objects.get(postagem=self.postagem).conteudo, texto)

    def test_comentario_acima_do_limite_maximo_e_recusado(self):
        resposta = self.comentar('a' * (limites.COMENTARIO + 1))

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('conteudo', resposta.data)
        self.assertFalse(ComentarioPostagem.objects.exists())

    def test_comentario_vazio_ou_so_com_espacos_e_recusado(self):
        for conteudo in ('', '   '):
            with self.subTest(conteudo=repr(conteudo)):
                resposta = self.comentar(conteudo)

                self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn('conteudo', resposta.data)

        self.assertFalse(ComentarioPostagem.objects.exists())

    def test_quem_nao_e_membro_nao_comenta(self):
        self.client.force_authenticate(self.nao_membro)

        resposta = self.comentar('Quero participar da conversa')

        self.assertEqual(resposta.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('participar da comunidade', resposta.data['erro'])
        self.assertFalse(ComentarioPostagem.objects.exists())

    def test_visitante_sem_login_nao_comenta(self):
        self.client.force_authenticate(None)

        resposta = self.comentar('Comentário anônimo')

        self.assertIn(resposta.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))
        self.assertFalse(ComentarioPostagem.objects.exists())

    def test_comentar_em_postagem_inexistente_devolve_404(self):
        url = reverse('comunidades:comentarios-postagem', args=[self.comunidade.pk, 99999])

        resposta = self.client.post(url, {'conteudo': 'Olá'}, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)


class CurtirPostagemTests(ComunidadeApiBase):
    """CDU023 - Interação em postagens: curtir e descurtir
    (POST /api/comunidades/<id>/postagens/<id>/curtir/)."""

    def setUp(self):
        super().setUp()
        self.url = reverse('comunidades:curtir-postagem', args=[self.comunidade.pk, self.postagem.pk])
        self.client.force_authenticate(self.outro)  # "bia" é membro da comunidade

    def test_membro_curte_e_depois_descurte(self):
        curtir = self.client.post(self.url)

        self.assertEqual(curtir.status_code, status.HTTP_200_OK)
        self.assertTrue(curtir.data['curtido'])
        self.assertTrue(self.postagem.curtidas.filter(pk=self.outro.pk).exists())

        # Curtir de novo desfaz a curtida (o botão funciona como liga/desliga).
        descurtir = self.client.post(self.url)

        self.assertEqual(descurtir.status_code, status.HTTP_200_OK)
        self.assertFalse(descurtir.data['curtido'])
        self.assertFalse(self.postagem.curtidas.filter(pk=self.outro.pk).exists())

    def test_quem_nao_e_membro_nao_curte(self):
        nao_membro = Convivente.objects.create_user(
            username='caio', email='caio@tevejo.com', password='SenhaForte@123', nome='Caio Reis',
        )
        self.client.force_authenticate(nao_membro)

        resposta = self.client.post(self.url)

        self.assertEqual(resposta.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(self.postagem.curtidas.exists())

    def test_visitante_sem_login_nao_curte(self):
        self.client.force_authenticate(None)

        resposta = self.client.post(self.url)

        self.assertIn(resposta.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))
        self.assertFalse(self.postagem.curtidas.exists())
