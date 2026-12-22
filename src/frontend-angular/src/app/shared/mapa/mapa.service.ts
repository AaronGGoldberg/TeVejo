import { Injectable } from '@angular/core';

/**
 * Acesso aos serviços gratuitos do OpenStreetMap (CDU009, CDU010 e CDU030):
 *  - Photon: busca endereços e lugares da Grande Natal (serve para o autocomplete);
 *  - Nominatim: descobre o endereço de um ponto marcado no mapa;
 *  - Overpass: lista serviços de saúde perto de um ponto (só quando o nosso backend,
 *    que guarda essa lista, não responder: ver /api/servicos-saude/).
 *
 * Usa `fetch` de propósito, e não o HttpClient: o interceptor de login anexa o
 * token do usuário em toda chamada do HttpClient, e ele nunca pode ir para um
 * site de terceiros.
 */

export interface Ponto {
  lat: number;
  lng: number;
}

/** Endereço separado em partes, para a pessoa preencher campo a campo. */
export interface PartesEndereco {
  /** Nome da rua ou do lugar (ex.: "Rua Mossoró" ou "Hospital Onofre Lopes"). */
  rua: string;
  numero: string;
  bairro: string;
  cidade: string;
}

export interface Sugestao extends Ponto {
  /** Linha de cima: o nome do lugar ou da rua. */
  nome: string;
  /** Linha de baixo: número, bairro e cidade. */
  detalhe: string;
  partes: PartesEndereco;
}

/** Cidades da região atendida, para o campo "Cidade". */
export const CIDADES_REGIAO = [
  'Natal',
  'Parnamirim',
  'São Gonçalo do Amarante',
  'Macaíba',
  'Extremoz',
  'Ceará-Mirim',
];

/** Junta as partes num texto só: "Rua Mossoró, 100 - Petrópolis, Natal". */
export function comporEndereco(p: PartesEndereco): string {
  const rua = [p.rua.trim(), p.numero.trim()].filter(Boolean).join(', ');
  const local = [rua, p.bairro.trim()].filter(Boolean).join(' - ');
  return [local, p.cidade.trim()].filter(Boolean).join(', ');
}

export interface ServicoSaude extends Ponto {
  id: string;
  nome: string;
  endereco: string;
  telefone: string | null;
  horario: string | null;
  site: string | null;
  distanciaKm: number;
  tipoUnidade?: string | null;
  especialidade?: string | null;
  email?: string | null;
  whatsapp?: string | null;
}

/** Centro padrão do mapa quando não há localização: Natal/RN. */
export const CENTRO_PADRAO: Ponto = { lat: -5.7945, lng: -35.211 };

/**
 * Região atendida: Grande Natal (Natal, Parnamirim, São Gonçalo do Amarante, Macaíba,
 * Extremoz, Ceará-Mirim...). A busca de endereço não sai daqui.
 * Formato do Photon: oeste, sul, leste, norte.
 */
const REGIAO_BBOX = '-35.50,-6.05,-35.05,-5.55';

const PHOTON = 'https://photon.komoot.io';
const NOMINATIM = 'https://nominatim.openstreetmap.org';
/**
 * Servidores públicos do Overpass. O principal costuma ficar sobrecarregado (erro 502),
 * então tentamos os outros em seguida.
 */
const OVERPASS = [
  'https://overpass-api.de/api/interpreter',
  'https://overpass.private.coffee/api/interpreter',
  'https://overpass.kumi.systems/api/interpreter',
  'https://maps.mail.ru/osm/tools/overpass/api/interpreter',
];
const TEMPO_POR_SERVIDOR_MS = 12000;
/**
 * Se o servidor da vez não respondeu nesse tempo, o próximo já começa em paralelo
 * (vale a primeira resposta). Se ele falhar antes disso, o próximo começa na hora.
 */
const ESPERA_ANTES_DO_PROXIMO_MS = 2500;
/** Serviços de saúde mudam pouco: a lista vale por uma hora, mesmo recarregando a página. */
const VALIDADE_CACHE_MS = 60 * 60 * 1000;
const PREFIXO_CACHE = 'tevejo:overpass:v2:';

type Tags = Record<string, string>;

interface RespostaOverpass {
  elements: {
    type: string;
    id: number;
    lat?: number;
    lon?: number;
    center?: { lat: number; lon: number };
    tags?: Tags;
  }[];
}

function distanciaEmKm(a: Ponto, b: Ponto): number {
  const rad = (g: number) => (g * Math.PI) / 180;
  const dLat = rad(b.lat - a.lat);
  const dLng = rad(b.lng - a.lng);
  const h =
    Math.sin(dLat / 2) ** 2 + Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin(dLng / 2) ** 2;
  return 6371 * 2 * Math.asin(Math.sqrt(h));
}

function enderecoDe(tags: Tags): string {
  const rua = [tags['addr:street'], tags['addr:housenumber']].filter(Boolean).join(', ');
  return [rua, tags['addr:suburb'], tags['addr:city']].filter(Boolean).join(' - ');
}

