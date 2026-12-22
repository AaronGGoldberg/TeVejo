import { Injectable, signal } from '@angular/core';

@Injectable({ providedIn: 'root' })
export class VLibrasService {
  readonly ativo = signal(false);
  readonly aberto = signal(false);

  alternarAtivacao(): void {
    const ativar = !this.ativo();
    this.ativo.set(ativar);
    this.aberto.set(false);
  }
}
