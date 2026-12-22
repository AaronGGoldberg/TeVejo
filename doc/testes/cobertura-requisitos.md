# Cobertura de Requisitos do TeVejo

**Projeto:** TeVejo · **Disciplina:** Prática de Desenvolvimento de Software (PDS) — TADS/IFRN  
**Data da medição:** 14/11/2026  
**Base:** todos os casos de uso de [doc/cdu](../cdu/cdu.md) (CDU-001 a CDU-028)  
**Relatório complementar:** [Cobertura de código](cobertura-codigo.md)

---

## 1. Método

A cobertura de requisitos mede quantos **requisitos de teste** foram cobertos em cada etapa do teste. Cada **fluxo** de cada CDU (fluxo principal, alternativos e de exceção) conta como um requisito de teste.

**Cobertura = T / RfT**, onde **RfT** é o total de fluxos e **T** é o número de fluxos em cada medição:

| Medição | Um fluxo conta quando... | Fonte de evidência |
| :--- | :--- | :--- |
| **Planejados (Tp)** | Existe caso de teste escrito para ele | [casos-de-teste.md](casos-de-teste.md) |
| **Implementados (Ti)** | Existe teste automatizado que exercita o fluxo | `*/tests.py` e `*/test_*.py` (Django) e `*.spec.ts` (Angular) |
| **Executados (Tx)** | O teste implementado rodou nesta medição | `python manage.py test` e `ng test`, em 14/11/2026 |
| **Bem-sucedidos (Ts)** | O teste executado passou | Saída das duas execuções |

Regras usadas:

- Fluxos com o texto ainda em branco ("...") não entram no RfT: **CDU-004 FA II** e **CDU-014 FA II**.
- "Registrar Presença em Encontro" aparece no [cdu.md](../cdu/cdu.md) sem detalhamento (e com o mesmo número do CDU-009), então não tem fluxos para contar.
- Um teste de modelo/serializer conta como implementado quando verifica a regra do fluxo (ex.: nome duplicado no CDU-008). Um teste que só cria o componente (`should create`) não conta.
- Testes manuais registrados como "Aprovado" no documento de casos de teste (CDU-001, 002 e 028) estão citados nas observações, mas as medições Tx e Ts consideram só os testes automatizados, que dá para repetir.

## 2. Resultado geral

**RfT = 103 fluxos** em 28 CDUs.

| Medição | Fluxos | Cobertura |
| :--- | :---: | :---: |
| Planejados (Tp) | 45 | **43,7%** |
| Implementados (Ti) | 47 | **45,6%** |
| Executados (Tx) | 47 | **45,6%** |
| Bem-sucedidos (Ts) | 47 | **45,6%** |

- **Taxa de êxito dos executados:** 47 de 47 (100%). Todos os 144 testes do backend e os 44 do frontend passaram.
- **Planejado e implementado:** 32 fluxos. **Planejado e não implementado:** 13. **Implementado sem planejamento formal:** 15 (CDU-004, 005, 012, 019, 022 e 026 têm testes, mas não têm seção no documento de casos de teste; CDU-008 FE01 e CDU-023 FA I/II também não estão no documento).
- Considerando só os CDUs com funcionalidade no sistema (tirando os três ❌ sem código: CDU-009, 013 e 020, que somam 6 fluxos), o RfT cai para 97 e a cobertura de implementados sobe para **48,5%**.

## 3. Cobertura por CDU

Legenda da situação do CDU (de [cdu.md](../cdu/cdu.md)): ✅ implementado · 🟡 parcial · ❌ não implementado.

