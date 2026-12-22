import {
  Component,
  ElementRef,
  OnDestroy,
  afterRenderEffect,
  computed,
  effect,
  inject,
  signal,
  viewChild,
} from '@angular/core';
import { CommonModule } from '@angular/common';

import { GuiaService } from '../../core/guia.service';

interface Caixa {
  top: number;
  left: number;
  width: number;
  height: number;
}

type Lado = 'direita' | 'esquerda' | 'abaixo' | 'acima' | 'centro';

const FOLGA = 8; // espaço entre o alvo e a borda do destaque
const LARGURA_BALAO = 340;
const MARGEM_TELA = 16;
const RAIO = 16; // cantos arredondados do destaque

/**
 * Sobreposição do guia condutor (CDU026): escurece a tela, recorta um
 * destaque em volta do elemento do passo atual e mostra o balão do Gui com
 * uma seta apontando para ele.
 */
@Component({
  selector: 'app-guia-tour',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './guia-tour.html',
  styleUrl: './guia-tour.css',
  host: {
    '(document:keydown)': 'aoTeclar($event)',
    '(window:resize)': 'medir()',
  },
})
export class GuiaTourComponent implements OnDestroy {
  readonly guia = inject(GuiaService);

  private readonly balao = viewChild<ElementRef<HTMLElement>>('balao');

  /** Posição do elemento destacado (null = passo sem alvo, balão no centro). */
  readonly alvo = signal<Caixa | null>(null);
  readonly alturaBalao = signal(220);
  private relogio: ReturnType<typeof setInterval> | null = null;
  private limiteEspera = 0;
  private focoAnterior: HTMLElement | null = null;
  private readonly passoPronto = signal<string | null>(null);
  readonly visivel = computed(
    () => !this.guia.navegando() && this.passoPronto() === this.guia.passoAtual()?.id,
  );
  readonly tela = signal({ largura: window.innerWidth, altura: window.innerHeight });
  private passoMedido: string | null = null;

  readonly destaque = computed(() => {
    const a = this.alvo();
    if (!a) return null;
    return {
      top: a.top - FOLGA,
      left: a.left - FOLGA,
      width: a.width + FOLGA * 2,
      height: a.height + FOLGA * 2,
    };
  });

  /** Caminho SVG: a tela inteira menos um retângulo arredondado em volta do alvo. */
  readonly mascara = computed(() => {
    const { largura: w, altura: h } = this.tela();
    const tela = `M0 0H${w}V${h}H0Z`;
    const d = this.destaque();
    if (!d) return tela;
    const r = Math.min(RAIO, d.width / 2, d.height / 2);
    const { left: x, top: y, width: lw, height: lh } = d;
    const furo =
      `M${x + r} ${y}H${x + lw - r}A${r} ${r} 0 0 1 ${x + lw} ${y + r}` +
      `V${y + lh - r}A${r} ${r} 0 0 1 ${x + lw - r} ${y + lh}` +
      `H${x + r}A${r} ${r} 0 0 1 ${x} ${y + lh - r}` +
      `V${y + r}A${r} ${r} 0 0 1 ${x + r} ${y}Z`;
    return tela + furo;
  });

  /** Onde o balão fica em relação ao alvo, conforme o espaço disponível. */
  readonly lado = computed<Lado>(() => {
    const d = this.destaque();
    if (!d) return 'centro';
    const { largura, altura } = this.tela();
    if (largura < 640) {
      return d.top + d.height + this.alturaBalao() + 24 < altura ? 'abaixo' : 'acima';
    }
    if (d.left + d.width + LARGURA_BALAO + 32 < largura && d.width < largura / 2) return 'direita';
    if (d.top + d.height + this.alturaBalao() + 24 < altura) return 'abaixo';
    if (d.top - this.alturaBalao() - 24 > 0) return 'acima';
    if (d.left - LARGURA_BALAO - 32 > 0) return 'esquerda';
    // Alvo grande: fica do lado com mais espaço, encostado na borda da tela.
    return altura - (d.top + d.height) >= d.top ? 'abaixo' : 'acima';
  });

  readonly posicaoBalao = computed(() => {
    const d = this.destaque();
    const lado = this.lado();
    const { largura: larguraTela, altura: alturaTela } = this.tela();
    const largura = Math.min(LARGURA_BALAO, larguraTela - MARGEM_TELA * 2);
    const limitarX = (x: number) =>
      Math.max(MARGEM_TELA, Math.min(x, larguraTela - largura - MARGEM_TELA));
    const limitarY = (y: number) =>
      Math.max(MARGEM_TELA, Math.min(y, alturaTela - this.alturaBalao() - MARGEM_TELA));

    if (!d || lado === 'centro') {
      return {
        left: (larguraTela - largura) / 2,
        top: limitarY((alturaTela - this.alturaBalao()) / 2),
        width: largura,
      };
    }
    switch (lado) {
      case 'direita':
        return {
          left: d.left + d.width + 20,
          top: limitarY(d.top + d.height / 2 - 40),
          width: largura,
        };
      case 'esquerda':
        return {
          left: d.left - largura - 20,
          top: limitarY(d.top + d.height / 2 - 40),
          width: largura,
        };
      case 'abaixo':
        return {
          left: limitarX(d.left + d.width / 2 - largura / 2),
          top: limitarY(d.top + d.height + 18),
          width: largura,
        };
      default:
        return {
          left: limitarX(d.left + d.width / 2 - largura / 2),
          top: limitarY(d.top - this.alturaBalao() - 18),
          width: largura,
        };
    }
  });

