import { Component, computed, inject, input, signal } from '@angular/core';

import { LeituraService } from '../../core/leitura.service';
import { PassoGuia, TIPOS_PASSO } from '../../services/guias-visuais.service';
import { caminhoDaIlustracao, ilustracao } from './ilustracoes';

/**
 * Um cartão ilustrado: uma ação, uma frase curta e o texto junto da imagem.
 * O texto fica em HTML (e não dentro do SVG) para ser selecionável, lido em voz
 * alta e traduzido pelo VLibras.
 */
@Component({
  selector: 'app-cartao-guia',
  template: `
    <article
      class="tv-cartao-guia"
      [class.tv-cartao-guia-destaque]="destaque()"
      [class.tv-cartao-guia-feito]="feito()"
      [attr.data-tipo]="passo().tipo"
      [attr.aria-labelledby]="idTitulo()"
    >
      <figure class="tv-cartao-guia-figura">
        <img [src]="arquivo()" [alt]="alt()" width="800" height="600" loading="lazy" />
      </figure>
      <div class="tv-cartao-guia-corpo">
        <p class="tv-cartao-guia-tipo">
          <i class="fas {{ tipo().icone }}" aria-hidden="true"></i>
          @if (numero()) {
            <span>{{ numero() }}{{ total() ? ' de ' + total() : '' }} · </span>
          }
          {{ tipo().rotulo }}
        </p>
        <h3 class="tv-cartao-guia-titulo" [id]="idTitulo()">{{ passo().titulo }}</h3>
        <p class="tv-cartao-guia-texto">{{ passo().texto }}</p>
        <div class="tv-cartao-guia-acoes">
          <button
            type="button"
            class="tv-btn tv-btn-ghost tv-btn-sm"
            (click)="ouvir()"
            [attr.aria-label]="'Ouvir o cartão: ' + passo().titulo"
          >
            <i
              class="fas"
              [class.fa-volume-high]="!lendoEste()"
              [class.fa-stop]="lendoEste()"
              aria-hidden="true"
            ></i>
            {{ lendoEste() ? 'Parar' : 'Ouvir' }}
          </button>
          <ng-content />
        </div>
      </div>
    </article>
  `,
})
export class CartaoGuiaComponent {
  private leitura = inject(LeituraService);

  readonly passo = input.required<PassoGuia>();
  readonly numero = input<number | null>(null);
  readonly total = input<number | null>(null);
  readonly destaque = input(false);
  readonly feito = input(false);

  private static proximoId = 0;
  private readonly sufixo = ++CartaoGuiaComponent.proximoId;
  private readonly textoLido = signal('');

  readonly idTitulo = computed(() => `cartao-guia-${this.passo().id ?? 'novo'}-${this.sufixo}`);
  readonly arquivo = computed(() => caminhoDaIlustracao(this.passo().ilustracao));
  readonly alt = computed(() => ilustracao(this.passo().ilustracao)?.alt ?? '');
  readonly tipo = computed(
    () => TIPOS_PASSO.find((t) => t.valor === this.passo().tipo) ?? TIPOS_PASSO[0],
  );
  readonly lendoEste = computed(() => this.leitura.lendo() && this.textoLido() === this.fala());

  private fala(): string {
    return `${this.passo().titulo}. ${this.passo().texto}`;
  }

  ouvir(): void {
    if (this.lendoEste()) {
      this.leitura.parar();
      return;
    }
    this.textoLido.set(this.fala());
    this.leitura.ler(this.textoLido());
  }
}
