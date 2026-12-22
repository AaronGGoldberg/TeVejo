import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';

import { AuthService } from './auth.service';
import { CHAVE_FAVORITOS, CHAVE_PROGRESSO, GuiasPessoaisService } from './guias-pessoais.service';

describe('GuiasPessoaisService (CDU-033)', () => {
  let auth: AuthService;
  let http: HttpTestingController;

  function criar(): GuiasPessoaisService {
    const servico = TestBed.inject(GuiasPessoaisService);
    TestBed.tick(); // roda o effect que lê o estado de login
    return servico;
  }

  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()],
    });
    auth = TestBed.inject(AuthService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    http.verify();
    localStorage.clear();
  });

  it('visitante não pode salvar favoritos', () => {
    const servico = criar();
    let recusado = false;
    servico.favoritar(7, true).subscribe({ error: () => (recusado = true) });

    expect(recusado).toBe(true);
    expect(servico.ehFavorito(7)).toBe(false);
    expect(localStorage.getItem(CHAVE_FAVORITOS)).toBeNull();
    http.expectNone((r) => r.url.includes('/favorito'));
  });

  it('visitante guarda e retoma o progresso de uma rotina', () => {
    const servico = criar();

    servico.salvarProgresso(3, { passos_concluidos: [10, 11], passo_atual: 2 }).subscribe();

    expect(servico.progresso(3, null)).toEqual({ passos_concluidos: [10, 11], passo_atual: 2 });
    expect(servico.progresso(4, null)).toEqual({ passos_concluidos: [], passo_atual: 0 });
  });

  it('ignora dados corrompidos no navegador', () => {
    localStorage.setItem(CHAVE_FAVORITOS, '{"não é": "lista"}');
    localStorage.setItem(CHAVE_PROGRESSO, 'isso não é JSON');
    const servico = criar();

    expect(servico.favoritos().size).toBe(0);
    expect(servico.progresso(1, null)).toEqual({ passos_concluidos: [], passo_atual: 0 });
  });

  it('ao entrar na conta, envia o progresso, sem importar favoritos do visitante', () => {
    localStorage.setItem(CHAVE_FAVORITOS, JSON.stringify([5]));
    localStorage.setItem(
      CHAVE_PROGRESSO,
      JSON.stringify({ 9: { passos_concluidos: [90], passo_atual: 1 } }),
    );
    auth.username.set('ana');
    const servico = criar();

    http.expectNone((r) => r.url.endsWith('/guias/5/favorito/'));
    const progresso = http.expectOne(
      (r) => r.method === 'PUT' && r.url.endsWith('/guias/9/progresso/'),
    );
    expect(progresso.request.body).toEqual({ passos_concluidos: [90], passo_atual: 1 });
    progresso.flush({ passos_concluidos: [90], passo_atual: 1 });

    http
      .expectOne((r) => r.method === 'GET' && r.url.endsWith('/guias/favoritos/'))
      .flush([{ id: 5 }, { id: 8 }]);

    expect(localStorage.getItem(CHAVE_FAVORITOS)).toBeNull();
    expect(localStorage.getItem(CHAVE_PROGRESSO)).toBeNull();
    expect([...servico.favoritos()]).toEqual([5, 8]);
  });

  it('falha passageira deixa o item no navegador para a próxima vez', () => {
    localStorage.setItem(CHAVE_FAVORITOS, JSON.stringify([5]));
    localStorage.setItem(
      CHAVE_PROGRESSO,
      JSON.stringify({ 9: { passos_concluidos: [90], passo_atual: 1 } }),
    );
    auth.username.set('ana');
    criar();

    http
      .expectOne((r) => r.url.endsWith('/guias/9/progresso/'))
      .flush('travado', { status: 500, statusText: 'Erro' });
    http.expectOne((r) => r.url.endsWith('/guias/favoritos/')).flush([{ id: 5 }]);

    expect(localStorage.getItem(CHAVE_FAVORITOS)).toBeNull();
    expect(JSON.parse(localStorage.getItem(CHAVE_PROGRESSO)!)).toEqual({
      9: { passos_concluidos: [90], passo_atual: 1 },
    });
  });

  it('recusa definitiva (guia apagado ou cartões mudaram) descarta o item', () => {
    localStorage.setItem(
      CHAVE_PROGRESSO,
      JSON.stringify({ 9: { passos_concluidos: [90], passo_atual: 1 } }),
    );
    auth.username.set('ana');
    criar();

    http
      .expectOne((r) => r.url.endsWith('/guias/9/progresso/'))
      .flush(
        { passos_concluidos: 'Há cartões que não são desta rotina.' },
        { status: 400, statusText: 'Bad Request' },
      );
    http.expectOne((r) => r.url.endsWith('/guias/favoritos/')).flush([]);

    expect(localStorage.getItem(CHAVE_PROGRESSO)).toBeNull();
  });

  it('logado usa a API e desfaz o favorito se ela falhar', () => {
    auth.username.set('ana');
    const servico = criar();
    http.expectOne((r) => r.url.endsWith('/guias/favoritos/')).flush([]);

    let falhou = false;
    servico.favoritar(2, true).subscribe({ error: () => (falhou = true) });
    expect(servico.ehFavorito(2)).toBe(true);
    http
      .expectOne((r) => r.method === 'PUT' && r.url.endsWith('/guias/2/favorito/'))
      .flush(null, { status: 500, statusText: 'Erro' });

    expect(falhou).toBe(true);
    expect(servico.ehFavorito(2)).toBe(false);
  });

  it('logado lê o progresso que vem da conta', () => {
    auth.username.set('ana');
    const servico = criar();
    http.expectOne((r) => r.url.endsWith('/guias/favoritos/')).flush([]);

    expect(servico.progresso(1, { passos_concluidos: [4], passo_atual: 1 })).toEqual({
      passos_concluidos: [4],
      passo_atual: 1,
    });
  });
});
