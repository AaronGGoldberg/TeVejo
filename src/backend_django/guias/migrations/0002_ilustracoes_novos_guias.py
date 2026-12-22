from django.db import migrations, models


# Atualiza os cartões de demonstração já existentes, mantendo os IDs usados no progresso.
TROCAS = (
    ("Conhecer uma escola nova", "Veja a entrada", "escola-nova", "entrada-escolar"),
    ("Conhecer uma escola nova", "Faça um mapa curto", "pedir-ajuda", "mapa-da-escola"),
    ("Conhecer uma escola nova", "Combine o que fazer se mudar", "mudanca-plano", "nova-sala"),
    ("Ir a uma festa", "Confira o convite", "festa", "convite-festa"),
    ("Ir a uma festa", "Combine uma pausa", "cartao-pausa", "pausa-na-festa"),
    ("Ir a uma festa", "Escolha como participar", "olhares", "cumprimento-festa"),
    ("Esperar para ser atendido", "Descubra como chamam", "sala-espera", "painel-atendimento"),
    ("Esperar para ser atendido", "Escolha o que levar", "mochila", "passatempo-espera"),
    ("Esperar para ser atendido", "Combine um plano para atrasos", "relogio-rotina", "horario-alternativo"),
    ("Preparar o lanche", "Escolha o lanche", "lanche", "escolher-lanche"),
    ("Preparar o lanche", "Separe a bebida", "mochila", "garrafa-do-lanche"),
    ("Preparar o lanche", "Deixe um lembrete", "cartao-pausa", "lembrete-lancheira"),
    ("Organizar a saída de casa", "Confira o compromisso", "porta-casa", "conferir-compromisso"),
    ("Organizar a saída de casa", "Separe os itens", "mochila", "itens-da-saida"),
    ("Organizar a saída de casa", "Faça a última conferência", "relogio-rotina", "conferencia-na-porta"),
    ("Separar a roupa do dia", "Escolha peças confortáveis", "trocar-roupa", "roupa-confortavel"),
    ("Separar a roupa do dia", "Deixe a sequência visível", "relogio-rotina", "ordem-das-roupas"),
    ("Separar a roupa do dia", "Deixe uma alternativa", "mudanca-plano", "roupa-reserva"),
    ("O combinado mudou de repente", "Por onde começar", "mudanca-plano", "agenda-alterada"),
    ("O combinado mudou de repente", "Mostre o que continua", "relogio-rotina", "plano-continua"),
    ("O combinado mudou de repente", "Aceite uma pausa", "cartao-pausa", "tempo-para-decidir"),
    ("As pessoas ficaram olhando", "Por onde começar", "olhares", "conversa-reservada"),
    ("As pessoas ficaram olhando", "Dê espaço", "cantinho-calmo", "espaco-ao-redor"),
    ("As pessoas ficaram olhando", "Siga a preferência dela", "porta-casa", "escolher-ficar-ou-sair"),
    ("A luz do lugar ficou incômoda", "Por onde começar", "cantinho-calmo", "ajuste-de-luz"),
    ("A luz do lugar ficou incômoda", "Reduza o brilho quando possível", "cartao-pausa", "baixar-o-brilho"),
    ("A luz do lugar ficou incômoda", "Combine o retorno", "respirar-esperar", "voltar-ou-esperar"),
    ("Várias pessoas começaram a falar ao mesmo tempo", "Por onde começar", "respirar-esperar", "uma-voz-por-vez"),
    ("Várias pessoas começaram a falar ao mesmo tempo", "Ofereça outro formato", "pedir-ajuda", "resposta-por-escrito"),
    ("Várias pessoas começaram a falar ao mesmo tempo", "Respeite a pausa", "cartao-pausa", "pausa-na-conversa"),
)

CHAVES = (
    'onibus',
    'ponto-onibus',
    'consultorio',
    'sala-espera',
    'festa',
    'escola-nova',
    'mochila',
    'porta-casa',
    'quarto-noite',
    'escovar-dentes',
    'trocar-roupa',
    'lanche',
    'relogio-rotina',
    'fone-abafador',
    'cantinho-calmo',
    'cartao-pausa',
    'pedir-ajuda',
    'sentar-segurar',
    'respirar-esperar',
    'mudanca-plano',
    'olhares',
    'ligar-ajuda',
    'entrada-escolar',
    'mapa-da-escola',
    'nova-sala',
    'convite-festa',
    'pausa-na-festa',
    'cumprimento-festa',
    'painel-atendimento',
    'passatempo-espera',
    'horario-alternativo',
    'escolher-lanche',
    'garrafa-do-lanche',
    'lembrete-lancheira',
    'conferir-compromisso',
    'itens-da-saida',
    'conferencia-na-porta',
    'roupa-confortavel',
    'ordem-das-roupas',
    'roupa-reserva',
    'agenda-alterada',
    'plano-continua',
    'tempo-para-decidir',
    'conversa-reservada',
    'espaco-ao-redor',
    'escolher-ficar-ou-sair',
    'ajuste-de-luz',
    'baixar-o-brilho',
    'voltar-ou-esperar',
    'uma-voz-por-vez',
    'resposta-por-escrito',
    'pausa-na-conversa',
)


def atualizar_cartoes(apps, schema_editor, *, reverter=False):
    passos = apps.get_model('guias', 'PassoGuia').objects.using(schema_editor.connection.alias)
    for guia, titulo, anterior, nova in TROCAS:
        origem, destino = (nova, anterior) if reverter else (anterior, nova)
        passos.filter(
            guia__titulo=guia,
            guia__curador__username='rafael.tavares',
            titulo=titulo,
            ilustracao=origem,
        ).update(ilustracao=destino)


def reverter_cartoes(apps, schema_editor):
    atualizar_cartoes(apps, schema_editor, reverter=True)


class Migration(migrations.Migration):
    dependencies = [('guias', '0001_initial')]

    operations = [
        migrations.AlterField(
            model_name='passoguia',
            name='ilustracao',
            field=models.CharField(choices=[(chave, chave) for chave in CHAVES], max_length=40),
        ),
        migrations.RunPython(atualizar_cartoes, reverter_cartoes),
    ]
