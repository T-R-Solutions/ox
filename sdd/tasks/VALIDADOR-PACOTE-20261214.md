# VALIDADOR-PACOTE-20261214 — A-4: candidato de validador determinístico do pacote do verificador

- Data de abertura: 2026-12-14
- Rota: Completa — ferramenta nova ligada a evidência, gates futuros e à vedação da POL-11 (risco material de autorização e integridade)
- Revisão atual: r4
- Spec(s): NOT APPLICABLE — capacidade candidata, não adotada; a spec viva fica bloqueada até autorização de escrita em `sdd/specs/` (pendência na seção 9)
- Estado: incompleta

<!-- Gerado por `sddtask.py new`; regras em sdd/workflow.md. -->

## 1. Prompt

Pedido original (literal): "Execute exclusivamente a etapa `../ox_refactor/02-CLAUDE-A4-validador.md`, considerando os resultados da etapa 01."

Continuação literal do mesmo pedido (mantenedor, 2026-12-14):

> Concedo as seguintes autorizações específicas:
>
> 1. Criar o registro da nova task e seu diretório de evidências em `sdd/tasks/`, utilizando o template do contrato efetivamente vigente.
> 2. Confirmar e seguir o item 4.2 e a rota Completa do contrato vigente. Registrar formalmente a designação excepcional do Claude como executor desta refatoração, sem alteração permanente dos papéis.
> 3. Criar a ferramenta Rust em `tools/verifier-package/`, desde que esse caminho esteja livre e não conflite com inputs protegidos ou restrições vigentes.
> 4. Utilizar a biblioteca padrão do Rust e, quando tecnicamente necessário, crates já disponíveis no cache local. Não realizar novos downloads.
> 5. Registrar no próprio registro da task as atualizações de `sdd/project.md` que precisarem ser diferidas. Não alterar esse arquivo protegido.
>
> A proposta A-4 consiste em implementar um validador determinístico do pacote de entrada do verificador, com:
>
> - Lista positiva dos arquivos permitidos.
> - Validação estrutural conforme o contrato vigente.
> - Identificação de arquivos inesperados.
> - Rejeição de pacotes incompletos ou inválidos.
> - Resultado estruturado e determinístico.
> - Tratamento explícito de erros.
> - Testes positivos, negativos e de regressão com fixtures sintéticas e autorizadas.
> - Impedimento de envio quando a validação falhar, após a futura integração autorizada.
>
> Não utilize regex como garantia exclusiva de conformidade.
>
> Preserve todas as alterações preexistentes, inputs protegidos e evidências.
>
> Não acesse o kit do auditor, direta ou indiretamente.
>
> Não altere os gates vigentes, AGENTS.md, constitution.md, workflow.md ou project.md.
>
> Registre as falhas preexistentes da baseline separadamente das falhas introduzidas nesta task.
>
> Implemente o candidato em Rust e execute os testes determinísticos autorizados.
>
> Não acione o Codex, não faça commit, não integre o candidato aos gates e não declare aceite independente.
>
> Caso o contrato vigente impeça alguma atividade, registre o bloqueio sem contorná-lo.
>
> Ao finalizar, registre os resultados no SDD e informe as condições para executar a etapa 03.
>
> Execute agora.

Referência estável do prompt da etapa (fora do checkout): `../ox_refactor/02-CLAUDE-A4-validador.md`, sha256 `de65f835c3a3fc6a8ebe1da7cabb32a58ce42449ee6659602296a00bb31199e1`.

### 1 - Objetivos

Implementar e testar, em `tools/verifier-package/`, um candidato em Rust que valide de forma
determinística o pacote de entrada do verificador contra o **Pacote mínimo autorizado** do
contrato vigente (pré-imagem `sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/sdd__workflow.md`,
seção Papel verificador), sem integrá-lo a gates.

### 2 - Requisitos

- Lista positiva: o manifesto declara cada arquivo do pacote com caminho, papel, origem e sha256; nada fora dela é aceito.
- Estrutura: arquivos ausentes, inesperados, diretórios sem entrada, links simbólicos, tipos especiais e hashes divergentes rejeitam o pacote.
- Completude: os papéis exigidos pelo contrato (contrato, pedido, critérios, regras, material, limites e a skill `software-testing`) estão presentes.
- Exclusões do contrato e POL-11: origens vedadas ou excluídas são recusadas por decisão lexical, antes de qualquer acesso ao sistema de arquivos.
- Material atual: cópia declarada tem os mesmos bytes da origem atual no checkout; recorte exige origem existente.
- Marcadores complementares de informação excluída, sem regex como garantia.
- Resultado JSON estruturado e determinístico, erros explícitos e exit não zero em qualquer falha (contrato fail-closed para o envio futuro).

### 3 - Restrições

- NÃO acessar `tools/auditor`, seus derivados, histórico ou cópias, direta ou indiretamente (POL-11); NÃO fazer busca global.
- NÃO alterar `AGENTS.md`, `sdd/constitution.md`, `sdd/workflow.md`, `sdd/project.md`, gates vigentes (`scripts/`, `sdd/tools/`, `tools/governance/`) nem os inputs protegidos da SDD-PROPORCIONAL-20261210.
- NÃO integrar o candidato a gates, NÃO acionar o Codex, NÃO fazer stage/commit/push, NÃO baixar dependências, NÃO alterar o produto (`application/`).
- NÃO declarar aceite independente; NÃO reduzir critérios para caber na implementação.
- NÃO usar regex como garantia exclusiva de conformidade.
- Permissões: escrita somente em `sdd/tasks/VALIDADOR-PACOTE-20261214.md`, `sdd/tasks/VALIDADOR-PACOTE-20261214/` e `tools/verifier-package/`; build com a biblioteca padrão do Rust 1.99.1 (pinado) e crates do cache local só se tecnicamente necessárias; diretório de build temporário fora do checkout.

### 4 - Critérios de Aceitação

