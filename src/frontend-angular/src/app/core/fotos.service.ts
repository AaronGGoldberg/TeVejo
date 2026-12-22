import { Injectable, signal } from '@angular/core';

/**
 * Lembra as fotos de perfil que não carregaram (arquivo ausente no servidor,
 * limite de requisições, rede instável...). Quem exibe um avatar pergunta aqui
 * antes de usar a URL: se ela já falhou, mostra as iniciais em vez de uma
 * imagem quebrada.
 */
@Injectable({ providedIn: 'root' })
export class FotosService {
  private readonly quebradas = signal<ReadonlySet<string>>(new Set());

  /** A própria URL, ou null quando não há foto ou ela já falhou ao carregar. */
  usar(url: string | null | undefined): string | null {
    if (!url) return null;
    return this.quebradas().has(url) ? null : url;
  }

  marcarFalha(url: string | null | undefined): void {
    if (!url || this.quebradas().has(url)) return;
    this.quebradas.update((atuais) => new Set(atuais).add(url));
  }
}
