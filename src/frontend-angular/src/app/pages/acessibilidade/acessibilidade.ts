import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';

import {
  AcessibilidadeService,
  PreferenciasAcessibilidade,
  TAMANHOS_TEXTO,
} from '../../core/acessibilidade.service';
import { LeituraService } from '../../core/leitura.service';
import { VLibrasService } from '../../core/vlibras.service';

@Component({
  selector: 'app-acessibilidade',
  standalone: true,
  imports: [RouterLink],
  templateUrl: './acessibilidade.html',
})
export class AcessibilidadeComponent {
  readonly ajustes = inject(AcessibilidadeService);
  readonly leitura = inject(LeituraService);
  readonly libras = inject(VLibrasService);

  readonly tamanhos = TAMANHOS_TEXTO;
  readonly opcoes: {
    chave: Exclude<keyof PreferenciasAcessibilidade, 'tamanho'>;
    nome: string;
    descricao: string;
  }[] = [
    {
      chave: 'contraste',
      nome: 'Alto contraste',
      descricao: 'Reforça a diferença entre texto, fundo e controles.',
    },
    {
      chave: 'espacamento',
      nome: 'Espaçamento maior',
      descricao: 'Dá mais espaço entre letras e linhas.',
    },
    {
      chave: 'movimentoReduzido',
      nome: 'Reduzir animações',
      descricao: 'Reduz as animações e transições do TeVejo.',
    },
    { chave: 'destacarLinks', nome: 'Destacar links', descricao: 'Sublinha os links de texto.' },
  ];

  readonly exemplo =
    'O TeVejo acolhe, informa e conecta famílias, cuidadores, educadores e pessoas com TEA.';
  readonly avisoAjustes = signal('');

  restaurar(): void {
    this.ajustes.restaurar();
    if (this.leitura.ativada()) {
      this.leitura.alternar();
    } else {
      this.leitura.parar();
    }
    if (this.libras.ativo()) this.libras.alternarAtivacao();
    this.avisoAjustes.set('Ajustes restaurados.');
  }
}
