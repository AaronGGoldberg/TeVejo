import time

from django.core.management.base import BaseCommand, CommandError
from django.db import connection
from django.db.utils import OperationalError


class Command(BaseCommand):
    """Espera o banco aceitar conexões antes do `migrate`.

    O `depends_on` com healthcheck já ordena a subida no compose, mas o banco
    pode reiniciar ou demorar (ex.: primeira inicialização do volume). Sem
    esta espera o `migrate` falha e o container reinicia em loop.
    """

    help = 'Aguarda o banco de dados ficar disponível.'

    def add_arguments(self, parser):
        parser.add_argument('--timeout', type=int, default=90, help='Segundos de espera (padrão: 90).')

    def handle(self, *args, timeout, **options):
        inicio = time.monotonic()
        while True:
            try:
                connection.ensure_connection()
                self.stdout.write(self.style.SUCCESS(f'Banco disponível ({connection.vendor}).'))
                return
            except OperationalError as erro:
                if time.monotonic() - inicio > timeout:
                    raise CommandError(f'Banco indisponível após {timeout}s: {erro}')
                self.stdout.write('Aguardando o banco...')
                time.sleep(2)
