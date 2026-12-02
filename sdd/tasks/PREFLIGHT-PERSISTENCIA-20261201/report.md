# Preparação offline observada — 2026-12-01

T-01/T-02 entregam material rastreável para a revisão independente. **O pacote ainda
não está pronto para ensaios.** A resolução Linux offline passou, mas há lacunas
materiais de notices e de fixtures executáveis. Nenhum encoder, candidato, harness
de efeitos, build de produto ou ensaio foi implementado ou executado. Este relatório
não atribui aceite aos ACs, não fecha a task e não decide D5/D6.

## Material e integridade

`historical-inputs.json` identifica os 21 blobs exatos extraídos do commit permitido
`ea3cf0f`, incluindo protocolo, manifestos/lock, corpus, oráculos, revisão e ledgers.
Os bytes históricos são preservados sob `historical/`; seus caminhos antigos são
dados, nunca uma instrução de acesso. Nenhum programa histórico foi executado.

`raw-binding.json` vincula explicitamente os caminhos históricos aos novos arquivos
em `.local/build/persistence-experiment-preflight-20261201/raw/`. Os **83 binários,
126130608 bytes**, coincidem com comprimento e SHA-256 históricos: 82 payloads
aritméticos periódicos e a identidade de `/usr/bin/true` como `oracle.bin` (39184
bytes). O binário não foi executado. Não é o executável futuro que produzirá exit17,
timeout ou efeitos: essas linhas são história sintética independente de candidatos.

`references.json` registra checks próprios dos quatro corpus: unicidade de IDs por
tabela, referências de attempts/checks/observations/dispositions, payloads,
acknowledgements e SHA-256 canônico de payloads de operações. Essas verificações
estruturais não são roundtrips de banco, execução do Engine ou prova de aceitação.

`cases.json` preserva todos os campos de `expected-cases.json` e acrescenta dono,
fixtures/oráculos, barreiras, condição para cada corpus e lacunas para as **54
variantes** E01–E08. A contagem é 6/6/6/1/8/8/14/5. Os calendários comuns (3 warmups,
20 medições, 10 repetições de falhas e alternância dos candidatos) e contratos de
efeitos/acks foram preservados. Todos os casos estão NOT EXECUTED; a cobertura de
produto continua sem observação. Exclusões de M0 exigem justificativa por célula ou
fixture de operação vazia/malformada congelada; não há skip implícito.

B4 tem uma divergência textual histórica: a prosa permite ausência ou observação
inteira em B3/B4, enquanto o JSON concreto exige `[1]` em B4. O mapa adota a fronteira
concreta **retorno interno bem-sucedido do commit antes da resposta**, coerente com
`allowed_complete_observation_counts=[1]`; não enfraquece o JSON. O congelamento e
a revisão devem confirmar que os hooks de ambos candidatos realmente representam
essa fronteira. B3 continua admitindo `[0,1]`. O contador de confirmação observado
externamente ainda é zero em B4; resultado incerto não autoriza repetir efeito.

## Dependências Linux offline

`dependency-archives.json` confere os checksums de todas as crates disponíveis do
lock histórico. **264/272** arquivos `.crate` foram encontrados e conferidos: 263 no
cache Cargo do repositório e `winnow 1.0.5` no caminho adicional explicitamente
permitido. Faltam js-sys 0.3.107, web-sys 0.3.107, os cinco pacotes wasm-bindgen
0.2.130/wasm-bindgen-futures 0.4.80 e toml_edit 0.25.18+spec-1.1.0 (lista exata no
ledger). Não houve aquisição ou download.

O pacote isolado é o Cargo.toml/Cargo.lock histórico mais um `src/lib.rs` vazio,
sem encoders. Foram inspecionados os caminhos de configuração Cargo em todos os
ancestrais do diretório e no CARGO_HOME: todos ausentes. O ambiente passado é
explícito e não herda RUSTFLAGS, CC/CFLAGS, LIBSQLITE ou outros overrides; ver
`cargo-config-check.json` e `environment.json`. A coordenação ampliou expressamente
o escopo para extrações Cargo das dependências exatas no cache do repositório e
seus locks incidentais. Nenhum arquivo `.crate` foi alterado.

