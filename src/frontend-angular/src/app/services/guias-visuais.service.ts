import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';
import { Curador } from './conteudo.service';

export type CaminhoGuia = 'preparar' | 'rotina' | 'aconteceu';
export type FocoGuia = '' | 'seguranca' | 'desconforto' | 'pressao_social';
export type StatusGuia = 'rascunho' | 'publicado';
export type TipoPasso =
  | 'passo'
  | 'por_onde_comecar'
  | 'pode_mudar'
  | 'comunicar'
  | 'apoio'
  | 'evitar'
  | 'procurar_ajuda';
export type TipoFonte =
  | 'orgao_publico'
  | 'universidade'
  | 'programa_tea'
  | 'estudo'
  | 'organizacao_autista'
  | 'acessibilidade'
  | 'relato';

export const CAMINHOS: { valor: CaminhoGuia; rotulo: string; curto: string; icone: string }[] = [
  { valor: 'preparar', rotulo: 'Quero me preparar', curto: 'Preparação', icone: 'fa-route' },
  {
    valor: 'rotina',
    rotulo: 'Quero organizar uma rotina',
    curto: 'Rotina',
    icone: 'fa-list-check',
  },
  {
    valor: 'aconteceu',
    rotulo: 'Aconteceu agora. O que eu faço?',
    curto: 'Aconteceu agora',
    icone: 'fa-life-ring',
  },
];

export const FOCOS: { valor: Exclude<FocoGuia, ''>; rotulo: string; explicacao: string }[] = [
  {
    valor: 'seguranca',
    rotulo: 'Risco real à segurança',
    explicacao:
      'Pode haver queda, ferimento ou acidente. O guia cuida primeiro da segurança no ambiente.',
  },
  {
    valor: 'desconforto',
    rotulo: 'Sinal de desconforto',
    explicacao:
      'A pessoa está sobrecarregada ou angustiada. O guia ajuda a reduzir o que incomoda e a dar apoio.',
  },
  {
    valor: 'pressao_social',
    rotulo: 'Reação das pessoas ao redor',
    explicacao:
      'O comportamento é seguro e o peso vem dos olhares. O guia ajuda a lidar com a pressão e a preservar a dignidade da pessoa autista.',
  },
];

export const TIPOS_PASSO: { valor: TipoPasso; rotulo: string; icone: string }[] = [
  { valor: 'passo', rotulo: 'Passo', icone: 'fa-shoe-prints' },
  { valor: 'por_onde_comecar', rotulo: 'Por onde começar', icone: 'fa-flag' },
  { valor: 'pode_mudar', rotulo: 'O que pode mudar', icone: 'fa-shuffle' },
  { valor: 'comunicar', rotulo: 'Comunicar uma necessidade', icone: 'fa-comment-dots' },
  { valor: 'apoio', rotulo: 'Opção de apoio', icone: 'fa-hand-holding-heart' },
  { valor: 'evitar', rotulo: 'O que evitar', icone: 'fa-ban' },
  { valor: 'procurar_ajuda', rotulo: 'Quando procurar ajuda', icone: 'fa-phone' },
];

export const TIPOS_FONTE: { valor: TipoFonte; rotulo: string }[] = [
  { valor: 'orgao_publico', rotulo: 'Órgão público de saúde ou educação' },
  { valor: 'universidade', rotulo: 'Universidade' },
  { valor: 'programa_tea', rotulo: 'Programa especializado em TEA' },
  { valor: 'estudo', rotulo: 'Estudo científico' },
  { valor: 'organizacao_autista', rotulo: 'Organização liderada por pessoas autistas' },
  { valor: 'acessibilidade', rotulo: 'Acessibilidade e comunicação' },
  { valor: 'relato', rotulo: 'Relato de experiência' },
];

export interface PassoGuia {
  id?: number;
  ordem?: number;
  tipo: TipoPasso;
  tipo_display?: string;
  titulo: string;
  texto: string;
  ilustracao: string;
}

export interface FonteGuia {
  id?: number;
  titulo: string;
  organizacao: string;
  url: string;
  tipo: TipoFonte;
  tipo_display?: string;
  o_que_sustenta: string;
}

