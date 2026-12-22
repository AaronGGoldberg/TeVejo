import { HttpClient } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';

import { environment } from '../../environments/environment';
import { AuthService, PerfilUsuario } from './auth.service';
import { ComunidadeService } from '../services/comunidade.service';

/**
 * Um passo do guia condutor (CDU026).
 *
 * `alvo` é o valor do atributo `data-guia` do elemento destacado; sem alvo o
 * balão aparece no centro da tela. `rota` é aberta antes de mostrar o passo.
 */
export interface PassoGuia {
  id: string;
  etapa: string;
  titulo: string;
  texto: string;
  alvo?: string;
  rota?: string;
  /** O alvo fica no menu lateral (no celular o menu é aberto sozinho). */
  noMenu?: boolean;
  /** Só aparece para quem tem esse papel. */
  papel?: 'visitante' | 'autenticado' | 'convivente' | 'curador' | 'moderador' | 'admin';
}

const PASSOS: PassoGuia[] = [
  {
    id: 'boas-vindas',
    etapa: 'Comece por aqui',
    titulo: 'Oi! Eu sou o Gui 👋',
    texto:
      'Vou te mostrar onde ficam os recursos do TeVejo. Use Próximo e Voltar no seu ritmo. Para sair, toque em Pular guia ou pressione Esc. Você pode recomeçar pelo botão de ajuda.',
  },
  {
    id: 'inicio',
    etapa: 'Comece por aqui',
    titulo: 'Oriente-se pelo menu',
    texto:
      'Volte ao Início pela marca TeVejo ou pelo menu. No celular, use o botão de três linhas para abrir a navegação. A página inicial tem atalhos para comunidades, conteúdos e encontros.',
  },
  {
    id: 'acesso',
    etapa: 'Comece por aqui',
    alvo: 'acesso-conta',
    papel: 'visitante',
    titulo: 'Entre ou crie sua conta',
    texto:
      'Use Entrar se já tem conta ou Criar conta para se cadastrar. Leia e responda ao Termo de Consentimento. A conta permite interagir nos grupos, salvar materiais, confirmar presença e usar o mapa.',
  },
  {
    id: 'discussoes',
    etapa: 'Comunidades',
    alvo: 'menu-discussoes',
    titulo: 'Discussões públicas',
    texto:
      'Veja as publicações recentes e use o botão de atualizar para buscar novas conversas. Toque em uma publicação para abrir a comunidade onde ela foi postada.',
    noMenu: true,
  },
  {
    id: 'busca-comunidades',
    etapa: 'Comunidades',
    rota: '/comunidades',
    alvo: 'busca-comunidades',
    titulo: 'Encontre uma comunidade',
    texto:
      'Pesquise pelo nome ou escolha uma categoria. Abra um grupo para conhecer a proposta. Com uma conta de convivente, toque em Participar para entrar no grupo ou use a opção de sair se mudar de ideia.',
  },
  {
    id: 'conversas',
    etapa: 'Comunidades',
    rota: '/discussoes',
    alvo: 'conversas-recentes',
    titulo: 'Interaja com as publicações',
    texto:
      'Dentro da comunidade, expanda a publicação para ler o texto completo. Com acesso às ações do grupo, você pode curtir, comentar, responder a comentários e curtir respostas.',
  },
  {
    id: 'convivencia',
    etapa: 'Comunidades',
    rota: '/discussoes',
    alvo: 'conversas-recentes',
    titulo: 'Veja perfis e denuncie quando precisar',
    texto:
      'Toque no nome ou na foto do autor, quando houver link, para ver seu perfil público. Use Mais opções na postagem ou a ação junto ao comentário para denunciar e indicar o motivo.',
  },
  {
    id: 'minhas-comunidades',
    etapa: 'Comunidades',
    alvo: 'minhas-comunidades',
    papel: 'convivente',
    titulo: 'Volte aos seus grupos e publique',
    texto:
      'Depois de entrar em um grupo, ele aparece em Minhas comunidades. Abra o grupo para rever suas regras, encontrar a moderação e usar Nova postagem quando a opção estiver disponível.',
    noMenu: true,
  },
  {
    id: 'conteudos',
    etapa: 'Conteúdos educacionais',
    rota: '/conteudo-educacional',
    alvo: 'aba-artigos',
    titulo: 'Encontre artigos e consulte as fontes',
    texto:
      'Na aba Artigos, pesquise por palavras ou filtre por tema. Abra um artigo para ler e consultar as referências. O aviso de demonstração indica que o material aguarda curadoria.',
  },
  {
    id: 'salvar-artigos',
    etapa: 'Conteúdos educacionais',
    rota: '/conteudo-educacional',
    alvo: 'aba-artigos',
    papel: 'autenticado',
    titulo: 'Salve artigos para depois',
    texto:
      'Abra o artigo e use Salvar artigo. Volte a Seus artigos salvos para encontrar o material com a capa ao lado. Você pode retirar o artigo dos salvos pelo próprio conteúdo.',
  },
  {
    id: 'denunciar-artigo',
    etapa: 'Conteúdos educacionais',
    rota: '/conteudo-educacional',
    alvo: 'aba-artigos',
    papel: 'autenticado',
    titulo: 'Avise a curadoria sobre um problema',
    texto:
      'Use Denunciar no artigo aberto quando encontrar algo incorreto ou inadequado. Escolha o motivo e, se ajudar, descreva o que encontrou antes de enviar.',
  },
  {
    id: 'guias-visuais',
    etapa: 'Conteúdos educacionais',
    rota: '/conteudo-educacional?aba=guias',
    alvo: 'aba-guias',
    titulo: 'Escolha um caminho visual',
    texto:
      'Em Guias e Rotinas Visuais, você encontra três caminhos: preparar-se para uma situação, construir uma rotina e lidar com algo que acabou de acontecer.',
  },
  {
    id: 'situacao-agora',
    etapa: 'Conteúdos educacionais',
    rota: '/conteudo-educacional?aba=guias',
    alvo: 'guias-aconteceu',
    titulo: 'Busque ajuda para uma situação',
    texto:
      'Em O que eu faço?, descreva a situação com suas palavras ou use um dos exemplos. Quando encontra um resultado, a busca mostra o primeiro cartão e permite abrir o guia completo.',
  },
  {
    id: 'caminhos-visuais',
    etapa: 'Conteúdos educacionais',
    rota: '/conteudo-educacional?aba=guias',
    alvo: 'guias-caminhos',
    titulo: 'Siga os cartões no seu ritmo',
    texto:
      'Filtre por um caminho e abra um guia para ver os cartões juntos ou um de cada vez. Nas rotinas, marque as etapas concluídas e escolha entre continuar de onde parou ou recomeçar.',
  },
  {
    id: 'favoritar-guias',
    etapa: 'Conteúdos educacionais',
    rota: '/conteudo-educacional?aba=guias',
    alvo: 'aba-guias',
    papel: 'autenticado',
    titulo: 'Favorite guias e rotinas',
    texto:
      'Toque na estrela de um guia ou rotina para encontrá-lo em Seus favoritos. Toque novamente quando quiser removê-lo. Seus favoritos também aparecem na seção privada Salvos do perfil.',
  },
  {
    id: 'filtrar-encontros',
    etapa: 'Encontros',
    rota: '/encontros',
    alvo: 'encontros-filtros',
    papel: 'autenticado',
    titulo: 'Veja os encontros dos seus grupos',
    texto:
      'Escolha Todos para descobrir atividades ou Minhas comunidades para ver só os encontros dos grupos de que você participa. Toque em um cartão para abrir os detalhes.',
  },
  {
    id: 'encontros',
    etapa: 'Encontros',
    rota: '/encontros',
    alvo: 'encontros-titulo',
    papel: 'autenticado',
    titulo: 'Encontre uma atividade e confirme presença',
    texto:
      'Abra um encontro para ver data, local ou link e as orientações. Toque em Vou participar para confirmar. A lista identifica os encontros que você marcou. Use Não vou mais para cancelar.',
  },
  {
    id: 'mapa-servicos',
    etapa: 'Mapa de serviços',
    rota: '/mapa-servicos',
    alvo: 'mapa-busca',
    papel: 'autenticado',
    titulo: 'Encontre serviços de saúde',
    texto:
      'Pesquise um bairro ou endereço. Se preferir, use Ver perto de mim e autorize a localização no navegador para encontrar serviços próximos.',
  },
  {
    id: 'mapa-filtros',
    etapa: 'Mapa de serviços',
    rota: '/mapa-servicos',
    alvo: 'mapa-filtro',
    papel: 'autenticado',
    titulo: 'Filtre os resultados e localize uma unidade',
    texto:
      'Escolha um tipo de unidade ou especialidade, como UBS, UPA, hospital ou farmácia e drogaria. Use os marcadores ou a lista de serviços. No cartão, toque em Ver no mapa para localizar a unidade.',
  },
  {
    id: 'mapa-contato',
    etapa: 'Mapa de serviços',
    rota: '/mapa-servicos',
    alvo: 'mapa-resultados',
    papel: 'autenticado',
    titulo: 'Fale diretamente com o serviço',
    texto:
      'Em Entrar em contato, veja os canais que a unidade disponibiliza, como telefone, e-mail ou WhatsApp. Use as sugestões de texto para preparar o primeiro contato. Revise a mensagem antes de abrir o canal escolhido. Se a unidade tiver página própria, use Site para visitá-la.',
  },
  {
    id: 'perfil',
    etapa: 'Seu perfil',
    rota: '/perfil',
    alvo: 'perfil-titulo',
    papel: 'autenticado',
    titulo: 'Personalize seu perfil',
    texto:
      'Abra Meu perfil para editar os dados disponíveis, trocar a foto e escrever sua biografia. Sua atividade também pode aparecer no seu perfil público. Use o botão de saída para encerrar a sessão.',
  },
  {
    id: 'perfil-salvos',
    etapa: 'Seu perfil',
    rota: '/perfil',
    alvo: 'perfil-salvos',
    papel: 'autenticado',
    titulo: 'Reencontre o que salvou',
    texto: 'Em Salvos, abra artigos, guias e rotinas marcados por você. Essa lista é privada.',
  },
  {
    id: 'perfil-encontros',
    etapa: 'Seu perfil',
    rota: '/perfil',
    alvo: 'perfil-encontros',
    papel: 'autenticado',
    titulo: 'Lembre-se dos próximos encontros',
    texto:
      'No seu perfil, os encontros confirmados aparecem até a data do evento ou até você desmarcar a presença. Abra o encontro por aqui para rever as informações. Essa lista é privada.',
  },
  {
    id: 'conta',
    etapa: 'Seu perfil',
    rota: '/perfil',
    alvo: 'perfil-conta',
    papel: 'autenticado',
    titulo: 'Gerencie sua conta',
    texto:
      'No fim do perfil, a Zona de perigo reúne as ações de exclusão da conta. Antes de confirmar, você pode escolher entre apagar suas postagens e comentários ou mantê-los anonimamente.',
  },
  {
    id: 'criar-nome',
    etapa: 'Criação e gestão',
    rota: '/criar-comunidade',
    alvo: 'cc-nome',
    papel: 'convivente',
    titulo: 'Crie uma comunidade',
    texto:
      'Se não encontrou um grupo sobre o seu assunto, escolha Criar comunidade. Comece com um nome fácil de reconhecer e descreva o que as pessoas poderão conversar ali.',
  },
  {
    id: 'criar-categoria',
    etapa: 'Criação e gestão',
    rota: '/criar-comunidade',
    alvo: 'cc-categoria',
    papel: 'convivente',
    titulo: 'Escolha a categoria',
    texto:
      'Escolha a categoria que mais combina com o tema. Ela ajuda quem usa os filtros a encontrar o grupo.',
  },
  {
    id: 'criar-imagens',
    etapa: 'Criação e gestão',
    rota: '/criar-comunidade',
    alvo: 'cc-imagens',
    papel: 'convivente',
    titulo: 'Escolha o ícone e o banner',
    texto:
      'Adicione as imagens que vão identificar o grupo. Use o recorte para mover a foto e ajustar o enquadramento antes de salvar.',
  },
  {
    id: 'criar-confirmar',
    etapa: 'Criação e gestão',
    rota: '/criar-comunidade',
    alvo: 'cc-criar',
    papel: 'convivente',
    titulo: 'Revise e conclua a criação',
    texto:
      'Confira as informações antes de tocar em Criar comunidade. Quem cria o grupo se torna moderador e pode editar seus dados, criar encontros e gerenciar a participação.',
  },
  {
    id: 'moderacao-comunidades',
    etapa: 'Criação e gestão',
    rota: '/moderacao',
    papel: 'moderador',
    titulo: 'Cuide das comunidades que você modera',
    texto:
      'Abra Moderação em Minhas comunidades e escolha um grupo. A tela separa o acompanhamento de denúncias e a gestão de conviventes. As ações disponíveis dependem da sua permissão no grupo.',
  },
  {
    id: 'gerenciar-grupo',
    etapa: 'Criação e gestão',
    rota: '/moderacao',
    papel: 'moderador',
    titulo: 'Edite o grupo e organize encontros',
    texto:
      'Na sua comunidade, abra Editar para atualizar os dados do grupo. Na seção Encontros, use a opção de criar uma atividade para informar data, local e detalhes. As opções aparecem conforme suas permissões.',
  },
  {
    id: 'publicar-conteudo',
    etapa: 'Criação e gestão',
    rota: '/conteudo-educacional',
    alvo: 'publicar-conteudo',
    papel: 'curador',
    titulo: 'Publique e atualize artigos',
    texto:
      'Curadores podem escrever artigos, indicar fontes e adicionar uma capa com descrição alternativa. Abra um artigo seu para editar o material ou trocar a capa.',
  },
  {
    id: 'curadoria-guias',
    etapa: 'Criação e gestão',
    rota: '/conteudo-educacional?aba=guias',
    alvo: 'criar-guia-visual',
    papel: 'curador',
    titulo: 'Crie e revise materiais visuais',
    texto:
      'Escolha o caminho e monte a ordem dos cartões. Em Fontes e revisão, indique as referências e registre as revisões. Você pode trabalhar em um rascunho antes de publicar.',
  },
  {
    id: 'administracao',
    etapa: 'Criação e gestão',
    rota: '/pessoas',
    papel: 'admin',
    titulo: 'Gerencie contas em Pessoas',
    texto:
      'A área Pessoas reúne a consulta de perfis e as ações de administração de contas. Abra um registro para ver os dados e as opções de sanção disponíveis ao seu perfil.',
  },
  {
    id: 'tema',
    etapa: 'Acessibilidade',
    alvo: 'tema',
    titulo: 'Troque entre os temas claro e escuro',
    texto:
      'No topo da página, use o botão de sol ou lua para escolher o tema que deixa a leitura mais confortável para você.',
  },
  {
    id: 'acessibilidade',
    etapa: 'Acessibilidade',
    rota: '/acessibilidade',
    alvo: 'titulo-ajustes',
    titulo: 'Ajuste a leitura e a navegação',
    texto:
      'Escolha um tamanho entre 80% e 130%. Experimente alto contraste, mais espaçamento, links destacados ou menos animações. Use Restaurar ajustes para voltar ao padrão.',
  },
  {
    id: 'leitura',
    etapa: 'Acessibilidade',
    rota: '/acessibilidade',
    alvo: 'titulo-leitura',
    titulo: 'Ouça o conteúdo',
    texto:
      'Ative a leitura em voz alta e experimente os controles na própria tela. A leitura pode ser pausada ou interrompida a qualquer momento.',
  },
  {
    id: 'vlibras',
    etapa: 'Acessibilidade',
    rota: '/acessibilidade',
    alvo: 'vlibras-ajuda',
    titulo: 'Traduza para Libras com o avatar',
    texto:
      'Ative o VLibras, abra o botão azul na lateral e selecione um trecho de texto público enquanto o avatar estiver aberto.',
  },
  {
    id: 'sobre-nos',
    etapa: 'Conheça o TeVejo',
    rota: '/sobre-nos',
    alvo: 'sobre-nos-titulo',
    titulo: 'Conheça a história e escreva para a equipe',
    texto:
      'Em Sobre nós, conheça a origem do TeVejo, sua missão, visão e valores. Na seção da equipe, toque no nome de um integrante para abrir sua apresentação.',
  },
  {
    id: 'sobre-contato',
    etapa: 'Conheça o TeVejo',
    rota: '/sobre-nos',
    alvo: 'sobre-contato',
    titulo: 'Escreva para a equipe',
    texto:
      'No formulário de contato, preencha seu nome, e-mail, assunto e mensagem para enviar uma sugestão ou dúvida aos administradores.',
  },
  {
    id: 'faq',
    etapa: 'Ajuda',
    rota: '/ajuda',
    alvo: 'ajuda-titulo',
    titulo: 'Consulte as perguntas frequentes',
    texto:
      'Na Central de ajuda, procure por uma dúvida e abra a pergunta para ler a resposta. Daqui você também pode iniciar o tour novamente.',
  },
  {
    id: 'ajuda',
    etapa: 'Ajuda',
    rota: '/ajuda',
    alvo: 'botao-ajuda',
    titulo: 'Volte ao guia quando quiser',
    texto:
      'O botão de ajuda abre os atalhos para refazer o guia ou consultar as perguntas frequentes. Quando estiver pronto, toque em Concluir.',
  },
];

