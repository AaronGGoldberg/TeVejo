from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from usuarios.models import Curador

from .models import ConteudoEducacional, ConteudoSalvo


class ConteudosSalvosTests(APITestCase):
    def setUp(self):
        self.autor = Curador.objects.create_user(
            username='autor', email='autor@exemplo.com', nome='Autor', especialidade='Educação',
        )
        self.outro = get_user_model().objects.create_user(
            username='outro', email='outro@exemplo.com', nome='Outro',
        )
        self.artigo = ConteudoEducacional.objects.create(
            titulo='Material educativo', descricao='Texto do artigo',
            fonte='https://example.com', curador=self.autor,
        )
        self.lista = reverse('conteudo-educacional-salvos')
        self.favorito = reverse('conteudo-educacional-favorito', args=[self.artigo.pk])

    def test_visitante_nao_pode_salvar_ou_listar(self):
        self.assertIn(self.client.put(self.favorito, {}).status_code, (401, 403))
        self.assertIn(self.client.get(self.lista).status_code, (401, 403))
        self.assertFalse(ConteudoSalvo.objects.exists())

    def test_favorito_privado_persistente_e_removivel(self):
        self.client.force_authenticate(self.autor)
        self.assertEqual(self.client.put(self.favorito, {}).status_code, 204)
        self.assertEqual(self.client.put(self.favorito, {}).status_code, 204)
        self.assertEqual(ConteudoSalvo.objects.count(), 1)
        self.assertEqual([item['id'] for item in self.client.get(self.lista).data], [self.artigo.pk])
        self.client.force_authenticate(self.outro)
        self.assertEqual(self.client.get(self.lista).data, [])
        self.assertFalse(self.client.get(self.favorito).data['salvo'])
        self.assertEqual(self.client.delete(self.favorito).status_code, 204)
        self.client.force_authenticate(self.autor)
        self.assertTrue(self.client.get(self.favorito).data['salvo'])
        self.assertEqual(self.client.delete(self.favorito).status_code, 204)
        self.assertEqual(self.client.get(self.lista).data, [])
