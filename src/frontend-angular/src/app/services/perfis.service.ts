import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { map } from 'rxjs';
import { environment } from '../../environments/environment';

export interface ComunidadeDoPerfil {
  id: number;
  nome: string;
  categoria: string;
  icone: string | null;
}

export interface PostagemDoPerfil {
  id: number;
  titulo: string;
  comunidade_id: number;
  comunidade: string;
  criado_em: string;
  curtidas: number;
  comentarios: number;
}

export type SituacaoConta = 'ativa' | 'restrita' | 'banida';

export interface SancaoDoPerfil {
  id: number;
  tipo: 'restringir' | 'banir';
  motivo: string;
  aplicada_por: string | null;
  criada_em: string;
  expira_em: string | null;
  ativa: boolean;
  revogada_em: string | null;
  revogada_por: string | null;
  motivo_revogacao: string;
}

export interface DenunciaRecebida {
  id: number;
  motivo: string;
  detalhe: string;
  denunciante: string | null;
  criado_em: string;
  status: 'pendente' | 'analisada';
}

/** O que só o administrador vê no perfil: situação da conta, o log de sanções e as denúncias. */
export interface AdministracaoDoPerfil {
  situacao: SituacaoConta;
  sancao_ativa_id: number | null;
  sancoes: SancaoDoPerfil[];
  denuncias: DenunciaRecebida[];
}

export interface NovaSancao {
  tipo: 'restringir' | 'banir';
  motivo: string;
  duracao_dias?: number;
}

export interface PerfilConsulta {
  id: number;
  nome: string;
  biografia: string | null;
  foto: string | null;
  /** Só vêm ao abrir uma pessoa, não na lista. */
  comunidades?: ComunidadeDoPerfil[];
  postagens?: PostagemDoPerfil[];
  /** Só na lista do administrador. */
  situacao?: SituacaoConta;
  denuncias_pendentes?: number;
  /** Só no perfil aberto por um administrador. */
  administracao?: AdministracaoDoPerfil;
}

interface PaginaPerfis {
  count: number;
  next: string | null;
  previous: string | null;
  results: PerfilConsulta[];
}

@Injectable({ providedIn: 'root' })
export class PerfisService {
  private http = inject(HttpClient);
  private url = `${environment.apiUrl}/usuarios/perfis/`;

  listar(busca: string, pagina: number, apenasDenunciadas = false) {
    const params: Record<string, string | number> = { search: busca, page: pagina };
    if (apenasDenunciadas) params['denunciadas'] = 1;
    return this.http.get<PaginaPerfis>(this.url, { params });
  }

  /** Convivente denuncia uma conta (e não uma postagem). */
  denunciar(id: number, motivo: string, detalhe: string) {
    return this.http.post<{ mensagem: string }>(`${this.url}${id}/denunciar/`, { motivo, detalhe });
  }

  /** Administrador restringe ou bane uma conta. Devolve a administração atualizada. */
  sancionar(id: number, sancao: NovaSancao) {
    return this.http.post<AdministracaoDoPerfil>(`${this.url}${id}/sancoes/`, sancao);
  }

  /** Administrador desfaz uma sanção ainda ativa. */
  revogar(sancaoId: number, motivo: string) {
    return this.http.post<AdministracaoDoPerfil>(
      `${environment.apiUrl}/usuarios/sancoes/${sancaoId}/revogar/`,
      { motivo },
    );
  }

  obter(id: number) {
    return this.http.get<PerfilConsulta>(`${this.url}${id}/`).pipe(
      map((perfil) => {
        if (perfil?.id !== id || typeof perfil.nome !== 'string' || !perfil.nome.trim()) {
          throw new Error('Perfil incompleto');
        }
        return perfil;
      }),
    );
  }
}
