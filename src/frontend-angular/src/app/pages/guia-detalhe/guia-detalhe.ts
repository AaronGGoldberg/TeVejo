import { DOCUMENT, DatePipe } from '@angular/common';
import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';

import { AcessibilidadeService } from '../../core/acessibilidade.service';
import { GuiasPessoaisService } from '../../core/guias-pessoais.service';
import { LeituraService } from '../../core/leitura.service';
import {
  FOCOS,
  Guia,
  GuiasVisuaisService,
  ProgressoRotina,
  rotuloCaminho,
} from '../../services/guias-visuais.service';
import { CartaoGuiaComponent } from '../../shared/guias/cartao-guia';

export type ModoGuia = 'todos' | 'um';
export const CHAVE_MODO = 'tevejo-guias-modo';

/** Detalhe de um guia ou rotina visual (CDU-033). */
@Component({
  selector: 'app-guia-detalhe',
  imports: [RouterLink, DatePipe, CartaoGuiaComponent],
  templateUrl: './guia-detalhe.html',
})
export class GuiaDetalheComponent implements OnInit {
  private rota = inject(ActivatedRoute);
  private api = inject(GuiasVisuaisService);
  private leitura = inject(LeituraService);
  private acessibilidade = inject(AcessibilidadeService);
  private storage = inject(DOCUMENT).defaultView?.localStorage;
  readonly pessoais = inject(GuiasPessoaisService);

  readonly guia = signal<Guia | null>(null);
  readonly carregando = signal(true);
  readonly erro = signal<string | null>(null);
  readonly aviso = signal<string | null>(null);

  readonly modo = signal<ModoGuia>(this.lerModo());
  readonly indice = signal(0);
  readonly progresso = signal<ProgressoRotina>({ passos_concluidos: [], passo_atual: 0 });

  readonly passos = computed(() => this.guia()?.passos ?? []);
  readonly ehRotina = computed(() => this.guia()?.caminho === 'rotina');
  readonly ehAconteceu = computed(() => this.guia()?.caminho === 'aconteceu');
  readonly passoAtual = computed(() => this.passos()[this.indice()] ?? null);
  readonly feitos = computed(() => new Set(this.progresso().passos_concluidos));
  readonly totalFeitos = computed(
    () => this.passos().filter((p) => p.id && this.feitos().has(p.id)).length,
  );
  readonly percentual = computed(() =>
    this.passos().length ? Math.round((this.totalFeitos() / this.passos().length) * 100) : 0,
  );
  readonly temProgresso = computed(
    () => this.totalFeitos() > 0 || this.progresso().passo_atual > 0,
  );
  readonly favorito = computed(() => {
    const guia = this.guia();
    return !!guia && this.pessoais.favoritos().has(guia.id);
  });
  readonly foco = computed(() => FOCOS.find((f) => f.valor === this.guia()?.foco) ?? null);
  readonly movimentoReduzido = computed(() => this.acessibilidade.preferencias().movimentoReduzido);
  rotuloCaminho = rotuloCaminho;

  ngOnInit(): void {
    const id = Number(this.rota.snapshot.paramMap.get('id'));
    if (!Number.isSafeInteger(id) || id <= 0) {
      this.erro.set('Guia não encontrado.');
      this.carregando.set(false);
      return;
    }
    this.api.obter(id).subscribe({
      next: (guia) => {
        this.guia.set(guia);
        if (guia.caminho === 'rotina')
          this.progresso.set(this.pessoais.progresso(guia.id, guia.meu_progresso));
        this.carregando.set(false);
      },
      error: (err) => {
        this.erro.set(
          err?.status === 404 ? 'Guia não encontrado.' : 'Não foi possível carregar o guia.',
        );
        this.carregando.set(false);
      },
    });
  }

  trocarModo(modo: ModoGuia): void {
    this.modo.set(modo);
    try {
      this.storage?.setItem(CHAVE_MODO, modo);
    } catch {
      /* sem armazenamento: vale só nesta visita */
    }
  }

  irPara(indice: number): void {
    const limite = this.passos().length - 1;
    this.leitura.parar();
    this.indice.set(Math.max(0, Math.min(indice, limite)));
    if (this.ehRotina()) this.salvar({ ...this.progresso(), passo_atual: this.indice() });
  }

  continuar(): void {
    this.trocarModo('um');
    this.irPara(this.progresso().passo_atual);
  }

  recomecar(): void {
    this.indice.set(0);
    this.salvar({ passos_concluidos: [], passo_atual: 0 });
  }

  estaFeito(id: number | undefined): boolean {
    return !!id && this.feitos().has(id);
  }

  marcar(id: number | undefined, feito: boolean): void {
    if (!id) return;
    const ids = new Set(this.progresso().passos_concluidos);
    if (feito) ids.add(id);
    else ids.delete(id);
    // Retoma do primeiro cartão ainda não feito.
    const proximo = this.passos().findIndex((p) => p.id && !ids.has(p.id));
    this.salvar({ passos_concluidos: [...ids], passo_atual: proximo === -1 ? 0 : proximo });
  }

  feitoEProximo(): void {
    const passo = this.passoAtual();
    if (!passo?.id) return;
    this.marcar(passo.id, true);
    if (this.indice() < this.passos().length - 1) this.irPara(this.indice() + 1);
  }

  alternarFavorito(): void {
    const guia = this.guia();
    if (!guia) return;
    this.pessoais.favoritar(guia.id, !this.favorito()).subscribe({
      error: () => this.aviso.set('Não foi possível salvar o favorito. Tente de novo.'),
    });
  }

  private salvar(progresso: ProgressoRotina): void {
    const guia = this.guia();
    if (!guia || guia.caminho !== 'rotina') return;
    const anterior = this.progresso();
    this.progresso.set(progresso);
    this.pessoais.salvarProgresso(guia.id, progresso).subscribe({
      next: () => this.aviso.set(null),
      error: () => {
        this.progresso.set(anterior);
        this.aviso.set(
          'Não foi possível salvar o seu progresso. Verifique a conexão e tente de novo.',
        );
      },
    });
  }

  private lerModo(): ModoGuia {
    try {
      return this.storage?.getItem(CHAVE_MODO) === 'um' ? 'um' : 'todos';
    } catch {
      return 'todos';
    }
  }
}
