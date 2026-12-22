import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { beforeEach, describe, expect, it } from 'vitest';

import { AuthService } from './auth.service';

describe('AuthService.linkDoPerfil (nome do autor -> perfil)', () => {
  let auth: AuthService;

  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()],
    });
    auth = TestBed.inject(AuthService);
    auth.token.set('token');
    auth.username.set('eu');
    auth.perfil.set({ is_convivente: true, is_curador: false } as never);
  });

  it('leva ao perfil de outra pessoa', () => {
    expect(auth.linkDoPerfil('outra', 5)).toEqual(['/pessoas', '5']);
  });

  it('leva ao próprio perfil quando o autor é o usuário logado', () => {
    expect(auth.linkDoPerfil('eu', 1)).toEqual(['/perfil']);
  });

  it('não dá link para visitante, nem para quem não é convivente, nem sem id do autor', () => {
    auth.perfil.set({ is_convivente: false, is_curador: true } as never);
    expect(auth.linkDoPerfil('outra', 5)).toBeNull();

    auth.perfil.set({ is_convivente: true, is_curador: false } as never);
    expect(auth.linkDoPerfil('outra', null)).toBeNull();

    auth.token.set(null);
    expect(auth.linkDoPerfil('outra', 5)).toBeNull();
  });
});
