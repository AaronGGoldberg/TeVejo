import { DatePipe, Location } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { BehaviorSubject, catchError, combineLatest, map, of, startWith, switchMap } from 'rxjs';
import { AuthService } from '../../core/auth.service';
import { FotosService } from '../../core/fotos.service';
import { AdministracaoDoPerfil, PerfisService } from '../../services/perfis.service';
import { AdministracaoPerfilComponent } from '../../shared/administracao-perfil/administracao-perfil';
import { DenunciarUsuarioComponent } from '../../shared/denunciar-usuario/denunciar-usuario';
import { IniciaisPipe } from '../../shared/marca';
import { TextoRicoPipe } from '../../shared/texto-rico/texto-rico';

@Component({
  selector: 'app-perfil-consulta',
  imports: [
    RouterLink,
    DatePipe,
    IniciaisPipe,
    TextoRicoPipe,
    AdministracaoPerfilComponent,
    DenunciarUsuarioComponent,
  ],
  styleUrl: './perfil-consulta.css',
  templateUrl: './perfil-consulta.html',
})
export class PerfilConsultaComponent {
  private rota = inject(ActivatedRoute);
  private perfis = inject(PerfisService);
  private auth = inject(AuthService);
  readonly fotos = inject(FotosService);
  private local = inject(Location);

  readonly ehAdmin = this.auth.isAdmin;
  readonly denunciando = signal(false);
  /** A administração recém-atualizada (depois de banir, restringir ou revogar), sem recarregar a tela. */
  readonly administracaoNova = signal<AdministracaoDoPerfil | null>(null);
  private recarregar = new BehaviorSubject(0);

  readonly estado = toSignal(
    combineLatest([this.rota.paramMap, this.recarregar]).pipe(
      switchMap(([params]) => {
        const chave = params.get('id') ?? '';
        const id = Number(chave);
        if (!/^[1-9]\d*$/.test(chave) || !Number.isSafeInteger(id)) {
          return of({ tipo: 'ausente' as const });
        }
        return this.perfis.obter(id).pipe(
          map((perfil) => ({ tipo: 'perfil' as const, perfil })),
          startWith({ tipo: 'carregando' as const }),
          catchError((erro: unknown) =>
            of({
              tipo:
                erro instanceof HttpErrorResponse && erro.status === 404
                  ? ('ausente' as const)
                  : ('erro' as const),
            }),
          ),
        );
      }),
    ),
  );

  voltar() {
    this.local.back();
  }

  tentarNovamente() {
    this.recarregar.next(this.recarregar.value + 1);
  }
}
