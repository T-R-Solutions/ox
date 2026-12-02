# Diagnóstico X11 — preparação dos três segmentos

As falhas da matriz `gui/x11-run-9c3f9f74/x11-matrix` permanecem: 150%/900×700 teve uma resposta entre vinte acima de 120 ms (máximo 120,546069 ms); 200%/900×700 teve vinte entre vinte respostas e frames acima dos respectivos limites (máximos 179,151755/153,690749 ms). Os outros quatro casos passaram naquela observação. Estatísticas e hashes anteriores estão preservados em `x11-failure-statistics.json`.

A raiz executou o baseline sem timer nas mesmas duas células (`gui/x11-diagnostic-run-70294325/x11-diagnostic`): 150% máximo 119,509531 ms; 200% máximo 184,428615 ms, com vinte respostas acima do limite. Isso confirma a falha de resposta em 200% sem o timer; a passagem da nova amostra em 150% não apaga a falha anterior. Não estabelece ainda causa no compositor.

## Callbacks e identidades

`runner_x11.py::run_matrix(directory, x11_env, resolution)` conserva o modo oficial de seis células. O modo separado é:

```python
run_diagnostic_cells(directory, x11_env, resolution,
                     artifact_path=".../client/x11-segments-artifact.json",
                     measure=True)
```

Ele executa somente 150%/900×700 e 200%/900×700, cria `directory/x11-diagnostic` e não atribui aceite: `passed=null`. `measure=False` não produz medição de frame, registra `frames=null` e estado UNVERIFIED. O default de artifact é `x11-diagnostic-baseline-artifact.json`, com aplicativo congelado `596420a3…` e teste congelado `32783776…`. A ação, hover, ROI, vinte amostras, três warmups, RSS e CPU permanecem iguais às da matriz.

Artefato segmentado: `/tmp/ox-f0-segments-20261201-tj2vz8pq/frozen-segments/ox`, SHA-256 `a27bdfabf24d1b41fd61e087a644c17e0123a64c3e46c9f66d0d081b83a3d371`. Usa o mesmo teste `/tmp/ox-f0-client-20261201-nflmesyc/frozen-collector-327837/desktop`, hash `32783776a5ff81150daea0864bc08ea59b73dc3792eccface18cdb3e41863a7b`. Fixtures do aplicativo estão junto a cada binário congelado. Artefato completo em `x11-segments-artifact.json`; hashes das fontes, runner, manifestos e lock em `segments-final-bindings.json`.

## Fronteiras e logs

A cópia local `iced_tiny_skia-0.14.1` mede três intervalos quando `OX_F0_MEASURE=1`:

1. Chamada/retorno de `surface.window.buffer_mut()` e seu mapeamento de erro original.
2. Todo o trabalho entre a obtenção do buffer e o início de present: idade, damage, layer stack, `renderer.draw` e o hook `on_pre_present`. O nome `raster_ms` abrange esse conjunto, não prova que só a rasterização consumiu o intervalo.
3. Chamada/retorno de `buffer.present()` e seu mapeamento de erro original.

Os loops, decisões de damage, chamada do hook e caminhos de erro são preservados. Falha em buffer_mut registra os outros intervalos como indisponíveis, nunca zero. Os tempos são guardados em um slot thread-local sem formatação/logging dentro desses segmentos. A fronteira total de iced_winit permanece início antes de `debug::draw` até primeira leitura elapsed após present retornar; só depois dessa leitura o slot é drenado e os dois logs são emitidos.

```text
OX_F0_CLIENT_FRAME pid=... window=... elapsed_ms=... unix_ns=... success=... ...
OX_F0_CLIENT_SEGMENTS pid=... window=... unix_ns=... buffer_ms=... raster_ms=... present_ms=... buffer_ok=... success=...
```

As duas linhas compartilham pid, janela e timestamp para correlação exata. `raster_ms`/`present_ms` podem ser `unavailable` no caminho de erro. O stderr do aplicativo continua separado em `app-stderr.log`, preservado integralmente. O runner conserva a correlação e estatísticas do tempo total; o novo log bruto fornece os três segmentos para a análise da raiz, sem converter a decomposição em critério de aceite.

Quando MEASURE=0, não se criam Instants, registros de segmentos nem acessos ao slot thread-local. A consulta adicional à variável de ambiente permanece na cópia diagnóstica. Quando ativo, relógios, armazenamento e dreno têm custo observador; não se declara overhead zero. A soma dos segmentos não inclui o desenho de interface anterior a compositor.present, nem todo o custo instrumental, e não representa scanout físico.

## Isolamento, grafo e verificação

Preparação reproduzível: `python3 sdd/tasks/FECHAMENTO-F0-20261201/runner_client.py prepare-segments`; build separado: `... build-segments`. A fonte é uma cópia delimitada da aplicação, vendor e iced_winit anteriores, mais o diretório exato iced_tiny_skia do cache. Links são recusados antes de ler/copiar e os hashes são comparados antes/depois/cópia. Nenhum target/cache é copiado. Registry, aplicativo original, perfis originais e os executáveis frozen anteriores não são alterados.

Cargo.toml do clone adiciona patch path para iced_tiny_skia. A cópia de iced_winit ganha uma dependência direta exclusivamente instrumental para drenar o registro após o total, com `default-features=false`. Metadata offline anterior/posterior foi normalizada por nome/versão, features e arestas: **zero pacotes, versões ou features diferentes**; única aresta nova `iced_winit@0.14.1 → iced_tiny_skia@0.14.1`. `segments-resolution-diff.json` registra a comparação. O lock só troca iced_tiny_skia registry/checksum por path e registra a aresta; diffs e lock em `segments-lock.diff` e `segments.Cargo.lock`.

Os metadados brutos ficam em arquivos próprios do clone `/tmp`, identificados por caminho, tamanho e SHA-256 nos summaries `segments-metadata-{before,after}-summary.json`. Diffs cumulativos das fontes e manifestos têm prefixo `segments-`; os snapshots anteriores não foram reescritos.

Comando real `cargo build --workspace --bins --offline`, cwd `/tmp/ox-f0-segments-20261201-tj2vz8pq/application`, CARGO_HOME local: **exit 0**, 10,186214 s; saída bruta `segments-build.log` e metadados `segments-build.json`. Metadata com `--locked --offline` anterior/posterior: exit 0. O build começou somente após a raiz terminar o baseline timer-off e liberar a compilação. Não houve GUI autônoma, downloads ou otimização de perfil. A hipótese de custo em iced_tiny_skia/softbuffer espera observações segmentadas antes de qualquer candidato.

Skill aplicada: `performance-engineering`, já lida nesta execução, com definição de fronteiras, baseline comparável, observador explícito, saídas brutas e hipótese ainda não comprovada. Não há aprovação do AC-04 neste lote.
