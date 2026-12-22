import * as L from 'leaflet';

import type { Ponto } from './mapa.service';

/** Cria o mapa do OpenStreetMap dentro de um elemento. */
export function criarMapa(el: HTMLElement, centro: Ponto, zoom: number): L.Map {
  const mapa = L.map(el, {
    // A roda do mouse rola a página; o zoom fica nos botões + e − e nos toques.
    scrollWheelZoom: false,
  }).setView([centro.lat, centro.lng], zoom);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution:
      '© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>',
  }).addTo(mapa);
  return mapa;
}

/** Pino no roxo do TeVejo, desenhado em SVG (não depende de imagens do Leaflet). */
export function pino(cor = '#635AE0'): L.DivIcon {
  return L.divIcon({
    className: 'tv-pino',
    html:
      `<svg viewBox="0 0 36 46" width="36" height="46" aria-hidden="true">` +
      `<path d="M18 2C9.7 2 3 8.5 3 16.6 3 27.5 18 44 18 44s15-16.500 15-27.400C33 8.500 26.300 2 18 2z" fill="${cor}" stroke="#FFFFFF" stroke-width="2.500"/>` +
      `<circle cx="18" cy="16.500" r="6" fill="#FFFFFF"/></svg>`,
    iconSize: [36, 46],
    iconAnchor: [18, 44],
    popupAnchor: [0, -40],
  });
}

/** Link do Google Maps com o trajeto até o ponto. É só um link: não usa chave nem cobra. */
export function linkComoChegar(ponto: Ponto): string {
  return `https://www.google.com/maps/dir/?api=1&destination=${ponto.lat},${ponto.lng}`;
}
