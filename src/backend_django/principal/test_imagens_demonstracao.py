from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.test import TestCase, override_settings
from PIL import Image

from comunidades.models import Comunidade, Encontro, Postagem
from usuarios.models import Usuario


class ImagensDemonstracaoTests(TestCase):
    def test_populacao_simulacao_e_reexecucao(self):
        with TemporaryDirectory() as pasta, override_settings(MEDIA_ROOT=pasta, DEBUG=True):
            def popular(*opcoes):
                saida = StringIO()
                call_command("popular_banco", *opcoes, stdout=saida)
                return saida.getvalue()

            popular("--dry-run")
            self.assertFalse(Usuario.objects.exists())
            self.assertEqual(list(Path(pasta).iterdir()), [])

            popular()
            self.assertEqual(Usuario.objects.count(), 140)
            self.assertEqual(Comunidade.objects.count(), 5)
            self.assertEqual(Encontro.objects.count(), 3)
            self.assertEqual(Postagem.objects.count(), 31)
            arquivos = list(Path(pasta).rglob("*.jpg"))
            self.assertEqual(len(arquivos), 153)
            for arquivo in arquivos:
                with Image.open(arquivo) as imagem:
                    imagem.verify()

            perfil = Usuario.objects.get(username="camila.souza")
            foto_original = perfil.foto.name
            perfil.foto = ""
            perfil.save(update_fields=["foto"])
            comunidade = Comunidade.objects.get(nome="Escola para Todos")
            comunidade.banner = "comunidades/banners/enviado-pela-moderadora.jpg"
            comunidade.save(update_fields=["banner"])
            real = Usuario.objects.create_user(
                username="ana.almeida.externo", email="real@example.com", password=None
            )

            self.assertIn("perfis=1", popular("--somente-imagens", "--dry-run"))
            perfil.refresh_from_db()
            self.assertFalse(perfil.foto)
            self.assertIn("perfis=1", popular("--somente-imagens"))
            self.assertIn(
                "perfis=0, icones=0, banners=0, encontros=0",
                popular("--somente-imagens"),
            )
            perfil.refresh_from_db()
            comunidade.refresh_from_db()
            real.refresh_from_db()
            self.assertEqual(perfil.foto.name, foto_original)
            self.assertEqual(comunidade.banner.name, "comunidades/banners/enviado-pela-moderadora.jpg")
            self.assertFalse(real.foto)
            self.assertEqual(Usuario.objects.count(), 141)
            self.assertEqual(len(list(Path(pasta).rglob("*.jpg"))), 153)

