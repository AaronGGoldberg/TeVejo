import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { ActivatedRoute, convertToParamMap, provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { ConteudoEducacionalComponent } from './conteudo-educacional';

describe('ConteudoEducacionalComponent', () => {
  let component: ConteudoEducacionalComponent;
  let fixture: ComponentFixture<ConteudoEducacionalComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ConteudoEducacionalComponent],
      providers: [provideRouter([]), provideHttpClient()],
    }).compileComponents();

    fixture = TestBed.createComponent(ConteudoEducacionalComponent);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});

describe('ConteudoEducacionalComponent: abas (issue #343)', () => {
  function criar(aba: string | null) {
    TestBed.configureTestingModule({
      imports: [ConteudoEducacionalComponent],
      providers: [
        provideRouter([]),
        provideHttpClient(),
        provideHttpClientTesting(),
        {
          provide: ActivatedRoute,
          useValue: { queryParamMap: of(convertToParamMap(aba ? { aba } : {})) },
        },
      ],
    });
    const fixture = TestBed.createComponent(ConteudoEducacionalComponent);
    fixture.detectChanges();
    return { fixture, http: TestBed.inject(HttpTestingController) };
  }

  it('abre em "Artigos" por padrão', () => {
    const { fixture } = criar(null);
    const aba = fixture.nativeElement.querySelector('#aba-artigos');
    expect(aba.getAttribute('aria-selected')).toBe('true');
    expect(fixture.nativeElement.querySelector('#painel-artigos')).not.toBeNull();
    expect(fixture.nativeElement.querySelector('app-guias-visuais')).toBeNull();
  });

  it('?aba=guias abre a aba "Guias e Rotinas Visuais"', () => {
    const { fixture, http } = criar('guias');
    expect(fixture.nativeElement.querySelector('#aba-guias').getAttribute('aria-selected')).toBe(
      'true',
    );
    expect(fixture.nativeElement.querySelector('app-guias-visuais')).not.toBeNull();
    expect(fixture.nativeElement.querySelector('#painel-artigos')).toBeNull();
    http.expectOne((r) => r.url.endsWith('/guias/')).flush([]);
  });
});
