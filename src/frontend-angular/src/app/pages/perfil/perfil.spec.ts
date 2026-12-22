import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { Router, provideRouter } from '@angular/router';

import { AuthService, PerfilUsuario } from '../../core/auth.service';
import { PerfilComponent } from './perfil';

const perfilConvivente: PerfilUsuario = {
  id: 1,
  username: 'ana',
  email: 'ana@tevejo.com',
  nome: 'Ana Lima',
  biografia: null,
  foto: null,
  is_convivente: true,
  is_curador: false,
  precisa_aceitar_termo: false,
  mostrar_convite_guia: false,
  tem_senha: true,
};

describe('PerfilComponent - excluir conta (CDU021)', () => {
  let auth: AuthService;
  let http: HttpTestingController;
  let router: Router;

  const criar = (perfil: PerfilUsuario = perfilConvivente) => {
    auth.perfil.set(perfil);
    const fixture = TestBed.createComponent(PerfilComponent);
    fixture.detectChanges();
    return fixture;
  };

  const pedidoExclusao = () => http.expectOne((r) => r.url.endsWith('/usuarios/me/excluir/'));

  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      imports: [PerfilComponent],
      providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()],
    });
    auth = TestBed.inject(AuthService);
    http = TestBed.inject(HttpTestingController);
    router = TestBed.inject(Router);
    localStorage.setItem('tevejo_token', 'abc');
    auth.token.set('abc');
  });

  it('abre a confirmação pela zona de perigo e cancela sem chamar a API', () => {
    const fixture = criar();
    const el = fixture.nativeElement as HTMLElement;

    (el.querySelector('[data-testid="abrir-exclusao"]') as HTMLButtonElement).click();
    fixture.detectChanges();
    expect(el.querySelector('#exclusaoTitle')).not.toBeNull();

    fixture.componentInstance.fecharExclusao();
    fixture.detectChanges();
    expect(el.querySelector('#exclusaoTitle')).toBeNull();
    http.expectNone((r) => r.url.endsWith('/usuarios/me/excluir/'));
  });

  it('não envia sem a senha', () => {
    const comp = criar().componentInstance;
    comp.abrirExclusao();
    comp.confirmarExclusao();

    expect(comp.erroExclusao()).toBe('Senha incorreta.');
    http.expectNone((r) => r.url.endsWith('/usuarios/me/excluir/'));
  });

  it('envia senha e a escolha de manter postagens, encerra a sessão e volta ao início', () => {
    const comp = criar().componentInstance;
    const navegar = vi.spyOn(router, 'navigate').mockResolvedValue(true);
    comp.abrirExclusao();
    comp.senhaExclusao = 'SenhaForte@123';
    comp.manterPostagens = true;
    comp.confirmarExclusao();

    const req = pedidoExclusao();
    expect(req.request.method).toBe('POST');
    expect(req.request.body).toEqual({ senha: 'SenhaForte@123', manter_postagens: true });
    req.flush(null, { status: 204, statusText: 'No Content' });

    expect(auth.isLoggedIn()).toBe(false);
    expect(localStorage.getItem('tevejo_token')).toBeNull();
    expect(navegar).toHaveBeenCalledWith(['/'], {
      state: { mensagem: 'Sua conta e seus dados foram excluídos.' },
    });
  });

  it('mostra "Senha incorreta." quando a API recusa a senha e mantém a sessão', () => {
    const comp = criar().componentInstance;
    comp.abrirExclusao();
    comp.senhaExclusao = 'errada';
    comp.confirmarExclusao();

    pedidoExclusao().flush(
      { senha: ['Senha incorreta.'] },
      { status: 400, statusText: 'Bad Request' },
    );

    expect(comp.erroExclusao()).toBe('Senha incorreta.');
    expect(comp.exclusaoAberta()).toBe(true);
    expect(auth.isLoggedIn()).toBe(true);
  });

  it('mostra a mensagem de falha quando o servidor não consegue excluir', () => {
    const comp = criar().componentInstance;
    comp.abrirExclusao();
    comp.senhaExclusao = 'SenhaForte@123';
    comp.confirmarExclusao();

    pedidoExclusao().flush({ detail: 'erro' }, { status: 500, statusText: 'Server Error' });

    expect(comp.erroExclusao()).toBe('Não foi possível excluir sua conta. Tente novamente.');
  });

  it('conta do Google confirma digitando EXCLUIR', () => {
    const comp = criar({ ...perfilConvivente, tem_senha: false }).componentInstance;
    comp.abrirExclusao();
    comp.confirmacaoExclusao = 'excluir';
    comp.confirmarExclusao();

    expect(pedidoExclusao().request.body).toEqual({
      confirmacao: 'excluir',
      manter_postagens: false,
    });
  });
});
