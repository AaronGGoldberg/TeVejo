import { registerLocaleData } from '@angular/common';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { ActivatedRoute, convertToParamMap, provideRouter } from '@angular/router';

import { CHAVE_PROGRESSO } from '../../core/guias-pessoais.service';
import { Guia, PassoGuia } from '../../services/guias-visuais.service';
import { GuiaDetalheComponent } from './guia-detalhe';
import localePt from '@angular/common/locales/pt';

registerLocaleData(localePt, 'pt-BR');

function passo(id: number, tipo: PassoGuia['tipo'] = 'passo'): PassoGuia {
  return {
    id,
    ordem: id,
    tipo,
    titulo: `Cartão ${id}`,
    texto: `Texto ${id}`,
    ilustracao: 'mochila',
  };
}

function guia(extra: Partial<Guia> = {}): Guia {
  return {
    id: 1,
    titulo: 'Arrumar a mochila',
    resumo: 'Rotina para arrumar a mochila.',
    caminho: 'rotina',
    caminho_display: '',
    foco: '',
    foco_display: '',
    status: 'publicado',
    curador: null,
    favoritado_por_mim: false,
    sou_autor: false,
    publicado_em: null,
    atualizado_em: '2026-11-26',
    para_quem: '',
    frases_busca: '',
    passos: [passo(1), passo(2), passo(3)],
    fontes: [],
    divergencias: '',
    envolve_saude_seguranca: false,
    revisado_por: '',
    participacao_autista: false,
    revisao_profissional: false,
    revisao_profissional_detalhe: '',
    meu_progresso: null,
    criado_em: '',
    ...extra,
  };
}

describe('GuiaDetalheComponent (CDU-033)', () => {
  let fixture: ComponentFixture<GuiaDetalheComponent>;
  let componente: GuiaDetalheComponent;
  let http: HttpTestingController;

  function abrir(dados: Guia): void {
    fixture = TestBed.createComponent(GuiaDetalheComponent);
    componente = fixture.componentInstance;
    fixture.detectChanges();
    http.expectOne((r) => r.url.endsWith('/guias/1/')).flush(dados);
    fixture.detectChanges();
  }

  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      imports: [GuiaDetalheComponent],
      providers: [
        provideRouter([]),
        provideHttpClient(),
        provideHttpClientTesting(),
        {
          provide: ActivatedRoute,
          useValue: { snapshot: { paramMap: convertToParamMap({ id: '1' }) } },
        },
      ],
    });
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => localStorage.clear());

  it('marca cartões da rotina, mostra o progresso e guarda no navegador do visitante', () => {
    abrir(guia());

    componente.marcar(1, true);
    componente.marcar(2, true);
    fixture.detectChanges();

    expect(componente.totalFeitos()).toBe(2);
    expect(fixture.nativeElement.textContent).toContain('2 de 3 feitos');
    expect(JSON.parse(localStorage.getItem(CHAVE_PROGRESSO)!)['1']).toEqual({
      passos_concluidos: [1, 2],
      passo_atual: 2,
    });
  });

  it('continua de onde parou, um cartão por vez', () => {
    localStorage.setItem(
      CHAVE_PROGRESSO,
      JSON.stringify({ 1: { passos_concluidos: [1], passo_atual: 1 } }),
    );
    abrir(guia());

    componente.continuar();
    fixture.detectChanges();

    expect(componente.modo()).toBe('um');
    expect(componente.passoAtual()?.titulo).toBe('Cartão 2');
    expect(fixture.nativeElement.querySelectorAll('app-cartao-guia').length).toBe(1);
  });

  it('recomeçar apaga o que foi marcado', () => {
    localStorage.setItem(
      CHAVE_PROGRESSO,
      JSON.stringify({ 1: { passos_concluidos: [1, 2], passo_atual: 2 } }),
    );
    abrir(guia());

    componente.recomecar();

    expect(componente.totalFeitos()).toBe(0);
    expect(componente.progresso().passo_atual).toBe(0);
  });

  it('no "Aconteceu agora" o primeiro cartão aparece em destaque', () => {
    abrir(
      guia({
        caminho: 'aconteceu',
        foco: 'seguranca',
        passos: [passo(1, 'por_onde_comecar'), passo(2)],
      }),
    );

    const primeiro = fixture.nativeElement.querySelector('.tv-cartao-guia');
    expect(primeiro.classList).toContain('tv-cartao-guia-destaque');
    expect(primeiro.textContent).toContain('Por onde começar');
    expect(fixture.nativeElement.textContent).toContain('SAMU (192)');
  });

  it('mostra "Guia não encontrado" quando a API devolve 404', () => {
    fixture = TestBed.createComponent(GuiaDetalheComponent);
    fixture.detectChanges();
    http
      .expectOne((r) => r.url.endsWith('/guias/1/'))
      .flush({}, { status: 404, statusText: 'Not Found' });
    fixture.detectChanges();

    expect(fixture.nativeElement.textContent).toContain('Guia não encontrado');
  });
});
