import { Component, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';

import { ComunidadeService, Encontro } from '../../services/comunidade.service';
import { CorDaMarcaPipe, TomDaMarcaPipe } from '../../shared/marca';
import { TextoRicoPipe } from '../../shared/texto-rico/texto-rico';
import { MapaLocalComponent } from '../../shared/mapa/mapa-local';

/** CDU005 - Visualizar Encontros Públicos (e CDU030 - Registrar Presença). */
@Component({
  selector: 'app-encontros',
  standalone: true,
  imports: [
    CommonModule,
    RouterLink,
    CorDaMarcaPipe,
    TomDaMarcaPipe,
    TextoRicoPipe,
    MapaLocalComponent,
  ],
  templateUrl: './encontros.html',
  styleUrl: './encontros.css',
})
export class EncontrosComponent {
  private comunidades = inject(ComunidadeService);
  private route = inject(ActivatedRoute);
  /** Encontro pedido na URL (?encontro=ID), por exemplo ao clicar nele dentro da comunidade. */
  private abrirAoCarregar = Number(this.route.snapshot.queryParamMap.get('encontro')) || null;

  readonly encontros = signal<Encontro[]>([]);
  readonly carregando = signal(true);
  readonly erro = signal<string | null>(null);
  readonly apenasMinhas = signal(false);
  readonly selecionadoId = signal<number | null>(null);
  /** CDU030: encontro cuja presença está sendo salva, e o aviso de erro dela. */
  readonly salvandoPresencaId = signal<number | null>(null);
  readonly erroPresenca = signal<string | null>(null);

  constructor() {
    this.carregar();
  }

  carregar(): void {
    this.carregando.set(true);
    this.erro.set(null);
    this.comunidades.listarEncontrosPublicos(this.apenasMinhas()).subscribe({
      next: (lista) => {
        this.encontros.set(lista);
        this.carregando.set(false);
        this.abrirEncontroDaUrl(lista);
      },
      error: () => {
        // Fluxo Alternativo II
        this.erro.set(
          'Não foi possível carregar as informações do encontro. Tente novamente mais tarde.',
        );
        this.carregando.set(false);
      },
    });
  }

  /** Abre o encontro pedido na URL e rola até ele. Se ele não estiver na lista (ex.: já passou), não faz nada. */
  private abrirEncontroDaUrl(lista: Encontro[]): void {
    const id = this.abrirAoCarregar;
    this.abrirAoCarregar = null;
    if (id === null || !lista.some((e) => e.id === id)) return;
    this.selecionadoId.set(id);
    setTimeout(() =>
      document
        .getElementById(`encontro-${id}`)
        ?.scrollIntoView({ behavior: 'smooth', block: 'center' }),
    );
  }

  filtrar(apenasMinhas: boolean): void {
    if (this.apenasMinhas() === apenasMinhas) return;
    this.apenasMinhas.set(apenasMinhas);
    this.selecionadoId.set(null);
    this.carregar();
  }

  alternarDetalhes(id: number): void {
    this.selecionadoId.update((atual) => (atual === id ? null : id));
  }

  /** CDU030: confirma ou cancela a presença e atualiza o encontro na lista. */
  alternarPresenca(encontro: Encontro): void {
    if (this.salvandoPresencaId() !== null) return;
    this.salvandoPresencaId.set(encontro.id);
    this.erroPresenca.set(null);
    const chamada = encontro.eu_vou
      ? this.comunidades.cancelarPresenca(encontro.id)
      : this.comunidades.confirmarPresenca(encontro.id);
    chamada.subscribe({
      next: (atualizado) => {
        this.encontros.update((lista) =>
          lista.map((e) => (e.id === atualizado.id ? atualizado : e)),
        );
        this.salvandoPresencaId.set(null);
      },
      error: (err) => {
        this.erroPresenca.set(
          err?.error?.erro ?? 'Não foi possível salvar agora. Tente novamente em instantes.',
        );
        this.salvandoPresencaId.set(null);
      },
    });
  }

  textoPresencas(n: number): string {
    if (n === 0) return 'Ninguém confirmou ainda. Seja a primeira pessoa!';
    return n === 1 ? '1 pessoa vai participar' : `${n} pessoas vão participar`;
  }

  tagsDe(encontro: Encontro): string[] {
    return (encontro.tags ?? '')
      .split(',')
      .map((t) => t.trim())
      .filter(Boolean);
  }
}
