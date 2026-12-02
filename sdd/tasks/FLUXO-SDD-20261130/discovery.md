# Sondagem da descoberta de skills

## Fixture

Repositório Git vazio em `/tmp/ox-skill-discovery-cnbqrjlk`, sem AGENTS.md,
configuração de skills, remotos ou fontes do Ox. Duas skills válidas, cada uma
com `name` igual ao nome do diretório e descrição de marcador.

| Caminho no projeto | Nome visível |
|---|---|
| `.agents/skills/ox-probe-agents/SKILL.md` | `ox-probe-agents` |
| `.codex/skills/ox-probe-codex/SKILL.md` | `ox-probe-codex` |

## CLI instalada

Binário `codex-cli 0.171.0`. Um `codex app-server` novo foi iniciado no
diretório do fixture, com `sqlite_home` temporário. Não houve chamada ao
modelo nem leitura de uma skill pedida ao agente. Pela entrada JSONL:

~~~json
{"method":"initialize","id":1,"params":{"clientInfo":{"name":"ox-local-probe","title":"Ox local probe","version":"1"}}}
{"method":"initialized"}
{"method":"skills/list","id":2,"params":{"cwds":["/tmp/ox-skill-discovery-cnbqrjlk"],"forceReload":true}}
~~~

Resultado filtrado aos dois marcadores, preservando a ordem retornada:

~~~json
{"cwd":"/tmp/ox-skill-discovery-cnbqrjlk","probes":["ox-probe-agents","ox-probe-codex"],"error_count":0}
~~~

Exit 0. A primeira tentativa no sandbox falhou ao abrir o SQLite padrão.
O app-server da execução autorizada emitiu aviso de que config, hooks e
políticas locais do fixture estavam desabilitados por confiança, e que a
descoberta de skills permanecia ativa. Os dados mostram que **esta versão**
descobriu ambos os caminhos de projeto; não demonstram outros clientes/versões.

## IntelliJ IDEA 2026.3 com Air

O comando `idea /tmp/ox-skill-discovery-cnbqrjlk` retornou 0. O resultado
do seletor de uma sessão nova do Codex no projeto ainda aguarda observação.
Abrir o projeto não confirma descoberta ou ativação.

A documentação vigente do [Air em IDEs](https://www.jetbrains.com/help/air/air-in-ides-extend-agent-capabilities.html#where-skills-are-installed)
documenta `.agents/skills` como alvo compartilhado do projeto e
`.codex/skills` como alvo de Codex no projeto. O guia geral de [skills do Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
lista `.agents/skills` na descoberta por repositório. Documentação e
inventário da sessão já em curso são referências, não observação da IDE nova.
