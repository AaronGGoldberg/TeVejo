import {
  AfterViewInit,
  Component,
  DestroyRef,
  ElementRef,
  QueryList,
  ViewChildren,
  computed,
  inject,
  signal,
} from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';

import { AuthService } from '../../core/auth.service';

export type Cena = 'silencio' | 'etapas' | 'aviso';

const CHAVE_PAUSA = 'tv-home-pausado';

/** Escolha salva; sem escolha, começa pausado para quem pediu menos movimento. */
function lerPausaSalva(): boolean {
  try {
    const salvo = localStorage.getItem(CHAVE_PAUSA);
    if (salvo !== null) return salvo === '1';
  } catch {
    /* armazenamento indisponível */
  }
  return typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
}

/**
 * CDU028 - Visualizar Página Inicial: a história da oficina de gravura,
 * os caminhos da plataforma e o convite para participar.
 */
@Component({
  selector: 'app-inicio',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './inicio.html',
})
export class InicioComponent implements AfterViewInit {
  private auth = inject(AuthService);
  private destroyRef = inject(DestroyRef);

  @ViewChildren('capitulo') private capitulos!: QueryList<ElementRef<HTMLElement>>;

  readonly logado = computed(() => !!this.auth.username());
  readonly podeCriarComunidade = computed(() => this.auth.isConvivente());

  /** CDU021: confirmação mostrada depois que a conta é excluída. */
  readonly mensagem: string | null =
    (typeof history !== 'undefined' && (history.state?.mensagem as string | undefined)) || null;

  readonly primeiroNome = computed(() => {
    const p = this.auth.perfil();
    const nome = (p?.nome || this.auth.username() || '').trim();
    return nome.split(' ')[0];
  });

  readonly cenas: Cena[] = ['silencio', 'etapas', 'aviso'];
  /** Cena do capítulo que está no meio da tela; muda a ilustração e a cor da seção. */
  readonly cena = signal<Cena>('silencio');

  /** Animações pausadas pelo usuário (WCAG 2.2.2); lembrado neste navegador. */
  readonly pausado = signal(lerPausaSalva());

  alternarAnimacao(): void {
    const novo = !this.pausado();
    this.pausado.set(novo);
    try {
      localStorage.setItem(CHAVE_PAUSA, novo ? '1' : '0');
    } catch {
      /* vale só nesta visita */
    }
  }

  irPara(alvo: HTMLElement): void {
    alvo.scrollIntoView({ behavior: this.pausado() ? 'auto' : 'smooth', block: 'start' });
  }

  ngAfterViewInit(): void {
    if (typeof IntersectionObserver === 'undefined') {
      this.capitulos.forEach((c) => c.nativeElement.classList.add('visto'));
      return;
    }

    // A conteúdo rola dentro do <main> do shell, não na janela: o observer
    // usa a viewport, então funciona com qualquer contêiner de rolagem.
    const olhoCena = new IntersectionObserver(
      (entradas) => {
        for (const en of entradas) {
          if (en.isIntersecting) this.cena.set(en.target.getAttribute('data-cena') as Cena);
        }
      },
      { rootMargin: '-50% 0px -50% 0px' },
    );
    const olhoEntrada = new IntersectionObserver(
      (entradas) => {
        for (const en of entradas) {
          if (en.isIntersecting) {
            en.target.classList.add('visto');
            olhoEntrada.unobserve(en.target);
          }
        }
      },
      { rootMargin: '0px 0px -12% 0px' },
    );

    this.capitulos.forEach(({ nativeElement }) => {
      olhoCena.observe(nativeElement);
      olhoEntrada.observe(nativeElement);
    });
    this.destroyRef.onDestroy(() => {
      olhoCena.disconnect();
      olhoEntrada.disconnect();
    });
  }
}