| CDU | Situação | RfT | Tp | Ti | Tx | Ts | Ti/RfT |
| :-- | :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| CDU-001 Fazer Login | ✅ | 2 | 2 | 2 | 2 | 2 | 100% |
| CDU-002 Autocadastro | ✅ | 3 | 3 | 3 | 3 | 3 | 100% |
| CDU-003 Visualizar Conteúdo Educacional | ✅ | 3 | 3 | 1 | 1 | 1 | 33% |
| CDU-004 Visualizar Discussões Públicas | ✅ | 2 | 0 | 1 | 1 | 1 | 50% |
| CDU-005 Visualizar Encontros Públicos | ✅ | 3 | 0 | 1 | 1 | 1 | 33% |
| CDU-006 Participar de Comunidade | ✅ | 2 | 2 | 0 | 0 | 0 | 0% |
| CDU-007 Postar em Comunidade | ✅ | 4 | 4 | 0 | 0 | 0 | 0% |
| CDU-008 Criar Comunidade | ✅ | 4 | 2 | 3 | 3 | 3 | 75% |
| CDU-009 Visualizar Mapa de Serviços de Saúde | ❌ | 2 | 0 | 0 | 0 | 0 | 0% |
| CDU-010 Criar Encontro | ✅ | 4 | 2 | 2 | 2 | 2 | 50% |
| CDU-011 Gerenciar Conteúdo Educacional | ✅ | 5 | 4 | 2 | 2 | 2 | 40% |
| CDU-012 Gerenciar Comunidades | ✅ | 2 | 0 | 2 | 2 | 2 | 100% |
| CDU-013 Ver Perfil de Outros Usuários | ❌ | 3 | 0 | 0 | 0 | 0 | 0% |
| CDU-014 Gerenciar Administradores | 🟡 | 2 | 0 | 0 | 0 | 0 | 0% |
| CDU-015 Gerenciar Moderadores | 🟡 | 5 | 0 | 0 | 0 | 0 | 0% |
| CDU-016 Gerenciar Curadores | ✅ | 3 | 0 | 0 | 0 | 0 | 0% |
| CDU-017 Gerenciar Conviventes | ✅ | 3 | 0 | 0 | 0 | 0 | 0% |
| CDU-018 Editar Dados Pessoais | ✅ | 6 | 4 | 4 | 4 | 4 | 67% |
| CDU-019 Termo de Consentimento | ✅ | 4 | 0 | 3 | 3 | 3 | 75% |
| CDU-020 Sugestão de Encaminhamento | ❌ | 1 | 0 | 0 | 0 | 0 | 0% |
| CDU-021 Excluir Conta e Dados Pessoais | ✅ | 7 | 7 | 7 | 7 | 7 | 100% |
| CDU-022 Denunciar Conteúdo Educacional | ✅ | 5 | 0 | 1 | 1 | 1 | 20% |
| CDU-023 Interação em Postagens | ✅ | 5 | 2 | 3 | 3 | 3 | 60% |
| CDU-024 Moderar Conviventes | ✅ | 4 | 3 | 3 | 3 | 3 | 75% |
| CDU-025 Analisar Denúncias | ✅ | 3 | 2 | 1 | 1 | 1 | 33% |
| CDU-026 Guia Condutor | ✅ | 6 | 0 | 4 | 4 | 4 | 67% |
| CDU-027 Consultar Ajuda e FAQ | ✅ | 5 | 0 | 0 | 0 | 0 | 0% |
| CDU-028 Visualizar Página Inicial | ✅ | 5 | 5 | 4 | 4 | 4 | 80% |
| **Total** | | **103** | **45** | **47** | **47** | **47** | **45,6%** |

## 4. Rastreabilidade fluxo → teste

P = planejado · I = implementado · ✔ sim · ✘ não. Todos os fluxos implementados foram executados e passaram, então as colunas Tx e Ts repetem a coluna I.

### CDU-001 - Fazer Login
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Credenciais válidas | ✔ | ✔ | `usuarios.test_api.LoginTests.test_login_com_email_e_senha_corretos`, `usuarios.tests...test_login_serializer_autentica_por_email_ou_username`, `auth.interceptor.spec.ts` |
| FA I - Credenciais inválidas | ✔ | ✔ | `LoginTests.test_login_com_senha_incorreta`, `test_login_serializer_rejeita_credenciais_invalidas_e_identificador_ausente` |

### CDU-002 - Autocadastro
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Cadastro | ✔ | ✔ | `CadastroConviventeTests.test_cadastro_cria_convivente_e_devolve_tokens`, `test_cadastro_devolve_papeis_do_usuario` |
| FA I - Dados inválidos | ✔ | ✔ | `test_cadastro_rejeita_senha_fraca`, `test_cadastro_rejeita_email_repetido_com_outra_caixa`, `test_cadastro_rejeita_nome_curto` |
| FA II - Senhas diferentes | ✔ | ✔ | `test_cadastro_rejeita_confirmacao_de_senha_diferente`, `test_cadastro_exige_confirmacao_de_senha`, `cadastro.spec.ts` (4 testes) |

### CDU-003 - Visualizar Conteúdo Educacional
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Visualizar conteúdo | ✔ | ✔ | `conteudos.tests...test_conteudo_serializer_cria_com_ids_e_representa_relacoes_aninhadas` |
| FE I - Nenhum conteúdo | ✔ | ✘ | - |
| FE II - Erro ao carregar | ✔ | ✘ | - |

