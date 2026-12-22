import { Component, input } from '@angular/core';

@Component({
  selector: 'a[tvItemSalvo]',
  template: `
    <span class="miniatura">
      @if (imagem(); as src) {
        <img [src]="src" alt="" width="52" height="44" loading="lazy" />
      } @else {
        <i class="fas fa-file-lines" aria-hidden="true"></i>
      }
    </span>
    <span>{{ titulo() }}</span>
    <i class="fas fa-chevron-right seta" aria-hidden="true"></i>
  `,
  styleUrl: './item-salvo.css',
})
export class ItemSalvoComponent {
  readonly titulo = input.required<string>();
  readonly imagem = input<string | null>(null);
}
