# Coleta visual e diagnóstico interno do renderer

As falhas anteriores permanecem. A ROI pequena não resolveu 200%: a raiz informou resposta/frame máximos 160,587021/152,459127 ms; os dois testes anteriores também falharam após as medidas no assert adicional de restauração de pixels. Nenhuma dessas execuções aprova a matriz.

## Coletor visual separado

`runner_x11.run_visual_matrix(directory, x11_env, resolution)` abre as seis células com app baseline frozen `596420a3…`, captura topo e PageDown 1/2/3, registra deslocamento no conteúdo e fecha. Não executa vinte amostras, RSS nem janelas CPU e não exige restaurar a página ao encerrar. Artifact `x11-visual-artifact.json`; teste frozen `/tmp/ox-f0-visual-20261201-ddqe09ci/frozen-visual/desktop`, SHA-256 `04388189de3aabed0d1829ddd054c9c81ba495399f6e78bb19c6ee1de8705d24`. Entrega PNG lossless, brutos identificados e veredito visual UNVERIFIED. A raiz informou execução 6/6 com exit 0; revisão visual continua independente.

No teste original que continua a jornada, topo é normalizado por PageUp até duas observações iguais de conteúdo, com limite de vinte entradas. A ROI central é x≥240 lógicos, y≥160, excluindo margem direita de 16 e rodapé de 64; chrome e tooltip ficam fora. PageDown deve produzir mudança efetiva. A volta ao mesmo limite observado permanece obrigatória. A igualdade exata com o conteúdo inicial foi preservada como diagnóstico, após a raiz observar que ela ainda falhava mesmo com PageUp estável e autorizar a remoção desse gate artificial. As assertivas de domínio anteriores permanecem.

`local_task_rendered_flow` agora inclui action 6 antes do hang: nova request com identidade attempt 2, ausência de result, ausência de produtor vivo e capturas do terminal/painel rolado. **Exit 17 visível é um oráculo gráfico da raiz**, distinto das assertivas de arquivos/processos; o harness não inventa um waitstatus do filho. As capturas registram essa expectativa explicitamente. Fmt, Clippy `-D warnings` e no-run do teste original: exit 0, logs `desktop-observed-top-*.log`. Fonte atual SHA-256 `0a83251be63c5804001ba5c9365e6327d57e9f363baa2382dc9234599b07a259`; teste atual `875e754a4537c51c448915dee1bdd5319c0876a473f102b4a54a7de458bbcbca`.

## Breakdown real de Renderer::draw

Nova cópia `/tmp/ox-f0-draw-20261201-1690k7sm`, derivada da instrumentação de três segmentos, preserva perfil baseline e fronteira total winit. `runner_x11.run_render_breakdown(directory, x11_env, resolution)` seleciona **somente 200%/900×700**, app `/tmp/ox-f0-draw-20261201-1690k7sm/frozen-draw/ox`, SHA-256 `84d860a61cac419933fe91ce9ea4c6ac1d18901293570c392afadc717770207b`; artifact `x11-draw-artifact.json`. Reutiliza o teste baseline frozen `32783776…`, mesma ação/hover/ROI/fixtures. Nenhuma otimização foi acrescentada.

A fonte pinada possui estes blocos efetivos: flush/setup, clear do fundo por damage, adjust_clip_mask, chamadas draw_quad, draw_primitive, draw_image, draw_text e trim do engine. São cronometrados nesses pontos reais, conservando loops/decisões. Os logs incluem contagem de clears, clips e cada chamada de desenho. Categoria vazia tem contador zero; Renderer não chamado é marcado como tal. Não há classes inventadas para operações ausentes.

Os totais são **aninhados, não somáveis**:

- `OX_F0_CLIENT_FRAME`: total winit original.
- `OX_F0_CLIENT_SEGMENTS`: buffer, intervalo raster/damage/hook e present originais.
- `OX_F0_CLIENT_RASTER_PARENT`: hook medido diretamente; `bookkeeping_other_ms` é residual derivado do intervalo pai menos draw e hook, incluindo damage/layers e custo instrumental restante.
- `OX_F0_CLIENT_DRAW`: total Renderer::draw e filhos setup/clear/clip/quads/primitives/images/text/trim; `other_ms` é residual de travessia/interseções/debug e observação. Clips de grupos são separados das chamadas draw_primitive.

Todos compartilham pid/janela/timestamp. Registros são guardados em thread-local; **todos os logs e a drenagem final para emissão ocorrem após ler o elapsed total winit**. A transferência interna do registro draw para o registro de compositor ocorre dentro do intervalo pai e seu custo está incluído na observação. Instants por chamada e contadores também têm custo observador explícito. Não se atribui a priori o residual às primitivas, nem se soma um pai aos seus filhos.

Comando `python3 .../runner_client.py build-draw`: `cargo build --workspace --bins --locked --offline`, exit 0 em 10,547703 s (`draw-build.log/json`). Os cinco manifestos/toolchain/lock comparados são byte a byte iguais aos do clone segmentado; o grafo/features observado anteriormente permanece aplicável por identidade dessas entradas. Não foi alegada nova execução de metadata. Diffs cumulativos e hashes estão em `draw-visual-final-bindings.json`, `draw-renderer.diff` e `draw-complete-*.diff`. Aplicativo, registry e perfis originais, além dos frozen anteriores, permanecem intactos. Não houve GUI autônoma nem conclusão causal neste lote.
