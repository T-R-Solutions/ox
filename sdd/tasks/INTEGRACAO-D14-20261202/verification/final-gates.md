# Parecer independente complementar T-08 — AC-05

Parecer técnico **APPROVED para AC-05** no snapshot integrado observado. Este relatório sucede somente a pendência documental/de gates de `verification/review.md`; seus bytes não foram alterados. AC-01–04 conservam o parecer favorável anterior. Todas as vinte cláusulas obrigatórias têm evidência técnica adequada no envelope adotado e resultado favorável. O escritor ainda deve integrar este parecer na observação de AC-05 e concluir a seção 9; este relatório não afirma que esses atos posteriores já ocorreram.

## Método executado e material

Li a versão integrada da task, critérios atuais, observações e 79 inputs da seção 8. Confrontei `clause-successor.md`, `sdd/specs/f0-gate.md`, ADR de integração, trecho F0 de `sdd/project.md` e `docs/decisions/open-questions.md` com o contrato original das vinte cláusulas e com os resultados técnicos próprios já registrados em `review.md`. A spec conserva sem aprovação retroativa seus critérios documentais herdados AC-01/03/04. A sucessão histórica mantém falhas, experimentos e limites; os estados atuais usam o produto integrado.

Executei `verification/final_gates_replay.py` na raiz do checkout. Antes dos checks, o script verificou o escopo nominal de cada input, sem enumerar outras tasks/specs. Preservou os comandos literais, stdout/stderr e snapshots dos inputs reais em `verification/final-gates-execution.json`. Comparou os bytes antes/depois e recompôs a atualidade de todos os 79 inputs e cinco critérios. Nenhuma alteração ocorreu durante a observação. O script só escreve suas próprias saídas em `verification/`.

| Gate executado por mim | Configuração/escopo | Resultado e saída própria |
|---|---|---|
| `python3 -B sdd/tools/validate.py --root . --task INTEGRACAO-D14-20261202 --matrix` | Uma task; matriz REQ → D → T → AC, sem enumeração global de tasks/specs | Exit 0; `final-gate-matrix.stdout`: estrutura e coerência declarada passam |
| `validate.spec_errors(Path('sdd/specs/f0-gate.md'))` | Import local inspecionado, uma spec; processo retorna falha caso a lista não esteja vazia | Exit 0; `final-gate-spec.stdout`: lista de erros vazia |
| `python3 -B sdd/tools/sddtask.py evidence --root . --task INTEGRACAO-D14-20261202 --check --require-all` | Somente observações vigentes da task, leitura dos inputs explicitamente conferidos; sem `--write` | Exit 0; `final-gate-evidence.stdout`: 0 problemas em 84 verificações, próximo input I-80 |

Os três stderr próprios estão vazios. Os resultados do escritor em `gates/preclose-results.json` foram inspecionados como comparação; o parecer acima usa minha execução. Não houve Cargo, GUI, rede, instalação, Git, verificação completa ou alteração de critérios/implementação/registro.

## Revisão final das vinte cláusulas

O mapa integrado preserva condição, aplicabilidade e limites dos oráculos originais. Os métodos abaixo complementam a revisão técnica por cláusula de `review.md`; não usam hashes ou logs como substitutos de observação semântica.

