import { DOCUMENT } from '@angular/common';
import { Component, ElementRef, HostListener, inject, signal, viewChild } from '@angular/core';
import { VLibrasService } from '../../core/vlibras.service';

@Component({ selector: 'app-vlibras', standalone: true, templateUrl: './vlibras.html' })
export class VLibrasComponent {
  readonly libras = inject(VLibrasService);
  readonly aviso = signal('');
  private readonly documento = inject(DOCUMENT);
  private readonly quadro = viewChild.required<ElementRef<HTMLIFrameElement>>('quadro');

  @HostListener('window:message', ['$event'])
  sincronizar(evento: MessageEvent): void {
    if (evento.source !== this.quadro().nativeElement.contentWindow || evento.origin !== 'null')
      return;
    if (evento.data?.tipo === 'tevejo-vlibras-painel' && typeof evento.data.aberto === 'boolean') {
      this.libras.aberto.set(evento.data.aberto);
      this.aviso.set('');
    }
    if (evento.data?.tipo === 'tevejo-vlibras-erro')
      this.aviso.set(
        'Não foi possível carregar o VLibras. Desative e ative o recurso para tentar novamente.',
      );
  }

  @HostListener('document:click', ['$event'])
  traduzir(evento: MouseEvent): void {
    if (!this.libras.aberto() || !(evento.target instanceof Element)) return;
    const alvo = evento.target;
    if (alvo.closest('a,button,label,form,input,select,textarea,[contenteditable],[role="button"]'))
      return;
    const bloco = alvo.closest<HTMLElement>('p,h1,h2,h3,h4,h5,h6,li,blockquote,figcaption');
    if (!bloco || !this.documento.getElementById('main-content')?.contains(bloco)) return;
    if (bloco.querySelector('input,select,textarea,[contenteditable]')) return;
    const texto = this.documento.getSelection()?.toString().trim();
    const selecao = this.documento.getSelection();
    const trecho =
      texto &&
      bloco.contains(selecao?.anchorNode ?? null) &&
      bloco.contains(selecao?.focusNode ?? null)
        ? texto
        : bloco.innerText.trim();
    if (!trecho || trecho.length > 1000) {
      this.aviso.set('Selecione um trecho de até 1.000 caracteres e clique nele.');
      return;
    }
    this.aviso.set('');
    this.quadro().nativeElement.contentWindow?.postMessage(
      { tipo: 'tevejo-vlibras-trecho', texto: trecho },
      '*',
    );
  }
}
