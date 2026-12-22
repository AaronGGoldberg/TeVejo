import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { Observable, switchMap } from 'rxjs';

import {
  CAMINHOS,
  CaminhoGuia,
  FOCOS,
  FocoGuia,
  FonteGuia,
  Guia,
  GuiasVisuaisService,
  PassoGuia,
  SalvarGuiaPayload,
  TIPOS_FONTE,
  TIPOS_PASSO,
  TipoPasso,
} from '../../services/guias-visuais.service';
import { CartaoGuiaComponent } from '../../shared/guias/cartao-guia';
import { ILUSTRACOES, caminhoDaIlustracao } from '../../shared/guias/ilustracoes';
import { LIMITES } from '../../shared/limites';

/** Junta as mensagens de erro do DRF, inclusive as dos cartões e fontes (listas aninhadas). */
export function mensagensDeErro(erro: unknown, prefixo = ''): string[] {
  if (typeof erro === 'string') return [prefixo + erro];
  if (Array.isArray(erro)) {
    return erro.flatMap((item, i) =>
      typeof item === 'object' && item !== null && !Array.isArray(item)
        ? mensagensDeErro(item, `${prefixo}item ${i + 1}: `)
        : mensagensDeErro(item, prefixo),
    );
  }
  if (erro && typeof erro === 'object') {
    const rotulos: Record<string, string> = { passos: 'Cartão', fontes: 'Fonte' };
    return Object.entries(erro as Record<string, unknown>).flatMap(([campo, valor]) => {
      if (
        campo in rotulos &&
        Array.isArray(valor) &&
        valor.some((v) => typeof v === 'object' && v !== null)
      ) {
        return (valor as unknown[]).flatMap((item, i) =>
          item && typeof item === 'object' && Object.keys(item).length
            ? mensagensDeErro(item, `${rotulos[campo]} ${i + 1}: `)
            : [],
        );
      }
      return mensagensDeErro(valor, prefixo);
    });
  }
  return [];
}

function passoVazio(tipo: TipoPasso = 'passo'): PassoGuia {
  return { tipo, titulo: '', texto: '', ilustracao: '' };
}

function fonteVazia(): FonteGuia {
  return { titulo: '', organizacao: '', url: '', tipo: 'orgao_publico', o_que_sustenta: '' };
}

/** Criar e editar um guia visual (CDU-034). Só o curador autor. */
@Component({
  selector: 'app-editor-guia',
  imports: [FormsModule, RouterLink, CartaoGuiaComponent],
  templateUrl: './editor-guia.html',
})
export class EditorGuiaComponent implements OnInit {
  private api = inject(GuiasVisuaisService);
  private rota = inject(ActivatedRoute);
  private router = inject(Router);

  readonly limites = LIMITES;
  readonly caminhos = CAMINHOS;
  readonly focos = FOCOS;
  readonly tiposPasso = TIPOS_PASSO;
  readonly tiposFonte = TIPOS_FONTE;
  readonly ilustracoes = ILUSTRACOES;
  caminhoDaIlustracao = caminhoDaIlustracao;

  readonly id = signal<number | null>(null);
  readonly status = signal<'rascunho' | 'publicado'>('rascunho');
  readonly carregando = signal(false);
  readonly salvando = signal(false);
  readonly erros = signal<string[]>([]);
  readonly sucesso = signal<string | null>(null);
  readonly seletorAberto = signal<number | null>(null);
  readonly confirmandoExclusao = signal(false);
  readonly previa = signal<number | null>(null);

  // Campos (ngModel). Os que entram nas regras de publicação também viram signals.
  readonly caminho = signal<CaminhoGuia>('preparar');
  readonly foco = signal<FocoGuia>('');
  titulo = '';
  resumo = '';
  paraQuem = '';
  frasesBusca = '';
  divergencias = '';
  readonly envolveSaudeSeguranca = signal(false);
  revisadoPor = '';
  participacaoAutista = false;
  readonly revisaoProfissional = signal(false);
  revisaoProfissionalDetalhe = '';
  readonly passos = signal<PassoGuia[]>([passoVazio(), passoVazio()]);
  readonly fontes = signal<FonteGuia[]>([fonteVazia()]);

