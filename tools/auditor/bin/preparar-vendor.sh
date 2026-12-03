#!/usr/bin/env bash
# Prepara o vendor Rust somente leitura de um pacote, sem rede e sem gravar no checkout do Ox.
# Reaproveita cache/vendor/<sha256 do Cargo.lock>/.
#   preparar-vendor.sh PACOTE OX   → imprime o diretório do vendor
#
# A entrega e o cache de crates do checkout são do executor. Por isso:
# - o Cargo é o do toolchain fixado pelo kit (chamado direto, sem o proxy do rustup), e a cópia de
#   application/ perde rust-toolchain*, .cargo/ e build scripts não são executados (cargo vendor
#   não compila); o comando roda a partir de um diretório neutro;
# - do cache de crates só entram registry/cache (os .crate, conferidos pelo checksum do Cargo.lock)
#   e registry/index, sem symlinks; registry/src (fontes já extraídas) é descartado;
# - um vendor com symlink é recusado.
set -euo pipefail
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CACHE="${OX_AUDITORIA_CACHE:-$KIT/cache}"
RUST_SRC="${OX_AUDITORIA_RUST:-$HOME/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu}"
PACOTE="$1" OX="$2"
CARGO="$RUST_SRC/bin/cargo"
[[ -x "$CARGO" ]] || { echo "toolchain Rust ausente: $RUST_SRC" >&2; exit 2; }
LOCK="$PACOTE/material/entrega/application/Cargo.lock"
[[ -f "$LOCK" && ! -L "$LOCK" ]] || { echo "pacote sem application/Cargo.lock regular" >&2; exit 2; }
SHA="$(sha256sum "$LOCK" | cut -d' ' -f1)"
DEST="$CACHE/vendor/$SHA"
if [[ -d "$DEST" ]]; then echo "$DEST"; exit 0; fi

FONTE="$OX/.cache/ox/cargo-home/registry"
[[ -d "$FONTE/cache" && ! -L "$FONTE" ]] || { echo "cache de crates ausente: $FONTE/cache" >&2; exit 2; }
CARGO_LOCAL="$CACHE/cargo-home"
if [[ ! -d "$CARGO_LOCAL/registry/cache" ]]; then
  rm -rf "$CARGO_LOCAL"
  mkdir -p "$CARGO_LOCAL/registry"
  [[ ! -L "$FONTE/cache" && ! -L "$FONTE/index" ]] || { echo "cache de crates com symlink, recusado" >&2; exit 2; }
  # Cópia real (sem hardlink): o Cargo não pode reescrever arquivos do checkout.
  cp -a --reflink=auto "$FONTE/cache" "$CARGO_LOCAL/registry/cache"
  [[ -d "$FONTE/index" ]] && cp -a --reflink=auto "$FONTE/index" "$CARGO_LOCAL/registry/index"
  find "$CARGO_LOCAL" -type l -delete
  find "$CARGO_LOCAL" -name '.package-cache*' -delete
fi

mkdir -p "$CACHE"
TMP="$(mktemp -d "$CACHE/.trabalho-XXXXXX")"
trap 'chmod -R u+w "$TMP" "$CACHE/vendor/.tmp-$SHA" 2>/dev/null || true; rm -rf "$TMP" "$CACHE/vendor/.tmp-$SHA"' EXIT
cp -a "$PACOTE/material/entrega/application" "$TMP/application"
chmod -R u+w "$TMP/application"
find "$TMP/application" \( -name 'rust-toolchain' -o -name 'rust-toolchain.toml' -o -name '.cargo' \) \
  -prune -exec rm -rf {} +
mkdir -p "$CACHE/vendor" "$TMP/neutro"
VENDOR_TMP="$CACHE/vendor/.tmp-$SHA"
rm -rf "$VENDOR_TMP"
( cd "$TMP/neutro" && env -u RUSTUP_TOOLCHAIN CARGO_HOME="$CARGO_LOCAL" CARGO_NET_OFFLINE=true \
    RUSTC="$RUST_SRC/bin/rustc" PATH="$RUST_SRC/bin:/usr/bin:/bin" \
    "$CARGO" vendor --locked --offline --quiet --manifest-path "$TMP/application/Cargo.toml" \
    "$VENDOR_TMP" >/dev/null )
mkdir -p "$VENDOR_TMP"   # sem dependências o Cargo não cria o diretório
if [[ -n "$(find "$VENDOR_TMP" -type l -print -quit)" ]]; then
  echo "vendor com symlink, recusado" >&2; exit 2
fi
chmod -R a-w "$VENDOR_TMP"
mv "$VENDOR_TMP" "$DEST"
echo "$DEST"
