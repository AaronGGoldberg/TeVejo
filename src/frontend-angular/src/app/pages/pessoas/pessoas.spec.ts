import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';
import { RouterTestingHarness } from '@angular/router/testing';

import { environment } from '../../../environments/environment';
import { AuthService } from '../../core/auth.service';
import { PerfilConsultaComponent } from '../perfil-consulta/perfil-consulta';
import { PessoasComponent } from './pessoas';

describe('CDU-013 — consulta de perfis', () => {
  const base = `${environment.apiUrl}/usuarios/perfis/`;
  const ana = { id: 7, nome: 'Ana Lima', foto: null, biografia: null };
  let http: HttpTestingController;
  let app: RouterTestingHarness;
  const tela = () => app.routeNativeElement!;
  const texto = () => tela().textContent ?? '';

  beforeEach(async () => {
    TestBed.configureTestingModule({
      providers: [
        provideRouter([
          { path: 'pessoas', component: PessoasComponent },
          { path: 'pessoas/:id', component: PerfilConsultaComponent },
        ]),
        provideHttpClient(),
        provideHttpClientTesting(),
      ],
    });
    // A lista de pessoas é a aba dos administradores: estes testes percorrem o fluxo deles.
    TestBed.inject(AuthService).perfil.set({ is_admin: true } as never);
    http = TestBed.inject(HttpTestingController);
    app = await RouterTestingHarness.create();
  });

  afterEach(() => http.verify());

  it('busca pelo nome, abre o perfil e conserva a busca no link de retorno', async () => {
    const lista = await app.navigateByUrl('/pessoas', PessoasComponent);
    http
      .expectOne((r) => r.url === base && r.params.get('page') === '1')
      .flush({ count: 0, results: [], next: null, previous: null });
    app.detectChanges();
    expect(texto()).toContain('Nenhuma pessoa encontrada.');
    lista.busca = ' Ana ';
    await lista.buscar();
    http
      .expectOne((r) => r.url === base && r.params.get('search') === 'Ana')
      .flush({ count: 1, results: [ana], next: null, previous: null });
    app.detectChanges();
    const links = Array.from(tela().querySelectorAll('li a'));
    const nome = links.find((link) => link.textContent?.trim() === ana.nome);
    const avatar = links.find(
      (link) => link.getAttribute('aria-label') === 'Ver o perfil de Ana Lima',
    );
    const destino = '/pessoas/7?busca=Ana';
    expect(nome?.getAttribute('href')).toBe(destino);
    expect(avatar?.getAttribute('href')).toBe(destino);
    expect(avatar?.textContent?.trim()).toBe('AL');
    await app.navigateByUrl(nome!.getAttribute('href')!, PerfilConsultaComponent);
    http.expectOne(base + '7/').flush(ana);
    app.detectChanges();
    expect(texto()).toContain('Biografia não informada.');
    expect(tela().querySelector('h1')?.textContent).toContain('Ana Lima');
    expect(tela().querySelector('a')?.getAttribute('href')).toBe('/pessoas?busca=Ana');
  });

  it('troca de página mantendo a busca e oferece retorno à anterior', async () => {
    await app.navigateByUrl('/pessoas?busca=Lima&pagina=2', PessoasComponent);
    http
      .expectOne(
        (r) => r.url === base && r.params.get('page') === '2' && r.params.get('search') === 'Lima',
      )
      .flush({ count: 21, results: [ana], previous: base, next: null });
    app.detectChanges();
    expect(texto()).toContain('Página 2');
    expect(tela().querySelector('nav a')?.getAttribute('href')).toContain('pagina=1');
  });

  it('exibe perfil não encontrado para 404 ou identificador inválido', async () => {
    await app.navigateByUrl('/pessoas/7', PerfilConsultaComponent);
    http.expectOne(base + '7/').flush({}, { status: 404, statusText: 'Not Found' });
    app.detectChanges();
    expect(texto()).toContain('Perfil não encontrado.');
    await app.navigateByUrl('/pessoas/invalido', PerfilConsultaComponent);
    expect(texto()).toContain('Perfil não encontrado.');
  });

  it('permite repetir a consulta após falha e mostra a foto e a biografia', async () => {
    await app.navigateByUrl('/pessoas/7', PerfilConsultaComponent);
    http.expectOne(base + '7/').error(new ProgressEvent('error'));
    app.detectChanges();
    expect(texto()).toContain('Não foi possível carregar o perfil. Tente novamente mais tarde.');
    tela().querySelector('button')!.click();
    http
      .expectOne(base + '7/')
      .flush({ ...ana, foto: '/media/ana.jpg', biografia: '**Educadora**' });
    app.detectChanges();
    expect(tela().querySelector('img')?.getAttribute('src')).toBe('/media/ana.jpg');
    expect(tela().querySelector('strong')?.textContent).toBe('Educadora');
  });

  it('trata resposta incompleta e descarta consulta anterior ao mudar de perfil', async () => {
    await app.navigateByUrl('/pessoas/7', PerfilConsultaComponent);
    const antiga = http.expectOne(base + '7/');
    await TestBed.inject(Router).navigateByUrl('/pessoas/8');
    expect(antiga.cancelled).toBe(true);
    http.expectOne(base + '8/').flush({ id: 8 });
    app.detectChanges();
    expect(texto()).toContain('Não foi possível carregar o perfil.');
  });
});