@Injectable({ providedIn: 'root' })
export class MapaService {
  private async buscarJson<T>(url: string, init?: RequestInit): Promise<T> {
    const resposta = await fetch(url, { signal: AbortSignal.timeout(20000), ...init });
    if (!resposta.ok) throw new Error(`Falha ${resposta.status}`);
    return (await resposta.json()) as T;
  }

  /** Procura endereços na Grande Natal. Serve para o autocomplete enquanto a pessoa digita. */
  async buscarEndereco(texto: string): Promise<Sugestao[]> {
    const q = texto.trim();
    if (q.length < 3) return [];
    const url =
      `${PHOTON}/api/?limit=6&bbox=${REGIAO_BBOX}` +
      `&lat=${CENTRO_PADRAO.lat}&lon=${CENTRO_PADRAO.lng}&q=${encodeURIComponent(q)}`;
    const dados = await this.buscarJson<{
      features: {
        geometry: { coordinates: [number, number] };
        properties: Record<string, string>;
      }[];
    }>(url);

    return dados.features.map((f) => {
      const p = f.properties;
      const rua = [p['street'], p['housenumber']].filter(Boolean).join(', ');
      const nome = p['name'] ?? (rua || 'Local sem nome');
      const detalhe = [nome === p['name'] ? rua : '', p['district'], p['city']]
        .filter((parte, i, todas) => parte && todas.indexOf(parte) === i)
        .join(' - ');
      const partes: PartesEndereco = {
        rua: p['name'] ?? p['street'] ?? '',
        numero: p['housenumber'] ?? '',
        bairro: p['district'] ?? '',
        cidade: p['city'] ?? '',
      };
      return {
        nome,
        detalhe,
        partes,
        lat: f.geometry.coordinates[1],
        lng: f.geometry.coordinates[0],
      };
    });
  }

  /** Descobre rua, número, bairro e cidade de um ponto do mapa. Devolve null se não achar. */
  async enderecoDoPonto(ponto: Ponto): Promise<PartesEndereco | null> {
    const url = `${NOMINATIM}/reverse?format=jsonv2&addressdetails=1&accept-language=pt-BR&lat=${ponto.lat}&lon=${ponto.lng}`;
    const dado = await this.buscarJson<{ address?: Record<string, string> }>(url);
    const a = dado.address;
    if (!a) return null;
    return {
      rua: a['road'] ?? a['pedestrian'] ?? '',
      numero: a['house_number'] ?? '',
      bairro: a['suburb'] ?? a['neighbourhood'] ?? a['city_district'] ?? '',
      cidade: a['city'] ?? a['town'] ?? a['municipality'] ?? a['village'] ?? '',
    };
  }

  private cacheOverpass = new Map<string, { quando: number; dados: RespostaOverpass }>();

  /** Guarda na memória e no navegador (localStorage), para a próxima visita abrir na hora. */
  private guardarOverpass(chave: string, dados: RespostaOverpass): void {
    const registro = { quando: Date.now(), dados };
    this.cacheOverpass.set(chave, registro);
    try {
      localStorage.setItem(PREFIXO_CACHE + chave, JSON.stringify(registro));
    } catch {
      // Sem espaço ou armazenamento bloqueado: fica só o cache da memória.
    }
  }

  private lerOverpassGuardado(chave: string): RespostaOverpass | null {
    let registro = this.cacheOverpass.get(chave);
    if (!registro) {
      try {
        const bruto = localStorage.getItem(PREFIXO_CACHE + chave);
        registro = bruto ? JSON.parse(bruto) : undefined;
      } catch {
        registro = undefined;
      }
    }
    if (!registro || !Array.isArray(registro.dados?.elements)) return null;
    if (Date.now() - registro.quando >= VALIDADE_CACHE_MS) return null;
    this.cacheOverpass.set(chave, registro);
    return registro.dados;
  }

  private async pedirOverpass(
    servidor: string,
    consulta: string,
    cancelar: AbortSignal,
  ): Promise<RespostaOverpass> {
    const controle = new AbortController();
    const abortar = () => controle.abort();
    cancelar.addEventListener('abort', abortar);
    const limite = setTimeout(abortar, TEMPO_POR_SERVIDOR_MS);
    try {
      const resposta = await fetch(servidor, {
        method: 'POST',
        body: new URLSearchParams({ data: consulta }),
        signal: controle.signal,
      });
      if (!resposta.ok) throw new Error(`Falha ${resposta.status}`);
      const dados = (await resposta.json()) as RespostaOverpass;
      if (!Array.isArray(dados.elements)) throw new Error('Resposta inesperada');
      return dados;
    } finally {
      clearTimeout(limite);
      cancelar.removeEventListener('abort', abortar);
    }
  }

