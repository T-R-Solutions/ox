#!/bin/sh
# Prepara HOME (e CARGO_HOME, quando definido) graváveis e executa o comando pedido.
set -eu
: "${HOME:=/tmp/home}"
export HOME
mkdir -p "$HOME"
if [ -n "${CARGO_HOME:-}" ]; then
  mkdir -p "$CARGO_HOME"
  cp /opt/ox-auditor/cargo-config.toml "$CARGO_HOME/config.toml"
fi
exec "$@"