- AC-01: um pacote conforme (todo arquivo do pacote listado e todo listado presente, sha256 de cada arquivo igual ao declarado, papéis obrigatórios, skill `software-testing`, origens permitidas, cópias atuais) é aceito | método: testes de integração `aceita_*` em `tools/verifier-package/tests/cli.rs` via `cargo test --locked --offline` | esperado: exit 0 da suíte, com o binário observado em exit 0 e `"status":"valid"`.
- AC-02: arquivo listado ausente, arquivo não listado, diretório sem entrada, hash divergente, link simbólico ou arquivo especial no pacote rejeitam o pacote | método: testes `rejeita_*` de estrutura em `tests/cli.rs` | esperado: cada caso com exit 1 e o código de violação específico (`arquivo-ausente`, `arquivo-inesperado`, `diretorio-inesperado`, `hash-divergente`, `link-simbolico`, `tipo-nao-suportado`).
- AC-03: manifesto inválido ou ambíguo (formato ou versão ausente ou desconhecida, linha desconhecida, campos em número errado, caminho absoluto, vazio, com `.`/`..`, barra invertida ou caractere de controle, entrada duplicada ou colisão por caixa, papel desconhecido, sha256 malformado, task ou rodada ausente, duplicada ou malformada) rejeita o pacote | método: testes unitários de `manifest.rs`/`paths.rs` e testes de integração | esperado: exit 0 da suíte; cada caso com o código específico.
- AC-04: a ausência de qualquer papel obrigatório (contrato, pedido, criterios, regras, material, limites, skill) ou da cópia da skill `.codex/skills/software-testing/SKILL.md` rejeita o pacote | método: testes de completude | esperado: exit 1 com `papel-obrigatorio-ausente` ou `skill-obrigatoria-ausente`.
- AC-05: origem sob `tools/auditor` (qualquer caixa), `.git`, `.local`, `.cache`, `.claude`, cópia integral de registro de task, parecer (`*.review.md` ou nome iniciado por `parecer`), histórico de verificação (`sdd/tasks/<ID>/verificacao/`) e perfis (`.codex/agents/`, `.codex/config.toml`) sem exceção declarada é recusada; a decisão sobre `tools/auditor` não acessa o sistema de arquivos | método: testes `rejeita_origem_*` e `regressao_*`, incluindo fixture com `tools/auditor` sem permissão de leitura | esperado: exit 1 com `origem-vedada`/`origem-excluida` e nenhum erro de E/S.
- AC-06: cópia cujo conteúdo difere da origem atual, origem ausente, origem que não é arquivo regular ou com link simbólico em algum componente rejeitam o pacote; recorte exige origem existente | método: testes de origem | esperado: exit 1 com `copia-divergente`, `origem-ausente`, `origem-invalida` ou `origem-com-link`.
- AC-07: marcadores complementares (item `T-<n>`, perfis operacionais `ec_*`, cabeçalhos das seções 4–9 de registro de task) em entradas de controle rejeitam o pacote; em `material` só passam com `excecao` declarada e usada; exceção em papel diferente de `material`, duplicada ou sem uso rejeita | método: testes unitários de `markers.rs` e de integração; inspeção de `Cargo.lock` e `src/` sem crate de regex | esperado: exit 0 da suíte; `Cargo.lock` sem dependência externa.
- AC-08: a saída é um único JSON em stdout com status, task, rodada, entradas e violações ordenadas e digests; duas execuções sobre pacotes iguais criados em ordens diferentes produzem bytes idênticos; erro de uso ou de E/S produz exit 2 com `"status":"error"`; entrada inválida não causa pânico | método: testes `saida_deterministica_*` e `erro_*` | esperado: exit 0 da suíte.
- AC-09: contrato de envio fail-closed: exit 0 somente com `"status":"valid"`, zero violações e `digest_pacote` presente; qualquer violação dá exit 1; o README documenta que o envio futuro só ocorre com exit 0 e o mesmo `digest_pacote` revalidado imediatamente antes do envio; nenhum envio é implementado nesta task | método: teste `envio_bloqueado_*` e inspeção de `tools/verifier-package/README.md` | esperado: exit 0 da suíte e a regra presente no README.
- AC-10: o SHA-256 próprio confere com os vetores FIPS 180-4 ("", "abc", mensagem de 448 bits e um milhão de "a") e com `sha256sum` (coreutils) sobre os arquivos de uma fixture | método: testes unitários de `sha256.rs` e comparação externa registrada na seção 7 | esperado: igualdade em todos os casos.
- AC-11: qualidade Rust: `cargo fmt --check`, `cargo clippy --all-targets --locked --offline` com `clippy.toml` e os flags do perfil `quick` de `scripts/config/automation.json` (`-W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings`) e `cargo test --locked --offline` com exit 0; `#![forbid(unsafe_code)]`; `Cargo.lock` com um único pacote; nenhum download | método: comandos em `tools/verifier-package/` com toolchain 1.99.1 e diretório de build fora do checkout | esperado: exit 0 nos três e `Cargo.lock` sem dependências.
- AC-12: o oráculo falha diante de defeitos representativos: mutantes que (a) ignoram arquivo inesperado, (b) ignoram hash divergente e (c) removem a vedação de `tools/auditor`, aplicados numa cópia descartável fora do checkout, fazem a suíte falhar; o original volta a passar | método: mutação manual registrada na seção 7 | esperado: exit ≠ 0 em cada mutante e exit 0 no original.
- AC-13: escopo preservado: os sha256 dos 26 inputs protegidos listados em `sdd/tasks/VALIDADOR-PACOTE-20261214/baseline/protected.list` são idênticos antes e depois; as mudanças desta task no status Git (pathspecs positivos) ficam restritas a `tools/verifier-package/` e aos caminhos `sdd/tasks/VALIDADOR-PACOTE-20261214*` | método: `sha256sum -c` e diff dos status antes/depois | esperado: 26 `OK` e diff restrito a esses caminhos.
- AC-14: falhas da baseline registradas separadamente: `validate.py --structure-only`, `run-tests.py --group fast --only governance --only sdd` e `unittest discover -s scripts/tests`, executados antes e depois, não apresentam falha nova atribuível a esta task | método: comparação dos conjuntos de falhas em `sdd/tasks/VALIDADOR-PACOTE-20261214/baseline/` e `.../final/` | esperado: falhas posteriores ⊆ falhas da baseline, salvo falha do próprio registro explicada pelo estado incompleto, registrada como introduzida.

