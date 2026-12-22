import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { describe, expect, it } from 'vitest';

import { NaoEncontradoComponent } from './nao-encontrado';

describe('NaoEncontradoComponent (erro 404)', () => {
  it('diz que a página não existe e leva de volta ao início', () => {
    TestBed.configureTestingModule({ providers: [provideRouter([])] });
    const fixture = TestBed.createComponent(NaoEncontradoComponent);
    fixture.detectChanges();
    const el = fixture.nativeElement as HTMLElement;

    expect(el.querySelector('h1')?.textContent).toContain('Não encontramos esta página');
    expect(el.querySelector('a')?.getAttribute('href')).toBe('/');
  });
});
