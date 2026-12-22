import { Component, inject, input, output, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import {
  AdministracaoDoPerfil,
  PerfisService,
  SancaoDoPerfil,
} from '../../services/perfis.service';
import { mensagemDoErro } from '../denunciar-usuario/denunciar-usuario';

/**
 * O que só o administrador do TeVejo vê no perfil de uma pessoa: a situação da conta,
 * as ações (restringir, banir, revogar), o log de sanções com o motivo e as denúncias recebidas.
 */
@Component({
  selector: 'app-administracao-perfil',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <section
      class="tv-card p-6 space-y-5"
      aria-labelledby="titulo-administracao"
      style="border: 1px solid var(--color-tv-warning);"
    >
      <div class="flex flex-wrap items-center justify-between gap-3">
        <h2 id="titulo-administracao" class="font-semibold">Administração da conta</h2>
        <span class="tv-badge" [ngClass]="classeDaSituacao()">{{ rotuloDaSituacao() }}</span>
      </div>
      <p class="text-sm" style="color: var(--color-tv-muted-fg);">
        Só administradores do TeVejo veem esta área. Tudo o que for feito aqui fica registrado no
        histórico.
      </p>

      @if (erro(); as msg) {
        <div class="tv-alert tv-alert-error" role="alert">
          <i class="fas fa-circle-exclamation mt-[2px]" aria-hidden="true"></i>
          <span>{{ msg }}</span>
        </div>
      }

      <!-- Sanção em vigor: dá para revogar -->
      @if (sancaoAtiva(); as s) {
        <div class="space-y-2 p-4 rounded-2xl tv-alert-warning">
          <p class="font-semibold">
            {{ s.tipo === 'banir' ? 'Banimento em vigor' : 'Restrição em vigor' }}
          </p>
          <p class="text-sm">Motivo: {{ s.motivo }}</p>
          @if (s.expira_em) {
            <p class="text-sm">
              Termina em {{ s.expira_em | date: "dd/MM/yyyy 'às' HH:mm" : '' : 'pt-BR' }}.
            </p>
          }
          <label class="tv-label" for="adm-revogar-motivo">Motivo para revogar (opcional)</label>
          <input
            id="adm-revogar-motivo"
            class="tv-input"
            type="text"
            [(ngModel)]="motivoRevogacao"
            maxlength="500"
          />
          <button
            type="button"
            class="tv-btn tv-btn-secondary"
            (click)="revogar(s)"
            [disabled]="enviando()"
          >
            Revogar {{ s.tipo === 'banir' ? 'banimento' : 'restrição' }}
          </button>
        </div>
      }

      <!-- Aplicar uma sanção nova -->
      @if (administracao().situacao !== 'banida') {
        <form class="space-y-3" (ngSubmit)="pedirOuAplicar()">
          <h3 class="font-medium">Aplicar uma sanção</h3>
          <div class="grid gap-3 sm:grid-cols-2">
            <div>
              <label class="tv-label" for="adm-tipo">O que fazer</label>
              <select
                id="adm-tipo"
                name="tipo"
                class="tv-input"
                [(ngModel)]="tipo"
                (ngModelChange)="confirmando.set(false)"
              >
                <option value="restringir">Restringir (só pode ler)</option>
                <option value="banir">Banir (não consegue entrar)</option>
              </select>
            </div>
            @if (tipo === 'restringir') {
              <div>
                <label class="tv-label" for="adm-dias">Por quantos dias</label>
                <input
                  id="adm-dias"
                  name="dias"
                  class="tv-input"
                  type="number"
                  min="1"
                  max="365"
                  [(ngModel)]="dias"
                />
              </div>
            }
          </div>
          <div>
            <label class="tv-label" for="adm-motivo"
              >Motivo (a pessoa vai ver) <span class="tv-required">*</span></label
            >
            <textarea
              id="adm-motivo"
              name="motivo"
              rows="3"
              class="tv-input"
              maxlength="500"
              [(ngModel)]="motivo"
              placeholder="Explique com calma e de forma clara."
            ></textarea>
            <span class="tv-contador">{{ motivo.length }}/500</span>
          </div>

          @if (confirmando()) {
            <div class="tv-alert tv-alert-error" role="alert">
              <i class="fas fa-triangle-exclamation mt-[2px]" aria-hidden="true"></i>
              <span>Banir impede a pessoa de entrar até alguém revogar. Tem certeza?</span>
            </div>
          }

          <div class="flex justify-end gap-2">
            @if (confirmando()) {
              <button
                type="button"
                class="tv-btn tv-btn-secondary"
                (click)="confirmando.set(false)"
              >
                Voltar
              </button>
            }
            <button type="submit" class="tv-btn tv-btn-danger" [disabled]="enviando()">
              {{
                enviando()
                  ? 'Aplicando…'
                  : confirmando()
                    ? 'Sim, banir'
                    : tipo === 'banir'
                      ? 'Banir'
                      : 'Restringir'
              }}
            </button>
          </div>
        </form>
      }

      <!-- O log -->
      <div class="space-y-2">
        <h3 class="font-medium">Histórico de sanções</h3>
        @if (!administracao().sancoes.length) {
          <p class="text-sm">Nenhuma sanção até agora.</p>
        }
        <ul class="space-y-3">
          @for (s of administracao().sancoes; track s.id) {
            <li class="space-y-0.5 pb-3" style="border-bottom: 1px solid var(--tv-border-blue);">
              <p class="font-medium">
                {{ s.tipo === 'banir' ? 'Banimento' : 'Restrição' }}
                <span class="tv-badge" [ngClass]="s.ativa ? 'tv-badge-danger' : ''">{{
                  estadoDaSancao(s)
                }}</span>
              </p>
              <p class="text-sm break-words">Motivo: {{ s.motivo }}</p>
              <p class="text-xs" style="color: var(--color-tv-muted-fg);">
                Por {{ s.aplicada_por || 'um administrador' }} em
                {{ s.criada_em | date: "dd/MM/yyyy 'às' HH:mm" : '' : 'pt-BR' }}
                @if (s.expira_em) {
                  · até {{ s.expira_em | date: 'dd/MM/yyyy' : '' : 'pt-BR' }}
                }
              </p>
              @if (s.revogada_em) {
                <p class="text-xs" style="color: var(--color-tv-muted-fg);">
                  Revogada por {{ s.revogada_por || 'um administrador' }} em
                  {{ s.revogada_em | date: "dd/MM/yyyy 'às' HH:mm" : '' : 'pt-BR' }}
                  @if (s.motivo_revogacao) {
                    : {{ s.motivo_revogacao }}
                  }
                </p>
              }
            </li>
          }
        </ul>
      </div>

      <!-- Denúncias contra esta conta -->
      <div class="space-y-2">
        <h3 class="font-medium">Denúncias recebidas</h3>
        @if (!administracao().denuncias.length) {
          <p class="text-sm">Nenhuma denúncia.</p>
        }
        <ul class="space-y-3">
          @for (d of administracao().denuncias; track d.id) {
            <li class="space-y-0.5 pb-3" style="border-bottom: 1px solid var(--tv-border-blue);">
              <p class="font-medium">
                {{ d.motivo }}
                <span
                  class="tv-badge"
                  [ngClass]="d.status === 'pendente' ? 'tv-badge-danger' : ''"
                  >{{ d.status === 'pendente' ? 'Pendente' : 'Analisada' }}</span
                >
              </p>
              @if (d.detalhe) {
                <p class="text-sm break-words">{{ d.detalhe }}</p>
              }
              <p class="text-xs" style="color: var(--color-tv-muted-fg);">
                Denunciada por {{ d.denunciante || 'uma conta removida' }} em
                {{ d.criado_em | date: "dd/MM/yyyy 'às' HH:mm" : '' : 'pt-BR' }}
              </p>
            </li>
          }
        </ul>
      </div>
    </section>
  `,
})
export class AdministracaoPerfilComponent {
  private perfis = inject(PerfisService);

  readonly perfilId = input.required<number>();
  readonly administracao = input.required<AdministracaoDoPerfil>();
  readonly atualizado = output<AdministracaoDoPerfil>();

  tipo: 'restringir' | 'banir' = 'restringir';
  dias = 7;
  motivo = '';
  motivoRevogacao = '';
  readonly enviando = signal(false);
  readonly confirmando = signal(false);
  readonly erro = signal<string | null>(null);

  sancaoAtiva(): SancaoDoPerfil | null {
    const id = this.administracao().sancao_ativa_id;
    return this.administracao().sancoes.find((s) => s.id === id) ?? null;
  }

  rotuloDaSituacao(): string {
    const s = this.administracao().situacao;
    return s === 'banida' ? 'Conta banida' : s === 'restrita' ? 'Conta restrita' : 'Conta ativa';
  }

  classeDaSituacao(): string {
    return this.administracao().situacao === 'ativa' ? 'tv-badge-success' : 'tv-badge-danger';
  }

  estadoDaSancao(s: SancaoDoPerfil): string {
    if (s.revogada_em) return 'Revogada';
    return s.ativa ? 'Em vigor' : 'Terminou';
  }

  /** Banir pede uma segunda confirmação; restringir aplica direto. */
  pedirOuAplicar(): void {
    if (this.motivo.trim().length < 5) {
      this.erro.set('Escreva o motivo, com pelo menos 5 letras.');
      return;
    }
    if (this.tipo === 'banir' && !this.confirmando()) {
      this.erro.set(null);
      this.confirmando.set(true);
      return;
    }
    this.aplicar();
  }

  private aplicar(): void {
    this.erro.set(null);
    this.enviando.set(true);
    const sancao =
      this.tipo === 'restringir'
        ? { tipo: this.tipo, motivo: this.motivo.trim(), duracao_dias: Number(this.dias) }
        : { tipo: this.tipo, motivo: this.motivo.trim() };
    this.perfis.sancionar(this.perfilId(), sancao).subscribe({
      next: (dados) => this.depoisDeSalvar(dados),
      error: (err) => this.falhar(err),
    });
  }

  revogar(sancao: SancaoDoPerfil): void {
    this.erro.set(null);
    this.enviando.set(true);
    this.perfis.revogar(sancao.id, this.motivoRevogacao.trim()).subscribe({
      next: (dados) => this.depoisDeSalvar(dados),
      error: (err) => this.falhar(err),
    });
  }

  private depoisDeSalvar(dados: AdministracaoDoPerfil): void {
    this.enviando.set(false);
    this.confirmando.set(false);
    this.motivo = '';
    this.motivoRevogacao = '';
    this.atualizado.emit(dados);
  }

  private falhar(err: { status?: number; error?: unknown }): void {
    this.enviando.set(false);
    this.confirmando.set(false);
    this.erro.set(mensagemDoErro(err));
  }
}
