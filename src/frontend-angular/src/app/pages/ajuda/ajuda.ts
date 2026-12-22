import { Component, computed, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';

import { AuthService } from '../../core/auth.service';
import { GuiaService } from '../../core/guia.service';
import { CenaAjuda, IlustracaoAjudaComponent } from './ilustracao-ajuda';

interface Pergunta {
  id: string;
  grupo: string;
  pergunta: string;
  /** Parágrafos da resposta (texto simples). */
  resposta: string[];
  cena: CenaAjuda;
  link?: { texto: string; rota: string; parametros?: { aba: 'guias' } };
}

const PERGUNTAS: Pergunta[] = [
  {
    id: 'o-que-e',
    grupo: 'Primeiros passos',
    pergunta: 'O que é o TeVejo?',
    cena: 'comunidade',
    resposta: [
      'O TeVejo é um espaço para acolher, informar e conectar pessoas que convivem com o autismo: famílias, cuidadores, educadores e pessoas com TEA.',
      'Aqui você encontra conteúdos educativos, conversa em comunidades sobre assuntos do seu interesse e participa de encontros.',
    ],
  },
  {
    id: 'sobre-nos',
    grupo: 'Primeiros passos',
    pergunta: 'Quem desenvolveu o TeVejo?',
    cena: 'comunidade',
    resposta: [
      'O TeVejo foi desenvolvido como Projeto de Desenvolvimento de Software do curso de Tecnologia em Análise e Desenvolvimento de Sistemas do IFRN, Campus Natal-Central.',
      'Em Sobre nós, abra o cartão de um integrante para ver o retrato e o curso. Você também pode escrever aos administradores pelo formulário.',
    ],
    link: { texto: 'Conhecer a equipe', rota: '/sobre-nos' },
  },
  {
    id: 'acessibilidade',
    grupo: 'Primeiros passos',
    pergunta: 'Como ajusto a acessibilidade do TeVejo?',
    cena: 'conteudo',
    resposta: [
      'Abra “Acessibilidade”. Lá você pode ajustar o contraste, o tamanho e o espaçamento do texto, reduzir as animações e usar a leitura em voz alta.',
      'Os ajustes ficam salvos neste navegador. Se quiser voltar ao visual inicial, toque em “Restaurar ajustes”.',
      'Ative o VLibras, abra o botão azul na lateral e clique no texto público que quer traduzir enquanto o avatar estiver aberto.',
    ],
    link: { texto: 'Abrir acessibilidade', rota: '/acessibilidade' },
  },
  {
    id: 'mapa-especialidades',
    grupo: 'Primeiros passos',
    pergunta: 'Como filtro os serviços de saúde no mapa?',
    cena: 'conteudo',
    resposta: [
      'Abra “Mapa de serviços” e pesquise um bairro ou use “Ver perto de mim”. Em “Filtrar serviços”, escolha um tipo de unidade, como UBS, ou uma especialidade, como Fisioterapia.',
      'O mapa e a lista mostram os serviços desta busca que correspondem ao filtro. Use “Todos os serviços” para voltar a ver também os locais sem essa informação.',
    ],
    link: { texto: 'Abrir mapa de serviços', rota: '/mapa-servicos' },
  },
  {
    id: 'mapa-entrar-contato',
    grupo: 'Primeiros passos',
    pergunta: 'Como entro em contato com uma clínica do mapa?',
    cena: 'conteudo',
    resposta: [
      'No cartão da clínica, toque em “Entrar em contato”. Escolha uma pergunta sugerida e edite o texto. Quando houver e-mail ou WhatsApp cadastrado, o TeVejo abre o canal com a mensagem pronta para você revisar e enviar.',
      'Se houver só telefone, use o texto como roteiro para a ligação. Quando o contato estiver ausente, confira o cartão e a localização. Combine com a clínica qualquer envio de documentos.',
    ],
    link: { texto: 'Abrir mapa de serviços', rota: '/mapa-servicos' },
  },
  {
    id: 'participar',
    grupo: 'Primeiros passos',
    pergunta: 'Como participo de uma comunidade?',
    cena: 'comunidade',
    resposta: [
      'Abra "Comunidades" no menu, procure pelo nome ou toque em uma categoria.',
      'Ao abrir a comunidade, toque no botão "Participar". Pronto: você já pode postar, comentar e curtir.',
      'Para sair, toque em "Participando" na página da comunidade.',
    ],
    link: { texto: 'Ver comunidades', rota: '/comunidades' },
  },
  {
    id: 'criar',
    grupo: 'Primeiros passos',
    pergunta: 'Como crio a minha própria comunidade?',
    cena: 'criar',
    resposta: [
      'No menu, toque em "Criar comunidade". Dê um nome, escreva sobre o que vocês vão conversar e escolha uma categoria.',
      'Se quiser, coloque um ícone e um banner: depois de escolher a foto, dá para arrastar e dar zoom para ajustar.',
      'Quem cria a comunidade vira moderador(a) e pode editar as informações, criar encontros e cuidar da convivência.',
    ],
    link: { texto: 'Criar comunidade', rota: '/criar-comunidade' },
  },
  {
    id: 'conteudos',
    grupo: 'Conteúdos e encontros',
    pergunta: 'Como confiro as fontes dos conteúdos?',
    cena: 'conteudo',
    resposta: [
      'Abra o artigo para consultar as fontes. O selo “Demonstração” indica que o material ainda aguarda revisão da curadoria.',
      'Se encontrar algo desatualizado ou incorreto, abra o conteúdo e toque em "Denunciar" para avisar a curadoria.',
    ],
    link: { texto: 'Ver conteúdos', rota: '/conteudo-educacional' },
  },
  {
    id: 'guias-visuais',
    grupo: 'Conteúdos e encontros',
    pergunta: 'Como uso os guias e as rotinas visuais?',
    cena: 'conteudo',
    resposta: [
      'Em Conteúdos Educacionais, abra “Guias e Rotinas Visuais”. Você pode se preparar para uma situação, organizar uma rotina ou buscar ajuda para algo que acabou de acontecer.',
      'Em “O que eu faço?”, escreva o que está acontecendo para ver o primeiro passo sugerido. Em uma rotina, marque os cartões concluídos para retomar depois.',
    ],
    link: {
      texto: 'Abrir guias e rotinas',
      rota: '/conteudo-educacional',
      parametros: { aba: 'guias' },
    },
  },
  {
    id: 'salvos',
    grupo: 'Conteúdos e encontros',
    pergunta: 'Onde encontro o que salvei?',
    cena: 'perfil',
    resposta: [
      'Entre na sua conta e toque na estrela de um guia ou em “Salvar artigo” com o artigo aberto.',
      'Em Meu perfil, abra a seção “Salvos” para encontrar seus artigos, guias e rotinas. A lista é privada.',
    ],
    link: { texto: 'Abrir meu perfil', rota: '/perfil' },
  },
  {
    id: 'encontros',
    grupo: 'Conteúdos e encontros',
    pergunta: 'Como encontro os encontros marcados?',
    cena: 'encontro',
    resposta: [
      'Toque em "Encontros" no menu para ver os próximos encontros de todas as comunidades. Use "Minhas comunidades" para ver só os seus.',
      'Toque em um encontro para ver a descrição, a data e o endereço ou link. Use “Vou participar” para confirmar ou “Não vou mais” para cancelar. Os próximos encontros confirmados ficam no seu perfil.',
    ],
    link: { texto: 'Ver encontros', rota: '/encontros' },
  },
  {
    id: 'formatar',
    grupo: 'Escrevendo e perfil',
    pergunta: 'Como deixo um texto em negrito ou grifado?',
    cena: 'editor',
    resposta: [
      'Selecione o trecho e toque no botão da barra acima do texto: B para negrito, I para itálico, U para sublinhado e o marca-texto para grifar.',
      'Também dá para criar listas e citações. O texto já aparece formatado enquanto você escreve.',
    ],
  },
  {
    id: 'foto',
    grupo: 'Escrevendo e perfil',
    pergunta: 'Como troco minha foto de perfil?',
    cena: 'perfil',
    resposta: [
      'Abra "Meu perfil" (no menu ou na sua foto no topo da tela) e toque em "Editar perfil".',
      'Toque na câmera, escolha a foto, ajuste o recorte arrastando e com o zoom e salve.',
    ],
    link: { texto: 'Abrir meu perfil', rota: '/perfil' },
  },
  {
    id: 'dados',
    grupo: 'Segurança e convivência',
    pergunta: 'Meus dados estão seguros?',
    cena: 'privacidade',
    resposta: [
      'Seus dados de perfil são usados só para o funcionamento da plataforma, conforme o termo de consentimento que você aceitou ao entrar.',
      'Seu e-mail não aparece para outras pessoas: nas comunidades aparecem apenas seu nome e sua foto.',
    ],
  },
  {
    id: 'ofensivo',
    grupo: 'Segurança e convivência',
    pergunta: 'Vi algo ofensivo. O que faço?',
    cena: 'denuncia',
    resposta: [
      'Toque na bandeirinha ao lado da postagem ou do comentário e escolha o motivo. A denúncia vai para a moderação da comunidade.',
      'Quem denunciou não é identificado para o autor da publicação.',
    ],
  },
  {
    id: 'restricao',
    grupo: 'Segurança e convivência',
    pergunta: 'O que acontece se eu for restrito(a) ou banido(a)?',
    cena: 'denuncia',
    resposta: [
      'Na restrição, você continua vendo a comunidade, mas não pode postar nem comentar até a data informada.',
      'No banimento, você sai da comunidade e não pode entrar de novo. Em ambos os casos, a moderação registra o motivo.',
    ],
  },
];

/** CDU027 - Consultar ajuda e perguntas frequentes. */
@Component({
  selector: 'app-ajuda',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink, IlustracaoAjudaComponent],
  templateUrl: './ajuda.html',
})
export class AjudaComponent {
  private auth = inject(AuthService);
  readonly guia = inject(GuiaService);

  readonly busca = signal('');
  readonly aberta = signal<string | null>(PERGUNTAS[0].id);

  readonly grupos = computed(() => {
    const termo = this.normalizar(this.busca());
    const filtradas = PERGUNTAS.filter(
      (p) => !termo || this.normalizar([p.pergunta, ...p.resposta].join(' ')).includes(termo),
    );
    const mapa = new Map<string, Pergunta[]>();
    for (const p of filtradas) mapa.set(p.grupo, [...(mapa.get(p.grupo) ?? []), p]);
    return [...mapa.entries()].map(([nome, perguntas]) => ({ nome, perguntas }));
  });

  readonly logado = computed(() => !!this.auth.token());

  alternar(id: string): void {
    this.aberta.update((atual) => (atual === id ? null : id));
  }

  /** Busca sem diferenciar acentos e maiúsculas ("duvida" acha "dúvida"). */
  private normalizar(texto: string): string {
    return texto.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();
  }
}