@Injectable({ providedIn: 'root' })
export class GuiaService {
  private http = inject(HttpClient);
  private router = inject(Router);
  private auth = inject(AuthService);
  private comunidades = inject(ComunidadeService);
  private roteiroAtivo = signal<PassoGuia[] | null>(null);
  private navegacao = 0;
  readonly navegando = signal(false);
  readonly rotaDisponivel = signal(true);

  /** Tour em andamento. */
  readonly ativo = signal(false);
  readonly indice = signal(0);
  /** O convite foi fechado nesta sessão (antes da resposta chegar do servidor). */
  private readonly conviteFechado = signal(false);
  /** Destaca o botão de ajuda por alguns segundos (depois de recusar o convite). */
  readonly destacarAjuda = signal(false);

  /** Passos que valem para o papel de quem está logado. */
  readonly passos = computed(() => {
    const perfil = this.auth.perfil();
    return this.roteiroAtivo() ?? PASSOS.filter((p) => !p.papel || this.temPapel(perfil, p.papel));
  });

  readonly passoAtual = computed(() => this.passos()[this.indice()] ?? null);
  readonly ehPrimeiro = computed(() => this.indice() === 0);
  readonly ehUltimo = computed(() => this.indice() === this.passos().length - 1);

  /** No celular o menu lateral precisa estar aberto para mostrar o alvo. */
  readonly precisaMenu = computed(() => this.ativo() && !!this.passoAtual()?.noMenu);

