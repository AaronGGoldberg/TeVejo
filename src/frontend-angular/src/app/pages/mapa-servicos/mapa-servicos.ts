import {
  AfterViewInit,
  Component,
  ElementRef,
  OnDestroy,
  ViewChild,
  computed,
  inject,
  signal,
} from '@angular/core';
import { CommonModule } from '@angular/common';
import * as L from 'leaflet';

import { CENTRO_PADRAO, MapaService, Ponto, ServicoSaude } from '../../shared/mapa/mapa.service';
import { criarMapa, linkComoChegar, pino } from '../../shared/mapa/mapa.util';
import {
  GRUPOS_FILTRO,
  PERGUNTAS,
  canaisDoServico,
  classificacoesDoServico,
  linkEmail,
  linkWhatsApp,
} from './encaminhamento';

/** CDU009 - Visualizar Mapa de Serviços de Saúde (dados do OpenStreetMap). */
@Component({
  selector: 'app-mapa-servicos',
  standalone: true,
  imports: [CommonModule],
  styleUrl: './mapa-encaminhamento.css',
  templateUrl: './mapa-servicos.html',
  styles: [
    `
      .tv-mapa {
        height: min(36rem, 75vh);
        min-height: 24rem;
        width: 100%;
        border-radius: var(--tv-radius);
        border: 1px solid var(--tv-border-blue);
        overflow: hidden;
      }
    `,
  ],
})
export class MapaServicosComponent implements AfterViewInit, OnDestroy {
  private servico = inject(MapaService);

  @ViewChild('mapa', { static: true }) private el!: ElementRef<HTMLElement>;
  private mapa?: L.Map;
  private camada = L.layerGroup();
  private marcadores = new Map<string, L.Marker>();

  readonly carregando = signal(false);
  readonly erro = signal<string | null>(null);
  readonly aviso = signal<string | null>(null);
  readonly todos = signal<ServicoSaude[]>([]);
  readonly selecionadoId = signal<string | null>(null);
  readonly localizando = signal(false);
  readonly gruposFiltro = GRUPOS_FILTRO;
  readonly perguntas = PERGUNTAS;
  readonly filtro = signal<string | null>(null);
  readonly visiveis = computed(() => {
    const filtro = this.filtro();
    return filtro
      ? this.todos().filter((s) => classificacoesDoServico(s).some(({ id }) => id === filtro))
      : this.todos();
  });
  readonly contato = signal<ServicoSaude | null>(null);
  readonly canais = computed(() => {
    const contato = this.contato();
    return contato ? canaisDoServico(contato) : null;
  });
  readonly mensagem = signal('');
  readonly email = computed(() => {
    const email = this.canais()?.email;
    return email ? linkEmail(email, this.mensagem()) : null;
  });
  readonly whatsapp = computed(() => {
    const numero = this.canais()?.whatsapp;
    return numero ? linkWhatsApp(numero, this.mensagem()) : null;
  });
  readonly classificacoesDoServico = classificacoesDoServico;

  private centro: Ponto = CENTRO_PADRAO;
  private voce = L.layerGroup();

  /** Mostra onde a pessoa está e o círculo de até onde a localização pode ter errado. */
  private marcarVoce(ponto: Ponto, margem: number): void {
    if (!this.mapa) return;
    this.voce.clearLayers();
    this.voce.addTo(this.mapa);
    const circulo = L.circle([ponto.lat, ponto.lng], {
      radius: margem,
      color: '#22B8CF',
      weight: 1,
      fillColor: '#22B8CF',
      fillOpacity: 0.1,
    }).addTo(this.voce);
    L.circleMarker([ponto.lat, ponto.lng], {
      radius: 8,
      color: '#FFFFFF',
      weight: 3,
      fillColor: '#22B8CF',
      fillOpacity: 1,
    })
      .bindTooltip('Você está aqui (aproximadamente)')
      .addTo(this.voce);
    if (margem > 1500) this.mapa.fitBounds(circulo.getBounds());
  }

  ngAfterViewInit(): void {
    this.mapa = criarMapa(this.el.nativeElement, CENTRO_PADRAO, 13);
    this.camada.addTo(this.mapa);
    this.aviso.set(
      'Mostramos o mapa de Natal. Use o botão abaixo para ver o que tem perto de você, ou procure um bairro.',
    );
    this.carregar();
  }

  ngOnDestroy(): void {
    this.mapa?.remove();
  }

