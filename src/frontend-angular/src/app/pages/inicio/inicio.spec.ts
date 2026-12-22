import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';

import { AuthService, PerfilUsuario } from '../../core/auth.service';
import { InicioComponent } from './inicio';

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
};

describe('InicioComponent (CDU028)', () => {
  let auth: AuthService;

  const renderizar = () => {
    const fixture = TestBed.createComponent(InicioComponent);
    fixture.detectChanges();
    return fixture.nativeElement as HTMLElement;
  };

  const rotas = (el: HTMLElement) =>
    Array.from(el.querySelectorAll('a')).map((a) => a.getAttribute('href'));

  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      imports: [InicioComponent],
      providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()],
    });
    auth = TestBed.inject(AuthService);
  });

  afterEach(() => localStorage.clear());

  it('mostra o título da nova página inicial', () => {
    const el = renderizar();
    expect(el.querySelector('h1')?.textContent).toContain('E se o mundo também se adaptasse?');
  });

  it('convida o visitante a criar conta', () => {
    const el = renderizar();
    expect(rotas(el)).toContain('/cadastro');
    expect(el.textContent).toContain('Um lugar para todo mundo');
  });

  it('leva aos três caminhos da plataforma', () => {
    const r = rotas(renderizar());
    expect(r).toContain('/comunidades');
    expect(r).toContain('/conteudo-educacional');
    expect(r).toContain('/encontros');
  });

  it('cumprimenta o convivente pelo primeiro nome e oferece criar comunidade', () => {
    auth.username.set('ana');
    auth.perfil.set(perfilConvivente);
    const el = renderizar();

    expect(el.textContent).toContain('Olá, Ana!');
    expect(rotas(el)).not.toContain('/cadastro');
    expect(rotas(el)).toContain('/criar-comunidade');
  });

  it('não oferece criar comunidade para o curador', () => {
    auth.username.set('carla');
    auth.perfil.set({
      ...perfilConvivente,
      username: 'carla',
      nome: 'Carla',
      is_convivente: false,
      is_curador: true,
    });

    expect(rotas(renderizar())).not.toContain('/criar-comunidade');
  });

  it('permite pausar as animações e lembra a escolha', () => {
    const fixture = TestBed.createComponent(InicioComponent);
    fixture.detectChanges();
    const el = fixture.nativeElement as HTMLElement;
    const botao = el.querySelector<HTMLButtonElement>('.pausa')!;

    expect(botao.getAttribute('aria-pressed')).toBe('false');
    botao.click();
    fixture.detectChanges();

    expect(botao.getAttribute('aria-pressed')).toBe('true');
    expect(botao.getAttribute('aria-label')).toBe('Retomar animações');
    expect(el.querySelector('.tv-home')?.classList).toContain('pausado');
    expect(localStorage.getItem('tv-home-pausado')).toBe('1');

    const outra = TestBed.createComponent(InicioComponent);
    outra.detectChanges();
    expect((outra.nativeElement as HTMLElement).querySelector('.tv-home.pausado')).not.toBeNull();
  });
});
