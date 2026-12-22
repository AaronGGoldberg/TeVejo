import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';

import {
  AcaoModeracao,
  AplicarAcaoPayload,
  Comunidade,
  ComunidadeService,
  MembroComunidade,
  ModeradorComunidade,
  TipoAcaoModeracao,
} from '../../services/comunidade.service';
import { LIMITES } from '../../shared/limites';
import { IniciaisPipe, TomDaMarcaPipe } from '../../shared/marca';

interface ModalState {
  membro: MembroComunidade;
  tipo: TipoAcaoModeracao;
}

interface HistoricoState {
  carregando: boolean;
  acoes: AcaoModeracao[] | null;
  erro: string | null;
}

@Component({
  selector: 'app-moderar-comunidade',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink, IniciaisPipe, TomDaMarcaPipe],
  templateUrl: './moderar-comunidade.html',
})
export class ModerarComunidadeComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private router = inject(Router);
  private comunidadeService = inject(ComunidadeService);

  comunidade = signal<Comunidade | null>(null);
  membros = signal<MembroComunidade[]>([]);
  moderadores = signal<ModeradorComunidade[]>([]);
  carregando = signal(false);
  erro = signal<string | null>(null);
  feedback = signal<string | null>(null);

  // Estado de gerenciamento de moderadores (Issue #347)
  salvandoModeradores = signal(false);
  erroModeradores = signal<string | null>(null);
  editandoModeradores = signal(false);
  selecionadosModeradores = signal<number[]>([]);

  modal = signal<ModalState | null>(null);
  justificativa = '';
  readonly limites = LIMITES;
  duracaoDias = 7;
  aplicando = signal(false);
  erroModal = signal<string | null>(null);

  /** Histórico carregado por membro (id → estado). */
  historicos = signal<Record<number, HistoricoState>>({});

  private comunidadeId = 0;

  /** Membros conviventes (exclui moderadores). */
  readonly membrosVisiveis = computed(() => this.membros().filter((m) => !m.is_moderador));

  /** Membros elegíveis para edição da lista de moderadores (todos exceto o criador). */
  readonly membrosEditaveisModeracao = computed(() => this.membros().filter((m) => !m.is_criador));

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    if (!Number.isFinite(id) || id <= 0) {
      this.router.navigate(['/comunidades']);
      return;
    }
    this.comunidadeId = id;
    this.carregarComunidade();
    this.carregarMembros();
    this.carregarModeradores();
  }

  carregarComunidade(): void {
    this.comunidadeService.detalhe(this.comunidadeId).subscribe({
      next: (c) => {
        this.comunidade.set(c);
        if (!c.is_moderador) {
          this.router.navigate(['/comunidades', this.comunidadeId]);
        }
      },
      error: () => this.erro.set('Não foi possível carregar a comunidade.'),
    });
  }

  carregarMembros(): void {
    this.carregando.set(true);
    this.comunidadeService.listarMembros(this.comunidadeId).subscribe({
      next: (lista) => {
        this.membros.set(lista);
        this.carregando.set(false);
      },
      error: (err) => {
        this.carregando.set(false);
        if (err?.status === 403) {
          this.router.navigate(['/comunidades', this.comunidadeId]);
        } else {
          this.erro.set('Não foi possível carregar os membros.');
        }
      },
    });
  }

  carregarModeradores(): void {
    this.comunidadeService.listarModeradores(this.comunidadeId).subscribe({
      next: (lista) => this.moderadores.set(lista),
      error: () => this.erroModeradores.set('Não foi possível carregar a equipe de moderação.'),
    });
  }

  // ----- Issue #347: Adicionar, Editar e Remover Moderadores -----

  promoverModerador(membro: MembroComunidade): void {
    if (this.salvandoModeradores()) return;
    this.salvandoModeradores.set(true);
    this.erroModeradores.set(null);

    this.comunidadeService.adicionarModerador(this.comunidadeId, membro.id).subscribe({
      next: (lista) => {
        this.moderadores.set(lista);
        this.salvandoModeradores.set(false);
        this.feedback.set(`${membro.nome || membro.username} agora é moderador(a) da comunidade.`);
        this.carregarMembros();
      },
      error: (err) => {
        this.salvandoModeradores.set(false);
        this.erroModeradores.set(
          this.extrairErro(err, 'Não foi possível adicionar este moderador.'),
        );
      },
    });
  }

  removerModerador(mod: ModeradorComunidade): void {
    if (mod.is_criador || this.salvandoModeradores()) return;
    this.salvandoModeradores.set(true);
    this.erroModeradores.set(null);

    this.comunidadeService.removerModerador(this.comunidadeId, mod.id).subscribe({
      next: () => {
        this.salvandoModeradores.set(false);
        this.feedback.set(`${mod.nome || mod.username} foi removido(a) da moderação.`);
        this.carregarModeradores();
        this.carregarMembros();
      },
      error: (err) => {
        this.salvandoModeradores.set(false);
        this.erroModeradores.set(this.extrairErro(err, 'Não foi possível remover este moderador.'));
      },
    });
  }

  iniciarEdicaoModeradores(): void {
    const idsAtuais = this.moderadores()
      .filter((m) => !m.is_criador)
      .map((m) => m.id);
    this.selecionadosModeradores.set(idsAtuais);
    this.erroModeradores.set(null);
    this.editandoModeradores.set(true);
  }

  cancelarEdicaoModeradores(): void {
    if (this.salvandoModeradores()) return;
    this.editandoModeradores.set(false);
    this.erroModeradores.set(null);
  }

  estaSelecionadoModerador(id: number): boolean {
    return this.selecionadosModeradores().includes(id);
  }

  alternarSelecaoModerador(id: number): void {
    this.selecionadosModeradores.update((ids) =>
      ids.includes(id) ? ids.filter((item) => item !== id) : [...ids, id],
    );
  }

  salvarEdicaoModeradores(): void {
    if (this.salvandoModeradores()) return;
    this.salvandoModeradores.set(true);
    this.erroModeradores.set(null);

    this.comunidadeService
      .atualizarModeradores(this.comunidadeId, this.selecionadosModeradores())
      .subscribe({
        next: (lista) => {
          this.moderadores.set(lista);
          this.salvandoModeradores.set(false);
          this.editandoModeradores.set(false);
          this.feedback.set('Equipe de moderadores atualizada com sucesso.');
          this.carregarMembros();
        },
        error: (err) => {
          this.salvandoModeradores.set(false);
          this.erroModeradores.set(
            this.extrairErro(err, 'Não foi possível atualizar os moderadores.'),
          );
        },
      });
  }

  // ----- CDU024: Restringir / Banir -----

  abrirModal(membro: MembroComunidade, tipo: TipoAcaoModeracao): void {
    this.justificativa = '';
    this.duracaoDias = 7;
    this.erroModal.set(null);
    this.modal.set({ membro, tipo });
  }

  fecharModal(): void {
    if (this.aplicando()) return;
    this.modal.set(null);
  }

  confirmar(): void {
    const state = this.modal();
    if (!state || this.aplicando()) return;

    const payload: AplicarAcaoPayload = {
      convivente_id: state.membro.id,
      tipo: state.tipo,
      justificativa: this.justificativa.trim(),
    };
    if (state.tipo === 'restringir') {
      payload.duracao_dias = this.duracaoDias;
    }

    // Validações locais antes de enviar
    if (state.tipo === 'banir' && !payload.justificativa) {
      this.erroModal.set('Justificativa é obrigatória para banimento.');
      return;
    }
    if (
      state.tipo === 'restringir' &&
      (!payload.duracao_dias || payload.duracao_dias <= 0 || payload.duracao_dias > 365)
    ) {
      this.erroModal.set('Informe uma duração entre 1 e 365 dias.');
      return;
    }

    this.aplicando.set(true);
    this.erroModal.set(null);
    this.comunidadeService.moderar(this.comunidadeId, payload).subscribe({
      next: (acao) => {
        this.aplicando.set(false);
        const alvoId = state.membro.id;
        this.modal.set(null);
        this.feedback.set(`${acao.tipo_display} aplicado(a) em ${acao.convivente}.`);
        // invalida histórico em cache do membro afetado
        this.historicos.update((map) => {
          const { [alvoId]: _, ...rest } = map;
          return rest;
        });
        this.carregarMembros();
      },
      error: (err) => {
        this.aplicando.set(false);
        this.erroModal.set(
          this.extrairErro(err, 'Não foi possível concluir a moderação. Tente novamente.'),
        );
      },
    });
  }

  limparFeedback(): void {
    this.feedback.set(null);
  }

  /** Abre/fecha o histórico de um membro. Carrega sob demanda na primeira abertura. */
  toggleHistorico(membro: MembroComunidade): void {
    const atual = this.historicos()[membro.id];
    if (atual) {
      // já aberto → fechar removendo do map
      this.historicos.update((map) => {
        const { [membro.id]: _, ...rest } = map;
        return rest;
      });
      return;
    }
    this.historicos.update((map) => ({
      ...map,
      [membro.id]: { carregando: true, acoes: null, erro: null },
    }));
    this.comunidadeService.historicoConvivente(this.comunidadeId, membro.id).subscribe({
      next: (acoes) => {
        this.historicos.update((map) => ({
          ...map,
          [membro.id]: { carregando: false, acoes, erro: null },
        }));
      },
      error: () => {
        this.historicos.update((map) => ({
          ...map,
          [membro.id]: {
            carregando: false,
            acoes: null,
            erro: 'Não foi possível carregar o histórico.',
          },
        }));
      },
    });
  }

  historicoDe(id: number): HistoricoState | null {
    return this.historicos()[id] ?? null;
  }

  private extrairErro(err: any, fallback: string): string {
    const msg = err?.error?.erro;
    if (typeof msg === 'string') return msg;
    if (Array.isArray(msg)) return msg.join(' ');
    return fallback;
  }
}
