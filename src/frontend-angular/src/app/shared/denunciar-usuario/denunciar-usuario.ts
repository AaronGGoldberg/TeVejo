import {
  AfterViewInit,
  Component,
  ElementRef,
  inject,
  input,
  output,
  signal,
  viewChild,
} from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { PerfisService } from '../../services/perfis.service';
import { LIMITES } from '../limites';

export const MOTIVOS_DENUNCIA_DE_PESSOA = [
  'Ofensas ou assédio',
  'Spam ou propaganda',
  'Se passa por outra pessoa',
  'Comportamento perigoso',
  'Outro motivo',
];

/** Denunciar uma pessoa (a conta dela), e não uma postagem. Vai para os administradores do TeVejo. */
@Component({
  selector: 'app-denunciar-usuario',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div
      class="fixed inset-0 z-[60] flex items-center justify-center p-4 tv-fade-in"
      style="background: rgba(18,18,20,0.5);"
      (click)="fechar.emit()"
      (keydown.escape)="fechar.emit()"
      role="dialog"
      aria-modal="true"
      aria-labelledby="den-usuario-titulo"
    >
      <div
        class="w-full max-w-md p-6 sm:p-7 space-y-5 tv-card tv-card-marca tv-scale-in"
        style="box-shadow: var(--tv-shadow-lg);"
        (click)="$event.stopPropagation()"
      >
        <div class="flex items-start justify-between gap-3">
          <div class="space-y-1">
            <p class="tv-page-eyebrow">Reportar</p>
            <h2 id="den-usuario-titulo" class="tv-section-title" style="font-size: 1.35rem;">
              Denunciar pessoa
            </h2>
          </div>
          <button
            type="button"
            (click)="fechar.emit()"
            aria-label="Fechar"
            class="tv-btn tv-btn-ghost tv-btn-icone"
          >
            <i class="fas fa-times" aria-hidden="true"></i>
          </button>
        </div>

        @if (!enviado()) {
          <p class="text-sm" style="color: var(--color-tv-muted-fg);">
            Você está denunciando <strong>{{ alvoNome() }}</strong
            >. A equipe do TeVejo vai analisar. A pessoa denunciada não vê quem fez a denúncia.
          </p>

          <div>
            <label class="tv-label" for="den-usuario-motivo"
              >Motivo <span class="tv-required">*</span></label
            >
            <select #seletor id="den-usuario-motivo" [(ngModel)]="motivo" class="tv-input">
              <option value="">Escolha um motivo</option>
              @for (m of motivos; track m) {
                <option [value]="m">{{ m }}</option>
              }
            </select>
          </div>

          <div>
            <label class="tv-label" for="den-usuario-detalhe">Quer contar mais? (opcional)</label>
            <textarea
              id="den-usuario-detalhe"
              rows="4"
              [(ngModel)]="detalhe"
              [maxlength]="limites.denunciaDetalhe"
              placeholder="O que aconteceu? Isso ajuda a equipe a entender."
              class="tv-input"
            ></textarea>
            <span class="tv-contador">{{ detalhe.length }}/{{ limites.denunciaDetalhe }}</span>
          </div>

          @if (erro(); as msg) {
            <div class="tv-alert tv-alert-error" role="alert">
              <i class="fas fa-circle-exclamation mt-[2px]" aria-hidden="true"></i>
              <span>{{ msg }}</span>
            </div>
          }

          <div class="flex justify-end gap-2">
            <button type="button" (click)="fechar.emit()" class="tv-btn tv-btn-secondary">
              Cancelar
            </button>
            <button
              type="button"
              (click)="enviar()"
              [disabled]="enviando()"
              class="tv-btn tv-btn-danger"
            >
              {{ enviando() ? 'Enviando…' : 'Enviar denúncia' }}
            </button>
          </div>
        } @else {
          <div class="tv-alert tv-alert-success" role="status">
            <i class="fas fa-check-circle mt-[2px]" aria-hidden="true"></i>
            <span>Denúncia enviada. A equipe do TeVejo vai analisar. Obrigado por avisar.</span>
          </div>
          <div class="flex justify-end">
            <button type="button" (click)="fechar.emit()" class="tv-btn tv-btn-primary">
              Fechar
            </button>
          </div>
        }
      </div>
    </div>
  `,
})
export class DenunciarUsuarioComponent implements AfterViewInit {
  private perfis = inject(PerfisService);

  readonly alvoId = input.required<number>();
  readonly alvoNome = input.required<string>();
  readonly fechar = output<void>();

  private seletor = viewChild<ElementRef<HTMLSelectElement>>('seletor');

  readonly limites = LIMITES;
  readonly motivos = MOTIVOS_DENUNCIA_DE_PESSOA;
  motivo = '';
  detalhe = '';
  readonly enviando = signal(false);
  readonly enviado = signal(false);
  readonly erro = signal<string | null>(null);

  ngAfterViewInit(): void {
    this.seletor()?.nativeElement.focus();
  }

  enviar(): void {
    if (!this.motivo) {
      this.erro.set('Escolha um motivo para denunciar.');
      return;
    }
    this.erro.set(null);
    this.enviando.set(true);
    this.perfis.denunciar(this.alvoId(), this.motivo, this.detalhe.trim()).subscribe({
      next: () => {
        this.enviando.set(false);
        this.enviado.set(true);
      },
      error: (err) => {
        this.enviando.set(false);
        this.erro.set(mensagemDoErro(err));
      },
    });
  }
}

/** Junta as mensagens que a API devolve (lista, texto ou objeto) numa frase só. */
export function mensagemDoErro(err: { status?: number; error?: unknown }): string {
  const corpo = err?.error;
  if (corpo && typeof corpo === 'object') {
    const partes = Object.values(corpo as Record<string, unknown>)
      .flat()
      .filter((v) => typeof v === 'string');
    if (partes.length) return partes.join(' ');
  }
  if (err?.status === 401 || err?.status === 403) return 'Você não tem permissão para fazer isso.';
  return 'Não foi possível enviar agora. Tente de novo em instantes.';
}
