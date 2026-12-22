import { Injectable, effect, signal } from '@angular/core';

export type Tema = 'claro' | 'escuro';

const CHAVE_STORAGE = 'tv-tema';

@Injectable({ providedIn: 'root' })
export class TemaService {
  readonly tema = signal<Tema>(this.carregarInicial());

  constructor() {
    effect(() => {
      const atual = this.tema();
      const root = document.documentElement;
      if (atual === 'escuro') {
        root.setAttribute('data-tv-tema', 'escuro');
      } else {
        root.removeAttribute('data-tv-tema');
      }
      try {
        localStorage.setItem(CHAVE_STORAGE, atual);
      } catch {
        // Ignora erro caso o navegador bloqueie storage
      }
    });
  }

  readonly ehEscuro = () => this.tema() === 'escuro';

  alternar(): void {
    this.tema.update((t) => (t === 'escuro' ? 'claro' : 'escuro'));
  }

  private carregarInicial(): Tema {
    try {
      const salvo = localStorage.getItem(CHAVE_STORAGE);
      if (salvo === 'escuro' || salvo === 'claro') return salvo;
    } catch {
      // Ignora erro de leitura
    }
    if (
      typeof window !== 'undefined' &&
      window.matchMedia?.('(prefers-color-scheme: dark)').matches
    ) {
      return 'escuro';
    }
    return 'claro';
  }
}
