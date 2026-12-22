# Uso das Ferramentas de Teste no TeVejo

**Projeto:** TeVejo · **Disciplina:** Prática de Desenvolvimento de Software (PDS) — TADS/IFRN

**Equipe:** Aaron Guerra Goldberg, Fernando Yuri, João Pedro Dantas, Lorrany Fagundes, Manoel Pinto Junior e Ramon Couto

## Introdução

Este relatório reúne o uso de três ferramentas de teste no TeVejo: as duas que a nossa equipe apresentou para a turma e uma escolhida entre as que os outros grupos apresentaram.

| Ferramenta | Tipo de teste | Quem apresentou | Onde está no projeto |
| :--- | :--- | :--- | :--- |
| **SonarQube** | Análise estática da qualidade do código | Nossa equipe (João Pedro, Manoel e Fernando Yuri) | SonarQube Cloud, ligado ao repositório |
| **Playwright** | Testes ponta a ponta (E2E) no navegador | Nossa equipe (Lorrany, Ramon e Aaron) | [`testes/e2e/`](../../testes/e2e) e pipeline de CD |
| **Locust** | Teste de carga e desempenho | Grupo de Fernanda, Alice, Leonardo e Walber | [`testes/carga/`](../../testes/carga) |

Cada uma olha o sistema de um jeito. O SonarQube lê o código sem executar a aplicação. O Playwright abre o TeVejo no navegador e confere o que a pessoa vê. O Locust simula muita gente usando o sistema ao mesmo tempo e mede se ele continua respondendo.

---

## 1. SonarQube

### 1.1. Como importamos o TeVejo

No SonarQube Cloud, abrimos a opção **Analyze new project**, escolhemos a organização e selecionamos o repositório privado do TeVejo. Quando a primeira análise da branch `main` terminou, abrimos o painel de resultados e a lista de apontamentos. A ferramenta faz essa análise lendo o código, sem precisar abrir a aplicação.

### 1.2. O que apareceu na análise

| Indicador | Resultado na análise mostrada |
| :--- | :--- |
| Total de apontamentos | 498 ocorrências no painel |
| Segurança | 41 apontamentos, nota E |
| Confiabilidade | 97 apontamentos, nota C |
| Manutenibilidade | 377 apontamentos, nota A |
| Duplicação | 2,4% de código duplicado |
| Quality Gate e cobertura | O Quality Gate ainda não tinha sido calculado e a cobertura estava sem dados |

Esses números são da análise mostrada na apresentação. Eles ajudam a entender o painel e a decidir quais problemas olhar primeiro.

### 1.3. Como usamos os apontamentos

Filtramos a lista pela regra de contraste entre texto e fundo e encontramos 33 apontamentos. Em `comunidade.css`, o SonarQube mostrou um botão com texto branco em fundo claro. Abrimos o apontamento para ver a linha, entender o problema e conferir um exemplo com uma cor de texto mais escura. Depois da correção, basta rodar outra análise para conferir se o apontamento saiu da lista.

Na aba **Code**, navegamos pelas pastas do projeto e olhamos separadamente o frontend em Angular e o backend em Django. No backend, os filtros de segurança e confiabilidade ajudam a revisar primeiro os casos mais importantes. Cada apontamento precisa ser lido junto com o código para entendermos se a mudança sugerida faz sentido no TeVejo.

---

## 2. Playwright

### 2.1. Como montamos o exemplo da oficina

O Playwright automatiza ações no navegador, como abrir uma página, preencher um formulário e clicar em um botão. Um teste E2E, ou ponta a ponta, percorre um fluxo e verifica o resultado que aparece para a pessoa que usa o site.

1. **Preparação.** Com o Node.js instalado, usamos `npm init playwright@latest` para criar a estrutura do exercício.
2. **Gravação.** Abrimos o TeVejo com `npx playwright codegen` e fizemos as ações no navegador. O gravador mostrou o código de cada ação para aproveitarmos no teste.
3. **Verificação.** Salvamos o código em `tests/oficina.spec.ts` e acrescentamos um `expect` para conferir o aviso quando o login recebe dados inválidos:

