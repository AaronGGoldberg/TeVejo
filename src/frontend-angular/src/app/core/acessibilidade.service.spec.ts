import { DOCUMENT } from '@angular/common';
import { TestBed } from '@angular/core/testing';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';

import { AcessibilidadeService } from './acessibilidade.service';

describe('AcessibilidadeService', () => {
  const chave = 'tevejo-acessibilidade';
  let raiz: HTMLElement;

  beforeEach(() => {
    localStorage.removeItem(chave);
    raiz = TestBed.inject(DOCUMENT).documentElement;
  });

  afterEach(() => {
    localStorage.removeItem(chave);
    for (const atributo of ['texto', 'contraste', 'espacamento', 'movimento', 'links']) {
      raiz.removeAttribute('data-tv-' + atributo);
    }
  });

  it('aplica e salva os ajustes feitos no painel', () => {
    const service = TestBed.inject(AcessibilidadeService);
    service.ajustar('tamanho', 130);
    service.ajustar('movimentoReduzido', true);
    TestBed.tick();

    expect(raiz.getAttribute('data-tv-texto')).toBe('130');
    expect(raiz.getAttribute('data-tv-movimento')).toBe('reduzido');
    expect(JSON.parse(localStorage.getItem(chave) ?? '{}')).toMatchObject({
      tamanho: 130,
      movimentoReduzido: true,
    });
  });

  it.each([80, 90])('recupera e aplica o tamanho reduzido de %i%%', (tamanho) => {
    localStorage.setItem(chave, JSON.stringify({ tamanho }));
    const service = TestBed.inject(AcessibilidadeService);
    TestBed.tick();

    expect(service.preferencias().tamanho).toBe(tamanho);
    expect(raiz.getAttribute('data-tv-texto')).toBe(String(tamanho));
  });

  it('recupera os ajustes salvos e permite restaurar o padrão', () => {
    localStorage.setItem(chave, JSON.stringify({ tamanho: 115, contraste: true }));
    const service = TestBed.inject(AcessibilidadeService);
    TestBed.tick();
    expect(raiz.getAttribute('data-tv-texto')).toBe('115');
    expect(raiz.hasAttribute('data-tv-contraste')).toBe(true);

    service.restaurar();
    TestBed.tick();
    expect(localStorage.getItem(chave)).toBeNull();
    expect(raiz.getAttribute('data-tv-texto')).toBe('100');
    expect(raiz.hasAttribute('data-tv-contraste')).toBe(false);
  });
});