Os dois comandos Cargo retornaram **exit 0**:

```
cargo metadata --offline --locked --format-version 1 --filter-platform x86_64-unknown-linux-gnu
cargo metadata --offline --locked --format-version 1 --no-deps
```

CWD: `.local/build/persistence-experiment-preflight-20261201/`.
CARGO_HOME: `.cache/ox/cargo-home` absoluto; CARGO_TARGET_DIR: `target/` do próprio
pacote; CARGO_NET_OFFLINE=true. Manifesto e lock permaneceram idênticos aos blobs.
A saída integral tem 790175 bytes e está arquivada em `metadata-linux.json`,
vinculada por SHA-256 em `linux-resolved.json` e por comando/exit em
`cargo-commands.json`. A cópia original permanece no build em
`metadata-3.json`. O verificador corrigiu a classificação anterior dessa saída
como maior que 1 MiB. Os ledgers anteriores e a primeira captura completa dos
comandos foram preservados no build.

`linux-resolved.json` percorre **resolve.root → resolve.nodes[].dependencies** da
metadata filtrada, encontrando **159 pacotes registry alcançáveis** (160 com o root).
Todos têm archive/checksum e manifesto da fonte local conferidos. **Nenhuma das
oito ausências está nesse conjunto Linux.** Não se contou simplesmente a lista
global `packages`. `linux-closure.json` é a análise conservadora auxiliar por
manifests/target cfg; o conjunto coincide com o grafo Cargo observado. A cadeia
Android ndk/android-activity → num_enum → num_enum_derive → proc-macro-crate →
toml_edit não demonstra falta Linux.

Os 11 arquivos conhecidos de rusqlite/libsqlite3-sys, incluindo amalgamação C/H,
coincidem com o ledger histórico (`native-source-checks.json`). As declarações
SQLite 3.54.1 e source ID histórico são fonte, não biblioteca carregada. Features
efetivamente resolvidas por pacote estão no grafo atual. Flags reais do compilador,
bindings gerados, versão/source_id carregados, compile_options, PRAGMAs, extensão
desabilitada, busy=0 e backup bounded permanecem **não observados**. Não houve build:
os pré-requisitos de notices e de congelamento ainda falham, portanto compilar o
pacote vazio não eliminaria os impeditivos desta rodada.

## Notices e lacunas concretas

`license-checks.json` registra expressão declarada, textos disponíveis nos archives
exatos, suas identidades, correspondência histórica e `.cargo_vcs_info.json`.
Textos foram copiados dos arquivos `.crate` conferidos, sem extração irrestrita e
sem consultar cópias históricas não permitidas. Declaração e checksum não equivalem
a aprovação jurídica ou de compatibilidade.

O conjunto Linux real contém dez subcrates Iced sem notice próprio no pacote:
iced_core, iced_debug, iced_futures, iced_graphics, iced_program, iced_renderer e
iced_runtime 0.14.0; iced_tiny_skia 0.14.1; iced_widget 0.14.2; iced_winit 0.14.1.
Os sete primeiros compartilham exatamente o commit
`3997291f318a8bc06fa522f5579836fb3feb94df` com iced 0.14.0, cujo LICENSE está
disponível. O ledger oferece esse texto como **candidato de notice raiz com
proveniência**, ainda dependente de revisão explícita de aplicabilidade. Os três
restantes declaram commits distintos, respectivamente `0ecf606…`, `54abf81…` e
`38237dd…`: não se presumiu a licença raiz de outra revisão. A origem/aplicabilidade
dos notices desses três pacotes permanece uma lacuna material do alvo. Avisos
históricos de outros alvos estão discriminados por pertinência ao conjunto Linux,
sem transformá-los automaticamente em bloqueio Linux nem marcar a ausência como
aprovação. Não houve distribuição.

