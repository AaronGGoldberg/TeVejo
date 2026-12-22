/**
 * Biblioteca de ilustrações dos cartões dos Guias e Rotinas Visuais.
 *
 * Cada chave é um arquivo em `public/assets/guias/<chave>.svg`. A mesma lista de
 * chaves está em `src/backend_django/guias/ilustracoes.py` — ao mudar uma, mude a outra.
 * O texto alternativo fica aqui (e não no SVG) para o leitor de tela ler junto do cartão.
 */
export interface Ilustracao {
  chave: string;
  nome: string;
  grupo: 'Lugares e situações' | 'Rotina' | 'Apoio e segurança';
  alt: string;
}

export const ILUSTRACOES: readonly Ilustracao[] = [
  {
    chave: 'onibus',
    nome: 'Ônibus',
    grupo: 'Lugares e situações',
    alt: 'Interior de um ônibus com bancos e barras de apoio.',
  },
  {
    chave: 'ponto-onibus',
    nome: 'Ponto de ônibus',
    grupo: 'Lugares e situações',
    alt: 'Pessoa esperando no ponto de ônibus.',
  },
  {
    chave: 'consultorio',
    nome: 'Consultório',
    grupo: 'Lugares e situações',
    alt: 'Consultório com profissional de saúde e paciente sentados.',
  },
  {
    chave: 'sala-espera',
    nome: 'Sala de espera',
    grupo: 'Lugares e situações',
    alt: 'Sala de espera com cadeiras e um relógio na parede.',
  },
  {
    chave: 'festa',
    nome: 'Festa',
    grupo: 'Lugares e situações',
    alt: 'Festa com bolo, balões e algumas pessoas.',
  },
  {
    chave: 'escola-nova',
    nome: 'Escola nova',
    grupo: 'Lugares e situações',
    alt: 'Fachada de uma escola com a porta aberta.',
  },
  {
    chave: 'mochila',
    nome: 'Mochila',
    grupo: 'Rotina',
    alt: 'Mochila aberta com caderno, estojo e garrafa de água.',
  },
  {
    chave: 'porta-casa',
    nome: 'Sair de casa',
    grupo: 'Rotina',
    alt: 'Porta de casa com chave e sapatos ao lado.',
  },
  {
    chave: 'quarto-noite',
    nome: 'Quarto à noite',
    grupo: 'Rotina',
    alt: 'Quarto com cama arrumada e luz baixa.',
  },
  {
    chave: 'escovar-dentes',
    nome: 'Escovar os dentes',
    grupo: 'Rotina',
    alt: 'Escova e pasta de dente na pia do banheiro.',
  },
  {
    chave: 'trocar-roupa',
    nome: 'Trocar de roupa',
    grupo: 'Rotina',
    alt: 'Roupas dobradas sobre a cama.',
  },
  { chave: 'lanche', nome: 'Lanche', grupo: 'Rotina', alt: 'Lancheira com fruta e sanduíche.' },
  {
    chave: 'relogio-rotina',
    nome: 'Relógio da rotina',
    grupo: 'Rotina',
    alt: 'Relógio ao lado de um quadro com a sequência do dia.',
  },
  {
    chave: 'fone-abafador',
    nome: 'Fone abafador',
    grupo: 'Apoio e segurança',
    alt: 'Fone de abafar ruídos.',
  },
  {
    chave: 'cantinho-calmo',
    nome: 'Cantinho calmo',
    grupo: 'Apoio e segurança',
    alt: 'Canto tranquilo com almofada e luz suave.',
  },
  {
    chave: 'cartao-pausa',
    nome: 'Cartão de pausa',
    grupo: 'Apoio e segurança',
    alt: 'Mão mostrando um cartão para pedir pausa.',
  },
  {
    chave: 'pedir-ajuda',
    nome: 'Pedir ajuda',
    grupo: 'Apoio e segurança',
    alt: 'Pessoa levantando a mão para pedir ajuda.',
  },
  {
    chave: 'sentar-segurar',
    nome: 'Sentar e segurar',
    grupo: 'Apoio e segurança',
    alt: 'Pessoa sentada segurando firme a barra de apoio.',
  },
  {
    chave: 'respirar-esperar',
    nome: 'Respirar e esperar',
    grupo: 'Apoio e segurança',
    alt: 'Pessoa respirando com calma enquanto espera.',
  },
  {
    chave: 'mudanca-plano',
    nome: 'Mudança de plano',
    grupo: 'Apoio e segurança',
    alt: 'Agenda com uma atividade trocada por outra.',
  },
  {
    chave: 'olhares',
    nome: 'Pessoas ao redor',
    grupo: 'Apoio e segurança',
    alt: 'Adulto acolhendo uma criança com calma enquanto outras pessoas olham.',
  },
  {
    chave: 'ligar-ajuda',
    nome: 'Ligar para buscar ajuda',
    grupo: 'Apoio e segurança',
    alt: 'Telefone fazendo uma ligação para pedir ajuda.',
  },
  {
    chave: 'entrada-escolar',
    nome: 'Visitar a entrada',
    grupo: 'Lugares e situações',
    alt: 'Entrada da escola com portão aberto, caminho e mochila.',
  },
  {
    chave: 'mapa-da-escola',
    nome: 'Mapa da escola',
    grupo: 'Lugares e situações',
    alt: 'Mapa com percurso pontilhado, três salas e um marcador.',
  },
  {
    chave: 'nova-sala',
    nome: 'Mudança de sala',
    grupo: 'Lugares e situações',
    alt: 'Duas portas de cores diferentes com uma seta entre elas.',
  },
  {
    chave: 'convite-festa',
    nome: 'Convite da festa',
    grupo: 'Lugares e situações',
    alt: 'Convite sobre um envelope ao lado de balões coloridos.',
  },
  {
    chave: 'pausa-na-festa',
    nome: 'Pausa na festa',
    grupo: 'Lugares e situações',
    alt: 'Cartão com símbolo de pausa ao lado de um banco e balões.',
  },
  {
    chave: 'cumprimento-festa',
    nome: 'Escolher como participar',
    grupo: 'Lugares e situações',
    alt: 'Duas pessoas se cumprimentam com um aceno ao lado de bandeirinhas.',
  },
  {
    chave: 'painel-atendimento',
    nome: 'Chamada no painel',
    grupo: 'Lugares e situações',
    alt: 'Painel luminoso e cadeira de espera com ficha de atendimento.',
  },
  {
    chave: 'passatempo-espera',
    nome: 'Passatempo para esperar',
    grupo: 'Lugares e situações',
    alt: 'Livro aberto e lápis de cor para usar durante a espera.',
  },
  {
    chave: 'horario-alternativo',
    nome: 'Combinar outro horário',
    grupo: 'Lugares e situações',
    alt: 'Relógio ao lado de uma ficha de atendimento com uma seta de retorno.',
  },
  {
    chave: 'escolher-lanche',
    nome: 'Escolher o lanche',
    grupo: 'Rotina',
    alt: 'Lancheira aberta com maçã e sanduíche.',
  },
  {
    chave: 'garrafa-do-lanche',
    nome: 'Separar a bebida',
    grupo: 'Rotina',
    alt: 'Garrafa reutilizável ao lado de um copo de água.',
  },
  {
    chave: 'lembrete-lancheira',
    nome: 'Lembrar de pegar o lanche',
    grupo: 'Rotina',
    alt: 'Lancheira fechada e quadro com itens marcados.',
  },
  {
    chave: 'conferir-compromisso',
    nome: 'Conferir o compromisso',
    grupo: 'Rotina',
    alt: 'Calendário ao lado de um mapa com marcador de destino.',
  },
  {
    chave: 'itens-da-saida',
    nome: 'Separar chaves e documentos',
    grupo: 'Rotina',
    alt: 'Chave e cartão ao lado de uma bolsa aberta.',
  },
  {
    chave: 'conferencia-na-porta',
    nome: 'Última conferência',
    grupo: 'Rotina',
    alt: 'Quadro com itens marcados ao lado da porta de saída.',
  },
  {
    chave: 'roupa-confortavel',
    nome: 'Escolher roupa confortável',
    grupo: 'Rotina',
    alt: 'Camiseta de tecido macio e etiqueta ao lado de uma janela ensolarada.',
  },
  {
    chave: 'ordem-das-roupas',
    nome: 'Organizar a sequência',
    grupo: 'Rotina',
    alt: 'Três cartões com camiseta, calça e sapato em sequência.',
  },
  {
    chave: 'roupa-reserva',
    nome: 'Separar uma peça alternativa',
    grupo: 'Rotina',
    alt: 'Duas camisetas em cabides de cores diferentes.',
  },
  {
    chave: 'agenda-alterada',
    nome: 'Mostrar o que mudou',
    grupo: 'Apoio e segurança',
    alt: 'Quadro de agenda com um cartão destacado e uma seta de troca.',
  },
  {
    chave: 'plano-continua',
    nome: 'Mostrar o que continua',
    grupo: 'Apoio e segurança',
    alt: 'Quadro de tarefas com itens marcados e duas opções ao lado.',
  },
  {
    chave: 'tempo-para-decidir',
    nome: 'Dar tempo para decidir',
    grupo: 'Apoio e segurança',
    alt: 'Ampulheta e cartão de pausa em uma mesa.',
  },
  {
    chave: 'conversa-reservada',
    nome: 'Falar em voz baixa',
    grupo: 'Apoio e segurança',
    alt: 'Duas pessoas lado a lado com um pequeno balão de conversa.',
  },
  {
    chave: 'espaco-ao-redor',
    nome: 'Dar espaço',
    grupo: 'Apoio e segurança',
    alt: 'Duas pessoas com espaço entre elas, indicado por setas.',
  },
  {
    chave: 'escolher-ficar-ou-sair',
    nome: 'Escolher se quer ficar ou sair',
    grupo: 'Apoio e segurança',
    alt: 'Banco e porta com indicações de dois caminhos.',
  },
  {
    chave: 'ajuste-de-luz',
    nome: 'Escolher como ajustar a luz',
    grupo: 'Apoio e segurança',
    alt: 'Abajur aceso e controle de intensidade.',
  },
  {
    chave: 'baixar-o-brilho',
    nome: 'Reduzir o brilho',
    grupo: 'Apoio e segurança',
    alt: 'Iluminação suave de abajur, janela com cortina e interruptor.',
  },
  {
    chave: 'voltar-ou-esperar',
    nome: 'Combinar se deseja voltar',
    grupo: 'Apoio e segurança',
    alt: 'Relógio, banco e seta de retorno.',
  },
  {
    chave: 'uma-voz-por-vez',
    nome: 'Uma pessoa fala por vez',
    grupo: 'Apoio e segurança',
    alt: 'Duas pessoas, com um balão de fala sobre a primeira.',
  },
  {
    chave: 'resposta-por-escrito',
    nome: 'Oferecer um jeito de responder',
    grupo: 'Apoio e segurança',
    alt: 'Pessoa ao lado de um caderno aberto e um lápis.',
  },
  {
    chave: 'pausa-na-conversa',
    nome: 'Pausar uma conversa',
    grupo: 'Apoio e segurança',
    alt: 'Dois assentos e um cartão com sinal de pausa entre eles.',
  },
];

const POR_CHAVE = new Map(ILUSTRACOES.map((i) => [i.chave, i]));

export function ilustracao(chave: string): Ilustracao | undefined {
  return POR_CHAVE.get(chave);
}

export function caminhoDaIlustracao(chave: string): string {
  return `assets/guias/${chave}.svg`;
}

const CAPAS_DEMONSTRACAO = new Map([
  ['Andar de ônibus', 'onibus'],
  ['Ir a uma consulta', 'consultorio'],
  ['Arrumar a mochila', 'mochila'],
  ['Rotina da noite', 'quarto-noite'],
  ['Começou a pular no ônibus andando', 'sentar-segurar'],
  ['Muito incomodado(a) com o barulho', 'fone-abafador'],
]);

export function capaDoGuia(titulo: string, primeiraIlustracao?: string): string {
  return caminhoDaIlustracao(
    CAPAS_DEMONSTRACAO.get(titulo) || primeiraIlustracao || 'relogio-rotina',
  );
}
