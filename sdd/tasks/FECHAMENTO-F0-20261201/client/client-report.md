# Instrumentação cliente e Shift+Tab — 2026-12-01

Lote preparatório T-03/T-04. Nenhuma GUI foi executada pelo implementador neste lote; não há resultado de latência nem aceite de teclado por compilação.

## Artefatos entregues

- Aplicação instrumental: `/tmp/ox-f0-client-20261201-nflmesyc/application/target/debug/ox`, SHA-256 `596420a3776f7ac41651ddb8bfab9328a51f989b98d16a773da04d51788f8d1e`.
- Fixtures compiladas juntas em `.../application/target/debug/`: `local-task`, `task-oracle`, `held-task-oracle`, `local-agent`, `local-oracle`, `local-plugin`.
- Teste de desktop do produto atualizado: `/home/rodrigo/Projetos/ox/application/target/debug/deps/desktop-c64b02931dbbe2e6`. Rodada nativa específica: `<binário> keyboard_focus_activation_and_exit --exact --ignored --nocapture`, no X11 privado da raiz, com `OX_DESKTOP_CAPTURE_DIR` apontando pasta própria existente.

## API da instrumentação isolada

`OX_F0_WIDTH` e `OX_F0_HEIGHT` aceitam floats positivos finitos, em unidades lógicas. Ausência/valor inválido conserva os defaults originais 1280×820. `OX_F0_MEASURE=1` ativa o timer e logs por frame; qualquer outro valor os desativa no mesmo binário, permitindo comparar o custo de observação com geometria equivalente. Isso não é um segundo executável original: a raiz deve identificar separadamente comparação com o binário original e comparação timer ligado/desligado.

Cada chamada de present que retorna produz uma linha stderr:

```text
OX_F0_CLIENT_FRAME pid=<u32> window=<Debug Id> elapsed_ms=<f64 com 6 decimais> unix_ns=<u128> success=<bool> result=<Debug Result> physical_width=<u32> physical_height=<u32> logical_width=<f32> logical_height=<f32> scale=<f32>
```

O início é imediatamente anterior a `let draw_span = debug::draw(id);`; o fim é a primeira leitura de elapsed após `current_compositor.present` retornar. Inclui interface.draw, solicitações/broadcast intermediários, preedit e present-return. Layout anterior, consulta de geometria, relógio civil e logging ficam fora do intervalo. Timestamp é colhido depois da leitura elapsed e representa aproximadamente o final observado; não é timestamp de scanout. O Result original é conservado e passado ao mesmo match: erros, reconfigure/redraw e panic de OutOfMemory mantêm seus caminhos. Panic antes de retornar não produz linha terminal do frame. O log expõe sucessos e erros, sem amostragem interna: seleção dos 3 warmups/20 samples e correlação por input/célula pertencem ao runner da raiz.

## Isolamento e proveniência

Runner: `python3 sdd/tasks/FECHAMENTO-F0-20261201/runner_client.py prepare`, depois `check-native` e `finalize`. Saídas exclusivas desta rodada devem ser preservadas; repetir exige novos nomes de output/corpora.

O prepare copia somente `application/Cargo.toml`, lock, toolchain, `crates/`, os dois diretórios vendor declarados e a cópia exata `iced_winit-0.14.1` do registry permitido. Rejeita symlinks antes da cópia e compara hashes antes/depois/cópia. Não copia target, caches ou checkout Git. O target é próprio do clone; Cargo usa o cache local somente como fonte de build offline.

Produto e registry originais não receberam instrumentação. O clone altera somente seu Cargo.toml (patch path), seu lock (retirada de source/checksum de iced_winit, mesmas versões), seu `ox-ui/src/desktop.rs` (env de geometria) e sua cópia `iced_winit/src/lib.rs` (fronteira temporal). Diffs individuais e cumulativo `iced_winit-complete.diff`, `clone.Cargo.lock`, hashes de todos inputs em `source-inputs.json` e finais em `clone-sources-current.json`; `artifact.json` identifica binário/toolchain/lock/fontes modificadas.

`sources-current.json` vincula os inputs originais atuais, sem substituir o manifesto backend anterior. `binding-summary.json`: nenhum conflito de conteúdo; única mudança desde `exec/sources-summary.json` é o teste desktop. No conjunto da task, as únicas fontes Rust originais alteradas são `f0_measure.rs` e `ox-app/tests/desktop.rs`.

## Teste de teclado e checks

Baseline `desktop.before.rs` e diff inicial vazio preservados. A mudança fica exclusivamente em `keyboard_focus_activation_and_exit`: após File→View por Tab, Shift+Tab deve restaurar os pixels estáveis do File; Tab deve restaurar os pixels de View antes do Enter. As assertivas antigas de mudança de foco e ativação do menu permanecem. Capturas adicionais: `keyboard-file-focus-backward` e `keyboard-view-focus-restored`. São oráculos nativos de reversão renderizada, ainda pendentes de execução pela raiz.

| Comando | Exit | Evidência |
|---|---:|---|
| Clone: `cargo build --workspace --bins --offline` | 0 | `client-build.log/json` |
| Clone: `cargo build --workspace --bins --locked --offline` | 0 | `client-build-locked.log/json` |
| Original: `cargo fmt --all -- --check` | 0 | `desktop-fmt.log/json` |
| Original: `cargo clippy -p ox-app --test desktop --locked --offline -- -D warnings` | 0 | `desktop-clippy.log/json` |
| Original: `cargo test -p ox-app --test desktop --locked --offline --no-run --message-format=json` | 0 | `desktop-compile.log/json` |
| Original: `cargo test -p ox-app --test desktop --locked --offline` | 0 | `desktop-test.log/json`: 0 executados, 6 ignorados |

Rust 1.99.1 / LLVM 23.1.1; dev original. Duas advertências preexistentes de depreciação na cópia de iced_winit aparecem no build; não foram ocultadas nem corrigidas fora de escopo. Não há alegação de build hermético/reprodutível por bytes, nem equivalência temporal automática entre binários; a raiz observará interferência no host identificado.

Skills adicionais lidas neste lote: `workspace-integrity-engineering`, `software-delivery` e referência `build-inputs-and-trust`, além das skills Rust/testes/desempenho já lidas no lote anterior. Sem subdelegação, Git mutation, download ou mudanças de layout no produto.