```ts
await expect(page.getByText('Usuário ou senha inválidos.')).toBeVisible();
```

No modo visual (`npx playwright test --ui`), acompanhamos os passos da execução. O comando `npx playwright show-report` abre o relatório HTML do teste. Se a conferência falha, o relatório mostra em qual passo isso aconteceu. Por exemplo, se o teste procura "Senha incorreta" e a tela mostra "Usuário ou senha inválidos.", a verificação falha, e a diferença entre os dois textos já indica onde olhar.

### 2.2. Playwright no TeVejo

No projeto, os testes ficam em [`testes/e2e/tests/healthcheck.spec.ts`](../../testes/e2e/tests/healthcheck.spec.ts) e rodam no Chromium:

| Teste | O que precisa acontecer |
| :--- | :--- |
| Frontend | A rota `/healthz` do Nginx responde com HTTP 200 |
| API e banco | A rota `/api/health/` responde com HTTP 200 e indica que a API e o banco estão funcionando |
| Página inicial | A página abre com o título TeVejo e o Angular carrega o conteúdo |
| Conteúdos educacionais | A API devolve uma lista e a tela mostra o título e a quantidade de conteúdos, sem alerta de erro |

Para rodar, subimos a aplicação com Docker a partir da raiz (com o `.env` preparado) e executamos a suíte na pasta `e2e`:

```bash
docker compose up -d --build --wait
cd testes/e2e
npm ci
npx playwright install chromium
npm test
```

O relatório HTML abre com `npm run report`. O GitHub Actions também roda essa suíte antes de publicar as imagens de uma versão no pipeline de CD e guarda o relatório para consulta.

---

## 3. Locust

### 3.1. Por que escolhemos o Locust

O Locust foi apresentado pelo grupo de Fernanda, Alice, Leonardo e Walber. Nós o escolhemos porque ele cobre uma parte que o SonarQube e o Playwright não cobrem: o **desempenho**. Além disso, ele é escrito em Python, a mesma linguagem do backend do TeVejo.

Escrevemos, num arquivo `locustfile.py`, o que um usuário faz no sistema. Depois, o Locust cria dezenas ou centenas desses usuários ao mesmo tempo e mede o tempo de resposta de cada requisição, quantas requisições por segundo o sistema atende e quantas falham.

### 3.2. Como montamos o teste

O teste está em [`testes/carga/locustfile.py`](../../testes/carga/locustfile.py), e o [README da pasta](../../testes/carga/README.md) explica como rodar. Ele simula dois tipos de usuário, cada um esperando de 1 a 3 segundos entre uma ação e outra, como uma pessoa real faria:

| Usuário simulado | Proporção | O que faz |
| :--- | :---: | :--- |
| **Visitante** (sem login) | 3 de cada 4 | Abre a lista de comunidades, as postagens de uma comunidade e a lista de conteúdos educacionais |
| **Convivente logado** | 1 de cada 4 | Faz login uma vez e depois abre os próprios dados, as próprias comunidades, a lista de comunidades e os encontros |

```python
class Visitante(HttpUser):
    weight = 3
    wait_time = between(1, 3)

    @task(3)
    def listar_comunidades(self):
        self.client.get('/api/comunidades/')
```

Cada `@task` é uma ação, e o número indica com que frequência ela acontece em relação às outras.

**Ambiente:** rodamos tudo no computador de um integrante, com o servidor de desenvolvimento do Django (`runserver`) e banco SQLite. Antes, populamos o banco com o comando `popular_banco` do projeto (5 comunidades, 31 postagens, 310 comentários, 21 conteúdos e 140 usuários fictícios). **Não rodamos no Azure:** simular centenas de usuários no site publicado poderia derrubá-lo e gerar custo.

Fizemos duas rodadas:

```bash
locust -f locustfile.py --headless -u 50 -r 5 -t 2m --host http://localhost:8000 --html resultados/relatorio-50-usuarios.html
locust -f locustfile.py --headless -u 150 -r 10 -t 90s --host http://localhost:8000 --html resultados/relatorio-150-usuarios.html
```

