import { ItemSalvoComponent } from '../item-salvo/item-salvo';
import { DatePipe } from '@angular/common';
import { Component, ElementRef, OnInit, computed, inject, signal, viewChild } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import {
  Observable,
  Subject,
  catchError,
  debounceTime,
  distinctUntilChanged,
  map,
  of,
  startWith,
  switchMap,
} from 'rxjs';

import { AuthService } from '../../core/auth.service';
import { GuiasPessoaisService } from '../../core/guias-pessoais.service';
import {
  CAMINHOS,
  CaminhoGuia,
  FOCOS,
  GuiaResumo,
  GuiasVisuaisService,
  rotuloCaminho,
} from '../../services/guias-visuais.service';
import { CartaoGuiaComponent } from './cartao-guia';
import { capaDoGuia } from './ilustracoes';

type EstadoBusca =
  | { tipo: 'vazio' }
  | { tipo: 'carregando'; termo: string }
  | { tipo: 'pronto'; termo: string; guias: GuiaResumo[] }
  | { tipo: 'erro'; termo: string };

/** Conteúdo da aba "Guias e Rotinas Visuais" (CDU-033). */
@Component({
  selector: 'app-guias-visuais',
  imports: [ItemSalvoComponent, FormsModule, RouterLink, DatePipe, CartaoGuiaComponent],
  templateUrl: './guias-visuais.html',
})
export class GuiasVisuaisComponent implements OnInit {
  private api = inject(GuiasVisuaisService);
  private auth = inject(AuthService);
  readonly pessoais = inject(GuiasPessoaisService);

  readonly caminhos = CAMINHOS;
  readonly isCurador = this.auth.isCurador;
  readonly campoBusca = viewChild<ElementRef<HTMLInputElement>>('campoBusca');

  readonly guias = signal<GuiaResumo[]>([]);
  readonly meusGuias = signal<GuiaResumo[]>([]);
  readonly carregando = signal(true);
  readonly erro = signal<string | null>(null);
  readonly caminhoSelecionado = signal<CaminhoGuia | null>(null);

  busca = '';
  private readonly termos = new Subject<string>();

  readonly estadoBusca = toSignal(
    this.termos.pipe(
      map((t) => t.trim()),
      debounceTime(350),
      distinctUntilChanged(),
      switchMap((termo): Observable<EstadoBusca> => {
        if (termo.length < 3) return of({ tipo: 'vazio' });
        return this.api.listar({ caminho: 'aconteceu', busca: termo }).pipe(
          map((guias): EstadoBusca => ({ tipo: 'pronto', termo, guias })),
          startWith<EstadoBusca>({ tipo: 'carregando', termo }),
          catchError(() => of<EstadoBusca>({ tipo: 'erro', termo })),
        );
      }),
    ),
    { initialValue: { tipo: 'vazio' } as EstadoBusca },
  );

  readonly guiasAconteceu = computed(() => this.guias().filter((g) => g.caminho === 'aconteceu'));
  readonly guiasFiltrados = computed(() => {
    const caminho = this.caminhoSelecionado();
    return caminho ? this.guias().filter((g) => g.caminho === caminho) : this.guias();
  });
  readonly favoritos = computed(() =>
    this.guias().filter((g) => this.pessoais.favoritos().has(g.id)),
  );
  readonly rascunhos = computed(() => this.meusGuias().filter((g) => g.status === 'rascunho'));

  ngOnInit(): void {
    this.carregar();
  }

  carregar(): void {
    this.carregando.set(true);
    this.erro.set(null);
    this.api.listar().subscribe({
      next: (guias) => {
        this.guias.set(guias);
        this.carregando.set(false);
      },
      error: () => {
        this.erro.set('Não foi possível carregar os guias.');
        this.carregando.set(false);
      },
    });
    if (this.isCurador()) {
      this.api
        .listar({ meus: true })
        .subscribe({ next: (g) => this.meusGuias.set(g), error: () => undefined });
    }
  }

  buscar(texto: string): void {
    this.termos.next(texto);
  }

  usarExemplo(exemplo: string): void {
    this.busca = exemplo;
    this.buscar(exemplo);
  }

  escolherCaminho(caminho: CaminhoGuia | null): void {
    this.caminhoSelecionado.set(this.caminhoSelecionado() === caminho ? null : caminho);
    if (caminho === 'aconteceu') this.campoBusca()?.nativeElement.focus();
  }

  alternarFavorito(guia: GuiaResumo, evento: Event): void {
    evento.preventDefault();
    evento.stopPropagation();
    this.pessoais
      .favoritar(guia.id, !this.pessoais.ehFavorito(guia.id))
      .subscribe({ error: () => undefined });
  }

  rotuloCaminho = rotuloCaminho;
  ilustracaoDoGuia(guia: GuiaResumo): string {
    return capaDoGuia(guia.titulo, guia.primeiro_passo?.ilustracao);
  }
  rotuloFoco(foco: string): string {
    return FOCOS.find((f) => f.valor === foco)?.rotulo ?? '';
  }

  readonly exemplos = [
    'Meu filho começou a pular no ônibus em movimento',
    'Minha filha está muito incomodada com o barulho',
    'Mudaram o combinado e agora ela está muito angustiada',
  ];
}
