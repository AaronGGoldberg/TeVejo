# TeVejo no GitHub Pages

[Abrir a demonstração](https://aaronggoldberg.github.io/TeVejo/)

Use **Demo** na lateral para entrar como convivente, moderador, curador ou administrador local. Também é possível escolher outra pessoa da população. Em **Entrar → Criar uma conta**, use um nome e um usuário fictícios. A demonstração dispensa senha e e-mail real.

Para testar a integração, publique como moderador em Famílias Atípicas do Nordeste. Troque de perfil, participe da comunidade e comente. Volte ao primeiro perfil para conferir. Faça isso na mesma aba. As alterações ficam no IndexedDB desse navegador, sem sincronização entre abas, dispositivos ou visitantes. **Restaurar exemplos** descarta as alterações locais da demonstração.

## O que está sendo demonstrado

A interface usa o Angular original numa cópia temporária. O build cria um SQLite vazio, executa as migrations e o comando popular_banco, coleta respostas serializadas pelo Django e copia a mídia recém-gerada. Nenhum banco ou volume de produção é necessário. A versão publicada contém os exemplos, inclusive material fictício para o fluxo de rascunhos. Todos os dados iniciais são públicos.

O adaptador local simula as operações da interface. As permissões são ilustrativas. Não há autenticação segura, envio de mensagens, e-mails, administração Django ou aplicação real de sanções. Nunca informe dados pessoais ou sensíveis. Mapa, fontes, ícones externos e VLibras podem exigir conexão com terceiros. Os encontros refletem as datas da geração. Use as rotas com # para compartilhar páginas internas.

## Compilar e conferir

Na raiz de feat/github-pages-demo, com Python 3.12, Node 24 e Bash, use um ambiente virtual limpo.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r src/backend_django/requirements.txt
bash pages/build.sh
npm ci --prefix testes/e2e
(cd testes/e2e && npx playwright install chromium)
python -m http.server 8081 -d out
```

Abra http://127.0.0.1:8081/TeVejo/ ou rode `node pages/test.cjs` em outro terminal. Mova a saída anterior para outro local antes de recompilar. O teste usa um contexto temporário sem acesso à API real.

## Publicação

O fluxo TeVejo Pages na branch de demonstração verifica o build antes de produzir a branch pages-dist. Para a publicação por branch, use gh-pages na raiz. Atualize somente depois de aprovar os testes, por avanço direto de gh-pages até pages-dist. Nunca publique a raiz da branch de desenvolvimento. Se houver divergência, examine-a antes de prosseguir.

```bash
git fetch origin pages-dist gh-pages
git push origin refs/remotes/origin/pages-dist:refs/heads/gh-pages
```

Não é necessário integrar a branch à main. Se a equipe optar por fazê-lo no futuro, revise antes os outros fluxos de produção e configure Pages para GitHub Actions. O job deploy está reservado para esse cenário.