  /** Só pede a localização quando a pessoa clica. Ela não é enviada ao nosso servidor. */
  usarMinhaLocalizacao(): void {
    if (!navigator.geolocation) {
      this.aviso.set(
        'Este aparelho não consegue informar a localização. Procure um bairro ou endereço.',
      );
      return;
    }
    this.localizando.set(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        this.localizando.set(false);
        const ponto = { lat: pos.coords.latitude, lng: pos.coords.longitude };
        const margem = Math.round(pos.coords.accuracy);
        this.irPara(ponto);
        this.marcarVoce(ponto, margem);
        if (margem > 300) {
          // No computador o navegador estima pela rede (Wi-Fi/IP) e pode errar por quilômetros.
          const quanto =
            margem >= 1000 ? `${(margem / 1000).toFixed(1).replace('.', ',')} km` : `${margem} m`;
          this.aviso.set(
            `Sua localização veio aproximada (pode errar até ${quanto}). Para mais precisão, use o celular com o GPS ligado ou procure seu bairro ou endereço abaixo.`,
          );
        }
      },
      () => {
        this.localizando.set(false);
        // Fluxo Alternativo II
        this.aviso.set(
          'Sem a sua localização, mostramos o mapa de Natal. Você pode digitar um endereço ou bairro para buscar.',
        );
      },
      // Alta precisão (GPS no celular) e sem reaproveitar uma posição antiga guardada pelo navegador.
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 0 },
    );
  }

  async buscarLugar(texto: string): Promise<void> {
    this.erro.set(null);
    try {
      const achados = await this.servico.buscarEndereco(texto);
      if (achados.length === 0) {
        this.aviso.set('Não achamos esse lugar. Tente só o bairro e a cidade.');
        return;
      }
      this.irPara(achados[0]);
    } catch {
      this.aviso.set('Não foi possível buscar agora. Tente novamente em instantes.');
    }
  }

  selecionar(s: ServicoSaude): void {
    this.selecionadoId.set(s.id);
    this.mapa?.setView([s.lat, s.lng], 17);
    this.marcadores.get(s.id)?.openPopup();
  }

  comoChegar(s: ServicoSaude): string {
    return linkComoChegar(s);
  }

  aplicarFiltro(filtro: string): void {
    this.filtro.set(filtro || null);
    this.selecionadoId.set(null);
    this.desenhar();
  }

  linkSite(s: ServicoSaude): string | null {
    // Só aceita http(s): o endereço do site vem de dados abertos, que qualquer pessoa edita.
    return s.site && /^https?:\/\//i.test(s.site) ? s.site : null;
  }

  temCanal(servico: ServicoSaude): boolean {
    const { email, telefone, whatsapp, site } = canaisDoServico(servico);
    return !!(email || telefone || whatsapp || site);
  }

  abrirContato(servico: ServicoSaude, janela: HTMLDialogElement): void {
    this.contato.set(servico);
    this.prepararMensagem(this.perguntas[0].texto);
    janela.showModal();
  }

  prepararMensagem(pergunta: string): void {
    this.mensagem.set(
      `Olá! Encontrei ${this.contato()?.nome} pelo mapa do TeVejo. ${pergunta} Obrigado!`,
    );
  }

  fecharContato(): void {
    this.contato.set(null);
    this.mensagem.set('');
  }

  textoDistancia(km: number): string {
    return km < 1 ? `${Math.round(km * 10) * 100} m` : `${km.toFixed(1).replace('.', ',')} km`;
  }

  private irPara(ponto: Ponto): void {
    this.centro = ponto;
    this.aviso.set(null);
    this.mapa?.setView([ponto.lat, ponto.lng], 14);
    this.carregar();
  }

  async carregar(): Promise<void> {
    this.carregando.set(true);
    this.erro.set(null);
    try {
      this.todos.set(await this.servico.servicosDeSaude(this.centro));
      this.desenhar();
    } catch {
      // Fluxo Alternativo III
      this.todos.set([]);
      this.desenhar();
      this.erro.set('Não foi possível carregar o mapa agora. Tente novamente mais tarde.');
    } finally {
      this.carregando.set(false);
    }
  }

  private desenhar(): void {
    this.camada.clearLayers();
    this.marcadores.clear();
    for (const s of this.visiveis()) {
      const nome = document.createElement('strong');
      nome.textContent = s.nome; // textContent: o nome vem de dados abertos e não pode virar HTML
      const marcador = L.marker([s.lat, s.lng], { icon: pino(), title: s.nome })
        .bindPopup(nome)
        .on('click', () => this.selecionadoId.set(s.id));
      marcador.addTo(this.camada);
      this.marcadores.set(s.id, marcador);
    }
  }
}
