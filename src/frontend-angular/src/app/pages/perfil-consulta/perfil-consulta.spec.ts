import { registerLocaleData } from '@angular/common';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import localePt from '@angular/common/locales/pt';
import { TestBed } from '@angular/core/testing';
import { ActivatedRoute, convertToParamMap, provideRouter } from '@angular/router';
import { of } from 'rxjs';
import { describe, expect, it } from 'vitest';

import { AuthService } from '../../core/auth.service';
import { PerfilConsultaComponent } from './perfil-consulta';

// O app registra o português; o teste precisa registrar também para a data aparecer em pt-BR.
registerLocaleData(localePt, 'pt-BR');

function abrir(perfil: object, admin = false) {
  TestBed.configureTestingModule({
    providers: [
      provideRouter([]),
      provideHttpClient(),
      provideHttpClientTesting(),
      { provide: ActivatedRoute, useValue: { paramMap: of(convertToParamMap({ id: '7' })) } },
    ],
  });
  TestBed.inject(AuthService).perfil.set({ is_admin: admin } as never);
  const fixture = TestBed.createComponent(PerfilConsultaComponent);
  fixture.detectChanges();
  TestBed.inject(HttpTestingController)
    .expectOne((req) => req.url.endsWith('/usuarios/perfis/7/'))
    .flush({ id: 7, nome: 'Ana Souza', biografia: 'Mãe e professora.', foto: null, ...perfil });
  fixture.detectChanges();
  return fixture.nativeElement as HTMLElement;
}

describe('PerfilConsultaComponent (CDU-013)', () => {
  it('mostra as comunidades da pessoa, com link para cada uma', () => {
    const el = abrir({
      comunidades: [
        { id: 3, nome: 'Apoio TEA', categoria: 'Apoio', icone: null },
        { id: 9, nome: 'Escola', categoria: 'Educação', icone: null },
      ],
      postagens: [],
    });

    const links = [...el.querySelectorAll('#titulo-comunidades ~ ul a')];
    expect(links.map((a) => a.textContent?.trim())).toEqual(['Apoio TEA', 'Escola']);
    expect(links[0].getAttribute('href')).toBe('/comunidades/3');
  });

  it('mostra as últimas postagens com a comunidade, a data e as contagens', () => {
    const el = abrir({
      comunidades: [],
      postagens: [
        {
          id: 1,
          titulo: 'Dicas de rotina',
          comunidade_id: 3,
          comunidade: 'Apoio TEA',
          criado_em: '2026-11-20T10:00:00Z',
          curtidas: 1,
          comentarios: 2,
        },
      ],
    });

    const secao = el.querySelector('#titulo-postagens')!.parentElement!;
    expect(secao.textContent).toContain('Dicas de rotina');
    expect(secao.textContent).toContain('em Apoio TEA');
    expect(secao.textContent).toContain('1 curtida');
    expect(secao.textContent).toContain('2 comentários');
    expect(secao.querySelector('a')?.getAttribute('href')).toBe('/comunidades/3');
  });

  it('avisa com calma quando a pessoa ainda não participa de nada nem postou', () => {
    const el = abrir({ comunidades: [], postagens: [] });

    expect(el.textContent).toContain('Ainda não participa de nenhuma comunidade.');
    expect(el.textContent).toContain('Ainda não fez nenhuma postagem.');
  });

  it('convivente comum vê o botão de denunciar a pessoa e não vê a administração', () => {
    const el = abrir({ comunidades: [], postagens: [] });

    expect(el.textContent).toContain('Denunciar pessoa');
    expect(el.querySelector('app-administracao-perfil')).toBeNull();
  });

  it('administrador vê a administração da conta (log e denúncias) e não o botão de denunciar', () => {
    const el = abrir(
      {
        comunidades: [],
        postagens: [],
        administracao: {
          situacao: 'restrita',
          sancao_ativa_id: 1,
          sancoes: [
            {
              id: 1,
              tipo: 'restringir',
              motivo: 'Spam repetido.',
              aplicada_por: 'Admin',
              criada_em: '2026-11-20T10:00:00Z',
              expira_em: '2099-01-01T10:00:00Z',
              ativa: true,
              revogada_em: null,
              revogada_por: null,
              motivo_revogacao: '',
            },
          ],
          denuncias: [
            {
              id: 3,
              motivo: 'Spam',
              detalhe: 'Mandou propaganda.',
              denunciante: 'Bia',
              criado_em: '2026-11-19T10:00:00Z',
              status: 'analisada',
            },
          ],
        },
      },
      true,
    );

    expect(el.textContent).not.toContain('Denunciar pessoa');
    const painel = el.querySelector('app-administracao-perfil')!;
    expect(painel.textContent).toContain('Conta restrita');
    expect(painel.textContent).toContain('Spam repetido.');
    expect(painel.textContent).toContain('Por Admin');
    expect(painel.textContent).toContain('Mandou propaganda.');
    expect(painel.textContent).toContain('Denunciada por Bia');
  });
});