  /**
   * Os servidores públicos do Overpass vivem sobrecarregados. Em vez de esperar um
   * por um (até 12 s cada), o próximo entra em paralelo se o anterior demorar ou
   * falhar; vale a primeira resposta e os outros pedidos são cancelados.
   */
  private async consultarOverpass(consulta: string, chave: string): Promise<RespostaOverpass> {
    const guardado = this.lerOverpassGuardado(chave);
    if (guardado) return guardado;

    const cancelar = new AbortController();
    const liberar: (() => void)[] = [];
    const vez = OVERPASS.map((_, i) => new Promise<void>((pronto) => (liberar[i] = pronto)));
    liberar[0](); // o primeiro servidor começa na hora
    const relogios = OVERPASS.slice(1).map((_, i) =>
      setTimeout(() => liberar[i + 1](), (i + 1) * ESPERA_ANTES_DO_PROXIMO_MS),
    );

    const tentativas = OVERPASS.map(async (servidor, i) => {
      await vez[i];
      if (cancelar.signal.aborted) throw new Error('Cancelado');
      try {
        return await this.pedirOverpass(servidor, consulta, cancelar.signal);
      } catch (erro) {
        liberar[i + 1]?.(); // falhou: o próximo não precisa esperar a vez
        throw erro;
      }
    });

    try {
      const dados = await Promise.any(tentativas);
      this.guardarOverpass(chave, dados);
      return dados;
    } catch (erro) {
      throw erro instanceof AggregateError ? (erro.errors.at(-1) ?? erro) : erro;
    } finally {
      cancelar.abort();
      relogios.forEach(clearTimeout);
      liberar.forEach((pronto) => pronto());
    }
  }

  /**
   * Serviços de saúde num raio (em metros) ao redor do ponto, do mais perto ao mais longe.
   * Primeiro pergunta ao nosso backend, que guarda a lista da Grande Natal e responde na
   * hora. Só se ele falhar é que consultamos os servidores públicos do Overpass direto.
   */
  async servicosDeSaude(centro: Ponto, raioMetros = 3000): Promise<ServicoSaude[]> {
    try {
      return await this.servicosDoBackend(centro, raioMetros);
    } catch {
      return this.servicosDoOverpass(centro, raioMetros);
    }
  }

  private async servicosDoBackend(centro: Ponto, raioMetros: number): Promise<ServicoSaude[]> {
    const url =
      `/api/servicos-saude/?lat=${centro.lat.toFixed(5)}&lng=${centro.lng.toFixed(5)}` +
      `&raio=${raioMetros}`;
    const dados = await this.buscarJson<{
      servicos: (Omit<ServicoSaude, 'distanciaKm'> & { distancia_km: number })[];
    }>(url, { signal: AbortSignal.timeout(10000) });
    if (!Array.isArray(dados.servicos)) throw new Error('Resposta inesperada');
    return dados.servicos.map(({ distancia_km, ...s }) => ({ ...s, distanciaKm: distancia_km }));
  }

  private async servicosDoOverpass(centro: Ponto, raioMetros: number): Promise<ServicoSaude[]> {
    const consulta =
      `[out:json][timeout:15];(` +
      `nwr["healthcare"](around:${raioMetros},${centro.lat},${centro.lng});` +
      `nwr["amenity"~"^(clinic|doctors|hospital|dentist|pharmacy)$"](around:${raioMetros},${centro.lat},${centro.lng});` +
      `nwr["shop"="drugstore"](around:${raioMetros},${centro.lat},${centro.lng});` +
      `);out center 40;`;
    const dados = await this.consultarOverpass(
      consulta,
      `${centro.lat.toFixed(3)},${centro.lng.toFixed(3)},${raioMetros}`,
    );

    const servicos: ServicoSaude[] = [];
    for (const el of dados.elements) {
      const tags = el.tags ?? {};
      const lat = el.lat ?? el.center?.lat;
      const lng = el.lon ?? el.center?.lon;
      if (lat === undefined || lng === undefined || !tags['name']) continue;
      servicos.push({
        id: `${el.type}-${el.id}`,
        nome: tags['name'],
        lat,
        lng,
        endereco: enderecoDe(tags),
        telefone: tags['phone'] ?? tags['contact:phone'] ?? null,
        horario: tags['opening_hours'] ?? null,
        tipoUnidade:
          [tags['healthcare'], tags['amenity'], tags['shop']].filter(Boolean).join(';') || null,
        especialidade: tags['healthcare:speciality'] ?? tags['healthcare'] ?? null,
        email: tags['contact:email'] ?? tags['email'] ?? null,
        whatsapp: tags['contact:whatsapp'] ?? tags['whatsapp'] ?? null,
        // O fallback público não fornece a verificação feita pelo backend.
        site: null,
        distanciaKm: distanciaEmKm(centro, { lat, lng }),
      });
    }
    return servicos.sort((a, b) => a.distanciaKm - b.distanciaKm);
  }
}
