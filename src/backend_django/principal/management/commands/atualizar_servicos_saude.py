import json

from django.core.management.base import BaseCommand, CommandError

from principal import servicos_saude as servicos


class Command(BaseCommand):
    help = 'Baixa do OpenStreetMap os serviços de saúde da Grande Natal e guarda no cache.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--de-arquivo',
            help='Usa uma resposta do Overpass já baixada (JSON) em vez de consultar a internet.',
        )
        parser.add_argument(
            '--gravar-semente',
            action='store_true',
            help='Também grava a lista em principal/dados/servicos_saude.json (cópia versionada).',
        )

    def handle(self, *args, **options):
        if options['de_arquivo']:
            with open(options['de_arquivo'], encoding='utf-8') as arquivo:
                itens = servicos.normalizar(json.load(arquivo))
        else:
            itens = servicos.baixar_do_overpass()
        if not itens:
            raise CommandError('Nenhum servidor do Overpass respondeu. A lista guardada continua valendo.')

        dados = {'atualizado_em': servicos._agora().isoformat(), 'itens': itens}
        servicos.cache.set(servicos.CHAVE, dados, None)
        if options['gravar_semente']:
            with open(servicos.SEMENTE, 'w', encoding='utf-8') as arquivo:
                json.dump(dados, arquivo, ensure_ascii=False, indent=0, separators=(',', ':'))
                arquivo.write('\n')
        self.stdout.write(self.style.SUCCESS(f'{len(itens)} serviços de saúde guardados.'))
