import { ItemSalvoComponent } from '../../shared/item-salvo/item-salvo';
import { Component, OnInit, computed, effect, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { toSignal } from '@angular/core/rxjs-interop';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { map } from 'rxjs';

import { AuthService } from '../../core/auth.service';
import { ConteudoEducacional, ConteudoService } from '../../services/conteudo.service';
import { Tag, TagsService } from '../../services/tags.service';
import { CorDaMarcaPipe, IniciaisPipe, TomDaMarcaPipe } from '../../shared/marca';
import { TextoSimplesPipe } from '../../shared/texto-rico/texto-rico';
import { GuiasVisuaisComponent } from '../../shared/guias/guias-visuais';

export type AbaConteudos = 'artigos' | 'guias';
const ABAS: AbaConteudos[] = ['artigos', 'guias'];

@Component({
  selector: 'app-conteudo-educacional',
  standalone: true,
  imports: [
    ItemSalvoComponent,
    CommonModule,
    FormsModule,
    RouterLink,
    CorDaMarcaPipe,
    IniciaisPipe,
    TomDaMarcaPipe,
    TextoSimplesPipe,
    GuiasVisuaisComponent,
  ],
  templateUrl: './conteudo-educacional.html',
  styleUrl: './conteudo-educacional.css',
})
export class ConteudoEducacionalComponent implements OnInit {
  private conteudoService = inject(ConteudoService);
  private tagsService = inject(TagsService);
  private auth = inject(AuthService);
  private rota = inject(ActivatedRoute);
  private router = inject(Router);

  readonly isCurador = this.auth.isCurador;

  /** Aba aberta, guardada no endereço (`?aba=guias`) para poder ser compartilhada. */
  readonly aba = toSignal(
    this.rota.queryParamMap.pipe(
      map((p): AbaConteudos => (p.get('aba') === 'guias' ? 'guias' : 'artigos')),
    ),
    { initialValue: 'artigos' as AbaConteudos },
  );
  readonly naAbaGuias = computed(() => this.aba() === 'guias');

  conteudos = signal<ConteudoEducacional[]>([]);
  tags = signal<Tag[]>([]);
  tagSelecionada = signal<number | null>(null);
  busca = signal('');
  carregando = signal(false);
  erro = signal<string | null>(null);

  readonly salvos = signal<ConteudoEducacional[]>([]);
  readonly erroSalvos = signal(false);

  constructor() {
    effect((limpar) => {
      const usuario = this.auth.username();
      const aba = this.aba();
      this.salvos.set([]);
      this.erroSalvos.set(false);
      if (!usuario || aba !== 'artigos') return;

      const pedido = this.conteudoService.listarSalvos().subscribe({
        next: (artigos) => this.salvos.set(artigos),
        error: () => this.erroSalvos.set(true),
      });
      limpar(() => pedido.unsubscribe());
    });
  }

  ngOnInit(): void {
    this.carregar();
    this.tagsService.listar().subscribe({
      next: (tags) => this.tags.set(tags),
      error: () => this.tags.set([]),
    });
  }

  carregar(): void {
    this.carregando.set(true);
    this.erro.set(null);
    this.conteudoService.listar().subscribe({
      next: (lista) => {
        this.conteudos.set(lista);
        this.carregando.set(false);
      },
      error: (err) => {
        this.erro.set(
          err?.status === 401
            ? 'Sessão expirada. Faça login novamente.'
            : 'Não foi possível carregar os conteúdos.',
        );
        this.carregando.set(false);
      },
    });
  }

  trocarAba(aba: AbaConteudos, focar = false): void {
    this.router.navigate([], {
      relativeTo: this.rota,
      queryParams: { aba: aba === 'guias' ? 'guias' : null },
      queryParamsHandling: 'merge',
      replaceUrl: true,
    });
    if (focar) document.getElementById(`aba-${aba}`)?.focus();
  }

  /** Setas, Home e End movem entre as abas (padrão de abas acessíveis). */
  teclaNaAba(evento: KeyboardEvent): void {
    const atual = ABAS.indexOf(this.aba());
    const destino: Record<string, number> = {
      ArrowRight: (atual + 1) % ABAS.length,
      ArrowLeft: (atual - 1 + ABAS.length) % ABAS.length,
      Home: 0,
      End: ABAS.length - 1,
    };
    if (!(evento.key in destino)) return;
    evento.preventDefault();
    this.trocarAba(ABAS[destino[evento.key]], true);
  }

  filtrar(tagId: number | null): void {
    this.tagSelecionada.set(tagId);
  }

  get conteudosFiltrados(): ConteudoEducacional[] {
    const tagId = this.tagSelecionada();
    const termo = this.busca().trim().toLowerCase();
    return this.conteudos().filter((c) => {
      if (tagId !== null && !c.tipos.some((t) => t.id === tagId)) return false;
      if (!termo) return true;
      return [
        c.titulo,
        c.fonte,
        c.descricao,
        c.curador?.nome ?? '',
        ...c.tipos.map((t) => t.nome),
      ].some((campo) => campo.toLowerCase().includes(termo));
    });
  }
}
