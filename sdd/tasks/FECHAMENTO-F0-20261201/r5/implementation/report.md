# T29–32 — candidato experimental D12P

O candidato está compilado e congelado em `/tmp/ox-f0-r5-candidate-D12P/frozen`; `artifact.json` fornece os caminhos e hashes consumidos pelos wrappers nativos existentes. A qualificação local passou. O efeito sobre o frame e a resposta X11 depende das observações nativas da raiz; esta entrega não aprova AC-19–22.

## Mudança e identidade

Foram conferidos os hashes dos 389 inputs do manifesto D12 antes da cópia, novamente durante a cópia e depois de todas as verificações. Os 389 inputs do controle continuam iguais. No candidato, 388 inputs conservam bytes idênticos; somente `application/Cargo.toml` recebe:

```toml
[profile.dev.package.iced_tiny_skia]
opt-level = 3
```

O override anterior de tiny-skia continua 3. Não mudam algoritmo, lockfile, toolchain 1.99.1, features declaradas, fixtures, fonte/notice, instrumentos, limites ou perfil canônico. `profile.diff`, `source-copy.json`, `source-deltas.json`, `pre-build-inputs.json`, `post-build-bindings.json` e `final-bindings.json` identificam o delta e as precondições. Os notices e as fontes modificadas do renderer/tiny-skia são os bytes D12 já atribuídos em `D12-rebuild.json`; `rebuild.json` referencia essa proveniência por digest. Não há nova alegação de aquisição ou revisão de advisories.

A hipótese é que a composição executada no próprio iced_tiny_skia ainda sem otimização contribui ao frame pesado do D12. O contraste autorizado altera somente seu perfil de compilação; deve observar tanto o frame pesado quanto ação→pixel com os instrumentos originais. Dois frames por ação e o intervalo final de polling não são eliminados por declaração. A decomposição anterior mede intervalos wall-clock, não CPU exclusiva de cada estágio. O piloto de perfil na baseline histórica não resolve essa hipótese específica do D12.

## Build e perfil efetivo

`prepare.py` copia exclusivamente os 389 caminhos manifestados, com precondições de conteúdo e rejeição de links simbólicos; a nova raiz deve estar ausente. `run.py` usa Cargo locked/offline, o Cargo home já qualificado e target dedicado dentro da nova raiz. Não há limpeza nem importação manual de artefatos do target r4.

O congelamento segue a mesma sequência do D12: build dos bins, compilação do teste native-desktop, compilação do teste renderer e cópia dos outputs para um frozen novo com hashes antes/depois. O coletor baseline é reutilizado pelo caminho/hash já atribuído em D12-artifact.json. O app congelado tem SHA-256 `b8ac24902981f41a9eb3600e53fb5694b9c3404ac21f0fb8cd5f7abc3ba79183`.

`native-profile-effective.json` conserva os compiler-artifacts normais do renderer e do app da compilação nativa que precede o freeze: renderer opt-level 3, debug assertions e overflow checks ativos, `test=false`; app opt-level 0. A compilação nativa unifica `x11rb/xtest`, como o controle D12. O renderer-test separado também confirma opt-level 3 com `test=true`, por herança do override do dev no profile test. Assim, o replay de raster usa a otimização do candidato.

Um `cargo build --workspace --bins --message-format=json` posterior, já sem a unificação de dev-dependency `xtest`, restaurou o output ordinary dev no target mutável. Seu hash difere do frozen, que permanece intacto. `dev-profile-effective.json` registra esse controle adicional de perfil; não substitui a atribuição do frozen pela compilação nativa. A divergência foi detectada por uma asserção auxiliar, investigada comparando os compiler-artifacts, registrada e comunicada antes das medidas. Nenhum frozen foi substituído. A fonte dos 389 inputs continuou igual em todos os passos.

## Verificação local executada

Todos os comandos abaixo tiveram exit 0, com comando, cwd, ambiente, duração e exit nos JSONs correspondentes e saída bruta nos logs:

| Comando | Evidência |
|---|---|
| `python3 prepare.py` | source-copy/source-deltas/pre-build-inputs |
| `cargo build --workspace --bins --locked --offline` | build.json/log |
| `cargo test -p ox-app --test desktop --locked --offline --no-run --message-format=json` | native-compile.json/log |
| `cargo test -p iced_tiny_skia --lib --locked --offline --no-run --message-format=json` | renderer-compile.json/log |
| Frozen renderer `f0_ --nocapture --test-threads=1` | renderer-replay.json/log |
| `cargo fmt --all -- --check` | fmt.json/log |
| `cargo check --workspace --all-targets --locked --offline` | check.json/log |
| `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | clippy.json/log |
| `cargo test --workspace --locked --offline` | test.json/log |
| `cargo build --workspace --bins --locked --offline --message-format=json` | dev-profile.json/log |
| `cargo metadata --format-version 1 --filter-platform x86_64-unknown-linux-gnu --locked --offline` | metadata.json/log |
| `python3 finalize.py` | final-bindings/graph/backend-impact/rebuild |

O replay executou 13 testes sem falhas/ignorados. Os vinte buffers RGBA nas quatro escalas coincidiram byte a byte com D12. Os buffers full/previous/flattened também coincidiram com os controles D2 arquivados. Os dezesseis casos de metadados mantiveram grupos não vazios e zero pixels diferentes. Foram conservados os oráculos de 133 máscaras, 7.680 casos da pipeline (7.488 com poda efetiva antes dos clears), 48 casos de alfa/quad D2, topologia real/ordens/AA e limites 32/33 com fallback. O teste de NaN captura panics esperados; o bruto permanece disponível. Os checks Cargo não executam jornadas GUI ignoradas; as jornadas e o retorno de foco são de responsabilidade da raiz.

## Grafo e impacto

`graph.json` foi recomposto do metadata atual: 213 pacotes Linux com versões, features, dependências, tipos/targets das arestas e licenças iguais a D12, normalizados somente os caminhos nominais. `backend-impact.json` aplica a allowlist herdada de 129 inputs: 128 são idênticos e o único delta é Cargo.toml. Os seis fixtures congelados são byte a byte iguais aos fixtures D12. Os dois exemplos de medição preservam fontes, e a alcançabilidade do history preserva o grafo anterior. Isso sustenta reter o corpus anterior dentro dos limites herdados; não constitui nova medição de backend/history nem prova ausência de todo efeito de linker.

## Escopo e limites

O implementador escreveu somente `r5/implementation/` e a nova cópia nominal; leu as autoridades/skills atribuídas, a task nominal, artefatos nominais pertinentes em r4/optimization/equivalence/verification e os 389 inputs D12/frozen declarados. Cargo consumiu somente o grafo offline qualificado. Não houve Git, download, persistência, GUI, promoção, alteração de critério, alteração canônica, execução global ou acesso/enumeração de material vedado pela POL-11.

A raiz liberou CPU antes do Cargo e recebeu a liberação novamente após checks/metadata; nenhuma compilação foi executada durante a janela GUI posterior. `artifact.json` foi enviado assim que congelado e não foi alterado. Os buffers e binários grandes permanecem nos caminhos nominais externos; os manifests/logs locais permitem vinculá-los. Não se alega rebuild independente idêntico em bytes. AC-19/21 exigem contraste e matriz nativa; AC-20 exige também jornadas/foco atuais; AC-22 exige verificação independente e integração pela coordenação. O experimento não promove a configuração ao produto nem fecha F0.
