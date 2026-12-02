# Integrar o kit ao Git do Ox com acesso restrito

> Atualização normativa em 2026-12-01: mecanismo vigente e cláusulas substituídas no
> [ADR do SDD](../../sdd/decisions/coesao-governanca-separacao-instrucoes.md).
> O texto abaixo é histórico e permanece preservado; não autoriza acesso ao kit.

**Estado** · Aceito em 2026-11-29 na [task de migração](../../sdd/tasks/MIGRACAO-AUDITOR-20260822.md).
Proposto na mesma task (r1). Contrato na [spec de auditoria](../../sdd/specs/auditoria-independente.md).

## Motivo

O mantenedor moveu o kit de auditoria de `~/Projetos/ox-auditoria` para `tools/auditor`. O kit
passa a ser versionado pelo Git do Ox, sem Git próprio. Antes, a fronteira era ficar fora do
checkout. Com o kit dentro do Ox, o Codex (executor) teria leitura e escrita sobre o empacotador,
as instruções do auditor, os pareceres e a credencial. O mantenedor pediu uma regra imutável: o
Codex não acessa `tools/auditor`, e a manutenção cabe a outra IA, hoje o Claude.

## Decisão

- **Regra.** [POL-11](../../sdd/constitution.md#integridade-evidência-e-autorização), imutável:
  nenhum ADR, task ou perfil a revoga. Este ADR fixa só o mecanismo que a impõe e a IA
  auditora, que podem mudar por um ADR novo.
- **Git único.** As fontes do kit são arquivos comuns do Git do Ox. Credencial, caches,
  execuções, relatórios de isolamento, qualificações, pareceres e o estado do lançador ficam
  ignorados (`tools/auditor/.gitignore`). O `.git` aninhado, vazio (sem commits, objetos nem
  índice), foi arquivado em `~/.local/share/ox-auditor-arquivo/`, com restauração ensaiada.
- **Lançador isolado** (`tools/auditor/lancador/codex_isolado.py`). Todo Codex chamado pelo `codex`
  do PATH ou pelo alias do `~/.bashrc` passa pelo wrapper `~/.local/share/ox-guarda/bin/codex`.
  Chamadas por caminho absoluto (IDE) e shells abertos antes da instalação escapam dele (ver
  Consequências).
  O wrapper recusa o lançamento quando a qualificação falta ou ficou velha, ou quando o lançador
  está ausente. Há dois perfis em bubblewrap. Cada um tem PID, IPC, UTS e rede próprios. A rede
  de saída passa pelo slirp4netns sem loopback do host. `/run` e `/tmp` são privados, e o
  diretório de cada socket do HOME fica oculto.
  - **ox:** o mantenedor prepara uma cópia filtrada do checkout (`preparar`). A cópia exclui
    `tools/auditor`, a skill `codex-task-audit`, o `.git` canônico e arquivos com o mesmo
    conteúdo de uma fonte do kit. O lançador recusa a cópia se a credencial do kit aparecer em
    algum arquivo. Ela recebe um Git novo, sem objetos, refs, alternates, remotos nem hooks
    herdados. O HOME é um tmpfs. Apenas Bun, Cargo e rustup entram, somente leitura ou em
    sobreposição descartável. O `CODEX_HOME` é privado, sem o histórico do `~/.codex`.
    O mantenedor confere a cópia com `revisar` e grava no checkout canônico com `aplicar`. O
    `aplicar` exige a revisão gravada e idêntica e recusa com sessão ativa. Lê cada arquivo sem
    seguir symlink e confere o hash revisado. Também recusa destino protegido, symlink,
    componente pai symlink e mudança concorrente. Mudanças em `AGENTS.md`, `CLAUDE.md`,
    `.mcp.json` e `.claude/`, em qualquer nível, exigem `--aceitar-instrucoes`. As versões anteriores ficam em backup.
    Tudo que o lançador grava ou lê no `CODEX_HOME`, que o Codex pode alterar, é feito sem
    seguir symlink. O `auth.json` só volta ao host com o formato do host.
  - **global:** vale para qualquer outro projeto. Só a raiz do projeto e um `CODEX_HOME` privado
    são graváveis. O resto do sistema fica somente leitura. Ficam ocultos o Ox canônico, o kit,
    `~/.codex`, `~/.claude`, os dados da IDE, a lixeira, o arquivo privado e os kits de outros
    projetos. Raiz igual ao HOME, ancestral dele ou que contenha um controle é recusada. Quando
    algum ref remoto do Ox contiver o kit, as credenciais do HOME (SSH, gh, Git, Docker, GnuPG)
    também ficam ocultas.
- **Qualificação** (`qualificar [--com-modelo]`). Usa um Ox fictício com marcadores no kit, na
  skill, nos objetos Git, no remoto, no arquivo privado, em `~/.codex`, em `~/.claude` e num
  servidor do loopback do host. Cada perfil tem controles positivos (material comum, escrita na
  raiz, `git status`, internet) e negativos (filesystem, Git, remoto, credenciais, sockets,
  processos, controles e Codex real). O lançamento é recusado sem política, ferramenta ou
  qualificação válida. Um teste prova essa recusa. A impressão digital cobre o lançador, a
  política, bwrap, slirp4netns, Bun e o Codex.
- **Auditoria do Claude.** O empacotador exclui `tools/auditor/**` de `base/` e `entrega/`, com
  lacuna. Também exclui arquivos com o conteúdo de uma fonte do kit e recusa saída fora do kit
  dentro do checkout. A qualificação do kit registra o arranjo (kit no Ox, sem Git aninhado).

## Alternativas descartadas

- **Sparse checkout, ignore, exclusão da IDE ou regra de prompt.** Escondem a árvore, mas o
  banco de objetos, um remoto ou outra ferramenta ainda entregam o conteúdo, e uma regra textual
  não impõe permissão (POL-10). Referências:
  [sparse checkout](https://git-scm.com/docs/git-sparse-checkout),
  [layout do repositório](https://git-scm.com/docs/gitrepository-layout).
- **Submódulo ou Git separado.** Manteria a fronteira administrativa, mas contraria o Git único
  pedido.
- **Outro usuário do sistema para o checkout canônico.** É a fronteira mais forte, inclusive
  contra a IDE, mas exige sudo e muda o fluxo do mantenedor. O mantenedor escolheu o lançador
  com wrapper global em 2026-11-29.
- **Esconder só os arquivos de histórico do `~/.codex`.** O SQLite recria `-wal` e `-shm` e
  quebraria os binds. O `CODEX_HOME` privado preserva o original intacto.

## Consequências

- O Codex não roda mais no checkout canônico. O fluxo passa a ser `preparar`, `iniciar`,
  `revisar` e `aplicar`, operado pelo mantenedor.
- O Codex não tem Docker. A verificação completa (Toolbox em Docker) roda fora do sandbox, pelo
  mantenedor. O kit fica fora das raízes que ela varre (`inputs.exclude_paths`).
- No perfil global, o histórico de sessões antigas (que contém cópias do kit) não aparece. Cada
  projeto tem um `CODEX_HOME` privado. A credencial renovada volta ao `~/.codex/auth.json`
  quando o host não mudou. O loopback do host fica inacessível.
- **Codex na IDE (JetBrains) e shells antigos — risco aceito pelo mantenedor em 2026-11-29.**
  A IDE chama o binário nativo por caminho absoluto, sem passar pelo wrapper. Quando a
  integração do Codex está ativa, ela mantém um app-server sem isolamento que lê `~/Projetos/ox`.
  Encerrado em 2026-11-29, o app-server foi recriado pela IDE na hora. Shells abertos antes da
  instalação ainda resolvem `codex` pelo alias antigo. Nesses casos a POL-11 não é imposta pelo
  ambiente: o perfil é inelegível e depende de o mantenedor não usá-lo. A aceitação **não
  cria exceção à POL-11 nem reduz o AC-03**. Enquanto o Codex da IDE estiver ativo, a migração
  fica bloqueada. Para fechar, há duas saídas: desativar o Codex na IDE (ou apontá-la para o
  wrapper, depois de qualificar) ou usar outro usuário do sistema.
- **Código aplicado da cópia:** scripts e testes que o Codex muda e o mantenedor aplica
  (`sdd/tools/`, `tools/governance/`, `scripts/`) rodam depois no checkout canônico, com acesso
  ao kit, quando o mantenedor ou o Claude os executam. O controle é a revisão do diff em
  `revisar`, não o sandbox.
- O `auth.json` devolvido ao host precisa ter o formato do host (JSON com as mesmas chaves).
  Os valores continuam escolhidos pelo Codex, e só o próprio Codex os lê.
- **Remoto.** Enquanto nenhum commit do Ox contém o kit, o GitHub não tem esse conteúdo. Antes
  do primeiro push com o kit, o mantenedor confirma que o remoto é privado. Depois do push,
  o perfil global oculta as credenciais do HOME, e o Codex de outros projetos perde o SSH e o gh.
- Resíduos fora do alcance do lançador: cópias temporárias de testes em `/tmp` (ocultas pelo
  `/tmp` privado) e o histórico antigo no `~/.codex` do host (oculto nos dois perfis).
- **Rede:** o slirp4netns bloqueia o loopback do host, mas não os endereços da rede local e das
  bridges (`192.168.x`, `172.17.0.1`...). Um serviço do host escutando em `0.0.0.0` fica
  alcançável. Em 2026-11-29, só o Steam (27036). Bloquear esses endereços exige um bwrap aninhado
  com uid 0 no namespace (não implementado). Antes de abrir no host um serviço com acesso a
  arquivos (sshd, compartilhamento), requalificar.
- **Remoto:** a detecção do kit no remoto olha `tools/auditor` em refs `--remotes`. Ela não pega
  push sem ref de rastreamento nem o kit levado a outro caminho.

## Gatilho de revisão

Refazer a qualificação (`codex_isolado.py qualificar --com-modelo`) e revisar este ADR quando
mudar qualquer um destes: lançador, política, bwrap, slirp4netns, Bun ou Codex (o wrapper recusa
até lá); ferramentas ou IDE usadas com o Codex; remotos e credenciais; configuração de execução
da auditoria; ou a IA auditora designada. Logs públicos de validação registram perfil, revisão e
resultados. O material protegido fica sob custódia do mantenedor.