### 5 - Entrega

- Arquivos/saídas: `tools/verifier-package/` (Cargo.toml, Cargo.lock, rust-toolchain.toml, README.md, src/, tests/); este registro; `sdd/tasks/VALIDADOR-PACOTE-20261214/` (baseline, final, mutação).
- Regra de conclusão: a task está concluída quando AC-01…AC-14 estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | A regra de triagem "Contexto independente indisponível → concluir análise e plano; bloquear a execução dependente" impede implementar sem o verificador? (relatório da etapa 01, item 4.2) | "Confirmar e seguir o item 4.2 e a rota Completa do contrato vigente." Leitura adotada: o bloqueio alcança só validação, aceite e fechamento; implementação e testes determinísticos seguem | etapas 7–9 |
| Q-2 | Onde criar a ferramenta Rust e com quais dependências? | "Criar a ferramenta Rust em `tools/verifier-package/` […]" e "Utilizar a biblioteca padrão do Rust e, quando tecnicamente necessário, crates já disponíveis no cache local. Não realizar novos downloads." | D-10, AC-11 |
| Q-3 | Como tratar `sdd/project.md`, input protegido? | "Registrar no próprio registro da task as atualizações de `sdd/project.md` que precisarem ser diferidas. Não alterar esse arquivo protegido." | etapa 9 |

Designação excepcional (registro formal pedido na autorização 2): nesta task o Claude Code
(CLI 2.1.345, modelo `claude-opus-5-5`) exerce, por designação do mantenedor restrita a esta
refatoração, os papéis de raiz, orquestrador e implementador que o contrato vigente atribui a
perfis Codex (`.codex/agents/ec_*.toml`). Desvio: os perfis Codex não são carregados; o mesmo
contexto analisa, planeja e implementa. Limites: os testes desta execução não são observação
independente; o verificador continua sendo o Codex em contexto novo (etapa 8), não acionado
nesta onda; a designação não altera papéis permanentes, a POL-11 nem a designação do auditor.

Suposições:

- SUPOSIÇÃO: o manifesto do pacote é artefato do controlador e não integra o pacote enviado; o pacote é o diretório que o verificador recebe.
- SUPOSIÇÃO: `regras` e `contrato` são papéis distintos (recorte do papel verificador × regras pertinentes das autoridades); ambos obrigatórios porque o contrato os enumera no pacote.
- SUPOSIÇÃO: `oraculo` e `configuracao` são opcionais; o contrato os inclui quando necessários aos métodos.

## 3. Especificação

Motivação: a investigação causal da REDESIGN-CANVAS-20261212 registrou pacote de
verificação com informação proibida e gate de preservação aprovado indevidamente. Um
controle determinístico do pacote reduz rodadas perdidas e falso aceite sem substituir o
julgamento do verificador. O candidato não decide aceite: só impede pacote malformado.

Atores: controlador da validação (monta o pacote e o manifesto), candidato (valida),
verificador Codex (recebe só pacote válido, após integração futura autorizada).

- REQ-01: o pacote coincide exatamente com a lista positiva do manifesto, com hashes conferidos.
- REQ-02: o manifesto é inequívoco e versionado.
- REQ-03: o pacote contém os papéis exigidos pelo contrato vigente.
- REQ-04: origens vedadas (POL-11) ou excluídas pelo contrato são recusadas sem acesso ao sistema de arquivos.
- REQ-05: cópias declaradas são o material atual; recortes preservam origem existente.
- REQ-06: marcadores complementares de informação excluída, com exceção explícita restrita a material.
- REQ-07: saída estruturada e determinística, com erros explícitos.
- REQ-08: contrato de envio fail-closed para a integração futura.
- REQ-09: integridade por SHA-256 sem dependência externa.
- REQ-10: qualidade Rust e oráculo desafiado.
- REQ-11: escopo preservado e baseline separada.
- AC-01 → REQ-01
- AC-02 → REQ-01
- AC-03 → REQ-02
- AC-04 → REQ-03
- AC-05 → REQ-04
- AC-06 → REQ-05
- AC-07 → REQ-06
- AC-08 → REQ-07
- AC-09 → REQ-08
- AC-10 → REQ-09
- AC-11 → REQ-10
- AC-12 → REQ-10
- AC-13 → REQ-11
- AC-14 → REQ-11

