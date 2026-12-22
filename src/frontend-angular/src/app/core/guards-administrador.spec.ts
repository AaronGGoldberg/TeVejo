import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import {
  ActivatedRouteSnapshot,
  RouterStateSnapshot,
  UrlTree,
  provideRouter,
} from '@angular/router';
import { beforeEach, describe, expect, it } from 'vitest';

import { AuthService, PerfilUsuario } from './auth.service';
import { adminGuard, perfilGuard } from './role.guards';

const base: PerfilUsuario = {
  id: 1,
  username: 'x',
  email: 'x@tevejo.com',
  nome: 'Pessoa',
  biografia: null,
  foto: null,
  is_convivente: true,
  is_curador: false,
  precisa_aceitar_termo: false,
  mostrar_convite_guia: false,
};

describe('guards da aba Pessoas e do perfil', () => {
  let auth: AuthService;

  const executar = (guard: typeof adminGuard) =>
    TestBed.runInInjectionContext(() =>
      guard({} as ActivatedRouteSnapshot, {} as RouterStateSnapshot),
    );

  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()],
    });
    auth = TestBed.inject(AuthService);
    auth.token.set('access.jwt');
  });

  it('a lista de pessoas é só dos administradores', () => {
    auth.perfil.set({ ...base, is_admin: true, is_convivente: false });
    expect(executar(adminGuard)).toBe(true);

    auth.perfil.set({ ...base, is_admin: false });
    expect((executar(adminGuard) as UrlTree).toString()).toBe('/');
  });

  it('visitante vai para o login ao tentar a lista de pessoas', () => {
    auth.token.set(null);
    expect((executar(adminGuard) as UrlTree).toString()).toBe('/login');
  });

  it('o perfil de uma pessoa abre para convivente e para administrador, e não para curador', () => {
    auth.perfil.set({ ...base, is_convivente: true });
    expect(executar(perfilGuard)).toBe(true);

    auth.perfil.set({ ...base, is_convivente: false, is_admin: true });
    expect(executar(perfilGuard)).toBe(true);

    auth.perfil.set({ ...base, is_convivente: false, is_curador: true });
    expect((executar(perfilGuard) as UrlTree).toString()).toBe('/comunidades');
  });
});
