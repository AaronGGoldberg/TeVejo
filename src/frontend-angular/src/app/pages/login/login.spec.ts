import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { LoginComponent } from './login';

describe('LoginComponent (botão do Google)', () => {
  const inicializar = vi.fn();
  const desenhar = vi.fn();

  beforeEach(() => {
    inicializar.mockClear();
    desenhar.mockClear();
    (globalThis as any).google = {
      accounts: { id: { initialize: inicializar, renderButton: desenhar } },
    };
    TestBed.configureTestingModule({
      providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()],
    });
  });

  afterEach(() => {
    delete (globalThis as any).google;
  });

  it('desenha o botão do Google ao abrir a tela', async () => {
    const fixture = TestBed.createComponent(LoginComponent);
    fixture.detectChanges();
    await fixture.whenStable();

    expect(desenhar).toHaveBeenCalledTimes(1);
  });

  it('desenha o botão de novo depois de um login que deu erro (o formulário volta à tela)', async () => {
    const fixture = TestBed.createComponent(LoginComponent);
    fixture.detectChanges();
    await fixture.whenStable();

    // Enviar o formulário esconde tudo; o erro faz o formulário voltar.
    fixture.componentInstance.enviando.set(true);
    fixture.detectChanges();
    await fixture.whenStable();
    fixture.componentInstance.enviando.set(false);
    fixture.componentInstance.erro.set('Usuário ou senha inválidos.');
    fixture.detectChanges();
    await fixture.whenStable();

    expect(desenhar).toHaveBeenCalledTimes(2);
    // O Google só precisa ser iniciado uma vez.
    expect(inicializar).toHaveBeenCalledTimes(1);
  });
});
