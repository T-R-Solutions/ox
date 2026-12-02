# Lote backend F0 — execução de 2026-12-01

Implementador: T-02 e parcela backend/histórico/cobertura de T-04/T-05. Resultados observados, sujeitos ao verificador independente; este relatório não fecha F0.

## Inputs e alteração

- Ambiente observado: Linux x86_64, kernel 7.3.5-2-default, glibc 2.44, AMD Ryzen 9 7900X; Rust 1.99.1 / LLVM 23.1.1, Cargo pinado, edition 2024 / MSRV declarado 1.99. Dev: debug=0, tiny-skia opt-level=3. `environment.json`, `toolchain.log` e `cargo-version.log` preservam detalhes.
- `sources-before.json` captura hashes antes da edição; `sources-summary.json` captura fontes finais com recusa explícita de symlinks. Somente `application/crates/ox-ui/examples/f0_measure.rs` difere. Manifest, lockfile, contratos, produto e limites não foram editados.
- Baseline textual em `f0_measure.before.rs`, diff inicial vazio em `f0_measure.before.diff`; diff final em `f0_measure.after.diff`. Binários medidos/instrumentados têm hashes em `backend-summary.json`.
- O harness original foi compilado e executado em corpus novo `/tmp/ox-f0-before-20261201`: exit **101**, assert `.contains("Success")` falha (`f0-before.log`). O controlador retorna português. A segunda expectativa antiga `APPROVED` também divergia do contrato atual.
- Correção do instrumento: verifica sucesso observado em português, estado ainda não verificado antes do oráculo, aprovação semântica, identidade do critério/artefato e bytes `result=42`; exige transição Cancelling e terminal Cancelled com filho ausente em `/proc`. As inspeções de identidade/bytes ficam fora dos intervalos cronometrados. Nenhuma API do controlador foi alterada.

## Comandos e resultados

Todos os comandos Cargo usam cwd `application`, `CARGO_HOME=/home/rodrigo/Projetos/ox/.cache/ox/cargo-home`, lockfile e modo offline nas operações de resolução. Runner reproduzível: `python3 sdd/tasks/FECHAMENTO-F0-20261201/runner_backend.py <init|checks|measure|coverage|summarize>` da raiz; os nomes de outputs/corpora são exclusivos e uma repetição deve preservar os anteriores usando novos nomes.