  /** Posição da seta: aponta para o centro do alvo, presa à borda do balão. */
  readonly posicaoSeta = computed(() => {
    const d = this.destaque();
    const b = this.posicaoBalao();
    const lado = this.lado();
    if (!d || lado === 'centro') return null;
    if (lado === 'direita' || lado === 'esquerda') {
      const y = Math.max(18, Math.min(d.top + d.height / 2 - b.top, this.alturaBalao() - 18));
      return { top: y, left: lado === 'direita' ? -7 : b.width - 7 };
    }
    const x = Math.max(18, Math.min(d.left + d.width / 2 - b.left, b.width - 18));
    return { left: x, top: lado === 'abaixo' ? -7 : this.alturaBalao() - 7 };
  });

  constructor() {
    effect(() => {
      const ativo = this.guia.ativo();
      const passo = this.guia.passoAtual();
      const navegando = this.guia.navegando();
      this.pararRelogio();
      this.passoPronto.set(null);
      this.alvo.set(null);
      if (!ativo || !passo) {
        this.focoAnterior?.focus({ preventScroll: true });
        this.focoAnterior = null;
        return;
      }
      if (!this.focoAnterior && document.activeElement instanceof HTMLElement) {
        this.focoAnterior = document.activeElement;
      }
      if (navegando) return;
      this.passoMedido = null;
      this.limiteEspera = performance.now() + 750;
      this.relogio = setInterval(() => this.medir(), 60);
    });

    afterRenderEffect(() => {
      if (this.visivel()) this.balao()?.nativeElement.focus({ preventScroll: true });
    });
  }

  ngOnDestroy(): void {
    this.pararRelogio();
  }

  medir(): void {
    const passo = this.guia.passoAtual();
    if (!this.guia.ativo() || !passo || this.guia.navegando()) return;

    const largura = window.innerWidth;
    const altura = window.innerHeight;
    const tela = this.tela();
    if (tela.largura !== largura || tela.altura !== altura) this.tela.set({ largura, altura });

    const balao = this.balao()?.nativeElement;
    if (!balao) return;
    this.alturaBalao.set(balao.offsetHeight);

    const elemento =
      passo.alvo && this.guia.rotaDisponivel() ? this.encontrarAlvo(passo.alvo) : null;
    if (!elemento) {
      this.alvo.set(null);
      if (!passo.alvo || !this.guia.rotaDisponivel() || performance.now() >= this.limiteEspera) {
        this.passoPronto.set(passo.id);
      }
      return;
    }

    if (this.passoMedido !== passo.id) {
      this.passoMedido = passo.id;
      const alto = elemento.getBoundingClientRect().height > altura * 0.35;
      elemento.scrollIntoView({
        block: alto ? 'start' : 'center',
        inline: 'nearest',
        behavior: 'instant',
      });
    }
    const r = elemento.getBoundingClientRect();
    const top = Math.max(r.top, 0);
    const left = Math.max(r.left, 0);
    const width = Math.min(r.right, largura) - left;
    const height = Math.min(r.bottom, altura) - top;
    const atual = this.alvo();
    if (width <= 0 || height <= 0) {
      this.alvo.set(null);
    } else if (
      !atual ||
      Math.abs(atual.top - top) > 0.5 ||
      Math.abs(atual.left - left) > 0.5 ||
      Math.abs(atual.width - width) > 0.5 ||
      Math.abs(atual.height - height) > 0.5
    ) {
      this.alvo.set({ top, left, width, height });
    }
    this.passoPronto.set(passo.id);
  }

  /** Mesmo `data-guia` pode existir no menu do computador e no do celular: usa o visível. */
  private encontrarAlvo(nome: string): HTMLElement | null {
    const candidatos = [...document.querySelectorAll<HTMLElement>(`[data-guia="${nome}"]`)];
    return (
      candidatos.find((el) => {
        const r = el.getBoundingClientRect();
        return (
          !el.closest('[aria-hidden="true"]') &&
          r.width > 0 &&
          r.height > 0 &&
          r.right > 0 &&
          r.left < window.innerWidth &&
          getComputedStyle(el).visibility === 'visible'
        );
      }) ?? null
    );
  }

  aoTeclar(evento: KeyboardEvent): void {
    if (!this.guia.ativo()) return;
    if (evento.key === 'Escape') {
      evento.preventDefault();
      this.guia.encerrar();
    } else if (!this.visivel()) {
      if (evento.key === 'Tab') evento.preventDefault();
    } else if (evento.key === 'Tab') {
      const balao = this.balao()?.nativeElement;
      const botoes = [
        ...(balao?.querySelectorAll<HTMLButtonElement>('button:not(:disabled)') ?? []),
      ];
      const atuais = botoes.indexOf(document.activeElement as HTMLButtonElement);
      if (atuais < 0 || (evento.shiftKey ? atuais === 0 : atuais === botoes.length - 1)) {
        evento.preventDefault();
        (evento.shiftKey ? botoes.at(-1) : botoes[0])?.focus();
      }
    } else if (evento.key === 'ArrowRight') {
      evento.preventDefault();
      this.guia.proximo();
    } else if (evento.key === 'ArrowLeft') {
      evento.preventDefault();
      this.guia.anterior();
    }
  }

  private pararRelogio(): void {
    if (this.relogio) clearInterval(this.relogio);
    this.relogio = null;
  }
}
