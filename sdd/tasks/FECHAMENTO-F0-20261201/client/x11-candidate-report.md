# Candidato isolado iced_tiny_skia — 2026-12-01

O coordenador informou que o ensaio segmentado de 200%/900×700 terminou exit 0, mantendo falha de desempenho: mediana total 141,755689 ms e raster/damage 141,569279 ms, contra 0,014230 ms de buffer e 0,043470 ms de envio; máximo total 155,510414 ms. Em 150%, o mesmo intervalo raster/damage também dominou. Esses resultados motivaram o candidato autorizado; não autorizam alterar limites nem apagar as falhas anteriores.

Foi preparada uma nova cópia delimitada a partir do clone **inicial**, sem usar as fontes com três segmentos. Única diferença de configuração:

```toml
[profile.dev.package.iced_tiny_skia]
opt-level = 3
```

O timer iced_winit é o original, e iced_tiny_skia volta a ser o pacote normal do registry. Não há a aresta instrumental direta winit→tiny, armazenamento thread-local nem logs de segmentos neste candidato. A otimização preexistente de tiny-skia, demais perfis, fontes, flags do comando e fixtures são preservados. Os manifestos e perfis do produto original continuam intactos.

Artefato pronto para a raiz:

- Aplicativo: `/tmp/ox-f0-candidate-20261201-sgn1_4ka/frozen-candidate/ox`.
- SHA-256: `274af571a6302874fe256c431226f73ac462b04de33e082c1ef514cfd8392c0e`.
- Fixtures de produção e oráculos congeladas no mesmo diretório, com hashes em `x11-candidate-artifact.json`.
- Teste: o mesmo `/tmp/ox-f0-client-20261201-nflmesyc/frozen-collector-327837/desktop`, SHA-256 `32783776a5ff81150daea0864bc08ea59b73dc3792eccface18cdb3e41863a7b`.
- Callback: `runner_x11.run_diagnostic_cells(directory, x11_env, resolution, artifact_path=".../client/x11-candidate-artifact.json", measure=True)`.

Esse callback executa somente as duas células diagnósticas com o mesmo mouse, hover, ROI, amostras, CPU e RSS. O campo diagnóstico `passed=null` não atribui aceite de F0. A matriz oficial de seis células permanece vinculada ao baseline anterior.

Reprodução: `python3 sdd/tasks/FECHAMENTO-F0-20261201/runner_client.py build-candidate`. Copia somente os manifests/lock/toolchain, crates, dois vendor declarados e iced_winit da cópia inicial, recusando links e verificando hashes antes/depois/cópia. Não copia target/cache/Git. `candidate-clone.json` identifica cada fonte de entrada e hash; `candidate-profile.diff` isola a mudança. `candidate.Cargo.toml` e `candidate.Cargo.lock` preservam o resultado.

Comando real `cargo build --workspace --bins --locked --offline`, cwd `/tmp/ox-f0-candidate-20261201-sgn1_4ka/application`, CARGO_HOME local: **exit 0**, 10,349629 s, logs `candidate-build.log/json`. Metadata offline locked: exit 0. O lock é **idêntico em bytes** ao clone baseline; comparação de pacotes/versões/features/arestas normalizadas retorna `changes={}` em `candidate-resolution.json`. Esse arquivo registra também caminho, tamanho e hash do metadata bruto em `/tmp`.

Nenhuma GUI foi executada pelo implementador. Baseline frozen `596420a3…` e segmentado `a27bdfab…` foram preservados. A eficácia deste único candidato aguarda a comparação pareada operada pela raiz, antes de eventual integração original ou nova matriz de doze células. Não há processos ou compilações pendentes deste lote.
