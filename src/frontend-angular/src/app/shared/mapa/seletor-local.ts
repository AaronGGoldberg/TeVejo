import {
  AfterViewInit,
  Component,
  ElementRef,
  HostListener,
  OnDestroy,
  ViewChild,
  inject,
  input,
  output,
  signal,
} from '@angular/core';
import { CommonModule } from '@angular/common';
import * as L from 'leaflet';

import {
  CENTRO_PADRAO,
  CIDADES_REGIAO,
  MapaService,
  PartesEndereco,
  Ponto,
  ServicoSaude,
  Sugestao,
  comporEndereco,
} from './mapa.service';
import { criarMapa, pino } from './mapa.util';

export interface LocalEscolhido extends Ponto {
  /** Endereço montado a partir dos campos (rua, número, bairro e cidade). */
  endereco: string | null;
}

/**
 * CDU010 - escolher o ponto exato do encontro no mapa.
 * O endereço é preenchido campo a campo (rua, número, bairro, cidade) e a pessoa
 * pode: procurar com sugestões, tocar/arrastar o pino ou usar a própria localização
 * (só se clicar e permitir).
 */
@Component({
  selector: 'app-seletor-local',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="space-y-4">
      <!-- 1. Nome da rua ou do lugar, com sugestões em menu suspenso -->
      <div>
        <label class="tv-label" for="sl-rua">Nome da rua ou do lugar</label>
        <div class="relative">
          <input
            id="sl-rua"
            type="text"
            class="tv-input"
            autocomplete="off"
            #busca
            role="combobox"
            aria-autocomplete="list"
            aria-controls="sl-lista"
            [attr.aria-expanded]="sugestoes().length > 0"
            placeholder="Comece a escrever. Ex: Rua Mossoró"
            [value]="partes().rua"
            (input)="aoDigitarRua(busca.value)"
            (keydown.enter)="$event.preventDefault(); buscar(busca.value)"
            (keydown.escape)="sugestoes.set([])"
          />

          @if (sugestoes().length > 0) {
            <ul id="sl-lista" role="listbox" class="sugestoes" aria-label="Lugares encontrados">
              @for (s of sugestoes(); track $index) {
                <li role="option">
                  <button type="button" (click)="escolherSugestao(s)">
                    <i class="fas fa-location-dot" aria-hidden="true"></i>
                    <span>
                      <strong>{{ s.nome }}</strong>
                      @if (s.detalhe) {
                        <small>{{ s.detalhe }}</small>
                      }
                    </span>
                  </button>
                </li>
              }
            </ul>
          }
        </div>
        <p class="text-xs mt-1" style="color: var(--color-tv-muted-fg);">
          As sugestões aparecem enquanto você escreve. Só mostramos lugares de Natal, Parnamirim e
          região.
        </p>
      </div>

      <!-- 2. Número, bairro e cidade -->
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <div>
          <label class="tv-label" for="sl-numero">Número</label>
          <input
            id="sl-numero"
            type="text"
            inputmode="numeric"
            class="tv-input"
            maxlength="10"
            placeholder="Ex: 100"
            [value]="partes().numero"
            (input)="mudar('numero', $any($event.target).value)"
          />
        </div>
        <div>
          <label class="tv-label" for="sl-bairro">Bairro</label>
          <input
            id="sl-bairro"
            type="text"
            class="tv-input"
            maxlength="80"
            placeholder="Ex: Petrópolis"
            [value]="partes().bairro"
            (input)="mudar('bairro', $any($event.target).value)"
          />
        </div>
        <div>
          <label class="tv-label" for="sl-cidade">Cidade</label>
          <select
            id="sl-cidade"
            class="tv-input"
            (change)="mudar('cidade', $any($event.target).value)"
          >
            @for (c of cidades(); track c) {
              <option [value]="c" [selected]="c === partes().cidade">
                {{ c }}
              </option>
            }
          </select>
        </div>
      </div>

      <div class="flex flex-wrap gap-2">
        <button
          type="button"
          class="tv-btn tv-btn-primary"
          (click)="acharNoMapa()"
          [disabled]="buscando()"
        >
          <i class="fas fa-map-pin text-xs" aria-hidden="true"></i>
          {{ buscando() ? 'Procurando…' : 'Achar no mapa' }}
        </button>
        <button
          type="button"
          class="tv-btn tv-btn-secondary"
          (click)="usarMinhaLocalizacao()"
          [disabled]="localizando()"
        >
          <i class="fas fa-crosshairs text-xs" aria-hidden="true"></i>
          {{ localizando() ? 'Procurando…' : 'Usar minha localização' }}
        </button>
      </div>
      <p class="text-xs" style="color: var(--color-tv-muted-fg);">
        A localização é opcional. O navegador vai pedir a sua permissão. Usamos a sua localização só
        agora, para colocar o pino no mapa. Não guardamos onde você está.
      </p>

      @if (aviso(); as msg) {
        <p class="text-sm" style="color: var(--color-tv-muted-fg);" role="status">
          {{ msg }}
        </p>
      }

      <!-- 3. Mapa: toque ou arraste o pino para acertar o lugar -->
      <div
        #mapa
        class="tv-mapa"
        role="application"
        aria-label="Mapa. Toque no lugar do encontro ou arraste o pino para ajustar."
      ></div>

      <p
        class="text-sm"
        [style.color]="marcado() ? 'var(--color-tv-success)' : 'var(--color-tv-muted-fg)'"
        role="status"
      >
        <i
          class="fas"
          [class.fa-circle-check]="marcado()"
          [class.fa-hand-pointer]="!marcado()"
          aria-hidden="true"
        ></i>
        {{
          marcado()
            ? 'Lugar marcado. Se precisar, arraste o pino para ajustar.'
            : 'Toque no mapa para marcar o lugar do encontro.'
        }}
      </p>

      <!-- Opcional: serviços de saúde perto do pino. Só busca quando a pessoa abre. -->
      <details class="saude" (toggle)="aoAlternarSaude($any($event.target).open)">
        <summary>
          <span
            ><i class="fas fa-house-medical" aria-hidden="true"></i> Lugares de saúde perto do
            pino</span
          >
          <small>Opcional</small>
        </summary>
        <div class="saude-corpo" aria-live="polite">
          @if (!marcado()) {
            <p>Marque o lugar do encontro no mapa para ver os serviços de saúde que ficam perto.</p>
          }
          @if (marcado() && carregandoSaude()) {
            <p>Procurando…</p>
          }
          @if (marcado() && erroSaude()) {
            <p>Não foi possível buscar agora. Tente de novo em instantes.</p>
          }
          @if (marcado() && !carregandoSaude() && !erroSaude() && saude().length === 0) {
            <p>Não encontramos serviços de saúde num raio de 1 km deste lugar.</p>
          }
          @if (marcado() && !carregandoSaude() && saude().length > 0) {
            <ul>
              @for (s of saude(); track s.id) {
                <li>
                  <strong>{{ s.nome }}</strong>
                  <small
                    >{{ textoDistancia(s.distanciaKm) }}
                    @if (s.endereco) {
                      · {{ s.endereco }}
                    }
                  </small>
                </li>
              }
            </ul>
          }
        </div>
      </details>
    </div>
  `,
  styles: [
    `
      .sugestoes {
        position: absolute;
        left: 0;
        right: 0;
        top: 100%;
        margin-top: 0.25rem;
        z-index: 2000; /* acima dos botões do mapa (Leaflet usa até 1000) */
        max-height: 18rem;
        overflow-y: auto;
        border: 1px solid var(--tv-border-blue);
        border-radius: var(--tv-radius);
        background: var(--color-tv-card);
        box-shadow: var(--tv-shadow-md);
      }
      .sugestoes li + li {
        border-top: 1px solid var(--tv-border-blue);
      }
      .sugestoes button {
        display: flex;
        width: 100%;
        gap: 0.75rem;
        align-items: flex-start;
        text-align: left;
        padding: 0.75rem 1rem;
        min-height: 3rem;
        background: transparent;
        color: var(--color-tv-foreground);
        cursor: pointer;
      }
      .sugestoes button:hover,
      .sugestoes button:focus-visible {
        background: var(--color-tv-sidebar-accent);
      }
      .sugestoes i {
        color: var(--color-tv-primary);
        margin-top: 0.25rem;
      }
      .sugestoes span {
        min-width: 0;
        overflow-wrap: anywhere;
      }
      .sugestoes strong {
        display: block;
        font-weight: 600;
      }
      .sugestoes small {
        display: block;
        color: var(--color-tv-muted-fg);
        font-size: 0.8125rem;
      }
      .saude {
        border: 1px solid var(--tv-border-blue);
        border-radius: var(--tv-radius);
        background: var(--color-tv-card);
      }
      .saude summary {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.75rem;
        min-height: 3rem;
        padding: 0.75rem 1rem;
        cursor: pointer;
        font-weight: 600;
        color: var(--color-tv-primary-ink);
      }
      .saude summary small {
        font-weight: 400;
        color: var(--color-tv-muted-fg);
      }
      .saude-corpo {
        padding: 0 1rem 1rem;
        font-size: 0.875rem;
        color: var(--color-tv-muted-fg);
      }
      .saude-corpo li {
        padding: 0.5rem 0;
        border-top: 1px solid var(--tv-border-blue);
      }
      .saude-corpo strong {
        display: block;
        color: var(--color-tv-foreground);
        font-weight: 600;
      }
      .saude-corpo small {
        display: block;
      }
      .tv-mapa {
        /* Retangular (mais largo que alto), como as outras imagens do site */
        height: min(26rem, 60vh);
        min-height: 18rem;
        width: 100%;
        border-radius: var(--tv-radius);
        border: 1px solid var(--tv-border-blue);
        overflow: hidden;
      }
    `,
  ],
})
export class SeletorLocalComponent implements AfterViewInit, OnDestroy {
  private servico = inject(MapaService);

  /** Ponto já escolhido (ao editar). */
  readonly inicial = input<Ponto | null>(null);
  readonly escolhido = output<LocalEscolhido>();

  @ViewChild('mapa', { static: true }) private el!: ElementRef<HTMLElement>;
  private mapa?: L.Map;
  private marcador?: L.Marker;
  private circulo?: L.Circle;

  readonly partes = signal<PartesEndereco>({
    rua: '',
    numero: '',
    bairro: '',
    cidade: CIDADES_REGIAO[0],
  });
  readonly cidades = signal<string[]>([...CIDADES_REGIAO]);
  readonly sugestoes = signal<Sugestao[]>([]);
  readonly aviso = signal<string | null>(null);
  readonly buscando = signal(false);
  readonly localizando = signal(false);
  readonly marcado = signal(false);

  // Serviços de saúde perto do pino (seção opcional, recolhida)
  readonly saude = signal<ServicoSaude[]>([]);
  readonly carregandoSaude = signal(false);
  readonly erroSaude = signal(false);
  private saudeAberta = false;
  private ultimaSaude = 0;

  ngAfterViewInit(): void {
    const inicio = this.inicial();
    this.mapa = criarMapa(this.el.nativeElement, inicio ?? CENTRO_PADRAO, inicio ? 17 : 13);
    this.mapa.on('click', (e: L.LeafletMouseEvent) =>
      this.colocarPino({ lat: e.latlng.lat, lng: e.latlng.lng }, true),
    );
    if (inicio) this.colocarPino(inicio, false);
  }

  @HostListener('document:click', ['$event'])
  fecharMenuAoClicarFora(evento: Event): void {
    if (
      this.sugestoes().length > 0 &&
      !(evento.target as HTMLElement).closest('.sugestoes, #sl-rua')
    ) {
      this.sugestoes.set([]);
    }
  }

  ngOnDestroy(): void {
    clearTimeout(this.espera);
    this.mapa?.remove();
  }

  // ----- serviços de saúde perto (opcional) -----

  aoAlternarSaude(aberta: boolean): void {
    this.saudeAberta = aberta;
    if (aberta) this.carregarSaude();
  }

  textoDistancia(km: number): string {
    return km < 1 ? `${Math.round(km * 10) * 100} m` : `${km.toFixed(1).replace('.', ',')} km`;
  }

  private async carregarSaude(): Promise<void> {
    if (!this.marcador) return;
    const { lat, lng } = this.marcador.getLatLng();
    const minha = ++this.ultimaSaude;
    this.carregandoSaude.set(true);
    this.erroSaude.set(false);
    try {
      const achados = await this.servico.servicosDeSaude({ lat, lng }, 1000);
      if (minha === this.ultimaSaude) this.saude.set(achados.slice(0, 6));
    } catch {
      if (minha === this.ultimaSaude) this.erroSaude.set(true);
    } finally {
      if (minha === this.ultimaSaude) this.carregandoSaude.set(false);
    }
  }

  // ----- campos -----

  mudar(campo: keyof PartesEndereco, valor: string): void {
    this.partes.update((p) => ({ ...p, [campo]: valor }));
    this.emitir();
  }

  /** A cidade vem do mapa e pode não estar na lista: acrescenta para aparecer no campo. */
  private aplicarPartes(novas: Partial<PartesEndereco>): void {
    const cidade = novas.cidade?.trim();
    if (cidade && !this.cidades().includes(cidade)) this.cidades.update((c) => [...c, cidade]);
    this.partes.update((p) => ({
      rua: novas.rua ?? p.rua,
      numero: novas.numero ?? p.numero,
      bairro: novas.bairro ?? p.bairro,
      cidade: cidade || p.cidade,
    }));
  }

  /** Só avisa o formulário quando já existe um ponto no mapa. */
  private emitir(): void {
    if (!this.marcador) return;
    const { lat, lng } = this.marcador.getLatLng();
    this.escolhido.emit({ lat, lng, endereco: comporEndereco(this.partes()) || null });
  }

  // ----- autocomplete -----

  private espera?: ReturnType<typeof setTimeout>;
  private ultimaBusca = 0;

  /** Autocomplete: espera a pessoa parar de digitar um instante antes de buscar. */
  aoDigitarRua(texto: string): void {
    this.mudar('rua', texto);
    clearTimeout(this.espera);
    if (texto.trim().length < 3) {
      this.sugestoes.set([]);
      this.aviso.set(null);
      return;
    }
    this.espera = setTimeout(() => this.buscar(texto), 400);
  }

  async buscar(texto: string): Promise<void> {
    clearTimeout(this.espera);
    this.aviso.set(null);
    if (texto.trim().length < 3) {
      this.sugestoes.set([]);
      this.aviso.set('Escreva pelo menos 3 letras do lugar ou da rua.');
      return;
    }
    const minhaBusca = ++this.ultimaBusca;
    this.buscando.set(true);
    try {
      const achados = await this.servico.buscarEndereco(texto);
      if (minhaBusca !== this.ultimaBusca) return; // chegou uma busca mais nova
      this.sugestoes.set(achados);
      if (achados.length === 0) {
        this.aviso.set(
          'Não achamos esse lugar na Grande Natal. Tente o nome da rua ou toque no mapa para marcar o lugar.',
        );
      }
    } catch {
      this.aviso.set('Não foi possível buscar agora. Você pode tocar no mapa para marcar o lugar.');
    } finally {
      if (minhaBusca === this.ultimaBusca) this.buscando.set(false);
    }
  }

  /** Escolheu uma sugestão: preenche os campos e põe o pino. */
  escolherSugestao(s: Sugestao): void {
    this.sugestoes.set([]);
    this.aviso.set(null);
    this.aplicarPartes(s.partes);
    this.colocarPino({ lat: s.lat, lng: s.lng }, false);
    this.mapa?.setView([s.lat, s.lng], 16);
  }

  /** Usa os campos que a pessoa preencheu para achar o ponto no mapa. */
  async acharNoMapa(): Promise<void> {
    this.sugestoes.set([]);
    const p = this.partes();
    if (p.rua.trim().length < 3) {
      this.aviso.set('Escreva o nome da rua ou do lugar primeiro.');
      return;
    }
    this.aviso.set(null);
    this.buscando.set(true);
    try {
      const achados = await this.servico.buscarEndereco(comporEndereco({ ...p, numero: '' }));
      if (achados.length === 0) {
        this.aviso.set('Não achamos esse endereço. Toque no mapa para marcar o lugar.');
        return;
      }
      const primeiro = achados[0];
      this.colocarPino({ lat: primeiro.lat, lng: primeiro.lng }, false);
      this.mapa?.setView([primeiro.lat, primeiro.lng], 17);
      this.aviso.set('Confira se o pino está no lugar certo. Se não estiver, arraste ele.');
    } catch {
      this.aviso.set('Não foi possível buscar agora. Toque no mapa para marcar o lugar.');
    } finally {
      this.buscando.set(false);
    }
  }

  // ----- localização e pino -----

  usarMinhaLocalizacao(): void {
    this.aviso.set(null);
    if (!navigator.geolocation) {
      this.aviso.set(
        'Este aparelho não consegue informar a localização. Procure o endereço ou toque no mapa.',
      );
      return;
    }
    this.localizando.set(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        this.localizando.set(false);
        const ponto = { lat: pos.coords.latitude, lng: pos.coords.longitude };
        this.colocarPino(ponto, true);
        const margem = Math.round(pos.coords.accuracy);
        if (this.mapa) {
          // O círculo mostra até onde a localização pode ter errado.
          this.circulo = L.circle([ponto.lat, ponto.lng], {
            radius: margem,
            color: '#635AE0',
            weight: 1,
            fillColor: '#635AE0',
            fillOpacity: 0.12,
          }).addTo(this.mapa);
          this.mapa.fitBounds(this.circulo.getBounds(), { maxZoom: 17 });
        }
        if (margem > 300) {
          this.aviso.set(
            `Sua localização veio com pouca precisão (pode errar uns ${margem} m). Arraste o pino até o lugar certo.`,
          );
        }
      },
      () => {
        this.localizando.set(false);
        this.aviso.set(
          'Tudo bem, sem a localização. Procure o endereço ou toque no mapa para marcar o lugar.',
        );
      },
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 0 },
    );
  }

  /** Põe (ou move) o pino. Se pedido, descobre rua, número, bairro e cidade do ponto. */
  private async colocarPino(ponto: Ponto, descobrirEndereco: boolean): Promise<void> {
    if (!this.mapa) return;
    this.circulo?.remove();
    this.circulo = undefined;
    if (this.marcador) {
      this.marcador.setLatLng([ponto.lat, ponto.lng]);
    } else {
      this.marcador = L.marker([ponto.lat, ponto.lng], {
        icon: pino(),
        draggable: true,
        keyboard: true,
        title: 'Lugar do encontro',
      }).addTo(this.mapa);
      this.marcador.on('dragend', () => {
        const p = this.marcador!.getLatLng();
        this.colocarPino({ lat: p.lat, lng: p.lng }, true);
      });
    }
    this.marcado.set(true);
    this.emitir();
    if (this.saudeAberta) this.carregarSaude();

    if (descobrirEndereco) {
      try {
        const achadas = await this.servico.enderecoDoPonto(ponto);
        if (achadas) {
          this.aplicarPartes(achadas);
          this.emitir();
        }
      } catch {
        // Sem o endereço do ponto, a pessoa ainda pode preencher os campos à mão.
      }
    }
  }
}
