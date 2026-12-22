import { DOCUMENT } from '@angular/common';
import { Injectable, computed, effect, inject, signal, untracked } from '@angular/core';
import { Observable, catchError, concat, map, of, switchMap, throwError, toArray } from 'rxjs';

import { GuiasVisuaisService, ProgressoRotina } from '../services/guias-visuais.service';
import { AuthService } from './auth.service';

export const CHAVE_FAVORITOS = 'tevejo-guias-favoritos';
export const CHAVE_PROGRESSO = 'tevejo-guias-progresso';

type ProgressosLocais = Record<string, ProgressoRotina>;

/** Item do navegador que a conta já recebeu (ou recusou de vez). */
interface ItemLocal {
  id: string;
}

/** Sem rede, erro do servidor ou sessão a renovar: vale tentar de novo depois. */
function falhaPassageira(err: { status?: number }): boolean {
  const status = err?.status ?? 0;
  return status === 0 || status === 401 || status === 429 || status >= 500;
}

function idsValidos(valor: unknown): number[] {
  return Array.isArray(valor)
    ? valor.filter((v): v is number => Number.isSafeInteger(v) && v > 0)
    : [];
}

function progressoValido(valor: unknown): ProgressoRotina | null {
  if (!valor || typeof valor !== 'object') return null;
  const bruto = valor as Partial<ProgressoRotina>;
  const atual = Number(bruto.passo_atual);
  return {
    passos_concluidos: idsValidos(bruto.passos_concluidos),
    passo_atual: Number.isSafeInteger(atual) && atual >= 0 ? atual : 0,
  };
}

/**
 * Favoritos e progresso das rotinas (CDU-033).
 *
 * Favoritos na conta e progresso local para visitantes.
 */
@Injectable({ providedIn: 'root' })
export class GuiasPessoaisService {
  private api = inject(GuiasVisuaisService);
  private auth = inject(AuthService);
  private storage = inject(DOCUMENT).defaultView?.localStorage;

  private readonly idsFavoritos = signal<Set<number>>(new Set());
  readonly favoritos = this.idsFavoritos.asReadonly();
  readonly logado = computed(() => !!this.auth.username());

  constructor() {
    effect((limpar) => {
      const usuario = this.auth.username();
      this.idsFavoritos.set(new Set());
      if (usuario) {
        const pedido = untracked(() => this.entrarNaConta());
        limpar(() => pedido.unsubscribe());
      }
    });
  }

  ehFavorito(id: number): boolean {
    return this.idsFavoritos().has(id);
  }

  favoritar(id: number, favorito: boolean): Observable<void> {
    const usuario = this.auth.username();
    if (!usuario) return throwError(() => new Error('Entre para salvar favoritos.'));
    const anterior = this.idsFavoritos().has(id);
    const novo = new Set(this.idsFavoritos());
    if (favorito) novo.add(id);
    else novo.delete(id);
    this.idsFavoritos.set(novo);

    const pedido = favorito ? this.api.favoritar(id) : this.api.desfavoritar(id);
    return pedido.pipe(
      catchError((err) => {
        if (this.auth.username() === usuario) {
          const atuais = new Set(this.idsFavoritos());
          if (anterior) atuais.add(id);
          else atuais.delete(id);
          this.idsFavoritos.set(atuais);
        }
        throw err;
      }),
    );
  }

  /** Progresso de uma rotina: o da conta vem junto do guia (`meu_progresso`). */
  progresso(id: number, daConta: ProgressoRotina | null): ProgressoRotina {
    if (this.logado()) return daConta ?? { passos_concluidos: [], passo_atual: 0 };
    return this.lerProgressosLocais()[String(id)] ?? { passos_concluidos: [], passo_atual: 0 };
  }

  salvarProgresso(id: number, progresso: ProgressoRotina): Observable<void> {
    if (this.logado()) return this.api.salvarProgresso(id, progresso).pipe(map(() => undefined));
    const todos = this.lerProgressosLocais();
    todos[String(id)] = {
      passos_concluidos: progresso.passos_concluidos,
      passo_atual: progresso.passo_atual,
    };
    this.gravar(CHAVE_PROGRESSO, todos);
    return of(undefined);
  }

  /**
   * Envia para a conta o que o visitante guardou no navegador e carrega os favoritos da conta.
   *
   * Os envios vão um de cada vez (gravações simultâneas travam o SQLite do ambiente local)
   * e só sai do navegador o que a conta recebeu. Uma falha passageira (sem rede, erro do
   * servidor, sessão a renovar) deixa o item guardado para a próxima vez; uma recusa
   * definitiva (guia apagado, cartões que mudaram) descarta o item.
   */
  private entrarNaConta() {
    this.apagar(CHAVE_FAVORITOS);
    const favoritosIniciais = this.idsFavoritos();
    const progressosLocais = this.lerProgressosLocais();
    const enviar = (pedido: Observable<unknown>, item: ItemLocal): Observable<ItemLocal | null> =>
      pedido.pipe(
        map(() => item),
        catchError((err: { status?: number }) => of(falhaPassageira(err) ? null : item)),
      );
    const envios = [
      ...Object.entries(progressosLocais).map(([id, progresso]) =>
        enviar(this.api.salvarProgresso(Number(id), progresso), { id }),
      ),
    ];

    return concat(...envios)
      .pipe(
        toArray(),
        switchMap((resultados) => {
          const resolvidos = resultados.filter((r): r is ItemLocal => r !== null);
          const progressosRestantes = Object.fromEntries(
            Object.entries(progressosLocais).filter(([id]) => !resolvidos.some((r) => r.id === id)),
          );
          this.guardarOuApagar(
            CHAVE_PROGRESSO,
            progressosRestantes,
            Object.keys(progressosRestantes).length > 0,
          );
          return this.api.favoritos();
        }),
      )
      .subscribe({
        next: (guias) => {
          if (this.idsFavoritos() === favoritosIniciais) {
            this.idsFavoritos.set(new Set(guias.map((g) => g.id)));
          }
        },
        error: () => undefined,
      });
  }

  private guardarOuApagar(chave: string, valor: unknown, temAlgo: boolean): void {
    if (temAlgo) this.gravar(chave, valor);
    else this.apagar(chave);
  }

  private lerProgressosLocais(): ProgressosLocais {
    const bruto = this.ler(CHAVE_PROGRESSO);
    const resultado: ProgressosLocais = {};
    if (bruto && typeof bruto === 'object' && !Array.isArray(bruto)) {
      for (const [id, valor] of Object.entries(bruto as Record<string, unknown>)) {
        const progresso = progressoValido(valor);
        if (Number(id) > 0 && progresso) resultado[id] = progresso;
      }
    }
    return resultado;
  }

  // O navegador pode bloquear o localStorage (modo privado, cota cheia): seguimos sem guardar.
  private ler(chave: string): unknown {
    try {
      const texto = this.storage?.getItem(chave);
      return texto ? JSON.parse(texto) : null;
    } catch {
      return null;
    }
  }

  private gravar(chave: string, valor: unknown): void {
    try {
      this.storage?.setItem(chave, JSON.stringify(valor));
    } catch {
      /* sem armazenamento: o progresso vale só nesta visita */
    }
  }

  private apagar(chave: string): void {
    try {
      this.storage?.removeItem(chave);
    } catch {
      /* ignorado */
    }
  }
}
