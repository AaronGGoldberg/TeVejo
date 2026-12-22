import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

/** Página para endereços que não existem no TeVejo (erro 404). */
@Component({
  selector: 'app-nao-encontrado',
  standalone: true,
  imports: [RouterLink],
  template: `
    <div class="min-h-screen flex items-center justify-center p-5">
      <section class="w-full max-w-xl tv-card tv-card-marca p-8 sm:p-10 text-center space-y-4">
        <img src="/assets/logo.svg" alt="TeVejo" class="h-11 w-auto mx-auto" />
        <p class="tv-page-eyebrow">Erro 404</p>
        <h1 class="tv-page-title">Não encontramos esta página</h1>
        <p class="tv-page-subtitle">
          O endereço pode estar errado ou a página mudou de lugar. Você não fez nada de errado.
        </p>
        <a routerLink="/" class="tv-btn tv-btn-primary">Voltar ao início</a>
      </section>
    </div>
  `,
})
export class NaoEncontradoComponent {}