## Ambiente e retomada

Rust **1.99.1**, host/target x86_64-unknown-linux-gnu, Cargo e kernel/CPU/RAM foram
capturados por comandos reais em `environment.json`. `findmnt` confirmou XFS local,
montagem rw,nosuid,nodev,relatime,seclabel,inode64,logbufs=8,logbsize=32k,noquota,
com aproximadamente **948 GiB disponíveis**, muito acima do cap de execução de
4 GiB. Isso é fotografia atual, não quota imposta; reobservar espaço, ambiente e
ausência de concorrentes imediatamente antes dos ensaios. Nenhum job de benchmark
ou candidato foi iniciado nesta tarefa.

Retomada necessária antes dos ensaios:

- Revisar os notices raiz candidatos e obter material de origem aplicável às três
  revisões Iced divergentes dentro de escopo autorizado. Lacuna material impede
  declarar o pacote runnable congelado.
- Congelar executáveis independentes de efeitos/acks, receitas de casos por corpus,
  referências/estados atuais e hooks físicos de ambos candidatos, inclusive B4.
- Materializar os históricos e arquivos concretos de admissão no limite e +1;
  admission.json hoje contém aritmética, não teste executado. Quota física, limite
  lógico de 128 MiB e reserva after de 32 MiB são controles distintos.
- Rever as limitações do v0 header-only, v2 sentinel, M32 com 26 observações/seis
  dispositions e a mutação compartilhada de oracle.bin que afeta todos os checks.
- Após F0, congelamento e revisão prévia, implementar/observar lease de dois
  processos, migração/backup/restore, corrupção preservada, erros bounded e o mesmo
  shell gráfico X11/Wayland. Um heartbeat não aprova integração gráfica.
- ENOSPC real continua sem autorização de filesystem descartável limitado;
  injeção de erro só demonstra simulação. Não preencher o disco ou montar volumes.

## Reprodução e execução registrada

```
python3 sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/prepare.py
python3 sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/check.py
```

Ambos **exit 0** na execução final. `prepare.py` extrai somente blobs fixos, recompõe
raws e checa referências; arquivos existentes precisam coincidir, sem sobrescrita.
`check.py` é somente leitura, sem Git/Cargo/índices ou execução histórica, e reconfere
material, mapa e arquivos exatos de cache/fonte/notices. Sua passagem prova
integridade/prontidão dos itens examinados, não aprovação global do pacote.

`dependencies.py` realizou uma observação offline completa, **exit 0**;
`finish.py` resolveu a alcançabilidade real e vinculou a saída, **exit 0**. Reexecutar
`dependencies.py` é nova observação, sujeita à recusa de sobrescrever bytes de
ambiente/metadata diferentes; preservar o material observado antes de integrar um
sucessor. Não é necessário executá-lo no check de integridade corrente.

Tentativas/falhas preservadas nesta implementação: o primeiro check identificou
que a coluna de cobertura por corpus sobrescrevia a coluna histórica `corpora` de
roundtrip; foi separada em `corpus_coverage` e todos os campos originais foram
reconferidos (check exit 0). A primeira reprodução após essa correção recusou bytes
JSON equivalentes em ordem diferente, como previsto pelo guard de preservação;
normalizada a ordem ao gerador, prepare e check retornaram exit 0. O primeiro mapa
permanece no build como `cases-first-map.json`. Falhas não foram ocultadas como
aceite nem exigiram alteração de critérios.

Escrita limitada ao diretório desta task, ao build atribuído e à extração/locks do
CARGO_HOME expressamente autorizada pela coordenação. Git foi somente leitura de
blobs exatos e enumeração da árvore histórica permitida. Registro da task, spec,
project e aplicação não foram editados pelo implementador.
