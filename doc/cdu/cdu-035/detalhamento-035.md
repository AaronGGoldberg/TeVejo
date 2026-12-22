# CDU-035 — Consultar Sobre Nós

**Atores** — Visitante e pessoa autenticada.

**Objetivo** — Conhecer o propósito do TeVejo e sua equipe de desenvolvimento.

**Pré-condição** — Acessar a plataforma. Para sessões autenticadas, valem as regras de consentimento da navegação.

**Pós-condição** — As informações da equipe e do projeto são exibidas. Se a pessoa enviar o formulário, a mensagem fica disponível no painel administrativo.

| Ator | Sistema |
| --- | --- |
| 1. Seleciona **Sobre nós** no menu, abaixo de **Discussões públicas**. | 2. Abre a página `/sobre-nos` e mostra a foto da equipe, a história do projeto e sua missão, visão e valores. |
| 3. Opcionalmente, abre o perfil de um integrante. | 4. Expande o cartão compacto com o retrato e o curso por extenso, junto ao nome na própria página. |
| 5. Opcionalmente, preenche seu nome, seu e-mail, assunto e mensagem e seleciona **Enviar mensagem**. | 6. Valida os campos, registra a mensagem e confirma o envio. |

Mensagens são consultadas no painel administrativo, em **Sobre nós → Mensagens de Sobre nós**, por superusuários. Se os dados estiverem inválidos, o formulário informa o erro e conserva o que foi digitado.

A página pode ser aberta diretamente pela rota `/sobre-nos`. O Gui destaca o atalho no guia condutor, e a Central de Ajuda oferece um link para a página.

## Bastidores do TeVejo (issue #402)

Com sessão autenticada, a foto da equipe aceita clique, toque e ativação pelo teclado para liberar o easter egg. Na sétima ativação, a foto treme, uma passagem se abre e o Gui salta para fora. Depois, ele percorre a área visível da página sem pausar ao passar o cursor. A pessoa clica, toca ou ativa o Gui pelo teclado para abrir o balão de fala. Ao selecionar **Prosseguir**, a pessoa vê a trajetória de desenvolvimento e o resumo das ferramentas e tecnologias. Com movimento reduzido, o Gui aparece em uma posição fixa e pode ser ativado da mesma forma.

A janela tem leitura independente da página e um botão para voltar. Escape fecha a janela e o foco retorna à foto. A contagem recomeça para que a visita possa ser repetida.

A API entrega o roteiro e o catálogo de tecnologias apenas com autenticação válida. Visitantes ainda podem consultar a página Sobre Nós. O conteúdo dos bastidores é retornado com cache privado desabilitado. A trajetória cobre um ano e meio de PDS Web, PDS Distribuído e PDS Corporativo.

O roteiro traz os períodos das iterações documentadas, a conclusão da trajetória e, em seguida, a apresentação do catálogo de ferramentas.
