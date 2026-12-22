import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { beforeEach, describe, expect, it } from 'vitest';

import { DenunciarUsuarioComponent } from './denunciar-usuario';

describe('DenunciarUsuarioComponent', () => {
  let http: HttpTestingController;

  function abrir() {
    const fixture = TestBed.createComponent(DenunciarUsuarioComponent);
    fixture.componentRef.setInput('alvoId', 9);
    fixture.componentRef.setInput('alvoNome', 'Bruno Lima');
    fixture.detectChanges();
    return fixture;
  }

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    http = TestBed.inject(HttpTestingController);
  });

  it('pede o motivo antes de enviar e não chama a API sem ele', () => {
    const fixture = abrir();

    fixture.componentInstance.enviar();
    fixture.detectChanges();

    expect(fixture.nativeElement.textContent).toContain('Escolha um motivo para denunciar.');
    http.expectNone((req) => req.url.includes('/denunciar/'));
  });

  it('envia a denúncia da conta e agradece', () => {
    const fixture = abrir();
    fixture.componentInstance.motivo = 'Spam ou propaganda';
    fixture.componentInstance.detalhe = '  Mandou propaganda  ';

    fixture.componentInstance.enviar();
    const req = http.expectOne((r) => r.url.endsWith('/usuarios/perfis/9/denunciar/'));
    expect(req.request.method).toBe('POST');
    expect(req.request.body).toEqual({
      motivo: 'Spam ou propaganda',
      detalhe: 'Mandou propaganda',
    });
    req.flush({ mensagem: 'ok' });
    fixture.detectChanges();

    expect(fixture.nativeElement.textContent).toContain('Denúncia enviada.');
  });

  it('mostra a explicação do servidor quando a denúncia é recusada (ex.: já denunciou)', () => {
    const fixture = abrir();
    fixture.componentInstance.motivo = 'Ofensas ou assédio';

    fixture.componentInstance.enviar();
    http
      .expectOne((r) => r.url.endsWith('/denunciar/'))
      .flush(['Você já denunciou esta pessoa. A equipe do TeVejo vai analisar.'], {
        status: 400,
        statusText: 'Bad Request',
      });
    fixture.detectChanges();

    expect(fixture.nativeElement.textContent).toContain('Você já denunciou esta pessoa.');
  });
});