  /** O que falta para publicar (as mesmas regras do backend, para avisar antes). */
  readonly pendencias = computed(() => {
    const faltas: string[] = [];
    const passos = this.passos();
    if (passos.filter((p) => p.titulo.trim() && p.texto.trim() && p.ilustracao).length < 2) {
      faltas.push('Pelo menos 2 cartões completos (título, texto e ilustração).');
    }
    if (!this.fontes().some((f) => f.titulo.trim())) faltas.push('Pelo menos 1 fonte.');
    if (this.caminho() === 'aconteceu') {
      if (!this.foco()) faltas.push('O foco do "Aconteceu agora".');
      if (passos[0]?.tipo !== 'por_onde_comecar')
        faltas.push('O primeiro cartão do tipo "Por onde começar".');
    }
    if (this.envolveSaudeSeguranca() && !this.revisaoProfissional()) {
      faltas.push('Revisão profissional (o guia envolve saúde ou segurança).');
    }
    return faltas;
  });

  ngOnInit(): void {
    const id = Number(this.rota.snapshot.paramMap.get('id'));
    if (!id) return;
    this.id.set(id);
    this.carregando.set(true);
    this.api.obter(id).subscribe({
      next: (guia) => {
        if (!guia.sou_autor) {
          this.erros.set(['Só quem criou o guia pode editá-lo.']);
        } else {
          this.preencher(guia);
        }
        this.carregando.set(false);
      },
      error: () => {
        this.erros.set(['Não foi possível carregar o guia.']);
        this.carregando.set(false);
      },
    });
  }

  escolherCaminho(caminho: CaminhoGuia): void {
    this.caminho.set(caminho);
    if (caminho !== 'aconteceu') {
      this.foco.set('');
      return;
    }
    const passos = this.passos();
    if (passos[0] && passos[0].tipo === 'passo' && !passos[0].titulo) {
      this.atualizarPasso(0, { tipo: 'por_onde_comecar' });
    }
  }

  // ----- Cartões -----
  atualizarPasso(indice: number, mudanca: Partial<PassoGuia>): void {
    this.passos.update((lista) => lista.map((p, i) => (i === indice ? { ...p, ...mudanca } : p)));
  }

  adicionarPasso(): void {
    if (this.passos().length >= LIMITES.guiaMaxPassos) return;
    this.passos.update((lista) => [...lista, passoVazio()]);
  }

  removerPasso(indice: number): void {
    this.passos.update((lista) => lista.filter((_, i) => i !== indice));
    this.seletorAberto.set(null);
  }

  moverPasso(indice: number, direcao: -1 | 1): void {
    const destino = indice + direcao;
    const lista = [...this.passos()];
    if (destino < 0 || destino >= lista.length) return;
    [lista[indice], lista[destino]] = [lista[destino], lista[indice]];
    this.passos.set(lista);
    this.seletorAberto.set(null);
    queueMicrotask(() =>
      document.getElementById(`passo-${destino}-mover-${direcao < 0 ? 'cima' : 'baixo'}`)?.focus(),
    );
  }

  escolherIlustracao(indice: number, chave: string): void {
    this.atualizarPasso(indice, { ilustracao: chave });
    this.seletorAberto.set(null);
  }

  alternarSeletor(indice: number): void {
    this.seletorAberto.set(this.seletorAberto() === indice ? null : indice);
  }

  // ----- Fontes -----
  atualizarFonte(indice: number, mudanca: Partial<FonteGuia>): void {
    this.fontes.update((lista) => lista.map((f, i) => (i === indice ? { ...f, ...mudanca } : f)));
  }

  adicionarFonte(): void {
    if (this.fontes().length >= LIMITES.guiaMaxFontes) return;
    this.fontes.update((lista) => [...lista, fonteVazia()]);
  }

  removerFonte(indice: number): void {
    this.fontes.update((lista) => lista.filter((_, i) => i !== indice));
  }

  // ----- Salvar / publicar -----
  validar(): string[] {
    const erros: string[] = [];
    if (this.titulo.trim().length < 5) erros.push('O título deve ter pelo menos 5 caracteres.');
    if (this.resumo.trim().length < 10) erros.push('O resumo deve ter pelo menos 10 caracteres.');
    if (this.passos().length === 0) erros.push('Adicione pelo menos 1 cartão.');
    this.passos().forEach((p, i) => {
      if (!p.titulo.trim() || !p.texto.trim())
        erros.push(`Cartão ${i + 1}: escreva o título e o texto.`);
      if (!p.ilustracao) erros.push(`Cartão ${i + 1}: escolha uma ilustração.`);
    });
    this.fontes().forEach((f, i) => {
      if (!f.titulo.trim() && (f.organizacao || f.url || f.o_que_sustenta)) {
        erros.push(`Fonte ${i + 1}: informe o título.`);
      }
    });
    return erros;
  }

