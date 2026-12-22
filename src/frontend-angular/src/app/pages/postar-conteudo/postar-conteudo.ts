import { Component, OnDestroy, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { forkJoin, of } from 'rxjs';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';

import { ConteudoService } from '../../services/conteudo.service';
import { Tag, TagsService } from '../../services/tags.service';
import { EditorTextoComponent } from '../../shared/editor-texto/editor-texto';
import { LIMITES } from '../../shared/limites';

interface TagSelecionavel extends Tag {
  selecionada: boolean;
}

@Component({
  selector: 'app-postar-conteudo',
  standalone: true,
  imports: [CommonModule, RouterLink, FormsModule, EditorTextoComponent],
  templateUrl: './postar-conteudo.html',
  styleUrl: './postar-conteudo.css',
})
export class PostarConteudoComponent implements OnInit, OnDestroy {
  private tagsService = inject(TagsService);
  private conteudoService = inject(ConteudoService);
  private router = inject(Router);

  readonly id = inject(ActivatedRoute).snapshot.paramMap.get('id');
  readonly destino = this.id ? ['/conteudo-educacional', this.id] : ['/conteudo-educacional'];
  pronto = signal(false);
  removerCapa = false;

  tituloConteudo = '';
  fonteConteudo = '';
  descricaoConteudo = '';
  imagem?: File;
  previaImagem = '';
  descricaoImagem = '';

  selecionarImagem(campo: HTMLInputElement): void {
    const arquivo = campo.files?.[0];
    if (!arquivo) return;
    if (
      arquivo.size > 5 * 1024 * 1024 ||
      !['image/jpeg', 'image/png', 'image/webp'].includes(arquivo.type)
    ) {
      campo.value = '';
      this.erro.set('Escolha uma imagem JPG, PNG ou WebP de até 5 MB.');
      return;
    }
    this.liberarPrevia();
    this.erro.set(null);
    this.removerCapa = false;
    this.descricaoImagem = '';
    this.imagem = arquivo;
    this.previaImagem = URL.createObjectURL(arquivo);
  }

  ngOnDestroy(): void {
    this.liberarPrevia();
  }

  private liberarPrevia(): void {
    if (this.imagem) URL.revokeObjectURL(this.previaImagem);
  }

  removerImagem(campo: HTMLInputElement): void {
    this.liberarPrevia();
    campo.value = '';
    this.imagem = undefined;
    this.previaImagem = '';
    this.descricaoImagem = '';
    this.removerCapa = true;
  }

  novaTag = '';
  readonly limites = LIMITES;

  tags = signal<TagSelecionavel[]>([]);
  enviando = signal(false);
  criandoTag = signal(false);
  erro = signal<string | null>(null);

  ngOnInit(): void {
    forkJoin({
      tags: this.tagsService.listar(),
      conteudo: this.id ? this.conteudoService.obterPorId(Number(this.id)) : of(null),
    }).subscribe({
      next: ({ tags, conteudo }) => {
        if (conteudo && !conteudo.pode_editar) {
          this.erro.set('Somente o curador que publicou este conteúdo pode editá-lo.');
          return;
        }
        if (conteudo) {
          this.tituloConteudo = conteudo.titulo;
          this.fonteConteudo = conteudo.fonte;
          this.descricaoConteudo = conteudo.descricao;
          this.descricaoImagem = conteudo.imagem_alt ?? '';
          this.previaImagem =
            conteudo.imagem ||
            (conteudo.capa_editorial
              ? '/assets/curadoria/' + conteudo.capa_editorial + '.webp'
              : '');
        }
        const selecionadas = new Set(conteudo?.tipos.map((tag) => tag.id));
        this.tags.set(tags.map((tag) => ({ ...tag, selecionada: selecionadas.has(tag.id) })));
        this.pronto.set(true);
      },
      error: () => this.erro.set('Não foi possível carregar o formulário.'),
    });
  }

  toggleTag(tag: TagSelecionavel): void {
    this.tags.update((arr) =>
      arr.map((t) => (t.id === tag.id ? { ...t, selecionada: !t.selecionada } : t)),
    );
  }

  criarTag(): void {
    const nome = this.novaTag.trim();
    if (this.criandoTag() || !nome) return;
    if (nome.length < 3) {
      this.erro.set('O nome da categoria deve ter pelo menos 3 caracteres.');
      return;
    }
    const existente = this.tags().find((t) => t.nome.toLowerCase() === nome.toLowerCase());
    if (existente) {
      if (!existente.selecionada) this.toggleTag(existente);
      this.novaTag = '';
      return;
    }

    this.erro.set(null);
    this.criandoTag.set(true);
    this.tagsService.criar(nome).subscribe({
      next: (tag) => {
        this.tags.update((arr) => [...arr, { ...tag, selecionada: true }]);
        this.novaTag = '';
        this.criandoTag.set(false);
      },
      error: () => {
        this.erro.set('Não foi possível criar a categoria.');
        this.criandoTag.set(false);
      },
    });
  }

  onSubmit(): void {
    if (!this.pronto() || this.enviando()) return;
    this.erro.set(null);

    const tipos_ids = this.tags()
      .filter((t) => t.selecionada)
      .map((t) => t.id);

    if (!tipos_ids.length) {
      this.erro.set('Selecione pelo menos uma categoria.');
      return;
    }
    this.enviando.set(true);
    const dados = {
      titulo: this.tituloConteudo,
      fonte: this.fonteConteudo,
      descricao: this.descricaoConteudo,
      tipos_ids,
    };
    const alt = this.descricaoImagem.trim();
    const requisicao = this.id
      ? this.conteudoService.atualizar(Number(this.id), dados, this.imagem, alt, this.removerCapa)
      : this.conteudoService.criar(dados, this.imagem, alt);
    requisicao.subscribe({
      next: () => {
        this.enviando.set(false);
        this.router.navigate(this.destino);
      },
      error: (err) => {
        this.enviando.set(false);
        if (err?.status === 401) {
          this.erro.set('Você precisa estar logado para postar.');
        } else if (err?.status === 403) {
          this.erro.set('Apenas curadores podem postar conteúdo.');
        } else if (err?.error && typeof err.error === 'object') {
          this.erro.set(Object.values(err.error).flat().join(' '));
        } else {
          this.erro.set('Falha ao enviar conteúdo.');
        }
      },
    });
  }
}
