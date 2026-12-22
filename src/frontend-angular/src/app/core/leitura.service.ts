import { DOCUMENT } from '@angular/common';
import { inject, Injectable, signal } from '@angular/core';
import { textoSelecionadoNoConteudo } from '../shared/texto-selecionado';

@Injectable({ providedIn: 'root' })
export class LeituraService {
  private readonly documento = inject(DOCUMENT);
  private readonly sintetizador = this.documento.defaultView?.speechSynthesis;
  private fala: SpeechSynthesisUtterance | undefined;

  readonly ativada = signal(false);
  readonly lendo = signal(false);
  readonly aviso = signal('');

  alternar(): void {
    this.ativada.update((ativa) => !ativa);
    if (this.ativada()) this.sintetizador?.getVoices();
    else this.parar();
  }

  lerSelecao(): void {
    const texto = textoSelecionadoNoConteudo(this.documento);
    if (!texto) {
      this.aviso.set('Selecione um trecho do conteúdo da página para ouvir.');
      return;
    }
    this.ler(texto);
  }

  ler(texto: string): void {
    this.parar();
    if (!this.sintetizador || typeof SpeechSynthesisUtterance === 'undefined') {
      this.aviso.set('Este navegador não oferece leitura em voz alta.');
      return;
    }
    const vozes = this.sintetizador.getVoices().filter((voz) => voz.localService);
    const voz =
      vozes.find((item) => item.lang.toLowerCase() === 'pt-br') ??
      vozes.find((item) => /^pt(?:-|$)/i.test(item.lang));
    // Alguns navegadores móveis só enumeram as vozes após a primeira fala.
    const fala = new SpeechSynthesisUtterance(texto);
    fala.lang = voz?.lang ?? 'pt-BR';
    if (voz) fala.voice = voz;
    fala.onend = () => this.finalizar(fala);
    fala.onerror = () =>
      this.finalizar(fala, 'Não foi possível ler o texto com a voz do dispositivo.');
    this.fala = fala;
    this.lendo.set(true);
    this.sintetizador.speak(fala);
  }

  parar(): void {
    if (this.fala) {
      this.fala = undefined;
      this.sintetizador?.cancel();
    }
    this.lendo.set(false);
    this.aviso.set('');
  }

  private finalizar(fala: SpeechSynthesisUtterance, aviso = ''): void {
    if (this.fala !== fala) return;
    this.fala = undefined;
    this.lendo.set(false);
    this.aviso.set(aviso);
  }
}