### CDU-004 - Visualizar Discussões Públicas
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Listar discussões | ✘ | ✔ | `comunidades.test_api.PostagemAutorTests.test_postagem_expoe_username_do_autor` |
| FA I - Nenhuma postagem | ✘ | ✘ | - |

### CDU-005 - Visualizar Encontros Públicos
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Listar encontros | ✘ | ✔ | `EncontrosPublicosTests.test_lista_proximos_encontros_de_todas_as_comunidades`, `test_filtra_pelas_minhas_comunidades` |
| FA I - Nenhum encontro | ✘ | ✘ | - |
| FA II - Erro ao carregar | ✘ | ✘ | - |

### CDU-006 - Participar de Comunidade
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Unir-se à comunidade | ✔ | ✘ | Só há testes do vínculo no modelo (`test_membros_e_related_name`, `test_is_membro`); `POST /participar/` não é testado |
| FE01 - Não autenticado | ✔ | ✘ | - |

### CDU-007 - Postar em Comunidade
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Postar | ✔ | ✘ | `POST /postagens/` não é testado |
| FA I - Conteúdo vazio | ✔ | ✘ | - |
| FA II - Não pertence à comunidade | ✔ | ✘ | - |
| FA III - Não autenticado | ✔ | ✘ | - |

### CDU-008 - Criar Comunidade
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Criar com sucesso | ✔ | ✔ | `ComunidadeSerializerTestCase.test_dados_validos_criam_comunidade`, `ComunidadeModelTestCase.test_cria_comunidade_com_campos_obrigatorios` |
| FE01 - Nome já existente | ✘ | ✔ | `test_nome_deve_ser_unico`, `test_nome_duplicado_ignorando_maiusculas` |
| FE02 - Campos inválidos | ✔ | ✔ | `test_campos_obrigatorios_ausentes`, `test_nome_respeita_tamanho_maximo`, `test_campos_obrigatorios_nao_podem_ficar_vazios` |
| FE03 - Falha técnica | ✘ | ✘ | - |

### CDU-009 - Visualizar Mapa de Serviços de Saúde (❌)
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Visualizar pontos e filtrar | ✘ | ✘ | Funcionalidade não implementada |
| FA I - Detalhes de um serviço | ✘ | ✘ | Funcionalidade não implementada |

### CDU-010 - Criar Encontro
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Criar encontro | ✔ | ✔ | `EncontroModelTest.test_criar_encontro_valido`, `EncontroSerializerTest.test_dados_validos` |
| FA I - Cancelamento | ✘ | ✘ | - |
| FE I - Campos obrigatórios | ✔ | ✔ | `test_titulo_obrigatorio_e_sem_espacos`, `test_endereco_obrigatorio_e_sem_espacos`, `test_campos_obrigatorios_ausentes` |
| FE II - Erro ao salvar | ✘ | ✘ | - |

### CDU-011 - Gerenciar Conteúdo Educacional
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Adicionar conteúdo | ✔ | ✔ | `test_conteudo_serializer_cria_com_ids_e_representa_relacoes_aninhadas`, `TagsPermissaoTests.test_curador_cria_tag` |
| FA I - Editar conteúdo | ✔ | ✘ | - |
| FA II - Remover conteúdo | ✔ | ✘ | - |
| FE I - Dados inválidos | ✔ | ✔ | `test_conteudo_model_exibe_titulo_e_valida_titulo_e_fonte`, `test_tags_model_exibe_nome_e_valida_tamanho_minimo`, `test_convivente_nao_cria_tag` |
| FE II - Falha ao persistir | ✘ | ✘ | - |

### CDU-012 - Gerenciar Comunidades
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Alterar informações | ✘ | ✔ | `GerenciarComunidadeTests.test_moderador_edita_informacoes`, `test_moderador_troca_imagens...`, `test_rejeita_nome_de_outra_comunidade`, `test_membro_nao_edita_nem_exclui` |
| FA I - Excluir comunidade | ✘ | ✔ | `test_moderador_exclui_comunidade_com_postagens_e_imagens` |