export interface ProgressoRotina {
  passos_concluidos: number[];
  passo_atual: number;
  atualizado_em?: string | null;
}

interface GuiaComum {
  id: number;
  titulo: string;
  resumo: string;
  caminho: CaminhoGuia;
  caminho_display: string;
  foco: FocoGuia;
  foco_display: string;
  status: StatusGuia;
  curador: Curador | null;
  favoritado_por_mim: boolean;
  sou_autor: boolean;
  publicado_em: string | null;
  atualizado_em: string;
}

export interface GuiaResumo extends GuiaComum {
  primeiro_passo: PassoGuia | null;
  total_passos: number;
}

export interface Guia extends GuiaComum {
  para_quem: string;
  frases_busca: string;
  passos: PassoGuia[];
  fontes: FonteGuia[];
  divergencias: string;
  envolve_saude_seguranca: boolean;
  revisado_por: string;
  participacao_autista: boolean;
  revisao_profissional: boolean;
  revisao_profissional_detalhe: string;
  meu_progresso: ProgressoRotina | null;
  criado_em: string;
}

export interface SalvarGuiaPayload {
  titulo: string;
  resumo: string;
  caminho: CaminhoGuia;
  foco: FocoGuia;
  para_quem: string;
  frases_busca: string;
  passos: PassoGuia[];
  fontes: FonteGuia[];
  divergencias: string;
  envolve_saude_seguranca: boolean;
  revisado_por: string;
  participacao_autista: boolean;
  revisao_profissional: boolean;
  revisao_profissional_detalhe: string;
}

export interface FiltroGuias {
  caminho?: CaminhoGuia;
  busca?: string;
  meus?: boolean;
}

/** API dos Guias e Rotinas Visuais (CDU-033 e CDU-034). */
@Injectable({ providedIn: 'root' })
export class GuiasVisuaisService {
  private http = inject(HttpClient);
  private base = `${environment.apiUrl}/guias`;

  listar(filtro: FiltroGuias = {}): Observable<GuiaResumo[]> {
    let params = new HttpParams();
    if (filtro.caminho) params = params.set('caminho', filtro.caminho);
    if (filtro.busca) params = params.set('busca', filtro.busca);
    if (filtro.meus) params = params.set('meus', '1');
    return this.http.get<GuiaResumo[]>(`${this.base}/`, { params });
  }

  obter(id: number): Observable<Guia> {
    return this.http.get<Guia>(`${this.base}/${id}/`);
  }

  criar(payload: SalvarGuiaPayload): Observable<Guia> {
    return this.http.post<Guia>(`${this.base}/`, payload);
  }

  atualizar(id: number, payload: SalvarGuiaPayload): Observable<Guia> {
    return this.http.put<Guia>(`${this.base}/${id}/`, payload);
  }

  remover(id: number): Observable<void> {
    return this.http.delete<void>(`${this.base}/${id}/`);
  }

  publicar(id: number): Observable<Guia> {
    return this.http.post<Guia>(`${this.base}/${id}/publicar/`, {});
  }

  despublicar(id: number): Observable<Guia> {
    return this.http.post<Guia>(`${this.base}/${id}/despublicar/`, {});
  }

  favoritos(): Observable<GuiaResumo[]> {
    return this.http.get<GuiaResumo[]>(`${this.base}/favoritos/`);
  }

  favoritar(id: number): Observable<void> {
    return this.http.put<void>(`${this.base}/${id}/favorito/`, {});
  }

  desfavoritar(id: number): Observable<void> {
    return this.http.delete<void>(`${this.base}/${id}/favorito/`);
  }

  salvarProgresso(id: number, progresso: ProgressoRotina): Observable<ProgressoRotina> {
    return this.http.put<ProgressoRotina>(`${this.base}/${id}/progresso/`, {
      passos_concluidos: progresso.passos_concluidos,
      passo_atual: progresso.passo_atual,
    });
  }
}

export function rotuloCaminho(caminho: CaminhoGuia): string {
  return CAMINHOS.find((c) => c.valor === caminho)?.curto ?? caminho;
}
