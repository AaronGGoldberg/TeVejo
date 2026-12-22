import { registerLocaleData } from '@angular/common';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import localePt from '@angular/common/locales/pt';
import { TestBed } from '@angular/core/testing';
import { beforeEach, describe, expect, it } from 'vitest';

import { AdministracaoDoPerfil } from '../../services/perfis.service';
import { AdministracaoPerfilComponent } from './administracao-perfil';

// O app registra o português; o teste precisa registrar também para as datas aparecerem em pt-BR.
registerLocaleData(localePt, 'pt-BR');

const ativa: AdministracaoDoPerfil = {
  situacao: 'ativa',
  sancao_ativa_id: null,
  sancoes: [],
  denuncias: [],
};

describe('AdministracaoPerfilComponent', () => {
  let http: HttpTestingController;

  function abrir(administracao: AdministracaoDoPerfil) {
    const fixture = TestBed.createComponent(AdministracaoPerfilComponent);
    fixture.componentRef.setInput('perfilId', 5);
    fixture.componentRef.setInput('administracao', administracao);
    fixture.detectChanges();
    return fixture;
  }

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    http = TestBed.inject(HttpTestingController);
  });

  it('exige o motivo antes de aplicar qualquer sanção', () => {
    const fixture = abrir(ativa);
    fixture.componentInstance.motivo = 'ok';

    fixture.componentInstance.pedirOuAplicar();
    fixture.detectChanges();

    expect(fixture.nativeElement.textContent).toContain('Escreva o motivo');
    http.expectNone((r) => r.url.includes('/sancoes/'));
  });

  it('restringir envia o motivo e os dias e devolve a administração atualizada', () => {
    const fixture = abrir(ativa);
    let recebido: AdministracaoDoPerfil | null = null;
    fixture.componentInstance.atualizado.subscribe((d) => (recebido = d));
    fixture.componentInstance.tipo = 'restringir';
    fixture.componentInstance.dias = 7;
    fixture.componentInstance.motivo = 'Spam repetido.';

    fixture.componentInstance.pedirOuAplicar();
    const req = http.expectOne((r) => r.url.endsWith('/usuarios/perfis/5/sancoes/'));
    expect(req.request.body).toEqual({
      tipo: 'restringir',
      motivo: 'Spam repetido.',
      duracao_dias: 7,
    });
    req.flush({ ...ativa, situacao: 'restrita' });

    expect((recebido as AdministracaoDoPerfil | null)?.situacao).toBe('restrita');
  });

  it('banir pede uma confirmação e só envia na segunda vez', () => {
    const fixture = abrir(ativa);
    fixture.componentInstance.tipo = 'banir';
    fixture.componentInstance.motivo = 'Ofendeu várias pessoas.';

    fixture.componentInstance.pedirOuAplicar();
    fixture.detectChanges();
    http.expectNone((r) => r.url.includes('/sancoes/'));
    expect(fixture.nativeElement.textContent).toContain('Tem certeza?');

    fixture.componentInstance.pedirOuAplicar();
    const req = http.expectOne((r) => r.url.endsWith('/usuarios/perfis/5/sancoes/'));
    expect(req.request.body).toEqual({ tipo: 'banir', motivo: 'Ofendeu várias pessoas.' });
    req.flush({ ...ativa, situacao: 'banida' });
  });

  it('mostra o log e permite revogar a sanção em vigor', () => {
    const fixture = abrir({
      situacao: 'banida',
      sancao_ativa_id: 4,
      sancoes: [
        {
          id: 4,
          tipo: 'banir',
          motivo: 'Ofendeu várias pessoas.',
          aplicada_por: 'Admin',
          criada_em: '2026-11-20T10:00:00Z',
          expira_em: null,
          ativa: true,
          revogada_em: null,
          revogada_por: null,
          motivo_revogacao: '',
        },
      ],
      denuncias: [],
    });

    expect(fixture.nativeElement.textContent).toContain('Conta banida');
    expect(fixture.nativeElement.textContent).toContain('Por Admin');
    // Conta banida não mostra o formulário de nova sanção.
    expect(fixture.nativeElement.querySelector('#adm-tipo')).toBeNull();

    fixture.componentInstance.motivoRevogacao = 'Foi um engano.';
    fixture.componentInstance.revogar(fixture.componentInstance.sancaoAtiva()!);
    const req = http.expectOne((r) => r.url.endsWith('/usuarios/sancoes/4/revogar/'));
    expect(req.request.body).toEqual({ motivo: 'Foi um engano.' });
    req.flush({ situacao: 'ativa', sancao_ativa_id: null, sancoes: [], denuncias: [] });
  });
});