Cenários rejeitados: arquivo extra ou faltante → exit 1; origem `tools/auditor/...` →
`origem-vedada` sem stat; registro de task inteiro → `origem-excluida`; parecer anterior →
`origem-excluida`; cópia desatualizada → `copia-divergente`; `T-3` no pedido → `marcador-excluido`;
pacote dentro do checkout → `pacote-no-checkout`; argumentos inválidos → exit 2.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Caminhada recursiva com `symlink_metadata`, sem seguir links; comparação exata entre arquivos encontrados e lista positiva; diretório só é aceito se contém entrada listada | `read_dir` seguindo links: atravessaria links para fora do pacote |
| D-02 | REQ-02 | Manifesto texto TSV `ox-verifier-package/1` (`formato`, `task`, `rodada`, `entrada`, `excecao`), campos sem tabulação, caminhos normalizados por componentes e unicidade também por caixa | JSON: exigiria crate ou parser próprio maior; formato `sha256sum`: não carrega papel nem origem |
| D-03 | REQ-03 | Papéis enumerados do Pacote mínimo autorizado; obrigatórios contrato, pedido, criterios, regras, material, limites e skill, com cópia de `.codex/skills/software-testing/SKILL.md` | Papéis livres: permitiria pacote incompleto (falso aceite) |
| D-04 | REQ-04 | Veto lexical da origem antes de qualquer E/S: `tools/auditor` (caixa ignorada), `.git`, `.local`, `.cache`, `.claude`, registro integral, pareceres, `verificacao/`; perfis Codex só como material com `excecao perfil` | `canonicalize`: resolveria e tocaria caminhos do kit |
| D-05 | REQ-05 | Origem resolvida componente a componente sob `--checkout` com `symlink_metadata`; `copia:` compara sha256 com a origem atual; `recorte:` exige arquivo regular existente | Confiar no hash do manifesto: não prova atualidade do material |
| D-06 | REQ-06 | Varredura de tokens por bytes (sem regex) para `T-<n>`, `ec_orquestrador`/`ec_planejador`/`ec_implementador`/`ec_verificador` e cabeçalhos das seções 4–9; complementar à lista positiva | Crate `regex` do cache: dependência desnecessária e regex como garantia |
| D-07 | REQ-07 | JSON serializado à mão com escape RFC 8259, entradas por caminho e violações por (código, caminho, detalhe); exit 0 válido, 1 inválido, 2 erro de uso/E/S; sem caminhos absolutos nem horário | Texto livre: não é estruturado nem estável |
| D-08 | REQ-08 | Contrato fail-closed documentado no README: só exit 0 com `digest_pacote`, revalidado imediatamente antes do envio; nenhum envio implementado | Wrapper de envio agora: seria integração não autorizada |
| D-09 | REQ-09 | SHA-256 próprio (FIPS 180-4) com leitura em blocos | Crate `sha2` do cache: dependência evitável; `sha256sum` externo: processo e portabilidade |
| D-10 | REQ-10 | Pacote Cargo isolado com `[workspace]` próprio, edition 2024, toolchain 1.99.1, `forbid(unsafe_code)`, lints do perfil `quick` e build em diretório temporário fora do checkout; mutação manual em cópia descartável | Crate em `application/`: produto com base não commitada de outra task |
| D-11 | REQ-11 | Baseline dos checks pertinentes e sha256 dos inputs protegidos antes de qualquer escrita, repetidos no fim | Perfil rápido inteiro: inclui testes do produto sem relação com a task |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | ACs com condição, método e esperado; restrições em divisão própria; regra de conclusão |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | etapa 4 (gate de pacote ligado a inputs e oráculos) | separação entre validação do pacote e aceite; falhas explícitas sem conversão em sucesso; mutantes representativos (AC-12) |
| `.codex/skills/rust/SKILL.md` | etapas 4 e 7 | biblioteca padrão antes de dependência; `forbid(unsafe_code)`; edition/MSRV do projeto; erros propagados sem pânico |
| `.codex/skills/software-testing/SKILL.md` | etapas 5 e 7 | partições positivas/negativas, oráculo independente (vetores FIPS e `sha256sum`), fixtures isoladas com limpeza, mutação deliberada |

ADR: NOT APPLICABLE — sem escolha de runtime, banco, IPC, parser de produto, licença ou sandbox (RQ-03); ferramenta local candidata, não adotada nem integrada

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | `tools/verifier-package/src/tree.rs`, `tools/verifier-package/tests/cli.rs` (raiz) | T-02 | AC-01, AC-02 | testes de estrutura passam | `rust` |
| T-02 | D-02 | `tools/verifier-package/src/manifest.rs`, `tools/verifier-package/src/paths.rs` (raiz) | — | AC-03 | testes do parser passam | `rust` |
| T-03 | D-03 | `tools/verifier-package/src/roles.rs` (raiz) | T-02 | AC-04 | testes de completude passam | `autonomous-verification-engineering` |
| T-04 | D-04 | `tools/verifier-package/src/origin.rs` (raiz) | T-02 | AC-05 | vetos e regressão sem E/S passam | `autonomous-verification-engineering` |
| T-05 | D-05 | `tools/verifier-package/src/source.rs` (raiz) | T-04, T-09 | AC-06 | testes de origem passam | `rust` |
| T-06 | D-06 | `tools/verifier-package/src/markers.rs` (raiz) | T-02 | AC-07 | testes de marcadores passam | `rust` |
| T-07 | D-07 | `tools/verifier-package/src/report.rs`, `tools/verifier-package/src/json.rs`, `tools/verifier-package/src/lib.rs`, `tools/verifier-package/src/main.rs` (raiz) | T-01, T-03, T-04, T-05, T-06 | AC-08 | saída determinística e erros passam | `rust` |
| T-08 | D-08 | `tools/verifier-package/README.md` (raiz) | T-07 | AC-09 | teste de envio bloqueado passa e README traz a regra | `autonomous-verification-engineering` |
| T-09 | D-09 | `tools/verifier-package/src/sha256.rs` (raiz) | — | AC-10 | vetores e `sha256sum` conferem | `software-testing` |
| T-10 | D-10 | `tools/verifier-package/Cargo.toml`, `tools/verifier-package/Cargo.lock`, `tools/verifier-package/rust-toolchain.toml` (raiz) | T-01…T-09 | AC-11, AC-12 | fmt, clippy e test com exit 0; mutantes falham | `software-testing` |
| T-11 | D-11 | `sdd/tasks/VALIDADOR-PACOTE-20261214/` (raiz) | T-10 | AC-13, AC-14 | evidências antes/depois gravadas e comparadas | `nenhuma: coleta de evidência por comandos, sem método técnico novo` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0

Conflitos com POL/GOV/RQ:

- Agentes (contrato vigente): raiz, orquestrador e implementador exercidos pelo Claude por designação excepcional do mantenedor (seção 2), sem perfis Codex; desvio registrado, sem mudança de política e sem ADR.
- Etapa 3 e GOV-10 (spec viva): criar ou atualizar `sdd/specs/` está fora das autorizações desta task → bloqueado, sem contorno; pendência na seção 9.
- `sdd/project.md` (etapas 7 e 9): input protegido da SDD-PROPORCIONAL-20261210 e vedado pelo pedido → atualização diferida (seção 9).
- POL-11: a execução não enumerou nem leu `tools/auditor`; status Git só com pathspecs positivos; os testes criam um `tools/auditor` sintético apenas no diretório temporário de build, fora do checkout.
- Auditoria independente: o auditor designado (Claude) coincide com o executor desta task → conflito de independência; a designação formal cabe ao mantenedor por ADR (POL-11); não resolvido aqui.
- Moratória ([ADR](../decisions/sdd-proporcional.md), item 7): não iniciada; o candidato não altera gates, runner nem catálogo.

## 7. Execução

Ambiente: Claude Code 2.1.345 (`claude-opus-5-5`); `rustc 1.99.1`, `cargo 1.99.1` ([toolchain](VALIDADOR-PACOTE-20261214/execucao/toolchain.txt)); build em diretório temporário fora do checkout, `--offline --locked`, sem download; `Cargo.lock` com um único pacote e nenhuma dependência.

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `tools/verifier-package/src/tree.rs`, `tools/verifier-package/tests/cli.rs` | `cargo test` (`aceita_*`, `rejeita_arquivo_*`, `rejeita_diretorio_inesperado`, `rejeita_hash_divergente`, `rejeita_link_*`, `rejeita_pacote_que_e_link_simbolico`, `rejeita_tipo_especial`) | 0 | tipo especial testado com FIFO |
| T-02 | `tools/verifier-package/src/manifest.rs`, `tools/verifier-package/src/paths.rs` | testes unitários de `manifest` e `paths`; `rejeita_caminho_com_componente_pai`, `rejeita_manifesto_sem_formato` | 0 | 7 testes do parser e 3 de caminhos |
| T-03 | `tools/verifier-package/src/roles.rs` | `roles::tests::*`, `rejeita_papel_obrigatorio_ausente`, `rejeita_sem_skill_software_testing` | 0 | — |
| T-04 | `tools/verifier-package/src/origin.rs` | `origin::tests::*`, `regressao_*`, `rejeita_kit_*`, `rejeita_historico_de_verificacao`, `rejeita_configuracao_de_agente_nao_classificada`, `rejeita_perfil_sem_excecao` | 0 | regressão com `tools/auditor` sintético em modo 000: nenhum `origem-inacessivel`, saída sem o caminho vedado |
| T-05 | `tools/verifier-package/src/source.rs` | `rejeita_copia_divergente`, `rejeita_origem_ausente`, `rejeita_origem_com_link`, `rejeita_origem_nao_regular` | 0 | — |
| T-06 | `tools/verifier-package/src/markers.rs` | `markers::tests::*`, `rejeita_item_*`, `rejeita_perfil_nos_criterios`, `rejeita_secao_*`, `rejeita_marcador_*`, `rejeita_excecao_*`, `rejeita_controle_nao_utf8`, `aceita_*_com_excecao*` | 0 | varredura de bytes, sem regex |
| T-07 | `tools/verifier-package/src/report.rs`, `tools/verifier-package/src/json.rs`, `tools/verifier-package/src/lib.rs`, `tools/verifier-package/src/main.rs` | `saida_deterministica_independe_da_ordem_de_criacao`, `erro_*`, `rejeita_pacote_dentro_do_checkout_e_nao_caminha_checkout`, `entrada_arbitraria_nao_causa_panico`, `json::tests::*` | 0 | saída sem caminhos absolutos; entrada vedada aparece como `<vedado:manifesto:N>` |
| T-08 | `tools/verifier-package/README.md` | `envio_liberado_somente_com_valid_e_digest`; inspeção do README (seção Contrato de envio) | 0 | nenhum envio implementado |
| T-09 | `tools/verifier-package/src/sha256.rs` | `sha256::tests::*` (vetores FIPS 180-4) e comparação com `sha256sum` (GNU coreutils 9.12) em [fixture externa](VALIDADOR-PACOTE-20261214/execucao/sha256-externo/) | 0 / 1 | manifesto com hashes do `sha256sum` aceito (exit 0), inclusive arquivo de 5.000.001 bytes e arquivo vazio; um dígito alterado → exit 1 com `hash-divergente` e `copia-divergente`; duas execuções com saída idêntica |
| T-10 | `tools/verifier-package/Cargo.toml`, `tools/verifier-package/Cargo.lock`, `tools/verifier-package/rust-toolchain.toml` | [fmt](VALIDADOR-PACOTE-20261214/execucao/rust-fmt.log), [clippy](VALIDADOR-PACOTE-20261214/execucao/rust-clippy.log) com flags do perfil `quick` e `clippy.toml`, [test](VALIDADOR-PACOTE-20261214/execucao/rust-test.log) (26 unitários e 41 de integração); [mutação](VALIDADOR-PACOTE-20261214/execucao/mutacao/resultado.txt) | 0 | mutantes (a) arquivo inesperado ignorado, (b) hash ignorado e (c) veto do kit removido: exit 101 cada, com falha exatamente nos testes do defeito; original exit 0 |
| T-11 | `sdd/tasks/VALIDADOR-PACOTE-20261214/` | baseline antes de qualquer escrita e repetição final; `sha256sum -c` dos inputs protegidos; diff do status Git com pathspecs positivos | 0 | 26/26 inputs protegidos inalterados ([conferência](VALIDADOR-PACOTE-20261214/final/protected-after.check)); [diff](VALIDADOR-PACOTE-20261214/final/status.diff) sem linha removida ou alterada e 43 adições, todas em `tools/verifier-package/` ou `sdd/tasks/VALIDADOR-PACOTE-20261214*` |

Identidade da entrega: [entrega.sha256](VALIDADOR-PACOTE-20261214/execucao/entrega.sha256) (17 arquivos de `tools/verifier-package/`).

Falhas e tentativas abandonadas:

- Primeira suíte: a fixture de origem não regular gravava arquivo sobre diretório (defeito da fixture) → corrigida para não sobrescrever origem existente.
- Clippy estrito: 18 apontamentos iniciais (tabulação em doc, `chunks_exact` constante, `must_use`, `assert!` de vazio, comparação de extensão) → corrigidos; duas permissões locais com motivo: `many_single_char_names` (nomes da FIPS 180-4) e `case_sensitive_file_extension_comparisons` (componentes já dobrados para minúsculas).
- Primeira rodada de mutação descartada: o teste de tipo especial usava socket Unix e falhou nos mutantes pelo limite de 108 bytes do caminho (ambiente), e `cargo test` sem `--no-fail-fast` não executou a regressão do kit no mutante (c) → socket trocado por FIFO e mutação repetida com `--no-fail-fast`.

Baseline e falhas (checks pertinentes, mesmos comandos antes e depois):

| Check | Baseline ([antes](VALIDADOR-PACOTE-20261214/baseline/)) | Final ([depois](VALIDADOR-PACOTE-20261214/final/)) | Introduzida por esta task |
|---|---|---|---|
| `validate.py --root . --structure-only` | exit 0 | exit 0 | nenhuma |
| `run-tests.py --group fast --only governance --only sdd` | exit 1: `test_real_task_record_passes` em MIGRACAO-AUDITOR-20260822, REDESIGN-DESKTOP-20261212 e SDD-PROPORCIONAL-20261210 (inputs `stale`) | exit 1: as mesmas 3 falhas, 208 testes | nenhuma; o novo registro passa em `test_real_task_record_passes` |
| `unittest discover -s scripts/tests` | exit 1: `test_manifest_hashes_match_current_rust_bytes` (manifesto do gitleaks com hash antigo de fonte Rust) | exit 1: a mesma falha, 180 testes (1 skip) | nenhuma |

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `tools/verifier-package/src/lib.rs` | material | `2853c251207f2de28ac5e7f092f2601a68cef9cc8309db2a06a4a1f6eeebc88b` |
| I-02 | `tools/verifier-package/src/main.rs` | material | `842f066ba074ae08efbf7c3b4189a2c941b025369902284b760eb5603e11c434` |
| I-03 | `tools/verifier-package/src/manifest.rs` | material | `1a6073736a419c0abb2a940bead1914bfb87dda6dff2c441d9f181e7607568e0` |
| I-04 | `tools/verifier-package/src/paths.rs` | material | `6ace28cd0bd33d5448552d2b46d0bb535561afe020ab7ec4402ef5b614f8fc8f` |
| I-05 | `tools/verifier-package/src/tree.rs` | material | `bfd4543ffecbf0e1f49e2ad8acbc66d35514ae99744f878de61fba7c71264d0a` |
| I-06 | `tools/verifier-package/src/roles.rs` | material | `3473b91653811d49eb825aac0c5dd0e812b515b20a17298f0e3fe3544623b0c0` |
| I-07 | `tools/verifier-package/src/origin.rs` | material | `f4fe5040d070b7559c0942939e13fa71c82c921da4b20799c1bf93213c46ecbb` |
| I-08 | `tools/verifier-package/src/source.rs` | material | `6b51f93737459bf5158e16d91b454da18fd4e2c435c5acb1d8fc49a5dead531e` |
| I-09 | `tools/verifier-package/src/markers.rs` | material | `933011bdad9cccd74c74358338e3909586b4fb52541f7dcfc7d053ea406c6280` |
| I-10 | `tools/verifier-package/src/report.rs` | material | `51bbfce0365b493a0194e06a21b04f75a23d3ee4f71487affc0ebf44d99acff9` |
| I-11 | `tools/verifier-package/src/json.rs` | material | `95e9e51dd706e1db3a6ea92727b0e9ddccf48af483b06f77b9a269623579507c` |
| I-12 | `tools/verifier-package/src/sha256.rs` | material | `7b5b16727997062bf5352001817f220736ff7bfb035cbc061ac3e2e23371b8aa` |
| I-13 | `tools/verifier-package/Cargo.toml` | material | `13896be8f42f6e6cba66ea66563487e762f0ea31ecbc055fa28b3c6c04cd7967` |
| I-14 | `tools/verifier-package/Cargo.lock` | material | `19e943bc9002dd866e1f2f0dd80a04b6cd548887de125026e122221d7d95be6e` |
| I-15 | `tools/verifier-package/rust-toolchain.toml` | material | `d13306be0ecda81ce779baa290ffb417380d525928477f16200884b5169cca33` |
| I-16 | `tools/verifier-package/README.md` | material | `06057fd401c643261637f37ae9fa3950e1571a007fa7d2758f4304f1f365057c` |
| I-17 | `tools/verifier-package/tests/cli.rs` | material | `9d378d7bf84b36d237af00c26bf493adad68178dd9903152b17f12a52f1be17e` |
| I-18 | `sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/sdd__workflow.md` | oráculo | `65ab3c696304672f308982d1ec4281a26ca0a2ebf5c9f8f75f967eb04b173df3` |
| I-19 | `scripts/config/native/clippy/clippy.toml` | configuração | `bee6c2730af741461e72c3b0cf0d81633ddea963736da3739edcd87fca499e5a` |
| I-20 | `sdd/tasks/VALIDADOR-PACOTE-20261214/baseline/protected-before.sha256` | oráculo | `947205308d34bce926cd2dee0460147df3070d20d66888f6cded1cbcc2525903` |
| I-21 | `sdd/tasks/VALIDADOR-PACOTE-20261214/baseline/governance-tests.out` | oráculo | `13b097033a350aa8d3e697281eb8e1813a680c939db04eff597c0d40e06b22ba` |
| I-22 | `sdd/tasks/VALIDADOR-PACOTE-20261214/baseline/scripts-tests.out` | oráculo | `f73e56efe88eaea7472ffc30c775e1994221d0af6ce631529ebe1e6bd36d2001` |
| I-23 | `sdd/tasks/VALIDADOR-PACOTE-20261214/final/governance-tests.out` | material | `2e704e67a11e850afd2e0153b10787b07df325306cddae8a5fef592616cb17ab` |
| I-24 | `sdd/tasks/VALIDADOR-PACOTE-20261214/final/scripts-tests.out` | material | `883d78c02c5072306b0a1746d9f2ef49397a92eadd0d756fcba96e25db016306` |
| I-25 | `sdd/tasks/VALIDADOR-PACOTE-20261214/final/status.diff` | material | `889b7fbe2beb496884165ae2706c83d30b5731047082014c9f83213f2481a5e7` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `e21d34039185df7f6a39bd07af6bbdf910510b8cbbb481e1b702e16c37f6cfcd` | nenhum — observação independente ausente | I-05, I-01, I-17, I-18 | não observado nesta onda | UNVERIFIED |
| AC-02 | `2e9d395cde2fc34bf95d6b2e0ee8997fe8bcacbcaecaf0c9a063547e9acae8f0` | nenhum — observação independente ausente | I-05, I-17, I-18 | não observado nesta onda | UNVERIFIED |
| AC-03 | `952ddb4ead73ee67191e8293825c511bddb94b92dce479962cb804a4d89777b4` | nenhum — observação independente ausente | I-03, I-04, I-17, I-18 | não observado nesta onda | UNVERIFIED |
| AC-04 | `56d0d1863374546469821abfb647d961425da7d066e93dbaf2ceccf1749c8cc8` | nenhum — observação independente ausente | I-06, I-17, I-18 | não observado nesta onda | UNVERIFIED |
| AC-05 | `fddb4f933e4e33874be3d41ed391aad0dbb76765b57533a6be1a1bbeaf8502b3` | nenhum — observação independente ausente | I-07, I-05, I-17, I-18 | não observado nesta onda | UNVERIFIED |
| AC-06 | `8fbe1847e358c121d71d6db789b44fc69884a587933b3277e1601f2d04ae5f42` | nenhum — observação independente ausente | I-08, I-17, I-18 | não observado nesta onda | UNVERIFIED |
| AC-07 | `6140341fb232519cdb5a963b9df4acd4234fe3b64032d6ffd61c4fa3a5f34362` | nenhum — observação independente ausente | I-09, I-03, I-14, I-17, I-18 | não observado nesta onda | UNVERIFIED |
| AC-08 | `5a472d4345cc72fa74b2b3858e382f84f523207821f16cfe96fe462b2687f9a3` | nenhum — observação independente ausente | I-10, I-11, I-01, I-02, I-17 | não observado nesta onda | UNVERIFIED |
| AC-09 | `2e14f5b163c7ffacf69e5b93b28545be8dedbe0af75e9e4736ac0a015cc8c01f` | nenhum — observação independente ausente | I-10, I-16, I-17, I-18 | não observado nesta onda | UNVERIFIED |
| AC-10 | `c755ea2ae1b25f156900e076db136eb018fa8d9322080e15d7c1566d997f0066` | nenhum — observação independente ausente | I-12, I-17 | não observado nesta onda | UNVERIFIED |
| AC-11 | `d5de92a17f8a5b280552788e6d9fde9ab1faaae881c86aba07f150e1abc54684` | nenhum — observação independente ausente | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-19 | não observado nesta onda | UNVERIFIED |
| AC-12 | `72c5626c84a5ae4aae043c4968658df1a9ce644dc2829ca65730748103686cbd` | nenhum — observação independente ausente | I-05, I-07, I-17 | não observado nesta onda | UNVERIFIED |
| AC-13 | `3c47f8c86f3d5ce77f247a1a78841825df3aff373c31295b9b34bfb5f8fc12ed` | nenhum — observação independente ausente | I-20, I-25 | não observado nesta onda | UNVERIFIED |
| AC-14 | `72658378c9e8e7f736637bc4b5bba2a0960da4ba7e8989c80b250e5cbcd8d531` | nenhum — observação independente ausente | I-21, I-22, I-23, I-24 | não observado nesta onda | UNVERIFIED |