### CDU-013, CDU-014, CDU-015, CDU-016, CDU-017, CDU-020, CDU-027
Nenhum fluxo planejado nem implementado em teste automatizado.
- CDU-013 (3 fluxos) e CDU-020 (1 fluxo): funcionalidade não implementada.
- CDU-014 (2 fluxos) e CDU-015 (5 fluxos): só pelo Django Admin, sem testes.
- CDU-016 e CDU-017 (3 fluxos cada): feitos pelo Django Admin; as telas do admin não têm testes.
- CDU-027 (5 fluxos): tela `/ajuda` sem `ajuda.spec.ts`.

### CDU-018 - Editar Dados Pessoais
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Editar dados | ✔ | ✔ | `EditarPerfilTests.test_aceita_foto_png_e_devolve_url_relativa`, `UsuarioMeSerializerTest.test_atualizacao_parcial_valida`, `test_campos_readonly_nao_alterados` |
| FA I - Dados inválidos | ✔ | ✔ | `EditarPerfilTests.test_rejeita_nome_curto`, `test_validacao_nome_curto_falha` |
| FA II - E-mail já cadastrado | ✔ | ✔ | `test_rejeita_email_de_outro_usuario_com_outra_caixa`, `test_validacao_email_em_uso_falha` |
| FA III - Alterar foto | ✔ | ✔ | `test_rejeita_foto_em_formato_nao_permitido`, `test_validacao_foto_formato_invalido`, `test_validacao_foto_tamanho_maximo` |
| FA IV - Cancelar edição | ✘ | ✘ | - |
| FA V - Falha ao salvar | ✘ | ✘ | - |

### CDU-019 - Termo de Consentimento
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Aceitar termo | ✘ | ✔ | `TermoConsentimentoTests.test_convivente_precisa_aceitar_e_aceite_e_registrado`, `role.guards.spec.ts` "convivente com termo aceito passa" |
| FA I - Não aceita | ✘ | ✔ | `role.guards.spec.ts` "convivente sem aceite do termo vai para o termo" |
| FA II - Erro ao registrar | ✘ | ✘ | - |
| FA III - Termo atualizado | ✘ | ✔ | `test_nova_versao_do_termo_exige_novo_aceite` |

### CDU-021 - Excluir Conta e Dados Pessoais
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Excluir tudo | ✔ | ✔ | `ExcluirContaTests.test_apagar_tudo_remove_conta_e_postagens`, `test_token_deixa_de_valer_apos_exclusao`, `test_mesmo_email_pode_ser_cadastrado_de_novo`, `test_conta_google_confirma_digitando_excluir`, `perfil.spec.ts` "envia senha e a escolha..." |
| FA I - Manter postagens anônimas | ✔ | ✔ | `test_manter_postagens_anonimiza_autor`, `test_conta_anonima_nao_pode_ser_excluida` |
| FA II - Criador de comunidade / curador | ✔ | ✔ | `test_comunidade_com_membros_e_excluida_por_completo`, `test_comunidade_nao_passa_para_administrador`, `test_conteudo_de_curador_passa_para_outro_curador` |
| FA III - Cancelar | ✔ | ✔ | `perfil.spec.ts` "abre a confirmação pela zona de perigo e cancela sem chamar a API" |
| FE I - Senha incorreta | ✔ | ✔ | `test_senha_incorreta_nao_exclui`, `test_senha_ausente_nao_exclui`, `test_visitante_nao_exclui`, `perfil.spec.ts` (2 testes) |
| FE II - Falha ao excluir | ✔ | ✔ | `test_falha_ao_excluir_desfaz_tudo`, `perfil.spec.ts` "mostra a mensagem de falha..." |
| FE III - Único curador | ✔ | ✔ | `test_unico_curador_com_conteudo_e_bloqueado` |

### CDU-022 - Denunciar Conteúdo Educacional
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Denunciar | ✘ | ✔ | `test_registrar_denuncia_serializer_valida_motivo_e_descricao_opcional`, `test_denuncia_model_define_status_padrao_e_representacao` |
| FA I - Já denunciou | ✘ | ✘ | `test_conteudo_serializer_retorna_denuncia_pendente_do_usuario` só mostra a denúncia pendente; o bloqueio da segunda denúncia não é testado |
| FA II - Cancelar | ✘ | ✘ | - |
| FA III - Não autenticado | ✘ | ✘ | - |
| FA IV - Erro ao registrar | ✘ | ✘ | - |