  /** CDU026: convite no primeiro acesso (depois do termo de consentimento). */
  readonly mostrarConvite = computed(() => {
    const perfil = this.auth.perfil();
    return (
      !!perfil &&
      perfil.mostrar_convite_guia &&
      !perfil.precisa_aceitar_termo &&
      !this.conviteFechado() &&
      !this.ativo()
    );
  });

  /** Resposta ao convite: "sim" inicia o guia; "agora não" mostra onde fica a ajuda. */
  responderConvite(aceitou: boolean): void {
    this.conviteFechado.set(true);
    this.http.post(`${environment.apiUrl}/usuarios/me/guia/`, {}).subscribe({
      next: () => {
        const perfil = this.auth.perfil();
        if (perfil) this.auth.perfil.set({ ...perfil, mostrar_convite_guia: false });
      },
      error: () => {},
    });
    if (aceitou) {
      this.iniciar();
    } else {
      this.destacarAjuda.set(true);
      setTimeout(() => this.destacarAjuda.set(false), 6000);
    }
  }

  iniciar(): void {
    this.roteiroAtivo.set(this.passos());
    this.indice.set(0);
    this.ativo.set(true);
    this.irParaRotaDoPasso();
  }

  proximo(): void {
    if (!this.ativo() || this.navegando()) return;
    if (this.ehUltimo()) {
      this.encerrar();
      return;
    }
    this.indice.update((i) => i + 1);
    this.irParaRotaDoPasso();
  }

