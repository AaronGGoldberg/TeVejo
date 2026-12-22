import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { toSignal } from '@angular/core/rxjs-interop';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { BehaviorSubject, catchError, combineLatest, map, of, startWith, switchMap } from 'rxjs';
import { PerfisService } from '../../services/perfis.service';
import { IniciaisPipe } from '../../shared/marca';
import { TextoSimplesPipe } from '../../shared/texto-rico/texto-rico';
import { FotosService } from '../../core/fotos.service';

@Component({
  selector: 'app-pessoas',
  imports: [FormsModule, RouterLink, IniciaisPipe, TextoSimplesPipe],
  templateUrl: './pessoas.html',
})
export class PessoasComponent {
  private rota = inject(ActivatedRoute);
  private router = inject(Router);
  private perfis = inject(PerfisService);
  readonly fotos = inject(FotosService);
  private recarregar = new BehaviorSubject(0);
  busca = '';
  /** Mostra só quem tem denúncia pendente (o administrador começa por elas). */
  soDenunciadas = false;

  readonly estado = toSignal(
    combineLatest([this.rota.queryParamMap, this.recarregar]).pipe(
      switchMap(([params]) => {
        const busca = (params.get('busca') ?? '').trim();
        const numero = Number(params.get('pagina'));
        const pagina = Number.isSafeInteger(numero) && numero > 0 ? numero : 1;
        const denunciadas = params.get('denunciadas') === '1';
        this.busca = busca;
        this.soDenunciadas = denunciadas;
        return this.perfis.listar(busca, pagina, denunciadas).pipe(
          map((dados) => ({ tipo: 'lista' as const, dados, busca, pagina, denunciadas })),
          startWith({ tipo: 'carregando' as const }),
          catchError(() => of({ tipo: 'erro' as const })),
        );
      }),
    ),
  );

  buscar() {
    return this.router.navigate([], {
      relativeTo: this.rota,
      queryParams: { busca: this.busca.trim() || null, denunciadas: this.soDenunciadas ? 1 : null },
    });
  }

  alternarDenunciadas() {
    this.soDenunciadas = !this.soDenunciadas;
    return this.buscar();
  }

  tentarNovamente() {
    this.recarregar.next(this.recarregar.value + 1);
  }
}
