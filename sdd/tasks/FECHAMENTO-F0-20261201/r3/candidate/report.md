# Ensaio A/B/C — implementação

T-14 (grafo), T-15, T-16, T-17 (instrumentos/offscreen) e T-19 foram executados sem alterar o produto canônico. A recomendação técnica deste implementador é **candidato C inapto no escopo observado**: a união conserva o repaint completo de C, mas a versão 0.14.0 perde a semântica de transformação/clip de A no corpus focal. Esta conclusão não substitui o parecer independente nem os resultados GUI operados pela raiz.

## Cópias e artefatos

Raiz descartável nominal: `/tmp/ox-f0-r3-candidate-0v4c_8ho`. `prepare.py`, `source-copy.json` e `location.json` delimitam os 194 arquivos de entrada exatos. Nenhum target/cache/Git foi copiado; links em qualquer componente foram recusados, com hashes antes, na cópia e depois. O target Cargo legado foi reutilizado com confirmação de escritor exclusivo; frozen legado e atual foram rechecados. Isso é separação por instruções, não proteção contra adversário concorrente no filesystem.

- A: `iced_tiny_skia 0.14.1`, cópia do registry já identificado.
- B: archive exato `0.14.0`, runtime sem correção.
- C: mesmo `0.14.0`, com união após `damage::group`; zero/uma região passam intactas. `runtime-compositor.diff` isola a alteração funcional. Nenhuma mudança de clear, ordem de layers/desenho/present, timer ou perfil.

`{A,B,C}-artifact.json` identifica aplicativo, fixtures, coletor e teste nativo por SHA-256. Todos os executáveis próprios ficam em `<raiz>/<variante>/frozen/`. O coletor frozen baseline foi reusado por identidade; mede o aplicativo explicitamente selecionado, com ROI grande. O teste nativo usa a fonte canônica atual com somente seleção de binário por `OX_F0_BINARY`, inclusive fixtures vizinhas do cenário de cancelamento; os diffs estão em `{A,B,C}-native.diff`. A raiz deve passar `native_env` do artefato.

O perfil é o baseline dev, `debug=0`, `tiny-skia opt-level=3`; não houve perfil otimizado adicional, timer breakdown ou ROI pequena. Instrumentação iced_winit de tempo total e geometria do app são idênticas nas três variantes. `canonical-binding.json` identifica todas as diferenças herdadas para o produto: manifest/lock para instrumentação, desktop do aplicativo para geometria e desktop de teste substituído pelo instrumento nativo atual.

O aviso MIT da revisão exata foi copiado integralmente para B/C, com `OX-NOTICE.md` explicando sua recuperação do commit upstream. `notice-binding.json` vincula os textos; origem/notice independentes vivem em `../origin/`. Esse texto foi acrescentado após o build congelado, sem alterar código, lock ou binário. Não atribui notice à baseline 0.14.1 nem autoriza adoção.

## Comandos e resultados

`build.py B C A` executou, por variante: `cargo update -p iced_tiny_skia --offline`, `cargo metadata --format-version 1 --filter-platform x86_64-unknown-linux-gnu --locked --offline`, `cargo build --workspace --bins --locked --offline` e compilação `cargo test -p ox-app --test desktop --locked --offline --no-run --message-format=json`: **todos exit 0**, toolchain pinado 1.99.1. Somente locks das cópias foram atualizados.

`checks.py B C A` executou `cargo check --workspace --all-targets --locked --offline`, `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` e `cargo test --workspace --locked --offline`: **todos exit 0**, com 106 testes passando e 7 testes gráficos ignorados por variante. Os testes gráficos são responsabilidade da raiz e esses ignores não são aceite nativo.

`cargo fmt --all -- --check` retornou **exit 1 nas três variantes**: o trecho OX_F0_WIDTH/HEIGHT herdado da instrumentação do piloto em `ox-ui/src/desktop.rs` está fora de formato. Os bytes do trecho são iguais em A/B/C e no manifesto legado. O formato dos arquivos alterados de instrumento nativo e offscreen foi conferido, exit 0. Não foi alterado o aplicativo congelado para corrigir esse detalhe textual. `cargo clippy -p iced_tiny_skia --lib --tests --locked --offline -- -D warnings` em C: exit 0.

Os arquivos `.json` de cada comando registram comando, cwd, ambiente Cargo, duração e exit; `.log` preserva stdout/stderr combinado. Nenhuma execução completa, publicação, stage ou commit ocorreu.

O import do parser RustSec gerou incidentalmente o bytecode nominal `r2/dependencies/__pycache__/review.cpython-313.pyc`. Após autorização nominal da coordenação, somente esse arquivo recém-gerado foi removido, conferindo arquivo regular, ausência de links, mtime e identidade; diretório e outros membros foram preservados. `bytecode-correction.json` registra o efeito e a correção. O fonte r2 conserva SHA-256 `248718fb179c556512509fc10935275b72131762ecdeabe196baa8abb5df60de`; o comparador agora proíbe escrita de bytecode. Nenhum acesso ao conteúdo vedado ocorreu.

## Geometria e pixels