  anterior(): void {
    if (!this.ativo() || this.navegando() || this.ehPrimeiro()) return;
    this.indice.update((i) => i - 1);
    this.irParaRotaDoPasso();
  }

  encerrar(): void {
    this.navegacao++;
    this.ativo.set(false);
    this.navegando.set(false);
    this.roteiroAtivo.set(null);
  }

  private async irParaRotaDoPasso(): Promise<void> {
    const rota = this.passoAtual()?.rota;
    const navegacao = ++this.navegacao;
    this.rotaDisponivel.set(true);
    if (!rota || this.router.url === rota) {
      this.navegando.set(false);
      return;
    }

    this.navegando.set(true);
    try {
      await this.router.navigateByUrl(rota);
    } catch {
      // O passo continua legível mesmo quando a página falha ao abrir.
    } finally {
      if (navegacao === this.navegacao) {
        this.rotaDisponivel.set(this.router.url === rota);
        this.navegando.set(false);
      }
    }
  }

  private temPapel(perfil: PerfilUsuario | null, papel: NonNullable<PassoGuia['papel']>): boolean {
    if (papel === 'visitante') return !perfil;
    if (!perfil) return false;
    switch (papel) {
      case 'convivente':
        return perfil.is_convivente;
      case 'curador':
        return perfil.is_curador;
      case 'moderador':
        return this.comunidades.minhas().some((comunidade) => comunidade.is_moderador);
      case 'admin':
        return !!perfil.is_admin;
      case 'autenticado':
        return true;
    }
  }
}
