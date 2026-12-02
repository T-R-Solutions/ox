# Diagnóstico de custo da captura e capturas suplementares

O candidato opt-level=3 anterior foi rejeitado pela raiz; nenhum perfil original foi integrado. As falhas anteriores permanecem. Este lote prepara a hipótese de interferência do GetImage grande, sem alterar critérios nem executar GUI.

Antes de implementar, a ROI lógica **x=100, y=200, 16×16** foi comparada em baseline/final PNG das seis células atuais: 100% dos pixels diferem em todas (256 a 100%, 576 a 150%, 1024 a 200%). A posição fica no conteúdo abaixo do chrome/hints e fora do botão/hover. Cores e hashes das doze imagens estão em `small-roi-validation.json`; a mudança é consistente com a alternância real entre navegação e conteúdo já estabilizada após 23 toggles.

Novo teste congelado: `/tmp/ox-f0-small-roi-20261201-luh2_ux1/frozen-small-roi/desktop`, SHA-256 `362edee722ce77b6c6fa6f14a2566792d3e55347983c04e16793e019dfb1ee3a`. Usa o mesmo aplicativo frozen `596420a3…`. Novo clone delimitado, sem copiar target/cache e sem alterar o clone/teste baseline; inputs em `small-roi-clone.json`, diff em `small-roi-source.diff`.

Para as duas células: `run_diagnostic_cells(..., artifact_path=".../client/x11-small-roi-artifact.json", measure=True)`. O artifact habilita explicitamente `OX_F0_SMALL_ROI=1`: somente o GetImage cronometrado passa à ROI pequena. A ação, coordenadas, hover, poll de 2 ms, fronteira input→pixels e 3+20 amostras permanecem; a mudança estável continua confirmada pela ROI grande original após 120 ms, fora do timer. O modo oficial conserva o binário e artifact anteriores. Resultados diagnósticos não atribuem aceite.

Novo callable `run_supplementary_matrix(directory, x11_env, resolution)` usa as seis células, artifact `x11-scroll-artifact.json`, flag small=0/ROI grande, sem veredito de aceite. Após o fim das janelas CPU e do sampler RSS, antes do fechamento, captura PageDown 1 e 3 e a restauração. Brutos PPM próprios ficam em `/tmp`; o runner entrega PNG lossless como nos lotes anteriores.

No teste original foram acrescentadas as mesmas capturas suplementares aos estados correto, stale, rejeitado e cancelado. Sempre são enviados três PageUp e assertada a restauração dos pixels anteriores antes de continuar. As assertivas existentes permanecem. Binário, fonte e hashes atuais: `scroll-bindings.json`; diff e baseline originais preservados em `desktop.scroll.after.diff` e `desktop.before-scroll.rs`.

Checks originais fmt/clippy/no-run: exit 0 (`desktop-scroll-*.log`). Clone novo: rustfmt, Clippy `-D warnings` e no-run locked/offline: exit 0 (`small-roi-*.log/json`). A observação de desempenho e a inspeção das novas capturas serão executadas pela raiz. Nenhuma mudança de produto/layout/perfil nem benchmark autônomo neste lote.