`cargo test -p iced_tiny_skia --lib --locked --offline f0_union_damage_geometry -- --nocapture`: teste final **exit 0**. Cobre vazio, uma região, disjuntas, sobrepostas, clip fora/na borda, frações, viewport integral e não integral. A primeira tentativa falhou por expectativa errada do teste: `group` legitimamente junta as regiões do viewport pequeno pelo limiar de área. A correção foi restrita a `cfg(test)`, mantendo a expectativa exata do retângulo final e a cobertura de cada região.

O corpus `../equivalence/offscreen.rs` usa Renderer real, fonte de texto identificada, estado anterior→atual, objeto movido e removido em cantos disjuntos, conteúdo estático com alfa no gap, cache de primitivas/texto, recorte e transformação não identidade. Observa escalas 100/125/150/200%. Há dois grupos após `group` em todas as escalas. O caminho C chama o helper real por wrapper `cfg(test)`; não reimplementa a união como seu oráculo. O oráculo de damage é repaint completo do mesmo estado atual.

Resultados exatos, sem tolerância/máscara:

| Escala | A grouped vs full | B grouped vs full | C union vs full | B/C full vs transformação previamente aplicada |
|---|---:|---:|---:|---:|
| 100% | 0 px | 0 px | 0 px | 2542 px |
| 125% | 0 px | 108 px | 0 px | 5096 px |
| 150% | 0 px | 0 px | 0 px | 7207 px |
| 200% | 0 px | 0 px | 0 px | 13130 px |

B e C têm full repaint idêntico. O oráculo geométrico aplica a transformação afim ao caminho e aos bounds/clip/texto lógicos, depois usa grupo identidade e a escala do viewport. A coincide exatamente com esse oráculo em todas as escalas; B/C divergem. Isso discrimina a mudança de versão da união: `layer.rs` 0.14.0 transforma novamente bounds de cache; `lib.rs` transforma novamente clip e inverte a ordem de escala/transformação para primitivas/texto. O patch de união não corrige esses comportamentos herdados.

`../equivalence/result.json` recompõe RGBA, caixas delimitadoras e hashes. `recompose.py` exit 0 significa recomposição bem-sucedida, **não equivalência aprovada**; seu campo `C_satisfies_flattened_oracle` é falso. Os testes bound reais passam em A e C e retornam 101 em B por 108 pixels divergentes. O log C inicial também retornou 101 porque a primeira versão do teste exigia sucesso de grouped diagnóstico e union simultaneamente; a versão final seleciona a estratégia real explicitamente e preserva ambos os contadores.

As inclusões offscreen/wrappers e a correção de teste de geometria vieram depois do build frozen e são somente `cfg(test)`; o rustfmt dos wrappers também reformata a declaração preexistente de Surface em A/B. `runtime-bindings.json` reconstrói o fonte inicial de C pelo archive+patch e compara os 36 fontes de runtime: iguais por bytes ou, nessa formatação A/B, após rustfmt independente. `test-instrumentation.json` guarda identidades pós-build separadamente do patch congelado `union-compositor.diff`. `union-compositor-final.diff` é o estado final de testes. O fixture teve ainda uma tentativa de compilação falha ao acessar helper privado `into_transform`; o oráculo final usa matriz literal independente.

## Grafo e riscos

`../dependencies/compare.py` recompôs 213 pacotes Linux. Nome/versão/features/arestas/kinds/targets são iguais em A/B/C após normalizar exclusivamente a versão do tiny-skia e os caminhos. A conserva nomes/versões/features dos 213 pacotes da r2. Apenas tiny-skia muda 0.14.1→0.14.0; nenhum novo pacote foi obtido.

`lock-platform-differences.json` preserva outra mudança do lock: Cargo selecionou windows-sys 0.52.0 em vez de 0.61.2 para errno, rustix e winapi-util, igualmente em A/B/C. Os três manifests exatos mostram dependências sob `cfg(windows)`; winapi-util não é nó ativo Linux. Isso não é verificação de compatibilidade Windows.

Os 31 advisories da seleção RustSec congelada foram novamente vinculados aos blobs da árvore e aplicados aos 213 pacotes candidatos. Não apareceu nova condição afetada; permanece `ttf-parser 0.25.1` unmaintained sob disposição vigente da fundação. Não houve nova consulta remota nem alegação sobre advisories publicados após o snapshot. Textos e responsabilidades de adoção continuam separados do experimento.

## Backend, histórico e limites

`../backend-history/impact.json` registra análise de não impacto permitida por T-19: fontes de domínio, processos, verificação, armazenamento/histórico e exemplos são idênticas às canônicas e às três cópias; as seis fixtures compiladas têm o mesmo SHA-256 em A/B/C. A alteração fica no renderer, sem mudança de versões/features nos caminhos operacionais de backend/histórico. O corpus original é preservado sem alegar nova medição. Não se demonstrou identidade dos executáveis antigos f0_measure/history_measure; a conclusão é análise de impacto por fonte/grafo, com esse limite.

Jornadas nativas, teclado e a matriz quantitativa são executados pela raiz com os artefatos frozen. Os resultados GUI e o parecer independente devem ser integrados pelo escritor do registro. Não há aprovação deste implementador dos ACs. A regressão afim já impede recomendar C como equivalente, mesmo que as medições de tempo passem.