| Comando | Exit | Saída bruta |
|---|---:|---|
| `cargo build --workspace --bins --locked --offline` | 0 | `build-bins.log` |
| `cargo fmt --all -- --check` | 0 | `fmt.log` |
| `cargo check --workspace --all-targets --locked --offline` | 0 | `check.log` |
| `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | 0 | `clippy.log` |
| `cargo test --workspace --locked --offline` | 0 | `test.log` |
| Build dos exemplos `f0_measure` e `history_measure`, locked/offline | 0 | `build-examples.log` |
| `f0_measure` atual com binários reais, `/usr/bin/time -v` | 0 | `backend-measure.log`, `backend-time.log` |
| `history_measure`, três corpora novos, `/usr/bin/time -v` | 0, 0, 0 | `history-{0,1,2}.log`, `history-{0,1,2}-time.log` |
| `cargo llvm-cov --workspace --all-targets --locked --offline --no-report` | 0 | `coverage-tests-retry.log` |
| `cargo llvm-cov run --locked --offline --no-report -p ox-ui --example f0_measure -- <bins instrumentados> <corpus novo>` | 0 | `coverage-harness.log` |
| Export JSON/LCOV por Cargo e LLVM local | 0 | `coverage*.json`, `coverage*.lcov`, logs e metadados de comandos |

Falhas intermediárias preservadas: fmt inicial exit 1 por formatação do diff, corrigido por rustfmt somente no arquivo atribuído (`fmt-initial.log`); primeira CLI de cobertura exit 1 porque `--no-clean` e `--no-report` são incompatíveis (`coverage-tests.log`), corrigida antes do build. A primeira montagem do resumo encontrou `StopIteration`: o JSON padrão exclui exemplos. A exportação direta do LLVM, limitada ao exemplo, resolveu a lacuna; o relatório padrão foi preservado.

## Medidas sem instrumentação de cobertura

`corpus.json` identifica os corpora novos. Backend: três warmups, vinte amostras, máximo de cada coluna, sem descarte de amostras medidas:

| Métrica | Máximo observado | Limite adotado |
|---|---:|---:|
| Execução Controller | 10,231699 ms | 50 ms |
| Verificação Controller | 2,827535 ms | 50 ms |
| Cancelamento Runtime até saída observada | 0,081650 ms | 100 ms |
| Cancelamento oráculo até saída observada | 2,063913 ms | 100 ms |
| Pico RSS do harness, GNU time | 5996 KiB (5,8555 MiB) | 32 MiB |
| Pico RSS histórico, três execuções | 34672 / 33708 / 33328 KiB (máx. 33,8594 MiB) | 256 MiB |

Histórico: duas entradas regulares de 15 MiB de zeros por corpus, como o instrumento existente; duas observações retidas e recusa prévia à próxima execução pelo orçamento de 128 MiB, sem evicção. O conteúdo anterior registrado em cada execução soma 63869984 bytes. Não representa conteúdo arbitrário nem um novo ensaio com bytes distintos. Não foi feito cache drop. GNU time mede high-water de RSS por processo/reportado por wait, não soma simultânea de toda uma árvore. Identidade, bytes e processos recolhidos são assertados pelo harness. As medidas instrumentadas de cobertura não entram nesta tabela.

## Controles efetivamente exercitados

`test.log` registra, entre outros, quatro testes Runtime, cinco Host, quatorze Engine e quatro Controller:

- Host negocia e correlaciona chamadas reais; incompatibilidade major, grant ausente e capacidade não anunciada são recusados. O plugin de negação termina com código 21 caso receba CALL, permitindo ao teste detectar efeito proibido além da mensagem de erro. Framing inválido/grande, correlação errada, crash, timeout e cancelamento falham sem continuar admissão.
- Runtime observa filho terminal antes de recuperação, recusa eventos de geração/ordem inválidas e mantém sentinela. O harness reforça a identidade terminal de cancelamento e a ausência do PID.
- Engine preserva rejeição/histórico e invalida por conteúdo; cancelamento antes do launch não cria marcador, cancelamento depois do barrier recolhe o oráculo sem aprovação. `history_payload_budget_refuses_before_effect_and_preserves_old_records` verifica orçamento, duas observações antigas/rejeição e ausência do marcador de efeito proibido. Limite de contagem e reinício sem aceite também são testados. FIFO não permite aprovação.
- Controller verifica identidade/resultado, invalidação, recusa por evidência ausente/FIFO, cancelamento/timeout e preservação do arquivo preexistente. Workspace inacessível é recusado antes de iniciar tentativa.

São controles locais mediados pelo host, em fixtures confiáveis; não demonstram sandbox, contenção de descendentes, processos hostis, autenticação entre usuários locais, deadline universal de filesystem, persistência do histórico ou agentes remotos. Aceite de risco continua pertencendo ao mantenedor.

## Cobertura e lacunas

Cobertura real de produção: **5318/7156 linhas (74,3153%)**, **440/620 funções (70,9677%)**, **8380/11236 regiões (74,5817%)**. JSON bruto de 638433 bytes em `coverage.json`; LCOV em `coverage.lcov`. Fontes e ferramentas correspondem aos hashes atuais. Não há medição branch/MC-DC; campos zero não significam 100%.

O exportador Cargo exclui `examples`, `tests`, dependências/toolchain e target por padrão (comando real em `coverage-verbose.log`). Para o único arquivo alterado, exportação direta do mesmo profile e do executável instrumentado, limitada a `f0_measure.rs`: **115/115 linhas e 213/213 regiões**; **35/35 linhas adicionadas executáveis** cobertas, 10 adicionadas sem mapeamento executável. `backend-summary.json` lista essas linhas e as métricas completas. Cobertura não prova adequação dos asserts nem satisfação de todas as cláusulas.

Todos os seis testes de desktop de `ox-app/tests/desktop.rs` ficaram **ignorados**, com seus motivos em ambos os logs de testes; nenhuma jornada GUI foi executada neste lote. O helper `subprocess_store_child` permanece ignorado na seleção principal, mas os testes pais o executam em subprocessos com caminhos isolados; há saídas dessas execuções no log. O teste de FIFO também se reexecuta em subprocesso controlado. Subprocessos normais herdam a configuração LLVM; filhos terminados por kill podem não gravar perfil, portanto não se presume cobertura interna desses filhos. A cobertura do supervisor pai é distinta dessa limitação. Binários externos, compositor e apresentação gráfica não entram no denominador.

## Skills lidas pelo implementador

`rust` (incluindo concurrency-and-safety), `software-testing`, `performance-engineering` (measurement-and-diagnosis e memory-and-work), `agent-runtime-engineering`, `plugin-protocol-engineering`, `application-security`. Aplicadas à correção do harness, seleção/interpretação das provas existentes, orçamento de desempenho e limites de autorização/supervisão. Não houve delegação, Git mutation, download nem execução GUI.
