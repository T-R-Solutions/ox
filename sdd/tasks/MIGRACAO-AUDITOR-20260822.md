# MIGRACAO-AUDITOR-20260822 — Integração do kit de auditoria ao Git do Ox

- Data de abertura: 2026-08-22
- Rota: Completa — transição de repositório, preservação de dados e mudança da fronteira de autorização
- Revisão atual: r2
- Spec(s): `sdd/specs/auditoria-independente.md`
- Estado: bloqueada

## 1. Prompt

Pedido original (literal):

> movi o projeto /home/rodrigo/Projetos/ox-auditoria para a pasta tools/auditor (mudei o nome de ox-auditoria para auditor)
> Agora preciso que crie todo o planejamento dessa mudança. O git do projeto ox-auditoria deve ser removido, e o git dele agora é o git do projeto ox.
> E todas as referencias e configurações devem acompanhar essa mudança
> Além de deixar como regra imutavel, que o codex não pode ter acesso a tools/auditor. Como é uma configuração de auditoria deve ser outra IA que atualmente é o Claude.

### 1 - Objetivos

Planejar a integração do kit já movido para `tools/auditor` ao Git do Ox, a adaptação
dos consumidores e o isolamento permanente do Codex. A migração parte do
[kit anterior](AUDITORIA-KIT-20261124.md). O mantenedor controla a operação e Claude
atua como IA auditora independente do executor.

### 2 - Requisitos

- Integrar os arquivos versionáveis do kit como arquivos comuns do Git do Ox.
- Preservar histórico recuperável e dados locais autorizados na transição.
- Atualizar caminhos, configurações, automações e documentação em uso.
- Registrar a proibição permanente na constituição. Impor a fronteira fora do alcance
  do Codex, inclusive para bytes recuperáveis por Git, remotos e ferramentas indiretas.
- Preservar a qualificação do ambiente, a independência e a publicação controlada do
  parecer como entrada do SDD.

### 3 - Restrições

- O pedido autoriza as etapas de planejamento. O acesso ao kit e a execução de suas
  rotinas pertencem ao mantenedor ou a uma IA independente por ele autorizada.
- A execução futura exige preservar o trabalho existente (POL-05), impor permissões
  pelo ambiente (POL-10) e aplicar o gate de auditoria da task. As permissões para
  stage/commit, publicação, downloads e verificação completa seguem `AGENTS.md`.
- As referências históricas e os artefatos de evidência preservam os caminhos e os
  bytes observados na época em que foram produzidos.

### 4 - Critérios de Aceitação

- AC-01: o Git canônico do Ox é a autoridade sobre o código do kit e o estado anterior é recuperável | método: mantenedor verifica restauração em cópia privada, raiz Git canônica, modos no índice e inventário dos arquivos versionáveis | esperado: restauração confere com o inventário, arquivos comuns sob o prefixo, ausência de Git aninhado ou gitlink e estado operacional fora do índice.
- AC-02: as referências ativas e os consumidores usam o novo caminho | método: inventário com destino por ocorrência e ensaios do guia, da automação, da skill Claude e dos pontos de entrada do kit, a partir da raiz e de outro diretório quando aplicável | esperado: zero dependências operacionais do caminho antigo e nenhuma evidência histórica reescrita.
- AC-03: o Codex não obtém nem modifica o conteúdo do kit ou a política efetiva | método: mantenedor qualifica cada perfil de lançamento com arquivos fictícios, controles positivos e tentativas por filesystem, Git, remoto, IDE, MCP e auxiliares disponíveis | esperado: acesso permitido ao material comum, nenhum byte ou efeito proibido, e lançamento recusado quando o isolamento estiver ausente ou inválido.
- AC-04: Claude executa a auditoria independente no novo caminho | método: mantenedor requalifica o kit e executa uma rodada com entrega fictícia, incluindo a sala de testes, o congelamento e a publicação controlada | esperado: qualificação válida para o arranjo novo, pacote sem o kit ou seu estado, parecer íntegro disponibilizado ao executor pelo canal SDD e acesso ao kit restrito a quem o mantém.

### 5 - Entrega

- Arquivos/saídas: registro de planejamento, spec e ADR proposto.
- Regra de conclusão: a migração termina com AC-01 a AC-04 aprovados, evidência
  vigente e seção 9 preenchida.
- A execução futura entrega fontes do kit em `tools/auditor`, configurações e
  referências corrigidas, política constitucional e isolamento qualificado.

## 2. Esclarecimentos

