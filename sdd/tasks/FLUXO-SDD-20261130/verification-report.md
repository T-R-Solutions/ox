# Parecer independente — FLUXO-SDD-20261130

Observação em 2026-11-30, contexto independente do implementador. Não editei
implementação, task, spec, project, critérios ou entradas do gate. Todo arquivo
produzido por mim está em `/tmp`. Não acessei nem enumerei o kit vedado, suas
cópias, Git global, objetos, remotos ou históricos do checkout. Não executei
verificação completa, scanners reais, downloads ou operações Git do checkout.

O método examinou fontes reais, consumidores e invariantes antes de executar
checks. A seleção documental não mede produtividade ou consumo de tokens.

| AC | Método executado | Inputs e papel | Observado | Estado |
|---|---|---|---|---|
| AC-01 | Aplicação independente de seis cenários concretos, inspeção das regras e dos consumidores; testes de rotas, geração Local, parser e evidência; mutação isolada de risco alto para normal | material: `sdd/workflow.md`; oráculos: `scenarios.md`, `tools/governance/tests/test_instruction_routes.py`, `sdd/tools/tests/test_sddtask.py`, `sdd/tools/tests/test_validate.py`; configuração: `allowlist.json`, runners abaixo | Pergunta → Consulta/raiz; correção isolada reversível → Local/raiz; coordenação conhecida → Completa/normal; autorização → Completa/alta; risco novo a partir de Local ou normal → Completa/alta. O normal devolve a troca à raiz. Cem testes focados passaram; o mutante foi rejeitado com exit 1 esperado | APPROVED |
| AC-02 | Conferência do gate de descoberta e das observações disponíveis neste contexto | material: `sdd/workflow.md` e `sdd/specs/fluxo-sdd.md`; oráculo: critério de sessões novas CLI+IDE com marcadores e sem leitura manual; sem log de execução dos clientes neste contexto | Não recebi resultado observável da sondagem conduzida pela raiz. Catálogo desta sessão ou leitura de arquivo não substitui descoberta real. A raiz poderá incorporar retorno posterior | UNVERIFIED |
| AC-03 | Inspeção da fonte e dos consumidores vigentes, inventário do catálogo na cópia e confirmação do corte condicionado | material: `sdd/constitution.md`, `sdd/workflow.md`, `sdd/project.md`, `.codex/skills/*/SKILL.md`; oráculos: `tools/governance/scripts/check-ox.py`, `sdd/tools/validate.py`, testes de SkillMap e de registros | Fonte vigente e consumidores continuam `.codex/skills`; mapa atual é bijetivo na cópia. Não houve corte para `.agents/skills` nem ensaio de compatibilidade desse corte. Isso preserva o gate, mas não cumpre o esperado específico do AC-03 | UNVERIFIED |
| AC-04 | Inspeção da ordem, âncoras, guia e consumidores; comparação literal com baselines permitidas; check existente de links nos dois documentos alterados; validação focada original e gates obrigatórios na cópia artificial | material: `sdd/workflow.md`, `docs/development/replicar-governanca.md`, `sdd/project.md`, `sdd/specs/fluxo-sdd.md`; oráculos: `tools/governance/scripts/check-ox.py`, `tools/governance/scripts/governance_support.py`, `tools/governance/tests/test_instruction_routes.py`, baselines e logs identificados abaixo; configuração: `allowlist.json` e runners | Triagem aparece antes das rotas/etapas/detalhes; detalhes acessíveis; guia aponta para autoridades. Links alterados exit 0; 23 blocos preservados literalmente; validate da cópia exit 0. O gate run-tests da cópia saiu 1 por arquivos deliberadamente ausentes, e os gates globais do original não podem ser executados nesse escopo. O esperado de gates de governança exit 0 não foi observado integralmente | INCONCLUSIVE |

As ausências dos gates não demonstram defeito introduzido em T-01/T-04. Também
não autorizam declarar o gate aprovado. A task permanece incompleta: descoberta,
corte condicionado e verificação de fechamento ainda exigem evidência válida.

Comandos e resultados realmente observados:

| Execução | Resultado |
|---|---|
| `python3 /tmp/ox-fluxo-verificacao.py` | Runner exit 0; preservação PASS de 23 blocos; 101 testes exit 1 por uma falha global de links ausentes; links dos dois documentos exit 0; validate global da cópia exit 0, 1 task atual/12 specs |
| `python3 /tmp/ox-fluxo-detalhes.py` | Runner exit 0; 100 testes focados exit 0, com exclusão explícita apenas de `test_check_ox.RealRepositoryTests.test_real_repository_passes`; mutante roteando risco material/novo ao normal exit 1 esperado |
| `python3 /tmp/ox-fluxo-gates.py` → `python3 -B tools/governance/scripts/run-tests.py` na cópia | Runner de captura exit 0; comando de gate exit 1, 261 testes em 200,485 s, uma falha e um skip de scanners reais opt-in |
| `python3 /tmp/ox-fluxo-finalizar-ensaio.py` | Copiou somente `application/README.md` por autorização específica; check-ox e reexecução da única fixture global continuaram exit 1, por 10 links históricos e 2 links de patches vendor ausentes |
| `python3 sdd/tools/validate.py --root . --task FLUXO-SDD-20261130 --matrix` no original, após inspecionar a seção 8 vazia | Exit 0; matriz REQ-01/D-01/T-01/AC-01, REQ-02/D-02/T-02/AC-02, REQ-03/D-03/T-03/AC-03, REQ-04/D-04/T-04+T-05/AC-04 |

O primeiro bootstrap do runner teve exit 1 porque tentei ler um template que não
estava na baseline T-01. Corrigi somente o runner: a comparação de bytes do
template usa o snapshot permitido `/tmp/ox-t01-focused-so0wjpgs/sdd/templates/task.md`.
Não foi uma falha da implementação. O segundo bootstrap produziu os resultados
acima. Uma busca auxiliar por `scripts/lib/environment.sh` inexistente saiu 2;
as fontes reais do ambiente foram identificadas nos scripts existentes.

Inspecionei `validate.forbidden_terms` (tabela Proibido), `check-ox.skill_errors`
(seção exata Skills), leitura de âncoras, `sddtask.new_record` e geração Local,
regras de evidência e os perfis TOML. O deslocamento da Triagem não altera esses
consumidores; o delimitador do teste de Triagem aceita cabeçalhos `##` e `###`.
As regressões abrangem gerações Local/Completa e rejeições de evidência ausente,+obsoleta, redirecionada, hashes existentes e inputs não referenciados.

As comparações literais usam `/tmp/ox-t01-baseline-z731sq_i/sdd/workflow.md`,
`/tmp/ox-t04-baseline-1bw4el4a/docs/development/replicar-governanca.md` e o snapshot
de template T-01 citado. Preservaram etapas 1–9, identificação/revisões,
evidência/retomada, skills, delegação e papéis, template, passos 7/9/10 e trechos
de auditoria do guia. Comparações não têm acesso a conteúdo do kit.

A cópia `tree/` contém somente fontes das raízes autorizadas e a task atual,
sem Git original, históricos de tasks, artefatos históricos, caches ou symlinks
de origem. `allowlist.json` informa caminhos e tamanhos. Os testes criam suas
próprias fixtures temporárias, inclusive Git sintético e links de teste; isso
não importa Git do checkout nem aprova scanners. `OX_REAL_SECURITY=0` manteve
os testes reais opt-in desabilitados. Nenhuma entrada ou scanner foi modificado
para fingir ausência de falhas. Os gates dessa cópia não equivalem aos do original.

Skills efetivamente lidas: `.codex/skills/software-testing/SKILL.md`,
`.codex/skills/technical-documentation/SKILL.md`,
`.codex/skills/engineering-productivity/SKILL.md` e a skill externa do host
`command-monitor` em
`/home/rodrigo/.cache/JetBrains/IntelliJIdea2026.3/ai-agent-extensions/agents/air-views/0b3c948d23c4f07e53dea0043f9e2efd/codex/4304b47c0aadc29a/.agents/skills/command-monitor/SKILL.md`.
Esta última orientou `exec_command`/`write_stdin` com Full access off; não é
uma skill instalada no catálogo do Ox.

Podem ser copiados ao registro público: este parecer, `scenarios.md`,
`preservation.log`, `allowlist.json`, os arquivos `*.stdout.log`, `*.stderr.log`
e `*.command.json` desse diretório e os quatro runners de `/tmp` citados.
Também podem ser copiados os baselines/snapshot de fontes permitidas acima,
quando usados como oráculos literais, sem incorporar o restante de diretórios
temporários. Não é necessário copiar `tree/`. Nenhum desses artefatos contém
material vedado; o escritor do registro calcula os hashes com a ferramenta
canônica e repete a conferência após integrar os inputs.