Contexto do validador: nenhuma rodada. O verificador do contrato vigente (Codex, contexto novo, papel verificador da pré-imagem do workflow) não foi acionado nesta onda por decisão do mantenedor. Os testes da seção 7 são da execução e não substituem a observação independente; nenhum AC é aprovado por eles.

Cobertura do pedido e pendências: observação ausente. Mapa preliminar da execução, não parecer: lista positiva, arquivos inesperados, incompletude e invalidez → AC-01…AC-07; resultado estruturado e erros → AC-08; impedimento de envio → AC-09 (contrato, sem integração); testes positivos, negativos e de regressão → AC-01…AC-12; preservação e baseline → AC-13 e AC-14; regex não usada como garantia → AC-07.

## 9. Fechamento

- Documentação: `tools/verifier-package/README.md` (uso, manifesto, regras, contrato de envio e limites).
- `sdd/project.md`: sem mudança — input protegido e vedado pelo pedido. Atualizações diferidas, a aplicar somente com autorização: (1) na tabela de escopo, a linha 2026-12-14 VALIDADOR-PACOTE-20261214, "Candidato Rust de validação do pacote do verificador em `tools/verifier-package/`", exclusões "conteúdo vedado pela POL-11, integração a gates, alteração de AGENTS/constituição/workflow/project, Codex, stage/commit, downloads"; (2) em Stack e organização, registrar ferramenta de governança candidata em Rust 1.99.1 sem dependências, fora do workspace do produto.
- Spec viva: bloqueada — `sdd/specs/` fora das autorizações; criar a spec da capacidade na integração autorizada.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `validate.py --root . --task VALIDADOR-PACOTE-20261214 --matrix` exit 0; `sddtask.py evidence --task VALIDADOR-PACOTE-20261214 --write` (39 células) e `--check` exit 0, 0 problema em 39 verificações; `run-tests.py --group fast --only governance --only sdd` repetido após a última edição do registro, com as mesmas 3 falhas preexistentes; `--require-all` não aplicável enquanto os ACs estiverem UNVERIFIED. Comandos globais `validate.py --root .` e `run-tests.py` sem `--group fast` não executados: alcance não conferido nesta task.
- Pendências:
  - Verificação independente (todos os ACs) → verificador Codex não acionado nesta onda → retomada: o mantenedor aciona o verificador com pacote do papel verificador sobre a entrega identificada em `entrega.sha256`.
  - Auditoria independente → conflito de independência (Claude executor e auditor designado) → retomada: designação formal por ADR do mantenedor (POL-11).
  - Spec viva e `sdd/project.md` → fora das autorizações → retomada: autorização de escrita específica.
  - Integração a gates e bloqueio efetivo de envio → não autorizados → retomada: após aceite independente, autorização e avaliação da moratória.
