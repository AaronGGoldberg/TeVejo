# CDU-021 — Excluir Conta e Dados Pessoais

- **Ator principal**: Convivente, Curador ou Moderador
- **Atores secundários**: Administrador
- **Resumo**: Esse caso de uso descreve como o usuário solicita a exclusão definitiva da sua conta e dos seus dados pessoais, exercendo o direito de eliminação previsto na LGPD (art. 18, VI). Como o TeVejo trata dados sensíveis de saúde, o usuário pode também optar por manter suas postagens e comentários de forma anônima, para não quebrar as discussões das comunidades. Atende à regra de negócio RN03 (Privacidade do usuário) e ao requisito não funcional RNF05 (Privacidade e confidencialidade) do [documento de visão](../../visao/doc-visao.md).
- **Pré-condição**: O usuário deve estar autenticado.
- **Pós-Condição**: A conta é desativada imediatamente, os dados pessoais (nome, e-mail, foto, data de nascimento e aceite do termo) são eliminados ou anonimizados, os tokens de acesso são invalidados e o usuário é levado à página inicial (CDU028) como visitante.

## Fluxo Principal - Excluir conta e todos os dados
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 1 - O usuário acessa a tela de perfil (CDU018) e clica em "Excluir minha conta". | |
| | 2 - O sistema exibe o que será apagado (dados pessoais, postagens, comentários, curtidas e participações em comunidades) e as opções "Apagar tudo" e "Manter minhas postagens de forma anônima". |
| 3 - O usuário escolhe "Apagar tudo" e informa sua senha atual para confirmar. | |
| | 4 - O sistema valida a senha, exclui os dados pessoais e todo o conteúdo do usuário, invalida os tokens JWT, encerra a sessão e exibe a mensagem: "Sua conta e seus dados foram excluídos." |

## Fluxo Alternativo I - Manter postagens de forma anônima
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 1.1 - No passo 3 do Fluxo Principal, o usuário escolhe "Manter minhas postagens de forma anônima" e informa a senha. | |
| | 1.2 - O sistema exclui os dados pessoais, substitui o autor das postagens e comentários por "Usuário removido", invalida os tokens e exibe a mensagem de confirmação do passo 4 do Fluxo Principal. |

## Fluxo Alternativo II - Usuário é criador de comunidade
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 2.1 - No passo 1 do Fluxo Principal, o usuário é o criador de uma ou mais comunidades. | |
| | 2.2 - O sistema avisa que as comunidades moderadas pelo usuário serão excluídas por completo junto com a conta, com postagens, comentários, encontros e imagens (como no CDU012); a moderação não é transferida a outro membro nem a um administrador. A comunidade está ligada a quem a criou e se expôs para falar da própria vida, por isso não continua depois da exclusão da conta. O fluxo retorna ao passo 2 do Fluxo Principal. |
| 2.3 - No passo 1 do Fluxo Principal, o usuário é curador e tem conteúdos educacionais publicados. | |
| | 2.4 - O sistema avisa que os conteúdos (que não são dados pessoais) passarão a outro curador. O fluxo retorna ao passo 2 do Fluxo Principal. |

## Fluxo Alternativo III - Cancelar exclusão
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 3.1 - No passo 3 do Fluxo Principal, o usuário clica em "Cancelar". | |
| | 3.2 - O sistema fecha a confirmação e mantém a conta sem alterações. |

## Fluxo de Exceção I - Senha incorreta
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 1.1 - No passo 3 do Fluxo Principal, o usuário informa uma senha incorreta ou vazia. | |
| | 1.2 - O sistema não exclui nada, exibe a mensagem: "Senha incorreta." e retorna ao passo 3 do Fluxo Principal. |

## Fluxo de Exceção II - Falha ao excluir
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 2.1 - O usuário confirma a exclusão. | |
| | 2.2 - O sistema encontra uma falha técnica, desfaz a operação inteira (nenhum dado é apagado pela metade) e exibe a mensagem: "Não foi possível excluir sua conta. Tente novamente." |

## Fluxo de Exceção III - Único curador com conteúdos
| Ações do ator | Ações do sistema |
| :-----------------: | :-----------------: |
| 3.1 - O curador confirma a exclusão, mas não existe outro curador para assumir seus conteúdos. | |
| | 3.2 - O sistema não exclui nada e exibe a mensagem: "Você é o único curador e tem conteúdos publicados. Peça a um administrador para cadastrar outro curador antes de excluir sua conta." |

## Regras
- A exclusão é feita em uma única transação: ou todos os dados são removidos/anonimizados, ou nenhum.
- O administrador não exclui a conta de terceiros por este caso de uso; a desativação de conviventes é feita no CDU017.
- Depois da exclusão, o mesmo e-mail pode ser usado em um novo autocadastro (CDU002).
- Quem entrou só com o Google (sem senha) confirma digitando EXCLUIR no lugar da senha.

## Implementação
- API: `POST /api/usuarios/me/excluir/` com `{"senha": "...", "manter_postagens": false}`; responde 204 (excluída), 400 (senha incorreta), 401 (não autenticado), 409 (Exceção III) ou 500 (Exceção II).
- Backend: [usuarios/services.py](../../../src/backend_django/usuarios/services.py) (`excluir_conta`) e `ExcluirContaView` em [usuarios/views.py](../../../src/backend_django/usuarios/views.py).
- Frontend: "Zona de perigo" na tela de [perfil](../../../src/frontend-angular/src/app/pages/perfil/perfil.html).
- Testes: [usuarios/test_excluir_conta.py](../../../src/backend_django/usuarios/test_excluir_conta.py) e [perfil.spec.ts](../../../src/frontend-angular/src/app/pages/perfil/perfil.spec.ts).

> Obs. as seções a seguir apenas serão utilizadas na segunda unidade do PDSWeb (segundo orientações do gerente do projeto).

## Diagrama de Interação (Sequência ou Comunicação)

> Substituir pela imagem correspondente...

## Diagrama de Classes de Projeto

> Substituir pela imagem contendo as classes (modelo, visão e templates) que implementam o respectivo CDU...
