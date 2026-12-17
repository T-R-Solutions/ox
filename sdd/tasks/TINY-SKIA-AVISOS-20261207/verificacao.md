# Verificação do tiny-skia

O Cargo resolveu `default`, `png`, `png-format`, `simd` e `std` para o `tiny-skia`
no grafo do Ox. O perfil `dev` define `opt-level = 3` para essa biblioteca.
O build `cargo build --locked --offline -p ox-app --bin ox --profile dev`
recompilou o fork e vinculou o aplicativo com exit 0 e sem avisos.

## Contexto independente

Cada rodada abriu uma sessão nova do Codex CLI 0.172.0 em um diretório temporário
fora do checkout. O pacote continha o pedido, o AC, o contrato do verificador,
as duas skills pertinentes, uma cópia de `src/`, o manifesto do fork, o lockfile
da aplicação e as bibliotecas necessárias à compilação da cópia. O canal de
retorno foi a saída JSONL capturada pelo chamador. O pedido delimitou o uso de
`rg`, `sed`, `ls` e do compilador instalado para ler apenas o pacote e permitiu
descartar a saída de metadados em `/dev/null`.

O cliente usou sessão efêmera, configuração estrita, `--ignore-user-config`,
`--sandbox read-only`, aprovação `never`, perfil do verificador e descoberta de
instruções de projeto, skills do host, subagentes, apps, plugins, hooks, memória e
busca web desativadas. A inicialização no sandbox externo falhou com `Read-only
file system`. A inicialização autorizada fora desse sandbox manteve a restrição
interna de somente leitura. O diretório separado e o recorte controlam os insumos
entregues. O limite de leitura dos caminhos depende também das instruções dadas
ao verificador.

## Primeira observação (obsoleta)

O verificador inspecionou o reexport interno, o import direto em `scan/hairline.rs`
e as sete assinaturas. Classificou o AC como `INCONCLUSIVE` após `rustc` sair com
código 1 e `E0463` para `bytemuck` e `tiny_skia_path`. O pacote omitia o proc-macro
transitivo `bytemuck_derive`, que foi incluído na nova cópia. Na preparação da
nova rodada, a emissão de metadados para stdout com redirecionamento a `/dev/null`
substituiu a tentativa de usar esse dispositivo como arquivo de saída do `rustc`.

## Segunda observação (obsoleta)

Com a dependência transitiva presente, `rustc --emit=metadata=-` chegou à etapa de
criação de um diretório temporário `rmeta…`. O ambiente somente leitura recusou
essa criação e o compilador saiu com código 1. O verificador confirmou as oito
correções por inspeção e manteve `INCONCLUSIVE` no critério de compilação.
O método da rodada seguinte usa a saída HIR tipada como oráculo dos lints sem
emitir metadados ou alterar o modo de acesso.

## Compilação independente em modo de diagnóstico

Na cópia da biblioteca, o verificador executou o comando abaixo com o `rustc`
1.99.1. `RUSTC_BOOTSTRAP` habilitou apenas a opção de diagnóstico na sessão
de verificação. O build do Ox usou a configuração regular do Cargo.

```bash
RUSTC_BOOTSTRAP=1 /home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin/rustc \
  --crate-name tiny_skia --crate-type lib --edition=2018 src/lib.rs \
  -Z unpretty=hir,typed -L dependency=deps \
  -C opt-level=3 -C debug-assertions=yes -C overflow-checks=yes \
  --cfg 'feature="default"' --cfg 'feature="png"' --cfg 'feature="png-format"' \
  --cfg 'feature="simd"' --cfg 'feature="std"' \
  --extern arrayref=deps/libarrayref-776011159eeb930f.rlib \
  --extern arrayvec=deps/libarrayvec-c5ed0eb5fcedca46.rlib \
  --extern bytemuck=deps/libbytemuck-b34f334163e59c97.rlib \
  --extern cfg_if=deps/libcfg_if-1ce4055b24bcfc3f.rlib \
  --extern log=deps/liblog-817eaffb2b6aabca.rlib \
  --extern png=deps/libpng-ed59fa2b31d00fb1.rlib \
  --extern tiny_skia_path=deps/libtiny_skia_path-bcbfe937562c0c64.rlib \
  -D unused_imports -D mismatched_lifetime_syntaxes > /dev/null
```

O comando saiu com código 0, sem diagnósticos. Esse método observa a análise de
tipos e os lints da biblioteca. A ligação do binário é coberta pelo build Cargo.

Na sessão nova, o verificador informou que o contexto recebido se limitava ao
material permitido. Confirmou o reexport removido, o import direto que permanece
em `scan/hairline.rs` e os vínculos de empréstimo das sete assinaturas. A busca
por supressões dos diagnósticos saiu com código 1 por ausência de correspondências.
A conferência da coordenação comparou os quatro fontes alterados, `hairline.rs`,
o manifesto e o lockfile da cópia com os bytes do checkout e encontrou igualdade.

O verificador aprovou a biblioteca na análise focada e classificou AC-01 como
`INCONCLUSIVE` porque o build Cargo integrado não foi repetido no contexto dele.
O build da coordenação permanece evidência de execução. A próxima observação de
aceite exige um contexto independente autorizado a compilar o binário usando uma
cópia delimitada e os destinos de escrita exigidos pelo Cargo e pelo compilador.
