import { Component, ElementRef, effect, inject, signal, viewChild } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';

import { environment } from '../../../environments/environment';
import { AuthService } from '../../core/auth.service';
import { HeroMarcaComponent } from '../../shared/hero-marca/hero-marca';

declare const google: any;

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink, HeroMarcaComponent],
  templateUrl: './login.html',
})
export class LoginComponent {
  private auth = inject(AuthService);
  private router = inject(Router);
  private route = inject(ActivatedRoute);

  private googleButton = viewChild<ElementRef<HTMLElement>>('googleButton');

  username = '';
  password = '';
  mostrarSenha = signal(false);
  enviando = signal(false);
  erro = signal<string | null>(
    // CDU019 - Fluxo Alternativo I: voltou para cá por recusar o termo.
    this.route.snapshot.queryParamMap.get('termo') === 'recusado'
      ? 'O aceite é obrigatório para utilizar a plataforma TeVejo.'
      : null,
  );

  private googleIniciado = false;

  constructor() {
    // O formulário some da tela enquanto envia (para mostrar o carregando) e volta depois,
    // com o espaço do botão do Google vazio. Por isso o botão é desenhado de novo toda vez
    // que esse espaço aparece, e não só na primeira abertura da tela.
    effect(() => {
      const botao = this.googleButton()?.nativeElement;
      if (botao) this.desenharBotaoGoogle(botao);
    });
  }

  /** Desenha o botão do Google. Se o script do Google ainda não carregou, tenta de novo por alguns segundos. */
  private desenharBotaoGoogle(botao: HTMLElement, tentativa = 0): void {
    if (typeof google === 'undefined') {
      if (tentativa < 20) setTimeout(() => this.desenharBotaoGoogle(botao, tentativa + 1), 250);
      return;
    }
    if (!botao.isConnected && tentativa > 0) return; // o espaço saiu da tela enquanto esperava

    if (!this.googleIniciado) {
      google.accounts.id.initialize({
        client_id: environment.googleClientId,
        callback: (resposta: { credential: string }) =>
          this.onGoogleCredential(resposta.credential),
      });
      this.googleIniciado = true;
    }
    google.accounts.id.renderButton(botao, { theme: 'outline', size: 'large', width: 320 });
  }

  onGoogleCredential(idToken: string): void {
    if (this.enviando()) return;
    this.erro.set(null);
    this.enviando.set(true);

    this.auth.loginGoogle(idToken).subscribe({
      next: () => {
        this.enviando.set(false);
        this.router.navigateByUrl(this.auth.rotaAposEntrar());
      },
      error: (err) => {
        this.enviando.set(false);
        this.erro.set(this.mensagemDoErro(err, 'Não foi possível entrar com o Google.'));
      },
    });
  }

  onSubmit(): void {
    if (this.enviando()) return;
    this.erro.set(null);
    this.enviando.set(true);

    this.auth.login(this.username, this.password).subscribe({
      next: () => {
        this.enviando.set(false);
        this.router.navigateByUrl(this.auth.rotaAposEntrar());
      },
      error: (err) => {
        this.enviando.set(false);
        this.erro.set(this.mensagemDoErro(err, 'Usuário ou senha inválidos.'));
      },
    });
  }

  /**
   * Conta suspensa (403): mostra o motivo, que o servidor só informa a quem acertou a senha.
   * Muitas tentativas (429): avisa com calma. Qualquer outro erro: a mensagem de sempre.
   */
  private mensagemDoErro(
    err: { status?: number; error?: Record<string, string[]> },
    padrao: string,
  ): string {
    const suspensa = err?.error?.['conta_suspensa']?.[0];
    if (err?.status === 403 && suspensa) return suspensa;
    if (err?.status === 429) {
      return (
        err?.error?.['non_field_errors']?.[0] ??
        'Muitas tentativas. Espere alguns minutos e tente de novo.'
      );
    }
    return padrao;
  }
}
