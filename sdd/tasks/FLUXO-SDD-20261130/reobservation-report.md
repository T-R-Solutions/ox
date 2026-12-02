# Reobservação independente — FLUXO-SDD-20261130

Em 2026-11-30, confirmei que a alteração posterior remove exatamente duas linhas
da asserção duplicada ao final de
`test_no_rule_text_repeated_across_normative_files`. O teste dedicado do guia,
incluindo os casos com e sem fence e a injeção de cópias das autoridades, ficou
literalmente intacto. Nenhuma fonte, critério ou registro foi editado por mim.

| AC | Método e inputs com papel | Resultado atual | Estado |
|---|---|---|---|
| AC-01 | Reaplicação dos seis casos de `scenarios.md` (oráculo) ao workflow atual (material); regressões de rotas, Local, parser e evidência no teste atual e em `test_sddtask.py`/`test_validate.py` (oráculos); configuração/comandos no manifesto | Regras do workflow inalteradas; Consulta/raiz, Local/raiz, coordenação conhecida/normal, autorização/alta e escalada por risco novo continuam determináveis. Cem testes focados passaram novamente | APPROVED |
| AC-02 | Inspeção de `sdd/tasks/FLUXO-SDD-20261130/discovery.md` (material) contra o requisito de descoberta nos dois clientes (oráculo) | O artefato da raiz registra CLI 0.171.0 em app-server novo, `skills/list`, os dois marcadores e exit 0, sem chamada ao modelo ou leitura manual. IDE tem somente abertura do projeto; seletor de sessão nova ainda sem observação. CLI parcial não aprova ambos os clientes | UNVERIFIED |
| AC-03 | Inspeção da fonte vigente no workflow, constituição, project e spec (materiais); check de mapa e consumidores (oráculos) | A fonte e os consumidores seguem `.codex/skills`. Não houve corte qualificado para `.agents/skills` nem regressão desse corte. A ausência de migração respeita o gate, mas não satisfaz o esperado do critério | UNVERIFIED |
| AC-04 | Inspeção dos documentos atuais (materiais); check existente de links e teste atual dedicado do guia (oráculos); comparação literal/manifesto de 23 blocos e baselines permitidas (oráculos); configuração e comandos consolidados | Links dos dois documentos exit 0, 100 testes exit 0 e 23/23 blocos com bytes iguais. Check-ox global atual da cópia exit 1 por links para históricos e patches vendor ausentes. O requisito de gates globais exit 0 permanece sem comprovação | INCONCLUSIVE |

Na cópia artificial foram sincronizados somente o teste alterado, o artefato de
descoberta e a spec atualizada. Workflow, guia, template, project e índice de
specs foram comparados com o original e permaneceram iguais à cópia. A fixture
da task retém o snapshot anterior às observações de evidência: não importei os
inputs atuais nem históricos do checkout para os scanners da cópia.

`commands-manifest.json` guarda argv, cwd, ambiente relevante, exits e as saídas
completas e separadas de cada comando atual. Também conserva as saídas completas
do gate integral anterior e sua identidade de snapshot: **261 testes, exit 1,
uma falha e um skip, antes da remoção redundante**. Esse gate não foi repetido
nem é apresentado como execução do teste atual. O check-ox atual confirma que
as ausências de links continuam discriminantes. Não houve acesso ao kit vedado,
Git do original, downloads, scanners reais ou verificação completa.

`preservation-manifest.json` substitui, como proposta de retenção compacta, a
necessidade de versionar cópias integrais dos três documentos preliminares. Ele
contém caminhos e SHA-256 integrais dos três snapshots, seletores/função regex,
faixas de bytes e SHA-256 de baseline/atual para cada um dos 23 blocos, todos
iguais. Esses são hashes diagnósticos, não hashes de critérios ou de evidência
preenchidos no registro.

Limite de retenção: os snapshots integrais continuam somente em `/tmp`, na
custódia da sessão. O manifesto permite recalcular os mesmos blocos atuais;
recalcular a extração histórica exige os snapshots. Quando essa custódia
temporária não existir mais, o manifesto sozinho não reconstrói os bytes
históricos. Não apaguei nem movi artefatos anteriores. O orquestrador conduz a
retenção autorizada e calcula os hashes finais com `sddtask.py`.

Quatro arquivos bastam para este retorno compacto: `report.md`, `scenarios.md`,
`commands-manifest.json` e `preservation-manifest.json`, todos neste diretório.
Podem ser copiados ao registro sem incluir runners extras. O runner de sessão
fica em `/tmp/ox-fluxo-reobservar.py`; suas duas tentativas preliminares falharam
antes dos checks por literal bytes/UTF-8 no runner e por detectar a spec alterada.
Corrigi apenas o runner e sincronizei a spec permitida antes da execução válida.

Skills efetivamente lidas no contexto continuam `software-testing`,
`technical-documentation`, `engineering-productivity` e `command-monitor`
externa do host, conforme identificação completa no parecer anterior.

A task deve ser encerrada incompleta enquanto a observação da IDE, o corte
condicionado e o gate de fechamento permanecerem sem evidência suficiente.
