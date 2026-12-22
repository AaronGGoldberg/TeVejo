import { TestBed } from '@angular/core/testing';
import { FotosService } from './fotos.service';

describe('FotosService', () => {
  let fotos: FotosService;

  beforeEach(() => {
    fotos = TestBed.inject(FotosService);
  });

  it('usa a foto enquanto ela não falhou', () => {
    expect(fotos.usar('/media/a.png')).toBe('/media/a.png');
  });

  it('sem foto, devolve null', () => {
    expect(fotos.usar(null)).toBeNull();
    expect(fotos.usar(undefined)).toBeNull();
    expect(fotos.usar('')).toBeNull();
  });

  it('depois de uma falha, troca só aquela foto pelas iniciais', () => {
    fotos.marcarFalha('/media/a.png');
    expect(fotos.usar('/media/a.png')).toBeNull();
    expect(fotos.usar('/media/b.png')).toBe('/media/b.png');
  });
});
