from unittest import mock

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from comunidades.models import ComentarioPostagem, Comunidade, Postagem
from conteudos.models import ConteudoEducacional

from .models import Convivente, Curador

SENHA = 'SenhaForte@123'


class ExcluirContaTests(APITestCase):
    """CDU021 - Excluir Conta e Dados Pessoais."""

    def setUp(self):
        self.usuario = Convivente.objects.create_user(
            username='ana', email='ana@tevejo.com', password=SENHA, nome='Ana Lima',
        )
        self.outro = Convivente.objects.create_user(
            username='bia', email='bia@tevejo.com', password=SENHA, nome='Bia Souza',
        )
        self.comunidade = Comunidade.objects.create(
            nome='Apoio TEA', descricao='Descrição', categoria='Apoio', moderador=self.outro,
        )
        self.comunidade.membros.add(self.usuario, self.outro)
        self.postagem = Postagem.objects.create(
            comunidade=self.comunidade, autor=self.usuario, titulo='Olá', conteudo='Relato pessoal',
        )
        self.comentario = ComentarioPostagem.objects.create(
            postagem=self.postagem, autor=self.usuario, conteudo='Comentário',
        )
        self.url = reverse('usuarios:excluir-conta')
        self.client.force_authenticate(self.usuario)

    def _curador(self, username, especialidade='Psicologia'):
        return Curador.objects.create_user(
            username=username, email=f'{username}@tevejo.com', password=SENHA,
            nome=f'Curador {username}', especialidade=especialidade,
        )

    # Fluxo Principal - apagar tudo
    def test_apagar_tudo_remove_conta_e_postagens(self):
        resposta = self.client.post(self.url, {'senha': SENHA}, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Convivente.objects.filter(username='ana').exists())
        self.assertFalse(Postagem.objects.filter(pk=self.postagem.pk).exists())

    def test_token_deixa_de_valer_apos_exclusao(self):
        login = self.client.post(
            reverse('usuarios:login'), {'username': 'ana', 'password': SENHA}, format='json',
        )
        self.client.force_authenticate(None)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + login.data['access'])

        self.assertEqual(self.client.post(self.url, {'senha': SENHA}, format='json').status_code, 204)
        self.assertEqual(self.client.get(reverse('usuarios:me')).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_mesmo_email_pode_ser_cadastrado_de_novo(self):
        self.client.post(self.url, {'senha': SENHA}, format='json')
        self.client.force_authenticate(None)

        resposta = self.client.post(reverse('usuarios:cadastro'), {
            'username': 'ana2', 'email': 'ana@tevejo.com', 'nome': 'Ana Lima',
            'password': SENHA, 'password_confirmacao': SENHA,
        }, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)

    def test_conta_google_confirma_digitando_excluir(self):
        self.usuario.set_unusable_password()
        self.usuario.save()

        recusada = self.client.post(self.url, {'confirmacao': 'sim'}, format='json')
        aceita = self.client.post(self.url, {'confirmacao': 'excluir'}, format='json')

        self.assertEqual(recusada.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(aceita.status_code, status.HTTP_204_NO_CONTENT)

    # Fluxo Alternativo I - manter postagens de forma anônima
    def test_manter_postagens_anonimiza_autor(self):
        resposta = self.client.post(self.url, {'senha': SENHA, 'manter_postagens': True}, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        postagem = Postagem.objects.get(pk=self.postagem.pk)
        self.assertEqual(postagem.autor.nome, 'Usuário removido')
        self.assertFalse(postagem.autor.is_active)
        self.assertFalse(postagem.autor.has_usable_password())
        self.assertEqual(ComentarioPostagem.objects.get(pk=self.comentario.pk).autor, postagem.autor)
        self.assertFalse(Convivente.objects.filter(email='ana@tevejo.com').exists())

    def test_conta_anonima_nao_pode_ser_excluida(self):
        self.client.post(self.url, {'senha': SENHA, 'manter_postagens': True}, format='json')
        anonimo = Postagem.objects.get(pk=self.postagem.pk).autor
        anonimo.set_password(SENHA)
        anonimo.save()
        self.client.force_authenticate(anonimo)

        resposta = self.client.post(self.url, {'senha': SENHA}, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)

    # Fluxo Alternativo II - usuário é criador de comunidade (e curador com conteúdos)
    def test_comunidade_com_membros_e_excluida_por_completo(self):
        self.client.force_authenticate(self.outro)
        resposta = self.client.post(self.url, {'senha': SENHA}, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Comunidade.objects.filter(pk=self.comunidade.pk).exists())
        self.assertFalse(Postagem.objects.filter(comunidade_id=self.comunidade.pk).exists())

    def test_comunidade_nao_passa_para_administrador(self):
        get_user_model().objects.create_superuser(
            username='admin', email='admin@tevejo.com', password=SENHA,
        )
        self.comunidade.membros.remove(self.usuario)
        self.client.force_authenticate(self.outro)
        self.client.post(self.url, {'senha': SENHA}, format='json')

        self.assertFalse(Comunidade.objects.filter(pk=self.comunidade.pk).exists())

    def test_conteudo_de_curador_passa_para_outro_curador(self):
        curador = self._curador('cura')
        outro = self._curador('cura2', 'Pediatria')
        conteudo = ConteudoEducacional.objects.create(
            titulo='Guia', fonte='Fonte', descricao='Texto', curador=curador,
        )
        self.client.force_authenticate(curador)

        self.assertEqual(self.client.post(self.url, {'senha': SENHA}, format='json').status_code, 204)
        conteudo.refresh_from_db()
        self.assertEqual(conteudo.curador_id, outro.pk)

    def test_unico_curador_com_conteudo_e_bloqueado(self):
        curador = self._curador('cura')
        ConteudoEducacional.objects.create(titulo='Guia', fonte='Fonte', descricao='Texto', curador=curador)
        self.client.force_authenticate(curador)

        resposta = self.client.post(self.url, {'senha': SENHA}, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertTrue(Curador.objects.filter(pk=curador.pk).exists())

    # Fluxo de Exceção I - senha incorreta
    def test_senha_incorreta_nao_exclui(self):
        resposta = self.client.post(self.url, {'senha': 'errada'}, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(resposta.data['senha'], ['Senha incorreta.'])
        self.assertTrue(Convivente.objects.filter(username='ana').exists())

    def test_senha_ausente_nao_exclui(self):
        resposta = self.client.post(self.url, {}, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertTrue(Convivente.objects.filter(username='ana').exists())

    def test_visitante_nao_exclui(self):
        self.client.force_authenticate(None)
        resposta = self.client.post(self.url, {'senha': SENHA}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)

    # Fluxo de Exceção II - falha ao excluir
    def test_falha_ao_excluir_desfaz_tudo(self):
        with mock.patch('usuarios.services._anonimizar_autoria', side_effect=RuntimeError('falha')):
            resposta = self.client.post(self.url, {'senha': SENHA, 'manter_postagens': True}, format='json')

        self.assertEqual(resposta.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(resposta.data['detail'], 'Não foi possível excluir sua conta. Tente novamente.')
        self.assertTrue(Convivente.objects.filter(username='ana').exists())
        self.assertEqual(Postagem.objects.get(pk=self.postagem.pk).autor_id, self.usuario.pk)