  payload(): SalvarGuiaPayload {
    return {
      titulo: this.titulo.trim(),
      resumo: this.resumo.trim(),
      caminho: this.caminho(),
      foco: this.caminho() === 'aconteceu' ? this.foco() : '',
      para_quem: this.paraQuem.trim(),
      frases_busca: this.frasesBusca.trim(),
      passos: this.passos().map(({ tipo, titulo, texto, ilustracao }) => ({
        tipo,
        titulo,
        texto,
        ilustracao,
      })),
      fontes: this.fontes()
        .filter((f) => f.titulo.trim())
        .map(({ titulo, organizacao, url, tipo, o_que_sustenta }) => ({
          titulo,
          organizacao,
          url: url.trim(),
          tipo,
          o_que_sustenta,
        })),
      divergencias: this.divergencias.trim(),
      envolve_saude_seguranca: this.envolveSaudeSeguranca(),
      revisado_por: this.revisadoPor.trim(),
      participacao_autista: this.participacaoAutista,
      revisao_profissional: this.revisaoProfissional(),
      revisao_profissional_detalhe: this.revisaoProfissionalDetalhe.trim(),
    };
  }

  salvar(publicar = false): void {
    const erros = this.validar();
    if (publicar) erros.push(...this.pendencias());
    this.erros.set(erros);
    this.sucesso.set(null);
    if (erros.length) return;

    this.salvando.set(true);
    const id = this.id();
    const gravar = id ? this.api.atualizar(id, this.payload()) : this.api.criar(this.payload());
    const pedido: Observable<Guia> =
      publicar && this.status() !== 'publicado'
        ? gravar.pipe(switchMap((guia) => this.api.publicar(guia.id)))
        : gravar;

    pedido.subscribe({
      next: (guia) => {
        this.salvando.set(false);
        if (publicar || guia.status === 'publicado') {
          this.router.navigate(['/guias', guia.id]);
          return;
        }
        this.preencher(guia);
        this.sucesso.set('Rascunho salvo. Só você consegue ver este guia até publicá-lo.');
        if (!id) this.router.navigate(['/guias', guia.id, 'editar'], { replaceUrl: true });
      },
      error: (err) => {
        this.salvando.set(false);
        this.erros.set(this.erroDaApi(err));
      },
    });
  }

  despublicar(): void {
    const id = this.id();
    if (!id) return;
    this.api.despublicar(id).subscribe({
      next: (guia) => {
        this.preencher(guia);
        this.sucesso.set('O guia voltou a ser rascunho e saiu da lista pública.');
      },
      error: (err) => this.erros.set(this.erroDaApi(err)),
    });
  }

  excluir(): void {
    const id = this.id();
    if (!id) return;
    this.api.remover(id).subscribe({
      next: () =>
        this.router.navigate(['/conteudo-educacional'], { queryParams: { aba: 'guias' } }),
      error: (err) => this.erros.set(this.erroDaApi(err)),
    });
  }

  private erroDaApi(err: { status?: number; error?: unknown }): string[] {
    if (err?.status === 401) return ['Sua sessão expirou. Faça login novamente.'];
    if (err?.status === 403) return ['Apenas o curador que criou o guia pode alterá-lo.'];
    const mensagens = mensagensDeErro(err?.error);
    return mensagens.length ? mensagens : ['Não foi possível salvar o guia. Tente novamente.'];
  }

  private preencher(guia: Guia): void {
    this.id.set(guia.id);
    this.status.set(guia.status);
    this.caminho.set(guia.caminho);
    this.foco.set(guia.foco);
    this.titulo = guia.titulo;
    this.resumo = guia.resumo;
    this.paraQuem = guia.para_quem;
    this.frasesBusca = guia.frases_busca;
    this.divergencias = guia.divergencias;
    this.envolveSaudeSeguranca.set(guia.envolve_saude_seguranca);
    this.revisadoPor = guia.revisado_por;
    this.participacaoAutista = guia.participacao_autista;
    this.revisaoProfissional.set(guia.revisao_profissional);
    this.revisaoProfissionalDetalhe = guia.revisao_profissional_detalhe;
    this.passos.set(
      guia.passos.map(({ tipo, titulo, texto, ilustracao }) => ({
        tipo,
        titulo,
        texto,
        ilustracao,
      })),
    );
    this.fontes.set(guia.fontes.length ? guia.fontes.map((f) => ({ ...f })) : [fonteVazia()]);
  }
}
