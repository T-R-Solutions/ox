# Exceção de commits na vedação ao auditor

**Estado:** adotado em 2026-12-03 por pedido expresso do mantenedor, na task
[COMMITS-AUDITOR-20261203](../tasks/COMMITS-AUDITOR-20261203.md). Altera a vedação da
[POL-11](../constitution.md#integridade-evidência-e-autorização) e complementa o
[ADR de coesão](coesao-governanca-separacao-instrucoes.md), que segue vigente no restante.

## Motivo

As fontes do kit em `tools/auditor` são versionadas pelo Git do Ox. Com a vedação absoluta,
o Codex não podia incluí-las nos commits pedidos pelo usuário, nem conferir o repositório
inteiro antes de commitar. A redação anterior também proibia exceção por ADR ou autorização;
por isso a mudança está no próprio texto da POL-11, a pedido do mantenedor que a instituiu,
e este ADR só a documenta. O mantenedor pediu uma exceção restrita à criação de commits.

## Decisão

- **Quando:** só com pedido explícito do usuário ao Codex para criar commits. A exceção
  termina quando os commits desse pedido estão criados e conferidos, ou quando o pedido é
  cancelado ou bloqueado.
- **Alcance:** todos os diretórios do projeto, inclusive `tools/auditor`, com arquivos
  versionados e não versionados, e o índice e os objetos Git necessários a esses commits.
  Vale para o Codex e suas ferramentas, não para subagentes.
- **Uso permitido:** somente o necessário para criar os commits: status, diff, leitura para
  agrupar e procurar segredos, stage, commit e conferência do commit criado.
- **Fora da exceção:** editar ou executar o kit, indexá-lo, usar seu conteúdo em outra
  atividade ou reproduzi-lo em tasks, relatórios ou outros agentes; consultar o histórico
  do kit fora desses commits; acessar o arquivo privado do mantenedor.
- **Ignorados pelo Git:** "não versionados" são os arquivos untracked. Os ignorados
  em `tools/auditor` (`.env`, pareceres, caches e execuções) não são lidos nem adicionados;
  `git add -f` não é usado ali. O [workflow](../workflow.md#commits-tags-e-publicação) já exclui segredos e
  estado local ignorado dos commits.
- **Push:** não faz parte desta exceção. Para commits que contenham o kit, vale a vedação da
  POL-11 até decisão do mantenedor.

## Alternativas consideradas

- **Manter a vedação absoluta:** o mantenedor teria de commitar o kit à parte; descartado
  pelo pedido.
- **Permitir stage sem leitura:** impediria a conferência de escopo e segredos exigida
  antes do commit; descartado.
- **Abrir acesso geral ao kit:** elimina a separação entre executor e auditor; descartado.

## Consequências

- O Codex pode ver as instruções do auditor e o empacotador ao criar commits. A separação
  entre executor e auditor fica mais fraca, e o conteúdo lido pode permanecer no contexto e
  na transcrição da sessão. Uma sessão dedicada só aos commits reduz essa exposição; é
  recomendação, não gate.
- A exceção é uma instrução, não um controle técnico (POL-10).
- Os demais registros e ADRs que descrevem a vedação absoluta ficam como histórico.

## Gatilho de revisão

Revisar se o kit sair do Git do Ox, se houver uso do acesso fora da criação de commits ou
se o mantenedor mudar a IA auditora ou o mecanismo de separação.
