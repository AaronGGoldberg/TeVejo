import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { MapaService, comporEndereco } from './mapa.service';

describe('comporEndereco (CDU010)', () => {
  it('junta rua, número, bairro e cidade', () => {
    expect(
      comporEndereco({ rua: 'Rua Mossoró', numero: '100', bairro: 'Petrópolis', cidade: 'Natal' }),
    ).toBe('Rua Mossoró, 100 - Petrópolis, Natal');
  });

  it('ignora o que ficou em branco', () => {
    expect(comporEndereco({ rua: 'Rua Mossoró', numero: '', bairro: '', cidade: 'Natal' })).toBe(
      'Rua Mossoró, Natal',
    );
  });
});

describe('MapaService.servicosDeSaude (CDU009)', () => {
  const centro = { lat: -5.8, lng: -35.2 };
  const resposta = (nome: string) =>
    new Response(
      JSON.stringify({
        elements: [{ type: 'node', id: 1, lat: -5.8, lon: -35.2, tags: { name: nome } }],
      }),
    );

  beforeEach(() => {
    localStorage.clear();
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  /** Simula o nosso backend fora do ar: os pedidos seguintes vão ao Overpass. */
  const semBackend =
    (overpass: (url: string) => Promise<Response>) =>
    (url: string): Promise<Response> =>
      url.startsWith('/api/') ? Promise.resolve(new Response('', { status: 502 })) : overpass(url);

  it('usa a lista do nosso backend e não consulta o Overpass', async () => {
    const consulta = vi.fn((url: string) => {
      expect(url).toBe('/api/servicos-saude/?lat=-5.80000&lng=-35.20000&raio=3000');
      return Promise.resolve(
        new Response(
          JSON.stringify({
            atualizado_em: '2026-12-02T00:00:00+00:00',
            servicos: [
              {
                id: 'node-1',
                nome: 'CER',
                lat: -5.8,
                lng: -35.2,
                endereco: '',
                telefone: null,
                horario: null,
                site: null,
                distancia_km: 0.25,
              },
            ],
          }),
        ),
      );
    });
    vi.stubGlobal('fetch', consulta);

    const lista = await new MapaService().servicosDeSaude(centro);

    expect(lista).toEqual([expect.objectContaining({ nome: 'CER', distanciaKm: 0.25 })]);
    expect(lista[0]).not.toHaveProperty('distancia_km');
    expect(consulta).toHaveBeenCalledTimes(1);
  });

  it('se o backend falha, consulta o Overpass', async () => {
    const pedidos: string[] = [];
    vi.stubGlobal(
      'fetch',
      vi.fn(
        semBackend((url) => {
          pedidos.push(url);
          return Promise.resolve(resposta('UBS'));
        }),
      ),
    );

    const lista = await new MapaService().servicosDeSaude(centro);

    expect(lista.map((s) => s.nome)).toEqual(['UBS']);
    expect(pedidos).toHaveLength(1);
  });

  it('se o primeiro servidor demora, o seguinte entra em paralelo e vale a primeira resposta', async () => {
    const pedidos: string[] = [];
    vi.stubGlobal(
      'fetch',
      vi.fn(
        semBackend((url) => {
          pedidos.push(url);
          return pedidos.length === 1
            ? new Promise<Response>(() => undefined)
            : Promise.resolve(resposta('UBS Rápida'));
        }),
      ),
    );

    const busca = new MapaService().servicosDeSaude(centro);
    await vi.advanceTimersByTimeAsync(2500);

    expect((await busca).map((s) => s.nome)).toEqual(['UBS Rápida']);
    expect(pedidos).toHaveLength(2);
  });

  it('se o primeiro servidor falha, o seguinte começa sem esperar a vez', async () => {
    const pedidos: string[] = [];
    vi.stubGlobal(
      'fetch',
      vi.fn(
        semBackend((url) => {
          pedidos.push(url);
          return Promise.resolve(
            pedidos.length === 1 ? new Response('', { status: 502 }) : resposta('Clínica'),
          );
        }),
      ),
    );

    const busca = new MapaService().servicosDeSaude(centro);
    await vi.advanceTimersByTimeAsync(0);

    expect((await busca).map((s) => s.nome)).toEqual(['Clínica']);
    expect(pedidos).toHaveLength(2);
  });

  it('guarda a lista do Overpass no navegador: outra visita não consulta de novo', async () => {
    const consulta = vi.fn(() => Promise.resolve(resposta('Hospital')));
    vi.stubGlobal('fetch', vi.fn(semBackend(consulta)));
    await new MapaService().servicosDeSaude(centro);

    const deNovo = await new MapaService().servicosDeSaude(centro);

    expect(deNovo.map((s) => s.nome)).toEqual(['Hospital']);
    expect(consulta).toHaveBeenCalledTimes(1);
  });
});
