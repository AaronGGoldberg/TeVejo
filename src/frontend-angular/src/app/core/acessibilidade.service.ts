import { DOCUMENT } from '@angular/common';
import { effect, inject, Injectable, signal } from '@angular/core';

export const TAMANHOS_TEXTO = [80, 90, 100, 115, 130] as const;
export type TamanhoTexto = (typeof TAMANHOS_TEXTO)[number];

export interface PreferenciasAcessibilidade {
  tamanho: TamanhoTexto;
  contraste: boolean;
  espacamento: boolean;
  movimentoReduzido: boolean;
  destacarLinks: boolean;
}

const CHAVE = 'tevejo-acessibilidade';
const PADRAO: PreferenciasAcessibilidade = {
  tamanho: 100,
  contraste: false,
  espacamento: false,
  movimentoReduzido: false,
  destacarLinks: false,
};

@Injectable({ providedIn: 'root' })
export class AcessibilidadeService {
  private readonly documento = inject(DOCUMENT);
  private readonly estado = signal(this.carregar());
  readonly preferencias = this.estado.asReadonly();

  constructor() {
    effect(() => {
      const preferencias = this.estado();
      const raiz = this.documento.documentElement;
      raiz.dataset['tvTexto'] = String(preferencias.tamanho);
      raiz.toggleAttribute('data-tv-contraste', preferencias.contraste);
      raiz.toggleAttribute('data-tv-espacamento', preferencias.espacamento);
      raiz.toggleAttribute('data-tv-links', preferencias.destacarLinks);
      if (preferencias.movimentoReduzido) {
        raiz.dataset['tvMovimento'] = 'reduzido';
      } else {
        delete raiz.dataset['tvMovimento'];
      }
    });
  }

  ajustar<K extends keyof PreferenciasAcessibilidade>(
    chave: K,
    valor: PreferenciasAcessibilidade[K],
  ): void {
    const preferencias = { ...this.estado(), [chave]: valor };
    this.estado.set(preferencias);
    try {
      this.documento.defaultView?.localStorage.setItem(CHAVE, JSON.stringify(preferencias));
    } catch {
      // Os ajustes continuam ativos na página se o navegador bloquear o armazenamento.
    }
  }

  restaurar(): void {
    this.estado.set({ ...PADRAO });
    try {
      this.documento.defaultView?.localStorage.removeItem(CHAVE);
    } catch {
      // Restaurar os ajustes da sessão continua funcionando.
    }
  }

  private carregar(): PreferenciasAcessibilidade {
    try {
      const valor = this.documento.defaultView?.localStorage.getItem(CHAVE);
      const dados = valor ? (JSON.parse(valor) as Partial<PreferenciasAcessibilidade>) : null;
      return {
        tamanho: TAMANHOS_TEXTO.find((tamanho) => tamanho === dados?.tamanho) ?? PADRAO.tamanho,
        contraste: dados?.contraste === true,
        espacamento: dados?.espacamento === true,
        movimentoReduzido: dados?.movimentoReduzido === true,
        destacarLinks: dados?.destacarLinks === true,
      };
    } catch {
      return { ...PADRAO };
    }
  }
}
