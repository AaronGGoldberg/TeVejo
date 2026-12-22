import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';
import { Tag } from './tags.service';

export interface Curador {
  id: number;
  nome: string;
  especialidade: string;
}

export type MotivoDenuncia = 'desatualizado' | 'incorreto' | 'link_quebrado' | 'outro';
export type StatusDenuncia = 'em_analise' | 'resolvida';

export interface MinhaDenuncia {
  id: number;
  motivo: MotivoDenuncia;
  motivo_display: string;
  status: StatusDenuncia;
  criado_em: string;
}

export interface ConteudoEducacional {
  id: number;
  titulo: string;
  fonte: string;
  descricao: string;
  imagem?: string | null;
  imagem_alt?: string;
  capa_editorial?: string;
  demonstrativo?: boolean;
  atualizado_em?: string | null;
  pode_editar?: boolean;
  tipos: Tag[];
  curador: Curador | null;
  minha_denuncia: MinhaDenuncia | null;
  criado_em: string;
}

export interface CriarConteudoPayload {
  titulo: string;
  fonte: string;
  descricao: string;
  tipos_ids: number[];
}

export interface DenunciaPayload {
  motivo: MotivoDenuncia;
  descricao?: string;
}

export interface Denuncia {
  id: number;
  conteudo: number;
  convivente: string;
  motivo: MotivoDenuncia;
  motivo_display: string;
  descricao: string;
  status: StatusDenuncia;
  status_display: string;
  criado_em: string;
}

@Injectable({ providedIn: 'root' })
export class ConteudoService {
  private http = inject(HttpClient);
  private base = `${environment.apiUrl}/conteudos/conteudo-educacional`;

  listarSalvos(): Observable<ConteudoEducacional[]> {
    return this.http.get<ConteudoEducacional[]>(`${this.base}/salvos/`);
  }

  consultarSalvo(id: number): Observable<{ salvo: boolean }> {
    return this.http.get<{ salvo: boolean }>(`${this.base}/${id}/favorito/`);
  }

  definirSalvo(id: number, salvo: boolean): Observable<void> {
    const url = `${this.base}/${id}/favorito/`;
    return salvo ? this.http.put<void>(url, {}) : this.http.delete<void>(url);
  }

  listar(): Observable<ConteudoEducacional[]> {
    return this.http.get<ConteudoEducacional[]>(`${this.base}/`);
  }

  criar(
    payload: CriarConteudoPayload,
    imagem?: File,
    descricaoImagem = '',
  ): Observable<ConteudoEducacional> {
    const dados = imagem ? this.comImagem(payload, imagem, descricaoImagem) : payload;
    return this.http.post<ConteudoEducacional>(`${this.base}/`, dados);
  }

  private comImagem(
    payload: Partial<CriarConteudoPayload>,
    imagem: File,
    descricao: string,
  ): FormData {
    const dados = new FormData();
    for (const [chave, valor] of Object.entries(payload)) {
      if (Array.isArray(valor)) {
        valor.forEach((id) => dados.append(chave, String(id)));
      } else {
        dados.set(chave, valor);
      }
    }
    dados.set('imagem', imagem);
    dados.set('imagem_alt', descricao);
    return dados;
  }

  atualizar(
    id: number,
    payload: Partial<CriarConteudoPayload>,
    imagem?: File,
    imagem_alt?: string,
    remover_capa = false,
  ): Observable<ConteudoEducacional> {
    const dados = imagem
      ? this.comImagem(payload, imagem, imagem_alt ?? '')
      : { ...payload, imagem_alt, remover_capa };
    return this.http.patch<ConteudoEducacional>(`${this.base}/${id}/`, dados);
  }

  remover(id: number): Observable<void> {
    return this.http.delete<void>(`${this.base}/${id}/`);
  }

  obterPorId(id: number): Observable<ConteudoEducacional> {
    return this.http.get<ConteudoEducacional>(`${this.base}/${id}/`);
  }

  denunciar(id: number, payload: DenunciaPayload): Observable<Denuncia> {
    return this.http.post<Denuncia>(`${this.base}/${id}/denunciar/`, payload);
  }
}
