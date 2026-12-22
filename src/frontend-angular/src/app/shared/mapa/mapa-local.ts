import { AfterViewInit, Component, ElementRef, OnDestroy, ViewChild, input } from '@angular/core';
import * as L from 'leaflet';

import { criarMapa, linkComoChegar, pino } from './mapa.util';

/** Mapa pequeno só para ver onde é o encontro (CDU030). */
@Component({
  selector: 'app-mapa-local',
  standalone: true,
  template: `
    <div class="space-y-2">
      <div
        #mapa
        class="tv-mapa"
        role="img"
        [attr.aria-label]="'Mapa mostrando onde é: ' + descricao()"
      ></div>
      <a
        class="tv-btn tv-btn-secondary tv-btn-sm"
        [href]="comoChegar()"
        target="_blank"
        rel="noopener"
      >
        <i class="fas fa-route text-xs" aria-hidden="true"></i> Como chegar
      </a>
    </div>
  `,
  styles: [
    `
      .tv-mapa {
        height: 14rem;
        width: 100%;
        border-radius: var(--tv-radius);
        border: 1px solid var(--tv-border-blue);
        overflow: hidden;
      }
    `,
  ],
})
export class MapaLocalComponent implements AfterViewInit, OnDestroy {
  readonly lat = input.required<number>();
  readonly lng = input.required<number>();
  readonly descricao = input('o local do encontro');

  @ViewChild('mapa', { static: true }) private el!: ElementRef<HTMLElement>;
  private mapa?: L.Map;

  comoChegar(): string {
    return linkComoChegar({ lat: this.lat(), lng: this.lng() });
  }

  ngAfterViewInit(): void {
    const ponto = { lat: this.lat(), lng: this.lng() };
    this.mapa = criarMapa(this.el.nativeElement, ponto, 16);
    L.marker([ponto.lat, ponto.lng], { icon: pino(), keyboard: false }).addTo(this.mapa);
  }

  ngOnDestroy(): void {
    this.mapa?.remove();
  }
}