### CDU-023 - Interação em Postagens
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Comentar | ✔ | ✘ | Só o bloqueio do comentário é testado, não o comentário publicado |
| FA I - Curtir | ✘ | ✔ | `RestricaoTests.test_restringido_ainda_curte` |
| FA II - Denunciar postagem | ✘ | ✔ | `test_denuncia_postagem_inicia_pendente_e_identifica_postagem`, `test_detalhe_de_denuncia_acima_do_limite_e_recusado` |
| FA III - Comentário inválido | ✔ | ✔ | `LimitesDeTextoTests.test_comentario_acima_do_limite_e_recusado` |
| FA IV - Remover curtida | ✘ | ✘ | - |

### CDU-024 - Moderar Conviventes
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Restringir | ✔ | ✔ | `test_acao_moderacao_restringir_registra_duracao_e_exibicao`, `test_aplicar_acao_moderacao_aceita_duracao_minima_e_justificativa_curta`, `RestricaoTests.test_restringido_nao_comenta`, `test_minha_restricao_ativa` |
| FA I - Banir | ✔ | ✔ | `test_acao_moderacao_banir_permite_moderador_removido`, `test_fui_banido` |
| FA II - Cancelar moderação | ✘ | ✘ | - |
| FA III - Erro ao aplicar | ✔ | ✔ | `test_aplicar_acao_moderacao_rejeita_duracao_zero_e_tipo_invalido` |

### CDU-025 - Analisar Denúncias
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Aprovar denúncia | ✔ | ✔ | `DenunciasOrfasTests` (2 testes) |
| FA I - Reprovar denúncia | ✔ | ✘ | - |
| FA II - Sem denúncias pendentes | ✘ | ✘ | - |

### CDU-026 - Guia Condutor
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Aceitar e concluir | ✘ | ✔ | `guia.service.spec.ts` "aceitar o convite..." e "avança, volta e encerra no último passo"; `GuiaCondutorTests` (4 testes) |
| FA I - Recusar convite | ✘ | ✔ | `guia.service.spec.ts` "recusar o convite..." |
| FA II - Passos de criar comunidade | ✘ | ✔ | `guia.service.spec.ts` "convivente vê os passos de criar comunidade..." |
| FA III - Guia do curador | ✘ | ✔ | mesmo teste acima (parte do curador) |
| FA IV - Sair antes do fim | ✘ | ✘ | - |
| FA V - Refazer o guia | ✘ | ✘ | - |

### CDU-028 - Visualizar Página Inicial
| Fluxo | P | I | Teste(s) |
| :--- | :-: | :-: | :--- |
| FP - Escolher o que procura | ✔ | ✔ | `inicio.spec.ts` "mostra os caminhos da plataforma..." |
| FA I - Usuário autenticado | ✔ | ✔ | `inicio.spec.ts` "cumprimenta o convivente..." e "não oferece criar comunidade para o curador" |
| FA II - Visitante quer participar | ✔ | ✔ | `inicio.spec.ts` "dá boas-vindas ao visitante e oferece criar conta e entrar" |
| FA III - Cartão que exige conta | ✔ | ✔ | `inicio.spec.ts` "avisa o visitante que os encontros pedem login" |
| FA IV - Endereço inexistente | ✔ | ✘ | Testado só manualmente (rota `**` → `/`) |

## 5. Análise

1. **Planejamento concentrado em 14 CDUs.** O documento de casos de teste cobre 14 dos 28 CDUs. Seis CDUs têm testes automatizados sem planejamento escrito (CDU-004, 005, 012, 019, 022, 026); vale escrever as seções deles para fechar o ciclo planejar → implementar.
2. **Lacunas mais graves: CDU-006 e CDU-007.** São fluxos centrais do produto (entrar na comunidade e postar), estão planejados e não têm nenhum teste automatizado de API. As views `ParticiparComunidadeView` e `PostagensComunidadeView.post` aparecem descobertas no [relatório de código](cobertura-codigo.md).
3. **Fluxos de exceção técnica quase nunca são testados.** "Falha técnica ao persistir" (CDU-008 FE03, CDU-010 FE II, CDU-011 FE II, CDU-018 FA V, CDU-022 FA IV) só está coberto no CDU-021, que simula a falha com `mock.patch`. O mesmo padrão serve para os outros.
4. **Fluxos de "cancelar" e de lista vazia ficam no frontend**, e só 11 telas/serviços do Angular têm `.spec.ts`. Testar telas como `encontros`, `discussoes` e `ajuda` cobriria vários fluxos de uma vez.
5. **Tudo o que foi implementado passou** (Ts = Tx): a suíte está estável; o problema é de alcance, não de qualidade dos testes.