`-u` é o número de usuários simultâneos, `-r` quantos entram por segundo e `-t` a duração.

### 3.3. Resultados

**Rodada 1: 50 usuários por 2 minutos**

![Estatísticas da rodada com 50 usuários](evidencias/locust/50-usuarios-tabela.png)

![Tempo de resposta com 50 usuários](evidencias/locust/50-usuarios-tempo-de-resposta.png)

- **2.819 requisições e nenhuma falha**, com média de 23,6 requisições por segundo.
- Metade das respostas chegou em até **30 ms**, e 95% em até **140 ms**.
- O **login** foi a exceção: levou cerca de **3 segundos** (veja a seção 3.4).

**Rodada 2: 150 usuários por 90 segundos**

![Estatísticas da rodada com 150 usuários](evidencias/locust/150-usuarios-tabela.png)

![Tempo de resposta com 150 usuários](evidencias/locust/150-usuarios-tempo-de-resposta.png)

- **3.579 requisições, com 206 falhas (5,8%)**, e 39,9 requisições por segundo.
- A mediana subiu para **270 ms**, e 95% das respostas chegaram em até **5,6 segundos**.
- As **postagens de uma comunidade** ficaram com mediana de **4,1 segundos**. É a rota que devolve mais dados (cerca de 23 KB por resposta, com os comentários de cada postagem).
- O **login** chegou a levar **12 segundos** (mediana) e deu **7 erros 500**. As outras 199 falhas (HTTP 401) são consequência disso: o usuário que não conseguiu entrar ficou sem token e teve as próximas requisições recusadas.

| | 50 usuários | 150 usuários |
| :--- | :---: | :---: |
| Requisições | 2.819 | 3.579 |
| Falhas | 0 | 206 (5,8%) |
| Requisições por segundo | 23,6 | 39,9 |
| Mediana do tempo de resposta | 30 ms | 270 ms |
| 95% das respostas em até | 140 ms | 5,6 s |
| Login (mediana) | 3 s | 12 s |

### 3.4. O que aprendemos

- **O login é lento de propósito.** O Django guarda as senhas com o algoritmo PBKDF2 em 1,5 milhão de repetições. Só para verificar uma senha, isoladamente, ele leva cerca de 0,6 segundo. Com vários logins ao mesmo tempo, esse tempo se soma e chega a 3 segundos ou mais. É uma escolha de segurança, porque deixa muito mais caro tentar adivinhar senhas por força bruta. O preço aparece no desempenho do login, e o Locust mostrou isso com números.
- **Com 150 usuários, o login começou a falhar.** Os erros 500 eram um `OperationalError`, um erro do banco de dados. Tentamos reproduzir com logins simultâneos e o erro apareceu de forma intermitente. A causa mais provável é o SQLite, que só aceita uma escrita por vez, e o login grava dados no banco: o token de sessão e o controle de tentativas de login, que fica numa tabela de cache dentro do próprio banco. Isso ainda precisa ser confirmado no ambiente com PostgreSQL, que é o banco usado no Azure.
- **O servidor de desenvolvimento tem limite.** Num teste à parte, com 90 conexões abertas ao mesmo tempo, o `runserver` recusou conexões. Em produção, o TeVejo usa o gunicorn atrás do Nginx, que é feito para isso.
- **Os números valem para comparação, não para dizer quanto o Azure aguenta.** O ambiente do teste (computador pessoal, `runserver` e SQLite) é diferente do de produção. Ainda assim, o teste mostrou com clareza onde o sistema sofre primeiro: o login e a lista de postagens.

---

## 4. Conclusão

As três ferramentas se completam. O SonarQube aponta onde investigar no código, o Playwright confere o comportamento que chega à pessoa e o Locust mostra até onde o sistema aguenta. Por exemplo, o SonarQube achou um problema de contraste no CSS, o Playwright confere se a tela de conteúdos educacionais abre e mostra os dados da API, e o Locust mediu quanto essa mesma lista de conteúdos demora quando 150 pessoas a acessam ao mesmo tempo.
