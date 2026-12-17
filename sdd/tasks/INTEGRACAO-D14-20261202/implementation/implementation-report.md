# Entrega do implementador — T01–04, T07 e T10

Os dois forks locais foram integrados ao produto atual, preservando navegação,
marca/SVG e os patches cryoglyph/png. A aplicação própria não recebeu alteração
de comportamento fora dos manifests atribuídos. Esta entrega relata execução;
o aceite dos ACs e o fechamento do F0 pertencem à coordenação e ao verificador.

`source-final-bindings.json` confirma os 380 inputs finais iguais aos do freeze
normal e todos os binários finais inalterados. `source-final-Cargo.toml.diff` e
`source-final-Cargo.lock.diff` mostram o delta contra as bases observadas. Os
dois pacotes são excluídos dos membros próprios e resolvidos por patches relativos
em application/vendor; o perfil dev mantém debug0, app opt0 e tiny-skia opt3,
acrescentando iced_tiny_skia opt3. Assertions e overflow permanecem habilitados.

O renderer reproduziu os cinco patches D12 e dois deltas D14 com hashes exatos,
sem fuzz. A restrição SVG D09 foi implementada depois do controle positivo:
resvg mantém raster-images e desabilita texto/system-fonts/memmap-fonts;
vector.rs usa Options::default sem fontdb. A fonte de Iced UI permanece separada.
O controle depende da fixture Inter retida, não de fontes do host. Os 12 casos
de logo × escala × filtro têm RGBA integral e metadados iguais antes/depois,
não vazios. O controle textual é positivo antes e transparente depois.
`raster-svg-control.json` e `raster-svg-after.json` retêm todos os envs usados;
as tentativas rejeitadas de seleção de features e a primeira dependência
inadequada de fontes do sistema foram preservadas.

O build normal final foi congelado antes de native/test. A variante instrumental
copia esses mesmos inputs e acrescenta somente timer iced_winit e geometria do
protocolo, com adições de fixtures de teste separadas. Os perfis e features dos
210 compiler-artifacts correspondentes são iguais; x11rb normal não contém xtest.
O coletor/nativo foi compilado depois dos freezes. O teste desktop aceita
OX_F0_BINARY para lançar o binário congelado. A variante normal não mede frames
diretamente: essa fronteira pertence ao timer da variante instrumental.

O contrato GUI está em `/tmp/oxd14-final-frozen/artifact.json`: app/test para
matriz e native_app/native_test para jornadas, com hashes e helpers irmãos.
O controle inicial permanece em `/tmp/oxd14-frozen/`, distinto do final D09.
Os manifests `final/build-*.json` ligam fontes, artefatos e configuração. Não foi
modificado o artifact.json final depois da entrega à raiz.

| Check focado | Exit e resultado |
|---|---|
| cargo fmt --all -- --check | 0 |
| cargo check --workspace --all-targets --locked --offline | 0 |
| cargo clippy --workspace --all-targets --locked --offline -- -D warnings | 0 |
| cargo test --workspace --locked --offline | 0; 105 passagens somadas nos blocos `test result`, incluindo helpers em subprocessos; 8 ignores nos blocos observados |
| cargo clippy -p ox-ui -p iced_tiny_skia --lib --locked --offline -- -D warnings | 0 |
| cargo test -p tiny-skia --lib --locked --offline | 0; 61 testes aprovados |
| exemplos f0_measure/history_measure | Build 0; congelados com os seis helpers |
| renderer atual | 21 testes aprovados: 19 retidos + 2 SVG |

Os oito ignores são sete jornadas desktop que exigem sessão dedicada e um helper
de subprocesso acionado pelo pai. Não contam como execução nativa. A relação
nominal está em `checks-observations.json`; as jornadas finais são executadas
pela raiz. Não há alegação de zero warnings global: oito warnings upstream do
tiny-skia referem-se ao import f32x2 e a sintaxe de lifetimes em arquivos sem delta
local; dependências têm cap-lints. Não foram alteradas fontes upstream por estilo
depois do freeze. A formatação do workspace não é apresentada como formatação de
todo o upstream vendor; os patches exatos e o novo teste foram compilados e o
renderer próprio foi alvo explícito de Clippy.

