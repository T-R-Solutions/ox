# Revisão transitiva textual atual — T-08

Revisão do implementador em 2026-12-01. O cruzamento cobriu todos os 213 pacotes
do inventário Linux, incluindo 16 próprios. Resultou em um aviso aplicável de
falta de manutenção, `ttf-parser 0.25.1`, já objeto de exceção F0 expressa. Não
houve atualização de dependência, scanner sem base, aquisição de pacote ou
aceitação nova de risco. A lacuna documental de origem do renderer continua
descrita em `../origin/report.md` e impede concluir Q10 como um todo.

## Base e completude

Fonte oficial: [RustSec advisory-db no commit observado](https://github.com/rustsec/advisory-db/tree/8b46c1ad6c00f8bf237b4b12a64652364eb3b2e8),
`8b46c1ad6c00f8bf237b4b12a64652364eb3b2e8`, commit datado
`2026-12-01T17:08:24Z`. O horário de cada consulta está em `acquisition.json`.
A árvore GitHub completa contém 2667 entradas, `truncated=false`, e 1574
arquivos de advisories no namespace `crates/`. A seleção local por nome exato
dos pacotes obteve 31 arquivos. Nenhum lockfile, nome privado, grafo ou conteúdo
do projeto foi enviado à rede: a seleção é local após obter a árvore pública;
as URLs seguintes identificam somente advisories públicos já presentes nela.

`sources/head.json` identifica o commit; `sources/tree.json` comprova a
enumeração pública completa; `selection.json` contém a seleção. As 31 respostas
integrais estão em `sources/crates/<nome>/<RUSTSEC>.md`, com URL imutável por
commit, HTTP 200, bytes e SHA-256 em `acquisition.json`. `review.py` revalida esses
hashes e o SHA-1 de cada objeto Git blob contra a árvore, analisa o TOML sem
executá-lo e recompõe a seleção para detectar omissões. Cada corpo e artefato
versionável tem menos de 1 MiB. A árvore retrata o momento consultado; a base
pode receber novos advisories posteriormente.

## Grafo e alcance

`package-review.json` contém uma linha por cada um dos 213 pares nome/versão,
fonte, features e todos os advisories desse nome com `patched`, `unaffected`,
`withdrawn`, `informational` e escopo `affected` preservados. São 197 terceiros,
incluindo duas dependências vendorizadas; os 16 próprios também foram cruzados.
Não se descartou aviso informativo ou pacote sem features. Há 33 comparações
pacote/advisory porque nomes com múltiplas versões geram múltiplas comparações.

O inventário `dependencies.json` foi produzido por `cargo metadata --locked
--offline --format-version 1 --filter-platform x86_64-unknown-linux-gnu`, com
exit 0 e identidade da saída original registrada nele. Este relatório **não
reexecutou Cargo metadata**. Releu os 213 manifests exatos e conferiu que todos
os pares nome/versão estão no Cargo.lock atual. `config-binding.json` comprova
que lock, manifesto raiz, toolchain e 16 manifests próprios coincidem com a
baseline `exec/sources-final.json`. `manifest-review.json` registra os hashes,
seções normal/dev/build/target, tabelas de features e features observadas no
inventário. Isso vincula a revisão aos inputs preservados; não recompõe o
resolvedor nem verifica todo ambiente/configuração externa de Cargo.

A política de cobertura é conservadora: revisar os 213 pacotes do inventário,
incluindo pacotes opcionais/inativos nele presentes, build scripts, proc macros
e dev dependencies; não inferir que todos entram no executável. `ox-app` tem
`x11rb` como dev dependency. Os manifests incluem os condicionais Linux e os
build dependencies das dependências. O Cargo.lock tem 320 pacotes; os 107 pares
que não estão no inventário Linux não foram avaliados como outra plataforma.
A cobertura não amplia suporte para Windows/macOS/Android/Wasm. Um candidato
futuro não foi revisado: mudança em lock, patch, manifest, features ou target
exige novo grafo e nova correspondência antes das medições finais.

## Comparador e resultados

O comparador usa componentes numéricos SemVer, conjunção por vírgula e união de
entradas nos arrays `patched`/`unaffected`. Interpreta `>=`, `>`, `<=`, `<`, `=`,
caret e requisito padrão, com três componentes completos; contempla precedência
e admissão de prereleases e ignora build metadata na precedência. Esse é o
subconjunto necessário aos 31 TOMLs obtidos. Gramática não suportada falha
explicitamente; não é tratada como ausência de afetação. `withdrawn` tem estado
próprio e precede correspondência. Não houve advisory retirado entre os 31.
Oráculo de requisitos: [Cargo Book](https://doc.rust-lang.org/cargo/reference/specifying-dependencies.html).

`test_review.py` passou em 11 casos agrupados: fronteiras antes/exatamente/após
correção, desigualdade inclusiva/exclusiva, comparação numérica (`0.18` vs
`0.9`), conjunção, união, caret em major zero, igualdade, prereleases e metadata,
gramática inválida/ausente, retirada e aviso sem versão corrigida. Não é uma
implementação geral substituta de cargo-audit. O método é reprodutível sobre os
TOMLs arquivados e não prova ausência de vulnerabilidades desconhecidas.

| Resultado | Comparações |
|---|---:|
| Versão no intervalo corrigido | 30 |
| Versão explicitamente não afetada | 2 |
| Versão afetada por aviso informativo unmaintained | 1 |

Pontos de fronteira relevantes: `arrayref 0.3.9` está explicitamente não afetado
por RUSTSEC-2026-0260 (aviso de pacote malicioso); `bytes 1.12.1` atende
RUSTSEC-2026-0007; `lru 0.18.5` atende os três avisos de lru, inclusive
RUSTSEC-2026-0253; `quick-xml 0.41.0` atende exatamente o mínimo de
RUSTSEC-2026-0194/0195; `memmap2 0.9.12` atende RUSTSEC-2026-0186;
`rustix 1.1.6` atende RUSTSEC-2026-0486 e `rustix 0.38.44` está explicitamente
não afetado por esse aviso. As justificativas são intervalos dos TOMLs
preservados, sem depender de inferência de funções não alcançadas.

## Exceção existente: ttf-parser

[RUSTSEC-2026-0192](https://rustsec.org/advisories/RUSTSEC-2026-0192.html) continua
`informational=unmaintained`, sem patched e sem retirada no snapshot. A versão
0.25.1 permanece alcançável na cadeia conservadora de texto
`ox-app → ox-ui → iced → iced_renderer → iced_graphics → cosmic-text → fontdb
→ ttf-parser`; há também caminho por `iced_tiny_skia → cosmic-text`.
As features incluem parsing de layouts, fontes variáveis e alocação gvar.

O ADR `docs/decisions/f0-boundary-20261102.md`, seção Subsequent explicit
dispositions, contém exceção já adotada pelo mantenedor: preservar lock no F0,
responsável mantenedor, expirar ao entrar distribuição ou fontes não confiáveis
e revisar na próxima revisão mensal. Revisão mensal obrigatória não é expiração
automática mensal. Esta revisão reobservou a classificação, versão e ausência de
correção em 2026-12-01. O pedido atual conserva fixtures locais controladas e
exclui distribuição/ampliação de escopo; não foi identificada mudança autorizada
que dispare aqueles gatilhos. Não se cria nova exceção nem se presume permissão
para arquivos de fonte arbitrários. O verificador julga o vínculo com o corpus;
fora desse envelope a disposição precisa ser renovada antes de uso. Revisitar na
próxima revisão mensal e imediatamente se mudar escopo ou surgir advisory novo.

## Fronteiras nativas, unsafe e licenças

`boundary-chains.json` registra as 19 entradas nativas previamente nomeadas,
features, versões e cadeias a partir de ox-app. As cadeias são a união
conservadora de arestas do lock restrita aos 213 pacotes, sem informação de kind
ou ativação de opcionais; as tabelas dos manifests permitem confrontar a
ativação. Não são tracing dinâmico ou prova de execução de cada chamada.

- Janela e entrada: `iced → iced_winit → winit`, com features X11/Wayland,
  chega a `x11-dl`, `xkbcommon-dl`, wayland-backend/sys e interfaces de OS.
  No corpus F0, servidores/compositores próprios e input local controlam a
  contraparte. `ox-app → x11rb` também é instrumentação dev; não se confunde
  esse caminho com capacidade de produto instalada por plugin.
- Apresentação: `iced_renderer → iced_tiny_skia → softbuffer` ativa X11,
  Wayland e dlopen; buffers e conexão com compositor atravessam componentes
  nativos. `tiny-skia` tem SIMD e rasteriza pixels. As medições não demonstram
  sandbox dessas dependências ou de plugins arbitrários.
- Memória/OS: memmap2, rustix (duas versões) e libc transitam chamadas de
  sistema, mapeamentos e apresentação. Os intervalos publicados estão
  corrigidos/não afetados nos avisos atuais. Mapeamentos de fontes e buffers
  continuam exigindo inputs estáveis e lifecycle correto; não foram auditadas
  todas as implementações unsafe nem feitas contagens geiger nesta rodada.
- Texto: cosmic-text/fontdb/ttf-parser atravessam descoberta/carregamento de
  fontes, memmap e parser; o aviso de manutenção tem a disposição acima.
  Fixtures locais controladas reduzem exposição no envelope aceito, sem provar
  segurança de fontes maliciosas ou de bibliotecas/fontes do sistema em geral.

`links` vazio e ELF NEEDED previamente observado em
`client/frozen-native-dynamic.log` não enumeram dlopen nem provam ausência de
unsafe/FFI. A proibição de unsafe próprio pertence à política de produto;
esta revisão não a estende automaticamente a terceiros e não executou uma
auditoria de código de segurança dessas bibliotecas.

`license-recheck.json` recompôs hashes dos 348 registros de arquivos de licença
(incluindo compartilhamentos), dos 199 pacotes com texto local entre os 213.
Os 14 sem texto nessa coleta permanecem relacionados; o relatório anterior
`license-source-recheck/report.md` e o preflight fundamentam os notices ou
declarações complementares de 13 deles. A lacuna restante é
iced_tiny_skia 0.14.1. Expressões incluem GPL-3.0-only próprio, MIT, Apache-2.0,
BSD, Zlib, CC0 e exceções; não se transforma declaração em conclusão jurídica
de compatibilidade de distribuição. Distribuição está fora do envelope desta
revisão. Nenhuma nova dependência/licença foi adotada.

## Reprodução, estados e limites

Comandos executados, todos exit 0:

```text
python3 sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/acquire.py --fetch
python3 -B sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/test_review.py
python3 -B sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/review.py
python3 -B sdd/tasks/FECHAMENTO-F0-20261201/r2/origin/review.py
```

`acquire.py --fetch` coleta de novo e pode mudar o snapshot; para reproduzir a
observação congelada use somente os três comandos offline. Os scripts foram
escritos e tiveram alcance revisado antes de executar. Não chamam Cargo, Git,
cargo-audit ou material POL-11. Fontes/caches locais foram acessados somente nos
paths exatos previamente declarados, com recusa de componentes symlink. Os
arquivos de resultado não aprovam por si os critérios.

Observado para AC-07: cobertura integral do inventário Linux preservado contra
base oficial atual, avisos dispostos por intervalos e exceção já adotada;
limites de resolução/candidato/código unsafe explícitos. A revisão de advisories
foi executada; a elegibilidade completa Q10/AC-07 permanece **INCONCLUSIVE**
enquanto a lacuna de origem/notice obrigatória não tiver disposição suficiente.
Não há achado novo de vulnerabilidade exigindo aceitação de risco nesta
correspondência. O mantenedor precisa resolver a fonte/notice descrita em T-07;
o executor não infere essa decisão. AC-06/07 e T-09–11 dependem do julgamento
independente e dos gates aplicáveis. Ausência de outro finding não prova
segurança, não amplia a exceção e não qualifica um candidato futuro.