- Estado final: incompleta

## Revisão r2 — 2026-12-15

Motivo: a execução `ox-run-45Xv7TUa` mostrou que T-10 usou `execucao/mutacao/mutate.py`, ferramenta Python nova, contra a regra da refatoração de escrever lógica nova em Rust. O mantenedor pediu a substituição funcional em Rust, com testes equivalentes e preservação da evidência original.

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-12 | D-10 | `tools/verifier-package/tests/mutantes.rs` (raiz) | T-10 | AC-12 | mesmos mutantes, byte a byte, e mesmos testes derrubados | `nenhuma: porte de contrato já registrado em T-10` |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-12 | `tools/verifier-package/tests/mutantes.rs` | fmt, clippy com as flags do perfil `quick` e `cargo test` ([saída](VALIDADOR-PACOTE-20261214/execucao/mutacao-r2/rust.out)) | 0 | 26 unitários e 41 de integração sem mudança, mais 3 de mutação. Os três mutantes têm o mesmo sha256 dos gerados por `mutate.py` ([equivalência](VALIDADOR-PACOTE-20261214/execucao/mutacao-r2/equivalencia.txt)) e derrubam exatamente os testes registrados em T-10. O teste também roda a cópia sem defeito e recusa trecho ausente ou repetido |

Os 17 arquivos de `entrega.sha256` continuam idênticos; a entrega ganha um arquivo de teste ([identidade](VALIDADOR-PACOTE-20261214/execucao/mutacao-r2/identidade.sha256)). `mutate.py`, os logs e `resultado.txt` foram preservados sem alteração, e por isso o original segue gerando 1 achado do Ruff e 1 do Bandit até a decisão S2 da [solicitação](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/solicitacao-ao-mantenedor.md).

### 9. Fechamento

- Documentação: o próprio teste descreve o contrato; README sem mudança
- `sdd/project.md`: sem mudança, pelas restrições da r1
- Pendências: as da r1, sem mudança; nenhum AC foi observado nesta revisão
- Estado final: incompleta

## Revisão r3 — 2026-12-15

Motivo: decisão S2 da [solicitação](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/solicitacao-ao-mantenedor.md), aprovada pelo mantenedor em 2026-12-15: o original substituído deixa de ser fonte Python e continua preservado byte a byte.

### 7. Execução

`execucao/mutacao/mutate.py` passou a se chamar `execucao/mutacao/mutate.py.txt`, com os mesmos bytes (sha256 `1e980efb45afeb9f385ff5d5aca0a54c63c1753bbea2b128f47f9be2b46a523f`, o mesmo de `mutacao-r2/identidade.sha256`). As menções anteriores a `mutate.py`, aqui, nos manifestos e no comentário de `tests/mutantes.rs`, referem-se a esse arquivo e não foram reescritas. A ferramenta ativa é `tools/verifier-package/tests/mutantes.rs`, sem mudança.

### 9. Fechamento

- Documentação: este registro
- `sdd/project.md`: sem mudança, pelas restrições da r1
- Pendências: as da r1, sem mudança; nenhum AC foi observado nesta revisão
- Estado final: incompleta

## Revisão r4 — 2026-12-15

Motivo: a verificação de SDD-PROPORCIONAL-20261210 parou porque um campo de configuração levava histórico de execução. O mantenedor pediu a correção da causa-raiz na geração e na validação dos pacotes, com lista positiva de arquivos, campos e conteúdos e testes em Rust. Detalhes na [r9 daquela task](SDD-PROPORCIONAL-20261210.md).

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-13 | D-10 | `tools/verifier-package/` (raiz) | T-12 | AC-12 | montagem por receita, representações conferidas e regressões do defeito observado | `nenhuma: correção do defeito reproduzido em fixture` |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-13 | `src/`, `tests/` e `README.md` de `tools/verifier-package/` | fmt, Clippy com as flags do perfil `quick` e `cargo test` ([saída](VALIDADOR-PACOTE-20261214/execucao/r4/rust.out)) | 0 | 41 unitários, 41 da CLI, 17 de montagem e 3 de mutação; oito mutantes, cada um derrubado exatamente pelos testes declarados |

Mudanças de contrato: formato `ox-verifier-package/2`, que recusa o 1; comandos `montar` e `campos`; opção `--previous`; linhas `representacao`, `campo` e `omissao`; exceção com contagem; marcadores `historico` e `fonte-fixada`; vetos em qualquer nível do caminho; bit de execução conferido. Os 14 critérios não mudaram e os testes anteriores foram mantidos, com fixtures no formato novo.

Os arquivos de `entrega.sha256` mudaram. Os bytes anteriores estão em `execucao/r4/base-r3.tar.gz`, e a nova identidade em [entrega.sha256](VALIDADOR-PACOTE-20261214/execucao/r4/entrega.sha256). Os hashes da seção 8 não foram renovados.

### 9. Fechamento

- Documentação: `tools/verifier-package/README.md`
- `sdd/project.md`: sem mudança, pelas restrições da r1
- Inputs da seção 8 alterados nesta revisão: os arquivos de `tools/verifier-package/`; todos os ACs já estavam UNVERIFIED e nenhum aceite foi perdido
- Pendências: as da r1, sem mudança; nenhum AC foi observado nesta revisão
- Estado final: incompleta
