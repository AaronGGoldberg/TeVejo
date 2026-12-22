"""Biblioteca de ilustrações dos cartões dos Guias e Rotinas Visuais.

Cada chave corresponde a `src/frontend-angular/public/assets/guias/<chave>.svg`.
A mesma lista (com o texto alternativo) está em
`src/frontend-angular/src/app/shared/guias/ilustracoes.ts`. Ao mudar uma, mude a outra.
"""

ILUSTRACOES = [
    # Lugares e situações
    'onibus',
    'ponto-onibus',
    'consultorio',
    'sala-espera',
    'festa',
    'escola-nova',
    # Rotina
    'mochila',
    'porta-casa',
    'quarto-noite',
    'escovar-dentes',
    'trocar-roupa',
    'lanche',
    'relogio-rotina',
    # Apoio e segurança
    'fone-abafador',
    'cantinho-calmo',
    'cartao-pausa',
    'pedir-ajuda',
    'sentar-segurar',
    'respirar-esperar',
    'mudanca-plano',
    'olhares',
    'ligar-ajuda',
    # Guias e rotinas adicionais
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
]

ILUSTRACAO_CHOICES = [(chave, chave) for chave in ILUSTRACOES]
