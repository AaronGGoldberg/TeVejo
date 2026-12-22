# CDU-009 — Visualizar Mapa de Serviços de Saúde

* **Ator principal**: Convivente
* **Atores secundários**: OpenStreetMap (serviço externo gratuito de mapas e dados de locais).
* **Resumo**: O convivente visualiza um mapa interativo com serviços de saúde perto dele, como clínicas e profissionais que atendem pessoas autistas (TEA). Os locais vêm do OpenStreetMap, que é aberto e gratuito. Ele vê a lista dos mais próximos, abre os detalhes de cada local e pode procurar outro bairro.
* **Pré-condição**: Estar autenticado na plataforma como Convivente.
* **Privacidade (LGPD)**: a localização só é pedida quando o convivente clica em "Ver perto de mim", fica apenas no navegador dele e não é enviada nem guardada pelo TeVejo. O texto digitado nas buscas de lugar é enviado aos serviços Photon e Nominatim (baseados no OpenStreetMap), que são de terceiros.
* **Pós-Condição**: O convivente encontra serviços de saúde próximos e obtém as informações de contato e atendimento.

## Fluxo Principal - Visualizar Pontos e Aplicar Filtros

| Ações do ator | Ações do sistema |
| --- | --- |
| 1 - Clicar em "Mapa de Serviços" no menu principal |  |
|  | 2 - Carregar o mapa e pedir permissão para usar a localização do usuário |
| 3 - Permitir o uso da localização |  |
|  | 4 - Centralizar o mapa na posição do usuário, buscar no OpenStreetMap os serviços de saúde próximos e exibir os marcadores. Mostrar os serviços de saúde encontrados, do mais perto ao mais longe, também em lista abaixo do mapa. |

## Fluxo Alternativo I - Visualizar Detalhes de um Serviço de Saúde

| Ações do ator | Ações do sistema |
| --- | --- |
| 1.1 - Clicar em um marcador específico no mapa |  |
|  | 1.2 - Exibir um card com as informações do local (Nome, Endereço, Telefone, Horário de funcionamento e um link "Como chegar", quando o OpenStreetMap tiver essas informações) |

## Fluxo Alternativo II - Localização não permitida

| Ações do ator | Ações do sistema |
| --- | --- |
| 3.1 - Não permitir o uso da localização |  |
|  | 3.2 - Exibir a mensagem: "Sem a sua localização, mostramos o mapa de Natal. Você pode digitar um endereço ou bairro para buscar." |
| 3.3 - Digitar um endereço ou bairro e confirmar |  |
|  | 3.4 - Centralizar o mapa no endereço informado e seguir para o passo 4 do fluxo principal |

## Fluxo Alternativo III - Nenhum serviço encontrado ou erro no mapa

| Ações do ator | Ações do sistema |
| --- | --- |
| 4.1 - Abrir o mapa em uma região sem serviços, ou com o serviço de mapas indisponível |  |
|  | 4.2 - Se não houver resultados, exibir: "Não encontramos serviços por aqui. Tente outra região ou outro bairro." Se o serviço de mapas falhar, exibir: "Não foi possível carregar o mapa agora. Tente novamente mais tarde." |

## Diagrama de Interação (Sequência ou Comunicação)

> Substituir pela imagem correspondente...

## Diagrama de Classes de Projeto

> Substituir pela imagem contendo as classes (modelo, visão e templates) que implementam o respectivo CDU...

## Filtros e contato com serviços de saúde

O filtro por tipo de unidade ou especialidade sincroniza os marcadores e a lista. O contato de cada cartão segue o [CDU020 — Sugestão de Encaminhamento](../cdu-020/detalhamento-020.md).
