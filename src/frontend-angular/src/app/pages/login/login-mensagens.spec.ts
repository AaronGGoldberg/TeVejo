import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { beforeEach, describe, expect, it } from 'vitest';

import { LoginComponent } from './login';

describe('LoginComponent (mensagens de erro)', () => {
  let http: HttpTestingController;

  function entrar(resposta: object, status: number) {
    const fixture = TestBed.createComponent(LoginComponent);
    fixture.detectChanges();
    fixture.componentInstance.username = 'bruno@tevejo.com';
    fixture.componentInstance.password = 'SenhaForte@123';
    fixture.componentInstance.onSubmit();
    http
      .expectOne((r) => r.url.endsWith('/usuarios/login/'))
      .flush(resposta, { status, statusText: 'x' });
    return fixture.componentInstance.erro();
  }

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()],
    });
    http = TestBed.inject(HttpTestingController);
  });

  it('conta suspensa mostra o motivo que o servidor mandou', () => {
    const msg =
      'Sua conta está suspensa. Motivo: Ofendeu várias pessoas. Se você acha que houve um engano, fale com a equipe do TeVejo.';

    expect(entrar({ conta_suspensa: [msg] }, 403)).toBe(msg);
  });

  it('muitas tentativas avisa com calma, com a mensagem do servidor', () => {
    expect(
      entrar({ non_field_errors: ['Muitas tentativas. Tente de novo em 10 minutos.'] }, 429),
    ).toBe('Muitas tentativas. Tente de novo em 10 minutos.');
  });

  it('senha errada continua com a mensagem de sempre (não revela nada da conta)', () => {
    expect(entrar({ non_field_errors: ['Usuário ou senha inválidos.'] }, 400)).toBe(
      'Usuário ou senha inválidos.',
    );
  });
});
