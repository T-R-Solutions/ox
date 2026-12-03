#!/usr/bin/env bash
# Download ÚNICO dos pacotes Debian da imagem do auditor (imagem/pacotes.txt) para cache/debs/.
# É o único passo do kit que usa rede além da API do Claude; o build da imagem roda sem rede.
# Exige autorização explícita do mantenedor (AGENTS.md do Ox). Não sobrescreve um cache existente.
set -euo pipefail
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASE="$(tr -d '[:space:]' < "$KIT/imagem/base.txt")"
DEST="$KIT/cache/debs"
[[ ! -e "$DEST" ]] || { echo "cache já existe: $DEST (apague-o para baixar de novo)" >&2; exit 2; }
PACOTES="$(grep -vE '^\s*(#|$)' "$KIT/imagem/pacotes.txt" | tr '\n' ' ')"
mkdir -p "$KIT/cache"
TMP="$(mktemp -d "$KIT/cache/.debs-XXXXXX")"
trap 'rm -rf "$TMP"' EXIT
docker run --rm --label ox-auditor=1 -e "PACOTES=$PACOTES" -e "DONO=$(id -u):$(id -g)" \
  -v "$TMP:/out:Z" "$BASE" sh -c '
    set -eu
    apt-get update -qq
    apt-get install -y -qq --download-only --no-install-recommends $PACOTES
    cp /var/cache/apt/archives/*.deb /out/
    chown -R "$DONO" /out'
( cd "$TMP" && sha256sum -- *.deb > SHA256SUMS )
mv "$TMP" "$DEST"
trap - EXIT
echo "$(grep -c . "$DEST/SHA256SUMS") pacotes em $DEST"