| Cláusula | Material/oráculo e observação atual | Parecer |
|---|---|---|
| P01 | Fonte/toolchain/bridge/checks e cobertura identificados; renderer e controles próprios, jornadas atuais e matriz completa satisfazem o envelope Linux adotado | APPROVED |
| P02 | Decisões de risco explícitas, controles de efeitos negados observados e revisão Q10 atual; não se presume sandbox do SO | APPROVED |
| P03 | Host/Runtime reais, grants/framing/correlação/timeout/cancelamento e recolhimento observados no contrato local | APPROVED |
| P04 | Adiamento durável explícito, novo Engine sem aprovação e UI honesta; recentes de projetos permanecem separados do aceite/histórico de tarefa | APPROVED |
| P05 | Controles de cinco estados/stale, negativos/sucessores e cenários críticos observados; inputs material/oráculo/configuração integrados, 79 inputs e cinco critérios atuais, gates próprios passam | APPROVED |
| P06 | ADR/versionamento/manutenção/retorno, origem/notices e sucessão documental coerentes com o build testado; gates passam. Distribuição e reconciliação documental herdada não são reaceitas | APPROVED |
| P07 | Adiamentos e gatilhos permanecem explícitos; contratos locais exercitados, sem SDK geral ou promessa de ausência de redesign | APPROVED |
| Q01 | Toolchain/lock/perfis identificados; sete checks inspecionados exit 0. Warnings upstream e ignores explicados; gráficos recebem jornadas/matriz próprias | APPROVED |
| Q02 | 21 renderer e 27 controles executados por mim; testes workspace/tiny-skia inspecionados e jornadas recompostas preservam sucesso/rejeição/falha/cancelamento/recuperação | APPROVED |
| Q03 | Recompus 646/767 linhas alteradas e 3536/5232 próprias de produção, com convenções e lacunas nominais separadas; cenários críticos observados, sem alvo inventado de 80% total | APPROVED |
| Q04 | RGBA/metadados exatos, negativos D13, masks/guards/fallbacks e foco integral atuais; falhas e sucessores legítimos conservados | APPROVED |
| Q05 | Fontes/UI e parecer NAV publicado no recorte Claro, SVG exato e jornadas atuais: Explorer, estados, ações, render/toggle/saída e mensagens de aprovação/cancelamento observados | APPROVED |
| Q06 | Recorte visual publicado preservado, três escalas e doze células atuais; teclado/foco X11/Wayland, comparação integral PPM/PNG com zero diferenças. Sem claim de AT/WCAG integral | APPROVED |
| Q07 | Controle de concorrência/stale e filhos diretos, held/cancel/fechamento atuais observados; I/O cooperante e limite sobre descendentes arbitrários mantidos | APPROVED |
| Q08 | Backend/histórico próprios e matriz 12/12 recomposta: 240 medidas, 36 aquecimentos e 36 janelas, dentro dos quatro limites originais sem remover amostra válida | APPROVED |
| Q09 | Modelo de ameaça e controles adversariais atuais demonstram efeitos negados/preservação no contrato de API; não demonstram isolamento do SO | APPROVED |
| Q10 | Superset/units efetivas distinguidos, notices/procedência e 33 corpos/35 comparações revistos; exceção ttf-parser e rustybuzz opcional inativo delimitados ao snapshot de 2026-12-01 | APPROVED |
| Q11 | Contratos locais exercitam compatibilidade, autorização, correlação, cancelamento, admissão limitada, shutdown e cleanup, sem extrapolar a SDK público | APPROVED |
| Q12 | Engine/Controller/UI atuais e reinício/limites observados; histórico/aceite voláteis, atualização explícita e recentes separados comunicados honestamente | APPROVED |
| Q13 | Métodos/oráculos independentes, materiais atuais e vínculos reais compõem cada veredito; replays e recomposições próprios, gráficos sucessores e estes gates fecham a pendência da revisão técnica | APPROVED |

Não resta lacuna obrigatória operacional identificada para este lote. A correção do harness foi aceita somente pelo sucessor `gui/journeys_rebound`; o predecessor de cancelamento continua com vínculo inconclusivo. A matriz tem seu próprio wrapper snapshot, distinto do launcher interno. `review.md` conserva os métodos detalhados, tentativas próprias inicialmente falhas e correções dos parsers, sem renovar observações históricas.

## Limites e integração posterior

Exit 0 dos gates demonstra estrutura/coerência declarada e atualidade de bytes; o aceite técnico também depende da revisão semântica e dos oráculos executados/recompostos descritos. Permanecem os limites de Linux/fixtures confiáveis, sessão nested, retorno cliente/RSS amostrado/CPU na resolução do contador, ausência do archive-container original, cobertura sem perfis gráficos, recorte visual Claro e data/disposições do snapshot RustSec. Não há clearance de distribuição, prova de soundness ou auditoria externa do mantenedor.

No instante deste parecer, a task está aberta, AC-01–04 estão registrados APPROVED e AC-05 ainda UNVERIFIED aguardando esta observação complementar. A seção 9 ainda contém o texto provisório anterior e deve ser preenchida pelo escritor com os resultados atuais; não é evidência de nova pendência de execução gráfica. O escritor pode preservar a observação provisória, adicionar este relatório como novo input e registrar AC-05 APPROVED sem renovar os hashes anteriores. Depois de integrar o parecer e finalizar a seção 9, deve repetir os gates focados sobre esse sucessor administrativo. Alteração material dos inputs/contratos/oráculos exige reavaliação; este relatório não antecipa resultado de bytes futuros. A auditoria externa permanece posterior e sob custódia do mantenedor.