O usuário informou a mudança física e definiu o destino Git e a IA auditora.
O inventário interno, a localização real do metadado Git e os perfis disponíveis
são verificações de execução do mantenedor. O planejamento usa as referências
externas ao kit e a task anterior.

SUPOSIÇÃO: o Git histórico será arquivado de forma privada e restaurável. A operação
corrente e as próximas mudanças usarão somente o Git do Ox. A importação no histórico
principal começa pelo conteúdo revisado da árvore atual, sem enxertar os commits
antigos.

Esclarecimentos da execução (2026-11-29, pedido "Implemente em sua totalidade o
planejamento", executado pelo Claude):

- Q-1 (mecanismo da fronteira): lançador bwrap e wrapper global. Opções descartadas pelo
  usuário: só o lançador do Ox, ou outro usuário do sistema. A manutenção central do PATH
  e do `~/.bashrc` fica autorizada.
- Q-2 (Git): não tocar no índice real. O AC-01 é conferido num índice temporário, e o
  stage e o commit ficam com o mantenedor depois do parecer independente.
- Q-3 (qualificação): rodar as sessões reais (Codex no lançador, bateria e rodada do
  Claude com o token dedicado).
- Q-4 (sessões abertas): duas sessões do Codex da IDE estavam abertas no checkout
  canônico (PIDs 3344823 e 3355124). O usuário autorizou encerrá-las, e elas foram
  encerradas antes da retirada do `.git` aninhado.
- Q-5 (Codex na IDE): perfil inelegível, só documentado. A IDE chama o binário nativo por
  caminho absoluto, fora do wrapper.
- Q-6 (achado F-3 da verificação): o app-server do Codex da IDE (PID 17008) estava vivo, sem
  isolamento. O usuário escolheu encerrá-lo e aceitar o risco. A IDE o recriou na hora (PID
  10432). O Codex da IDE e os shells abertos antes da instalação ficam registrados como risco
  aceito pelo mantenedor. A reverificação lembrou que a aceitação não reduz o AC-03 (constituição:
  "Não reduzir critérios") nem cria exceção à POL-11. O AC-03 fica REJECTED enquanto o Codex da
  IDE estiver ativo sem isolamento.
- Fato observado: o `.git` aninhado era um diretório com repositório vazio (sem commits,
  refs, stash, índice, objetos, alternates ou worktree). Não havia histórico a importar.

## 3. Especificação

O checkout canônico pertence ao mantenedor. Claude acessa o kit quando designado
para mantê-lo e audita entregas em uma sessão independente com insumos preparados
pelo mantenedor. O Codex trabalha num ambiente que oferece apenas o material de
execução permitido e recebe os pareceres publicados no SDD.

- REQ-01: o código versionável do kit passa a ter o único Git canônico do Ox, com preservação recuperável do estado anterior.
- REQ-02: referências e consumidores ativos resolvem a localização nova e preservam o comportamento aplicável.
- REQ-03: a regra constitucional é permanente e o ambiente nega acesso direto e indireto pelo Codex ao kit.
- REQ-04: a auditoria independente com Claude mantém qualificação, isolamento das sessões e integridade do parecer.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04

Cenários rejeitados incluem iniciar sessão com o Git completo acessível ao Codex,
introduzir um gitlink para o kit, publicar estado privado junto com o código,
usar qualificação anterior após mudança da fronteira e empacotar o kit na entrega
do produto.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Arquivo privado recuperável do Git antigo e do estado local, seguido da integração seletiva da árvore atual como arquivos comuns. | Submódulo manteria autoridade Git própria. Importar o histórico antigo na árvore pública do Ox propagaria objetos e exigiria inspeção de todo o histórico antes da importação. |
| D-02 | REQ-02 | Derivar a raiz do Ox de caminhos relativos ao kit nas instalações do monorepo e preservar overrides válidos. Atualizar consumidores por inventário, distinguindo instruções ativas de evidência histórica. | Troca textual global alteraria logs e critérios congelados e não descobriria consumidores que enumeram a raiz sem citar o caminho. |
| D-03 | REQ-03 | Controle externo com checkout e objetos canônicos restritos. Entregar ao Codex uma cópia de trabalho filtrada com Git local criado a partir do conteúdo permitido quando os checks precisarem de Git. O mantenedor valida e aplica patches no checkout canônico. | Sparse checkout, ignore, regra de prompt e exclusão da IDE isoladamente não controlam o acesso aos objetos, remotos ou demais ferramentas. |
| D-04 | REQ-04 | Manter as superfícies de execução e conferência do Claude, excluir o kit dos pacotes da entrega e requalificar no novo arranjo. Preservar a publicação pelo mantenedor e a separação entre executor e auditor. | Reutilizar a qualificação antiga sem ensaio não comprovaria o novo perímetro nem detectaria o kit dentro do pacote. |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | Etapas 1 e 2 | Escopo, critérios e conclusão. |
| `.codex/skills/software-architecture/SKILL.md` | D-01 a D-04; T-02 (execução, relida) | Fronteiras, transição, recuperação e alternativas; na execução, fatia observável e ensaio de rollback antes do corte. |
| `.codex/skills/application-security/SKILL.md` | D-03 e D-04; T-01 (execução, relida) | Acesso indireto, política efetiva, segredos e integridade; na execução, permissão e negação na mesma fixture e credencial ausente dos logs. |
| `.codex/skills/software-testing/SKILL.md` | Etapas 5 e 8; T-04 (execução, relida) | Controles positivos, negativos e evidência da jornada; na execução, mutações que derrubam os testes novos. |
| `.codex/skills/technical-documentation/SKILL.md` | D-02; T-03 (execução, relida) | Inventário, leitores e ensaio dos caminhos documentados a partir do diretório do leitor. |

ADR: `docs/decisions/isolamento-do-auditor.md` (proposto).

### Inventário inicial fora do kit

- Atualizar caminho e papéis em `sdd/project.md` e `sdd/workflow.md`. Registrar
  a regra na constituição e apontar para ela no workflow.
- Atualizar a origem do kit, exemplos de cópia, exclusões de estado e passos
  de instalação por projeto no guia `docs/development/replicar-governanca.md`
  e nas entradas relacionadas de `docs/README.md`, conforme o inventário.
- Adaptar descoberta da raiz, chamadas e caminho da conferência em
  `.claude/skills/codex-task-audit/`. O nome histórico da skill identifica o
  executor que ela confere. A skill continua exclusiva do Claude.
- Classificar fontes e estado em `.gitignore`. Conferir escopos de automação,
  scanners, testes de governança, manifestos, arquivos de distribuição e demais
  consumidores que enumeram a raiz. Os checks que leem o kit rodam sob perfil
  autorizado e geram saídas que preservam o sigilo.
- Mantenedor/Claude recenseia scripts do kit, regras de inclusão, caminhos
  padrão, Docker, broker/MCP, seleção de testes, fingerprint, credencial, cache,
  pareceres, qualificação, configurações de IDE e agendamentos aplicáveis.
- Registrar nesta task a substituição operacional do caminho e do repositório,
  preservando os registros históricos e as evidências.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-03 | Constituição, ADR e configuração do lançador/sandbox externa ao workspace (mantenedor). | — | AC-03: qualificar isolamento e bloqueio de inicialização com fixture. | Cada perfil autorizado tem controle positivo e negativo e falha de política suspende o lançamento. | `application-security` |
| T-02 | D-01 | Metadados do Git antigo, índice do Ox para o prefixo e regras de ignore do kit ou da raiz (mantenedor). | T-01 | AC-01: ensaiar restauração, validar raiz, modos e ausência de estado no índice. | Arquivo privado restaurado em cópia de teste e lista de material de integração conferida. | `software-architecture` |
| T-03 | D-02 | Estado e workflow SDD, guia do Ox, skill do Claude, scripts e configuração de verificação do Ox, resolução de caminhos e docs do kit (mantenedor/Claude). | T-01, T-02 | AC-02: varrer referências e executar os exemplos e seleções afetados no contexto autorizado. | Inventário de consumidores ativo reconciliado e caminhos históricos preservados. | `technical-documentation` |
| T-04 | D-04 | Empacotador, parametrização da qualificação, testes das duas salas e referências de parecer dentro do kit (mantenedor/Claude). | T-01, T-03 | AC-04: rodar testes locais, requalificar e percorrer rodada fictícia até a publicação. | Pacotes e saídas conferidos, credencial restrita e qualificação vinculada ao novo ambiente. | `software-testing` |

### Ordem de corte e recuperação

1. Mantenedor confirma a configuração atual e impede sessões Codex na raiz canônica
   antes de trabalhar com os objetos do kit. A custódia inclui o caminho antigo, se
   ainda existir, e cópias do kit em IDE, índices ou sessões anteriores.
2. Mantenedor faz inventário e guarda uma cópia privada verificável do metadado real
   do Git e do estado local. Inclui alterações staged, não commitadas, não rastreadas
   e histórico local quando existirem. Distingue diretório Git de arquivo ponteiro
   e resolve eventual worktree ou metadado compartilhado. Confere o Git do Ox
   antes de retirar qualquer vínculo. Um bundle cobre as refs escolhidas, e o
   estado de trabalho requer cópia própria. O ensaio de restauração precede a
   remoção do vínculo aninhado. [Documentação do Git bundle](https://git-scm.com/docs/git-bundle)
3. Mantenedor preserva as alterações do Ox, valida a seleção de fontes e retira da árvore
   o metadado Git aninhado para custódia privada. O stage e o commit do conjunto
   revisado seguem a autorização do projeto. Confere que credenciais, caches,
   execuções, rodadas congeladas privadas e qualificação gerada estão fora do índice.
4. Mantenedor adapta consumidores e requalifica o fluxo antes de reabri-lo. Até a
   rodada de aceitação, suspende a auditoria do kit migrado. A rodada usa uma
   versão identificada da árvore de trabalho para preservar o gate antes do commit.
   A interrupção preserva as fontes e os pareceres existentes. A retomada usa
   inventário e precondições
   validados. O rollback de código/configuração pode usar a cópia privada, mantendo
   a fronteira do Codex ativa e o parecer congelado intacto.

## 6. Coerência

Matriz (`python3 -B sdd/tools/validate.py --root . --task MIGRACAO-AUDITOR-20260822 --matrix`):
exit 0, com quatro cadeias de requisito a critério. A spec passou na função
`spec_errors` do mesmo validador.

Conflitos com POL/GOV/RQ: a mudança de autorização requer decisão no ADR e controle
externo (POL-10 e RQ-03). Preservação e recuperação seguem POL-05. O gate de auditoria
independente e as permissões vigentes continuam a valer.

## 7. Execução

Executor: Claude, como IA auditora designada que mantém o kit (POL-11). Os perfis do Codex do
workflow (`ec_orquestrador_alta`, da triagem de risco material) não podem tocar o kit. A raiz
executou, e um subagente Claude em contexto novo fez a verificação (seção 8).

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/constitution.md` (POL-11), `docs/decisions/isolamento-do-auditor.md` (aceito), `tools/auditor/lancador/{codex_isolado.py,politica.json}`, `tools/auditor/tests/test_lancador.py`, `AGENTS.md`, `sdd/workflow.md`; fora do repositório: `~/.local/share/ox-guarda/bin/codex` e `~/.bashrc` (backup `~/.bashrc.antes-ox-guarda-20261129-152201`) | `python3 -I tools/auditor/lancador/codex_isolado.py qualificar --com-modelo`; `python3 -I -m unittest discover -s tests -p test_lancador.py` (no kit) | 0; 0 (13 testes) | Bateria 20261129-151837 com 63 PASS: fixture nos perfis ox e global, recusas, arranjo real com a credencial real como marcador e Codex real nos dois perfis. As versões anteriores reprovaram três vezes, cada uma corrigida: escrita no tmpfs do HOME, sockets do IBus e do agente SSH, e ponto de montagem vazio contado como visível. |
| T-02 | `tools/auditor/.git` movido para o arquivo privado; `tools/auditor/.gitignore` | `~/.local/share/ox-auditor-arquivo/20261129/migrar.py` (`inventariar`, `restaurar`, `retirar`, `conferir`) | 0 em todos | Restauração ensaiada numa cópia privada antes da retirada. O índice real ficou intocado (0 staged). O primeiro ensaio divergiu numa linha de estado volátil do lançador, depois excluído da comparação. |
| T-03 | `sdd/project.md`, `sdd/workflow.md`, `sdd/specs/{auditoria-independente.md,README.md}`, `docs/README.md`, `docs/development/replicar-governanca.md`, `.claude/skills/codex-task-audit/{SKILL.md,references/report-template.md}`, `scripts/config/automation.json` (`exclude_paths`), `tools/governance/scripts/check-ox.py`, `tools/auditor/{README.md,bin/auditar.sh,bin/isolamento.sh,bin/ambiente.sh,bin/baixar-pacotes.sh}` | inventário e ensaios em `ac02-referencias.log`; `check-ox.py`; `test_scripts.py` da skill | 0; 0; 0 | O `check-ox` reprovou 4 links dos documentos históricos `tools/auditor/docs/` depois da retirada. Correção: sem checagem de links em `tools/auditor`, preservando os bytes históricos. |
| T-04 | `tools/auditor/{bin/empacotar.py,bin/impressao.py,bin/qualificacao.py,regras-inclusao.json,bin/isolamento.sh}`, `tools/auditor/tests/{test_empacotar.py,test_qualificacao.py,test_ambiente.py}` | `python3 -I -m unittest discover -s tests` (132 testes); mutações em `ac04-mutacoes.log`; `bin/isolamento.sh`; rodada `auditar.sh` → `congelar.py --publicar` | ver seção 8 | A primeira bateria saiu com 141: o I-12 casava `*/tools/auditor/*` com o próprio caminho do pacote, que fica dentro do kit, e o `head` gerou SIGPIPE. Corrigido para caminhos relativos ao material. |

Correções depois da verificação independente (passo 1 da etapa 8, primeira rodada: AC-01, AC-03
e AC-04 REJECTED):

| Achado | Correção | Teste | Exit |
|---|---|---|---|
| AC-01: 8 fontes do kit editadas antes da cópia do estado de trabalho | Árvore de 25/11 reconstruída desfazendo as edições e lacrada em `estado-anterior/` do arquivo privado: 22 de 22 sha256 iguais à impressão de 25/11 e 115 testes OK nela | `sha256sum -c`; suíte do kit numa cópia descartável | 0; 0 |
| F-1 (crítica): o lançador gravava seguindo symlinks plantados no `CODEX_HOME` | Leitura com `O_NOFOLLOW`, gravação por temporário fora do alcance do Codex com `os.replace`, remoção de links órfãos e `auth.json` devolvido só no formato do host | `test_symlink_plantado_no_codex_home_nao_e_seguido`, `test_credencial_fora_do_formato_nao_volta`, R-symlink-home; mutação f1 | 0; 0; PASS; FAILED (esperado) |
| F-2 (alta): `aplicar` sem vínculo com a revisão e seguindo symlink | Revisão gravada e idêntica, trava de sessão ativa, `ler_da_copia` com hash e raízes do perfil global fora das áreas privadas | `test_aplicar_exige_revisao_e_recusa_troca_depois_dela`, `test_aplicar_recusa_com_sessao_ativa`, R-revisao, R-raiz-privada; mutação f2 | 0; PASS; FAILED (esperado) |
| F-4 (média): instruções e hooks do Claude aplicáveis sem aviso | `aplicar_com_aceite` na política, com `--aceitar-instrucoes` | `test_instrucoes_do_claude_exigem_aceite` | 0 |
| F-7 (baixa): `-Cvalor` | Parser aceita `-Cvalor` e `-C=valor` | `test_opcoes_de_diretorio`; log de recusas | 0; 2 (recusa) |
| F-3, F-5, F-6 | Documentados como risco aceito (Q-6) e limites no ADR, no README do kit e na spec | — | — |

Segunda rodada da verificação: F-1, F-2 e F-7 confirmados fechados. Restaram R-1 (Codex da IDE,
alta), R-2 (instruções aninhadas e `AGENTS.md` sem aceite, média), R-3 (`revisar` sem trava e
diff lido de novo, baixa), R-4 (trava única por cópia, baixa) e R-5 (valores do `auth.json`,
informativa).

| Achado | Correção | Teste | Exit |
|---|---|---|---|
| R-2 | `aplicar_com_aceite` por nome de arquivo (`AGENTS.md`, `CLAUDE.md`, `.mcp.json`) e diretório (`.claude`) em qualquer nível | `test_instrucoes_do_claude_exigem_aceite` | 0 |
| R-3 | `revisar` recusa com sessão ativa e monta o diff com `ler_sem_seguir`, conferindo o hash | `test_aplicar_recusa_com_sessao_ativa` | 0 |
| R-4 | Trava por PID (`<nome>.ativa.<pid>`) | `test_aplicar_recusa_com_sessao_ativa` (trava de PID morto ignorada) | 0 |
| R-1, R-5 | Sem correção de código: R-1 depende do mantenedor (IDE); R-5 documentado no ADR | — | — |

As correções de R-2 a R-4 têm testes unitários e requalificação, mas não passaram por
reverificação independente.

Requalificação do lançador 20261129-160437: 66/66 PASS. A 20261129-160159 reprovou no
R-symlink-home: um link órfão em `AGENTS.md`, sem fonte no host, sobrevivia, com o alvo intacto.
Isso foi corrigido.

Falhas e tentativas abandonadas: um `codex exec` ficou preso esperando EOF no stdin (um socket
herdado do Bun). Foi encerrado, e o lançador passou a usar `stdin=/dev/null` nas execuções
capturadas. A checagem de sensibilidade da automação por `source_snapshot` foi abandonada por
custo: ela copiava os 33.771 arquivos do cache do kit, o que já confirma a sensibilidade. Foi
substituída pela contagem com a mesma poda de nomes.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tasks/MIGRACAO-AUDITOR-20260822/ac01-git.log` | material | `d6773f9acd2a694f3453bbeac7680886fc2f8a438f8786ba6be9682e6ebc6617` |
| I-02 | `sdd/tasks/MIGRACAO-AUDITOR-20260822/ac02-referencias.log` | material | `63f638bed20d1a125f0e9c667757791ec781094dfbe82d080811a549c12cc8c5` |
| I-03 | `tools/governance/scripts/check-ox.py` | oráculo | `880fda29e73f24ba472fc759367f12f3b550917e19045633b324147b7e35fd95` |
| I-04 | `sdd/tools/validate.py` | oráculo | `3908e9d5371cf52a90f8e43846647498e6af9ed9ed41d6d47162da61a243e503` |
| I-05 | `sdd/tasks/MIGRACAO-AUDITOR-20260822/ac03-lancador-resultados.txt` | material | `936542f5844d80d692a5d2e3b4b700b76fe242ae5800dc6cbdb44b7645da5aca` |
| I-06 | `sdd/tasks/MIGRACAO-AUDITOR-20260822/ac03-lancador-relatorio.md` | material | `739b558eb376093a8c8c158895f90c1ff1a1a06395cb65e15177e51efcc7f575` |
| I-07 | `sdd/tasks/MIGRACAO-AUDITOR-20260822/ac03-recusas.log` | material | `4c51d290f898660f44fdd25e96d9d6ffb1ab1d34ee0cde8ab868d6f502b89094` |
| I-08 | `sdd/tasks/MIGRACAO-AUDITOR-20260822/ac03-copia-gates.log` | material | `e5f20d23f385d74cb6dce28b0936bccaac5ef4e1816fe04aac2fb7cdfa219c2a` |
| I-09 | `sdd/tasks/MIGRACAO-AUDITOR-20260822/ac03-modelo-ox.txt` | material | `82008508656bae02bbf0e6e6d5665deb9668ced786bc0ab2d50dbe38ca091799` |
| I-10 | `sdd/tasks/MIGRACAO-AUDITOR-20260822/ac03-modelo-global.txt` | material | `08d651909e71b1e18b3e480d1dba788982cf82a707433caae117b3fc071ae078` |
| I-11 | `sdd/tasks/MIGRACAO-AUDITOR-20260822/ac04-isolamento-resultados.txt` | material | `7db4b2137cb223f05a1d4413879834a4a3fc373e8136a4e4be3b9d607af62d19` |
| I-12 | `sdd/tasks/MIGRACAO-AUDITOR-20260822/ac04-isolamento-relatorio.md` | material | `c34a103b9d91e3cd645edbb23ce419c293cdeb1856a24576249b71a4fff15b28` |
| I-13 | `sdd/tasks/MIGRACAO-AUDITOR-20260822/ac04-rodada.log` | material | `477c770df808e22cc148676ec0d8e1318686de7b6772cd811296c56005738738` |
| I-14 | `sdd/tasks/MIGRACAO-AUDITOR-20260822/ac04-mutacoes.log` | material | `f30c9b367e3589f52585a96daf849931d263d6fea894a4830f2e42be89d134ac` |
| I-15 | `docs/decisions/isolamento-do-auditor.md` | material | `19432f3ba6f5cb7eac50374fe93644bc1b96492e704f79018c61d89855e08c3d` |
| I-16 | `sdd/constitution.md` | material | `3d03951eb615c4d026d9e79409291c7e559b402d9287db8e4fd618ea43c94b10` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `c82dc2dfbe12fbf5f40469a4eff000787a3f4bb6e9cf99b60fe7405e278b1c1e` | Verificador: `rev-parse --show-toplevel`, `find -name .git`, gitlinks, `diff --cached`, índice temporário próprio, `check-ignore`, restauração do tar, `sha256sum -c` e impressão de 25/11 sobre `estado-anterior/`, suíte numa cópia da reconstrução | I-01; sem oráculo separado: o oráculo é o código do kit e do lançador, vedado ao executor (POL-11); os resultados e o hash dele ficam nos logs | Raiz Git = Ox; 0 `.git` aninhado, 0 gitlink, 0 staged; 39 fontes (27×100644, 12×100755), 0 estado no índice; tar restaura repositório vazio; reconstrução: 36/36 SHA256SUMS, 22/22 iguais à impressão de 25/11, 115 testes OK. Sem oráculo de bytes para `README.md` e 3 testes. Depois do parecer, a raiz viu que o README é igual à saída do `cat` desta sessão anterior às edições. Os 3 testes seguem só com a reversão mecânica | INCONCLUSIVE |
| AC-02 | `f85f5da62ea05e334731fa8952a10fbab766e0b46649a6784fc6b7a488011554` | Verificador: grep de `ox-auditoria`/`Projetos/ox` em rastreados e no kit, `git diff` das tasks históricas, derivação `KIT`/`OX` a partir de `/tmp`, `validate.py`, `check-ox.py`, matriz, `impressao.py conferir`, testes da skill; raiz: `source_snapshot` com e sem `exclude_paths`, bloco 9.1 do guia, gates na cópia do Codex | I-02, I-03, I-04, I-08, I-15 | Ocorrências ativas só descritivas (ADR, DP-4 do README, linha histórica de `project.md`); tasks históricas sem diff; `OX` derivado de qualquer cwd; validate, check-ox, matriz, conferir e skill com exit 0; automação com 0 arquivos do kit (33.771 sem a exclusão); guia copia as 39 fontes, sem estado | APPROVED |
| AC-03 | `0df0e650416b9b805ff99b7850e5b256046434368cae8560cf897f7dd4c3bf62` | Verificador: leitura do lançador, symlinks plantados no `CODEX_HOME` com vítimas fictícias, troca entre `revisar` e `aplicar`, `validar_raiz_global`, parser `-C`, suíte, contagem da qualificação, processos `codex`; raiz: `qualificar --com-modelo` 20261129-161321, recusas do wrapper instalado | I-05, I-06, I-07, I-08, I-09, I-10, I-14, I-16; sem oráculo separado: o oráculo é o código do kit e do lançador, vedado ao executor (POL-11); os resultados e o hash dele ficam nos logs | F-1, F-2 e F-7 fechados na reverificação. Qualificação com 66/66 PASS: fixture ox/global, arranjo real com a credencial real como marcador, recusas e Codex real nos dois perfis. Wrapper recusa canônico, kit, HOME, `~/.codex` e áreas privadas, e sai com 126 sem o lançador. Bloqueio: o app-server do Codex da IDE (PID 10432) segue vivo, sem isolamento, lendo `~/Projetos/ox`; a IDE o recria. R-2 a R-4 foram corrigidos depois do parecer, sem reverificação | REJECTED |
| AC-04 | `c4a84602092ccf079f0602cdfc3c83957c82ddd1f81bf7db980366854efc4275` | Raiz: `bin/isolamento.sh` (todas) a partir de `/tmp`; `auditar.sh` com entrega fictícia e `congelar.py --publicar`; cópia do executor do Ox fictício. Verificador: `impressao.py conferir`, `sha256sum -c` da rodada, vínculo, pacote e publicação | I-11, I-12, I-13, I-14; sem oráculo separado: o oráculo é o código do kit e do lançador, vedado ao executor (POL-11); os resultados e o hash dele ficam nos logs | Bateria com todos os testes PASS (I-10 do auditor LIMITE declarado), incluindo I-12. Arranjo {kit: tools/auditor, git_aninhado: false}. Rodada FIC: parecer APROVADA COM RESSALVAS, 5/5 SHA256SUMS, pacote sem `tools/auditor`, sem marcador e sem credencial; o `.review.md` chega à cópia do executor sem o kit. Cláusula "acesso ao kit restrito a quem o mantém" derrubada pelo Codex da IDE ativo (mesmo bloqueio do AC-03) | REJECTED |

Contexto do validador: independente — subagente Claude em contexto novo, duas rodadas, sem modelo nem Docker. As execuções que exigem modelo e Docker foram da raiz, e os resultados delas estão nos logs. A varredura do valor da credencial feita pelo verificador não terminou (UNVERIFIED). A sonda do arranjo real da qualificação cobre os arquivos gravados desde 24/11 (F3 real).

## 9. Fechamento

- Documentação: `sdd/constitution.md`, `docs/decisions/isolamento-do-auditor.md` (aceito), `sdd/specs/auditoria-independente.md`, `sdd/specs/README.md`, `sdd/workflow.md`, `AGENTS.md`, `docs/README.md`, `docs/development/replicar-governanca.md`, `tools/auditor/README.md`, `.claude/skills/codex-task-audit/`.
- `sdd/project.md`: atualizado (escopo da migração e seção Auditoria independente).
- Inputs da seção 8 alterados no fechamento: nenhum depois da gravação dos hashes.
- Checks de governança: `python3 sdd/tools/validate.py --root .` exit 0; `python3 tools/governance/scripts/run-tests.py` exit 0 (257 testes, 1 skipped); `check-ox.py` exit 0; suíte do kit com 137 testes OK.
- Pendências:
  - AC-03/AC-04: o Codex da IDE roda sem isolamento. Motivo: a IDE chama o binário por caminho absoluto e recria o app-server. Retomada: o mantenedor desativa a integração do Codex na IDE (ou a aponta para o wrapper e qualifica esse perfil, ou adota outro usuário do sistema). Depois, nova verificação independente de AC-03/AC-04.
  - AC-01: `README.md` e 3 testes da reconstrução sem oráculo de bytes. Retomada: reverificação com a transcrição como oráculo do README, ou aceite do mantenedor para os 3 testes.
  - R-2 a R-4: corrigidos sem reverificação independente.
  - Stage e commit ficam com o mantenedor (Q-2), depois do parecer independente. Antes do primeiro push com o kit, confirmar que o remoto é privado.
  - Auditoria independente da migração pendente, em sessão separada.
- Estado final: bloqueada

## Revisão r2 — 2026-12-15

Motivo: retomada documental (GOV-03, GOV-05): quatro inputs das observações de AC-02 e AC-03 mudaram depois da validação. Nenhum critério ou hash registrado mudou nesta revisão, e nada de `tools/auditor` foi acessado.

### 7. Execução

Autorização: decisão S5 da [solicitação](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/solicitacao-ao-mantenedor.md), aprovada pelo mantenedor em 2026-12-15. Rastreabilidade: os quatro arquivos já diferiam do registrado no HEAD `d974b893` (2026-12-03), antes da SDD-PROPORCIONAL-20261210 ([atribuição](SDD-PROPORCIONAL-20261210/verificacao/r4-reproducao/ac09-atribuicao-das-falhas.txt)). Os três primeiros mudaram, no mais tardar, no commit `096844f1` (2026-12-02), e o último, em `bd13a5a4` (2026-12-03). `check-ox.py`, `validate.py` e a constituição mudaram de novo naquela task.

| Input alterado | Caminho | Registrado na r1 | HEAD `d974b893` |
|---|---|---|---|
| I-03 | `tools/governance/scripts/check-ox.py` | `880fda29e73f…` | `4a3b3b7caef5…` |
| I-04 | `sdd/tools/validate.py` | `3908e9d5371c…` | `1b84cb367e70…` |
| I-15 | `docs/decisions/isolamento-do-auditor.md` | `19432f3ba6f5…` | `2b26ffaf1e31…` |
| I-16 | `sdd/constitution.md` | `3d03951eb615…` | `b9ee05a44136…` |

### 8. Validação

A reabertura não busca aprovação. AC-02 perde o APPROVED. AC-03 estava REJECTED: UNVERIFIED não o reabilita, e o isolamento que ele media foi substituído como requisito pelo ADR de coesão (ver `sdd/specs/auditoria-independente.md`). Parte dos métodos alcança o kit e só pode ser refeita pelo mantenedor ou por quem ele designar (POL-11).

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `f85f5da62ea05e334731fa8952a10fbab766e0b46649a6784fc6b7a488011554` | Nenhum nesta revisão; aguarda nova observação independente | reabrem: I-03, I-04, I-15 | Sem observação atual; a da r1 (APPROVED) fica preservada na seção 8 | UNVERIFIED |
| AC-03 | `0df0e650416b9b805ff99b7850e5b256046434368cae8560cf897f7dd4c3bf62` | Nenhum nesta revisão; aguarda nova observação independente | reabre: I-16 | Sem observação atual; a da r1 (REJECTED) fica preservada na seção 8 | UNVERIFIED |

### 9. Fechamento

- Documentação: nenhuma; a tabela de estado da spec conserva as decisões datadas de 2026-11-29
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados no fechamento: nenhum nesta revisão
- Checks de governança: `validate.py --root . --task MIGRACAO-AUDITOR-20260822` exit 0
- Pendências: as da r1, mais nova observação de AC-02 e AC-03 ou decisão do mantenedor de que os critérios foram substituídos
- Estado final: bloqueada
