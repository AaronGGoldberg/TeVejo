import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';

import { EditorGuiaComponent, mensagensDeErro } from './editor-guia';

describe('EditorGuiaComponent (CDU-034)', () => {
  let fixture: ComponentFixture<EditorGuiaComponent>;
  let editor: EditorGuiaComponent;
  let http: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [EditorGuiaComponent],
      providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()],
    });
    http = TestBed.inject(HttpTestingController);
    fixture = TestBed.createComponent(EditorGuiaComponent);
    editor = fixture.componentInstance;
    fixture.detectChanges();
  });

  function preencherValido(): void {
    editor.titulo = 'Arrumar a mochila';
    editor.resumo = 'Sequência para arrumar a mochila da escola.';
    editor.atualizarPasso(0, {
      titulo: 'Caderno',
      texto: 'Coloque o caderno.',
      ilustracao: 'mochila',
    });
    editor.atualizarPasso(1, {
      titulo: 'Lanche',
      texto: 'Coloque o lanche.',
      ilustracao: 'lanche',
    });
    editor.atualizarFonte(0, { titulo: 'Apoios visuais' });
  }

  it('não envia nada com título curto e cartões vazios', () => {
    editor.salvar();

    expect(editor.erros()).toContain('O título deve ter pelo menos 5 caracteres.');
    expect(editor.erros()).toContain('Cartão 1: escolha uma ilustração.');
    http.expectNone(() => true);
  });

  it('lista o que falta para publicar no "Aconteceu agora"', () => {
    preencherValido();
    editor.escolherCaminho('aconteceu');

    expect(editor.pendencias()).toContain('O foco do "Aconteceu agora".');
    expect(editor.pendencias()).toContain('O primeiro cartão do tipo "Por onde começar".');

    editor.foco.set('seguranca');
    editor.atualizarPasso(0, { tipo: 'por_onde_comecar' });
    expect(editor.pendencias()).toEqual([]);
  });

  it('saúde ou segurança exige revisão profissional', () => {
    preencherValido();
    editor.envolveSaudeSeguranca.set(true);
    expect(editor.pendencias().some((p) => p.includes('Revisão profissional'))).toBe(true);
    editor.revisaoProfissional.set(true);
    expect(editor.pendencias()).toEqual([]);
  });

  it('move cartões para cima e para baixo', () => {
    preencherValido();
    editor.moverPasso(1, -1);
    expect(editor.passos().map((p) => p.titulo)).toEqual(['Lanche', 'Caderno']);
  });

  it('salva rascunho com os cartões na ordem e sem fontes vazias', () => {
    preencherValido();
    editor.adicionarFonte();
    editor.salvar();

    const pedido = http.expectOne((r) => r.method === 'POST' && r.url.endsWith('/guias/'));
    expect(pedido.request.body.passos.map((p: { titulo: string }) => p.titulo)).toEqual([
      'Caderno',
      'Lanche',
    ]);
    expect(pedido.request.body.fontes.length).toBe(1);
    expect(pedido.request.body.foco).toBe('');
  });

  it('junta os erros aninhados do backend', () => {
    const mensagens = mensagensDeErro({
      titulo: ['Muito curto.'],
      passos: [{}, { texto: ['Escreva o que fazer neste cartão.'] }],
      publicacao: ['Inclua pelo menos 1 fonte.'],
    });
    expect(mensagens).toEqual([
      'Muito curto.',
      'Cartão 2: Escreva o que fazer neste cartão.',
      'Inclua pelo menos 1 fonte.',
    ]);
  });
});