O replay corrente compara 20 RGBA com D12, 12 controles com D2 e 16 cenários de
metadados, todos exatos. `raster-current-replay.json` conserva resultados e
oráculos; `raster-final-test-artifact.json` entrega o tester não instrumental ao
verificador. O replay independente não é substituído por este relatório.

Os quatro testes runtime/host/engine/local_task, seis helpers e dois exemplos
estão congelados em `/tmp/oxd14-check-frozen/debug/`, com manifest em
`checks-frozen-tests-examples.json`. Três testes dependem de CARGO_BIN_EXE em paths
embutidos: os originais nominais permanecem preservados e vinculados por hash.
local_task encontra os helpers pela estrutura debug/deps do freeze. Isso é uma
dependência de reprodução explícita, não um pacote relocável autossuficiente.

Backend e histórico foram repetidos em janela exclusiva depois de parar Cargo,
cobertura e testes do verificador. As 20 amostras máximas foram execução
10,233313 ms, verificação 2,797646 ms, cancelamento runtime 0,073900 ms e
cancelamento de verificação 2,014704 ms. As três execuções do histórico mediram
28,242 / 32,387 / 27,878 ms com dois inputs de 15 MiB cada, recusando a próxima
admissão antes de lançar oracle e preservando observações. RSS máximo externo:
6712 KiB no backend e 34652 KiB no maior histórico. Comandos, CSVs, time-v e
hashes pré/pós estão em `backend-current-{binding,summary}.json` e logs separados.
São oráculos anteriores reexecutados, sem mudança de workload nem limites.

Q10 está detalhado em `dependencies-report.md`: 239 nós conservadores, 181
identidades compiladas, 33 advisories/35 comparações e textos aplicáveis retidos
para todos os pacotes. Rustybuzz é somente a alternativa GPU inativa em metadata;
ttf-parser mantém a exceção já vigente. Q03 está em `coverage-report.md`:
646/767 linhas alteradas elegíveis (84,2243%), com total próprio separado e
convenção histórica também recomposta. Nenhum percentual aprova sozinho um AC.

Reprodução usa a toolchain pinada, CARGO_HOME=/tmp/oxd14-cargo-home,
CARGO_TARGET_DIR nominal por fase, TMPDIR=/tmp/oxd14-build e jobs2. Os JSONs de
comando fornecem argv/cwd/exit e os scripts o ambiente completo de cada fase.
`oxd14-checks.py`, `oxd14-svg.py`, `oxd14-instrument.py`, `oxd14-final-build.py`,
`oxd14-coverage.py`, `oxd14-coverage-analyze.py` e `oxd14-backend.py` são insumos
retidos. Para nova execução, usar novos destinos nominais: não sobrescrever
observações existentes nem executar os runners históricos que escrevem nelas.

As falhas e limites estão em `attempts.json`. O único bruto maior que 1 MiB tem
retenção excepcional documentada em `retained-large-artifacts.json`. Não houve
rede, instalação, verificação completa, stage/commit, alteração de layout,
persistência, publicação nem acesso a escopos vedados nesta implementação.
Não há processo Cargo, de teste ou de medição do implementador em execução.


## Historical transcript relocation — 2026-12-04

The one-off source transcripts `oxd14-coverage-resume.py` and `oxd14-final-build.py` are preserved byte-for-byte as `.py.txt`. Their original paths in `delivery-manifest.json` denote the historical capture; that manifest and its recorded digests remain unchanged. These transcripts depended on discarded `/tmp` inputs and have no operational caller in the current scoped product/automation/docs contracts. They are retained for inspection, not execution. The relocation receipt is `sdd/tasks/VARREDURA-20261204/r2/security/opengrep-relocation.json`.
