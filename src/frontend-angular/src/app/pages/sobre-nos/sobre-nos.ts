import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Component, effect, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { finalize } from 'rxjs';

import { AuthService } from '../../core/auth.service';
import { environment } from '../../../environments/environment';

interface HistoriaTevejo {
  capitulos: { disciplina: string; periodo: string; titulo: string; paragrafos: string[] }[];
  grupos: {
    nome: string;
    cor: string;
    itens: { nome: string; descricao: string; icone: string; sigla: string }[];
  }[];
  conclusao: string[];
  pergunta_final: string;
}

@Component({
  selector: 'app-sobre-nos',
  imports: [ReactiveFormsModule],
  templateUrl: './sobre-nos.html',
  styleUrls: ['./sobre-nos.css', './sobre-nos-bastidores.css', './sobre-nos-animacoes.css'],
})
export class SobreNosComponent {
  readonly auth = inject(AuthService);
  readonly historia = signal<HistoriaTevejo | null>(null);
  readonly carregandoBastidores = signal(false);
  readonly erroBastidores = signal('');
  private readonly http = inject(HttpClient);
  readonly curso = 'Tecnologia em Análise e Desenvolvimento de Sistemas';
  readonly equipe = [
    { nome: 'Aaron Goldberg', foto: 'aaron' },
    { nome: 'Fernando Yuri', foto: 'fernando' },
    { nome: 'Lorrany Fagundes', foto: 'lorrany' },
    { nome: 'Ramon Couto', foto: 'ramon' },
    { nome: 'João Pedro', foto: 'joao' },
    { nome: 'Manoel Junior', foto: 'manoel' },
  ];
  readonly contato = inject(FormBuilder).nonNullable.group({
    nome: ['', [Validators.required, Validators.maxLength(100)]],
    email: ['', [Validators.required, Validators.email, Validators.maxLength(254)]],
    assunto: ['', [Validators.required, Validators.maxLength(120)]],
    mensagem: ['', [Validators.required, Validators.maxLength(3000)]],
  });
  readonly enviando = signal(false);
  readonly sucesso = signal(false);
  readonly erro = signal('');

  private interacoesFoto = 0;
  private guiAtivo?: HTMLButtonElement;
  private dialogoAtivo?: HTMLDialogElement;

  constructor() {
    effect(() => {
      if (this.auth.isLoggedIn()) return;
      this.interacoesFoto = 0;
      if (this.guiAtivo) this.guiAtivo.hidden = true;
      this.dialogoAtivo?.close();
      this.historia.set(null);
    });
  }

  descobrirBastidores(foto: HTMLElement, gui: HTMLButtonElement): void {
    if (!this.auth.isLoggedIn() || !gui.hidden || ++this.interacoesFoto < 7) return;
    this.interacoesFoto = 0;

    const retangulo = foto.getBoundingClientRect();
    gui.style.setProperty('--gui-x', `${retangulo.left + retangulo.width / 2}px`);
    gui.style.setProperty(
      '--gui-y',
      `${Math.max(0, Math.min(innerHeight, retangulo.top + retangulo.height / 2))}px`,
    );
    this.guiAtivo = gui;
    gui.hidden = false;
  }

  abrirBastidores(gui: HTMLButtonElement, dialogo: HTMLDialogElement): void {
    if (!this.auth.isLoggedIn()) return;
    this.dialogoAtivo = dialogo;
    this.erroBastidores.set('');
    dialogo.dataset['etapa'] = 'premio';
    dialogo.setAttribute('aria-labelledby', 'gui-premio-titulo');
    dialogo.showModal();
    gui.hidden = true;
  }

  prosseguirBastidores(dialogo: HTMLDialogElement, titulo: HTMLElement): void {
    if (!this.auth.isLoggedIn() || this.carregandoBastidores()) return;
    this.carregandoBastidores.set(true);
    this.erroBastidores.set('');
    this.http
      .get<HistoriaTevejo>(`${environment.apiUrl}/sobre-nos/bastidores/`)
      .pipe(finalize(() => this.carregandoBastidores.set(false)))
      .subscribe({
        next: (historia) => {
          if (!dialogo.open || !this.auth.isLoggedIn()) return;
          this.historia.set(historia);
          dialogo.dataset['etapa'] = 'historia';
          dialogo.setAttribute('aria-labelledby', titulo.id);
          titulo.focus();
        },
        error: () =>
          this.erroBastidores.set(
            'Não foi possível abrir os bastidores. Tente novamente com uma sessão ativa.',
          ),
      });
  }

  enviar(): void {
    if (this.enviando()) return;
    this.sucesso.set(false);
    this.erro.set('');
    if (this.contato.invalid) {
      this.contato.markAllAsTouched();
      this.erro.set('Confira os campos e informe um e-mail válido.');
      return;
    }

    const { nome, email, assunto, mensagem } = this.contato.getRawValue();
    if (!nome.trim() || !assunto.trim() || !mensagem.trim()) {
      this.erro.set('Preencha o nome, o assunto e a mensagem.');
      return;
    }

    this.enviando.set(true);
    this.http
      .post<void>(`${environment.apiUrl}/sobre-nos/contato/`, {
        nome: nome.trim(),
        email: email.trim(),
        assunto: assunto.trim(),
        mensagem: mensagem.trim(),
      })
      .pipe(finalize(() => this.enviando.set(false)))
      .subscribe({
        next: () => {
          this.contato.reset();
          this.sucesso.set(true);
        },
        error: (erro: HttpErrorResponse) => {
          this.erro.set(
            erro.status === 429
              ? 'Você enviou muitas mensagens. Tente novamente mais tarde.'
              : 'Não foi possível enviar sua mensagem agora. Tente novamente.',
          );
        },
      });
  }
}
