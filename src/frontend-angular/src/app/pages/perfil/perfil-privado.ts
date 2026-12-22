import { ItemSalvoComponent } from '../../shared/item-salvo/item-salvo';
import { DatePipe } from '@angular/common';
import { Component, computed, effect, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { timer } from 'rxjs';

import { capaDoGuia } from '../../shared/guias/ilustracoes';
import { AuthService } from '../../core/auth.service';
import { ComunidadeService, Encontro } from '../../services/comunidade.service';
import { ConteudoEducacional, ConteudoService } from '../../services/conteudo.service';
import { GuiaResumo, GuiasVisuaisService } from '../../services/guias-visuais.service';

@Component({
  selector: 'app-perfil-privado',
  imports: [ItemSalvoComponent, DatePipe, RouterLink],
  templateUrl: './perfil-privado.html',
  styleUrl: './perfil-privado.css',
})
export class PerfilPrivadoComponent {
  private auth = inject(AuthService);
  private conteudos = inject(ConteudoService);
  private guias = inject(GuiasVisuaisService);
  private comunidades = inject(ComunidadeService);

  readonly artigos = signal<ConteudoEducacional[] | null>(null);
  readonly guiasSalvos = signal<GuiaResumo[] | null>(null);
  private readonly agenda = signal<Encontro[] | null>(null);
  private readonly agora = signal(Date.now());
  readonly encontros = computed(
    () =>
      this.agenda()?.filter(
        (encontro) => encontro.eu_vou && Date.parse(encontro.data_hr_encontro) > this.agora(),
      ) ?? null,
  );
  readonly erroArtigos = signal(false);
  readonly erroGuias = signal(false);
  readonly erroEncontros = signal(false);

  capaGuia(guia: GuiaResumo): string {
    return capaDoGuia(guia.titulo, guia.primeiro_passo?.ilustracao);
  }

  constructor() {
    effect((limpar) => {
      const usuario = this.auth.username();
      this.artigos.set(null);
      this.guiasSalvos.set(null);
      this.agenda.set(null);
      this.erroArtigos.set(false);
      this.erroGuias.set(false);
      this.erroEncontros.set(false);
      if (!usuario) return;

      const artigos = this.conteudos.listarSalvos().subscribe({
        next: (dados) => this.artigos.set(dados),
        error: () => this.erroArtigos.set(true),
      });
      const guias = this.guias.favoritos().subscribe({
        next: (dados) => this.guiasSalvos.set(dados),
        error: () => this.erroGuias.set(true),
      });
      const encontros = this.comunidades.listarEncontrosPublicos().subscribe({
        next: (dados) => this.agenda.set(dados),
        error: () => this.erroEncontros.set(true),
      });
      const relogio = timer(0, 1000).subscribe(() => this.agora.set(Date.now()));

      limpar(() => {
        artigos.unsubscribe();
        guias.unsubscribe();
        encontros.unsubscribe();
        relogio.unsubscribe();
      });
    });
  }
}
