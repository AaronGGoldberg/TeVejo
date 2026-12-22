from django.test import TestCase
from django.core.exceptions import ValidationError
from usuarios.models import Curador
from conteudos.models import Tags, ConteudoEducacional

class TagsModelTest(TestCase):
    def test_tag_cria_com_sucesso(self):
        tag = Tags.objects.create(nome="Inclusão")
        self.assertEqual(tag.nome, "Inclusão")
        self.assertEqual(str(tag), "Inclusão")

    def test_tag_nome_curto_falha(self):
        tag = Tags(nome="Te")
        with self.assertRaises(ValidationError):
            tag.full_clean()

class ConteudoEducacionalModelTest(TestCase):
    def setUp(self):
        self.curador = Curador.objects.create(username="curador_teste", password="password123", nome="Curador Teste", email="curador@teste.com")
        self.tag = Tags.objects.create(nome="Autismo")

    def test_conteudo_cria_com_sucesso(self):
        conteudo = ConteudoEducacional.objects.create(
            titulo="Guia de Rotinas",
            fonte="Associação Médica",
            descricao="Texto explicativo detalhado sobre rotinas estruturadas.",
            curador=self.curador
        )
        conteudo.tipos.add(self.tag)
        self.assertEqual(conteudo.titulo, "Guia de Rotinas")
        self.assertEqual(str(conteudo), "Guia de Rotinas")
        self.assertTrue(conteudo.tipos.filter(nome="Autismo").exists())

    def test_conteudo_titulo_curto_falha(self):
        conteudo = ConteudoEducacional(
            titulo="Cur",  # Menor que 5 caracteres
            fonte="Fonte Válida",
            descricao="Texto longo o suficiente",
            curador=self.curador
        )
        with self.assertRaises(ValidationError):
            conteudo.full_clean()  # Força a execução das validações do model

    def test_conteudo_fonte_curta_falha(self):
        conteudo = ConteudoEducacional(
            titulo="Título Válido",
            fonte="Min",
            descricao="Texto longo o suficiente",
            curador=self.curador
        )
        with self.assertRaises(ValidationError):
            conteudo.full_clean()