## 6. Participação da equipe

### 6.1. Testes automatizados escritos por pessoa

Contagem pelo autor da linha que declara cada teste (`def test_` ou `it(`), segundo o `git blame` em 14/11/2026. Se uma pessoa reescreveu o teste de outra, ele conta para quem reescreveu.

| Integrante | Backend | Frontend | Total | O que os testes cobrem |
| :--- | :---: | :---: | :---: | :--- |
| Ramon Couto | 57 | 35 | **92** | CDU-001, 002, 004, 005, 012, 019, 021, 023, 024, 025 e 028 (APIs), interceptor, guards, editor e texto rico |
| Fernando Yuri | 49 | 1 | **50** | CDU-008 e vínculo de membros (CDU-006/024) em `test_comunidade.py`; CDU-003, 011 e 022 em `conteudos/tests.py`; serializers de login e cadastro (CDU-001/002) |
| Manoel Pinto | 23 | 1 | **24** | CDU-010 (modelo e serializer de encontro) e CDU-018 (modelo e serializer de perfil) |
| Aaron Goldberg | 13 | 5 | **18** | CDU-024 e 025 (modelos e serializers de moderação e denúncia) e CDU-026 (guia condutor, API e serviço) |
| Lorrany Fagundes | 2 | 0 | **2** | Healthcheck da API (`principal/tests.py`), ligado ao pipeline de CI/CD que ela montou; nenhum teste de CDU |
| João Pedro Dantas | 0 | 1 | **1** | "should create" da tela de conteúdo educacional |
| **Total** | **144** | **44** | **188** | |

João também tem **5 testes** de modelo do CDU-011 em `legado/TeVejoWeb/mysite/conteudos/test_models.py`, no projeto antigo (Django com templates). Eles ficaram fora desta medição porque testam um código que não está mais em uso; o resultado deles está no [relatório anterior](cobertura-cdu003-cdu011-joao.md).

### 6.2. Cobertura dos CDUs de cada responsável

Responsáveis conforme a seção 3 de [casos-de-teste.md](casos-de-teste.md). Aqui conta a cobertura do CDU, não importa quem escreveu o teste.

| Responsável | CDUs | RfT | Planejados | Implementados | Ti/RfT |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Ramon Couto | 001, 002, 021 | 12 | 12 | 12 | 100% |
| Manoel Pinto | 010, 018 | 10 | 6 | 6 | 60% |
| Aaron Goldberg | 024, 025 | 7 | 5 | 4 | 57% |
| Lorrany Fagundes | 008, 023 | 9 | 4 | 6 | 67% |
| João Pedro Dantas | 003, 011 | 8 | 7 | 3 | 38% |
| Fernando Yuri | 006, 007 | 6 | 6 | 0 | 0% |
| Equipe | 028 | 5 | 5 | 4 | 80% |

Observações:
- Todos planejaram os casos de teste dos seus CDUs no documento de casos de teste.
- Os testes que cobrem os CDUs de Lorrany (008 e 023) e de João (003 e 011) foram escritos por Yuri e Ramon.
- Yuri escreveu o maior volume de testes de modelo, mas em CDUs de outras pessoas; os fluxos dos CDUs dele (006 e 007) estão planejados e ainda sem teste.

## Atualização do CDU-013 em 26/11/2026

A tabela da seção 3 registra a medição de 14/11. Na revisão do CDU-013, os três fluxos passaram a ter casos planejados, implementados e executados com sucesso.

| Fluxo | Evidência executada |
| --- | --- |
| Principal | A API lista os perfis elegíveis e permite consultar um deles. O teste Angular busca, abre o perfil e verifica o retorno à mesma busca. |
| Alternativo I | A API retorna 404 para um perfil indisponível. A interface apresenta “Perfil não encontrado.” |
| Alternativo II | O teste Angular simula falha de conexão, repete a consulta e verifica a recuperação. Outro teste verifica a resposta sem nome. |

[Plano de testes, seção 4.15](casos-de-teste.md) · [Testes Django](../../src/backend_django/usuarios/test_perfis.py) · [Testes Angular](../../src/frontend-angular/src/app/pages/pessoas/pessoas.spec.ts)

## 7. Como reproduzir

```bash
cd src/backend_django
python manage.py test -v 2
```

```bash
cd src/frontend-angular
npm test -- --watch=false
```
