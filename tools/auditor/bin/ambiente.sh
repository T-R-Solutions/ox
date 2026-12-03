#!/usr/bin/env bash
# Ambiente Docker efêmero da auditoria, com duas salas separadas:
#
#   sala do auditor (perfil auditor): o Claude, com a credencial (--env-file) e rede para a API.
#     Não executa código: a sessão não tem Bash. Monta só /auditor e /material (ro), /saida e
#     /pedidos (rw) e /resultados (ro). Não monta /trabalho nem o vendor.
#   sala de testes (perfil executor): roda os pedidos, um container por pedido, com --network none,
#     SEM credencial e sem /saida, /pedidos ou /resultados. Monta /material e /deps/vendor (ro),
#     /trabalho (rw) e o script do pedido em /pedido.sh (ro). Exit e saída são capturados pelo
#     broker no host.
#
#   ambiente.sh construir EXEC TAG                          monta a imagem sem rede e sem cache de build
#   ambiente.sh rodar-auditor EXEC TAG [opções] -- CMD...   opções: --credencial --interativo --stdin
#   ambiente.sh rodar-executor EXEC TAG [opções] -- CMD...  opções: --nome N --pedido ARQ --stdin
#   ambiente.sh comando-auditor|comando-executor …          só imprimem o argv (um por linha)
#   ambiente.sh comando-criar TAG                           argv do container de montagem
#   ambiente.sh conferir-credencial | remover TAG | limpar
#
# EXEC: EXEC/pacote/{auditor,material}, EXEC/{saida,pedidos,resultados,trabalho}.
# O vendor Rust do executor vem de OX_AUDITORIA_VENDOR (diretório somente leitura).
# As montagens usam :z (rótulo SELinux compartilhado): /material é usado pelas duas salas.
set -euo pipefail

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROTULO="ox-auditor=1"
BASE="$(tr -d '[:space:]' < "$KIT/imagem/base.txt")"
RUST_SRC="${OX_AUDITORIA_RUST:-$HOME/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu}"
ENV_FILE="${OX_AUDITORIA_ENV:-$KIT/.env}"
CLAUDE_SRC="${OX_AUDITORIA_CLAUDE:-$(readlink -f "$HOME/.local/bin/claude" 2>/dev/null || true)}"

falha() { echo "ambiente: $*" >&2; exit 2; }

# O container de montagem nunca sobrevive ao script, nem em falha.
CID_MONTAGEM=""
trap '[[ -z "$CID_MONTAGEM" ]] || docker rm -f "$CID_MONTAGEM" >/dev/null 2>&1 || true' EXIT

# A imagem é montada sem BuildKit (create + cp + commit) para não deixar cache de build: remover a
# imagem apaga tudo. O container de montagem roda com --network none, então nada é baixado.
argv_criar() {
  local tag="$1"
  printf '%s\n' docker create --network none --label "$ROTULO" --name "ox-auditor-montagem-${tag//[^a-z0-9]/-}" \
    --entrypoint sleep "$BASE" infinity
}

COMMIT_CHANGES=(
  'ENV PATH=/opt/ox-auditor/bin:/opt/ox-auditor/rust/bin:/usr/local/bin:/usr/bin:/bin'
  'ENV LANG=C.UTF-8'
  "LABEL $ROTULO"
  'ENTRYPOINT ["/opt/ox-auditor/bin/ox-entrada"]'
  'CMD ["sh"]'
)

construir() {
  local exec_dir="$1" tag="$2"
  [[ -f "$KIT/cache/debs/SHA256SUMS" ]] || falha "sem cache de pacotes: rode bin/baixar-pacotes.sh"
  [[ -x "$RUST_SRC/bin/cargo" ]] || falha "toolchain Rust ausente: $RUST_SRC"
  [[ -x "$CLAUDE_SRC" ]] || falha "binário do Claude Code ausente: $CLAUDE_SRC"
  docker image inspect "$BASE" >/dev/null 2>&1 || falha "imagem-base ausente no Docker local: $BASE"
  ( cd "$KIT/cache/debs" && sha256sum --quiet -c SHA256SUMS ) || falha "cache de pacotes adulterado"
  local -a criar
  mapfile -t criar < <(argv_criar "$tag")
  CID_MONTAGEM="$("${criar[@]}")"
  local cid="$CID_MONTAGEM"
  local rede
  rede="$(docker inspect -f '{{.HostConfig.NetworkMode}}' "$cid")"
  [[ "$rede" == none ]] || falha "container de montagem com rede '$rede' (esperado: none)"
  echo "montagem: container $cid com NetworkMode=$rede" >&2
  docker start "$cid" >/dev/null
  docker exec -u 0 "$cid" mkdir -p /tmp/ox-auditor-debs /opt/ox-auditor/bin
  docker cp -q "$KIT/cache/debs/." "$cid:/tmp/ox-auditor-debs/"
  docker exec -u 0 -e DEBIAN_FRONTEND=noninteractive "$cid" sh -c 'apt-get install -y -qq --no-install-recommends /tmp/ox-auditor-debs/*.deb >/dev/null \
    && rm -rf /tmp/ox-auditor-debs /var/cache/apt/archives/*.deb /var/lib/apt/lists/*'
  docker cp -q "$RUST_SRC/." "$cid:/opt/ox-auditor/rust/"
  docker cp -q "$CLAUDE_SRC" "$cid:/opt/ox-auditor/bin/claude"
  docker cp -q "$KIT/imagem/entrada.sh" "$cid:/opt/ox-auditor/bin/ox-entrada"
  docker cp -q "$KIT/bin/mcp_executor.py" "$cid:/opt/ox-auditor/bin/mcp_executor.py"
  docker cp -q "$KIT/imagem/cargo-config.toml" "$cid:/opt/ox-auditor/cargo-config.toml"
  docker exec -u 0 "$cid" sh -c 'chown -R 0:0 /opt/ox-auditor && chmod 0755 /opt/ox-auditor/bin/* && chmod -R a+rX /opt/ox-auditor'
  docker stop -t 0 "$cid" >/dev/null
  local -a mudancas=()
  local c
  for c in "${COMMIT_CHANGES[@]}"; do mudancas+=(--change "$c"); done
  docker commit "${mudancas[@]}" "$cid" "$tag" >/dev/null
  docker rm -f "$cid" >/dev/null
  CID_MONTAGEM=""
  echo "imagem $tag montada sem rede a partir de $BASE" >&2
}

emitir() { if [[ "${ARGV_NUL:-0}" == 1 ]]; then printf '%s\0' "$@"; else printf '%s\n' "$@"; fi; }

COMUNS=(--rm --label "$ROTULO" --read-only --cap-drop=ALL --security-opt no-new-privileges
  --user "$(id -u):$(id -g)" -e LANG=C.UTF-8)

argv_auditor() {
  local exec_dir="$1" tag="$2"; shift 2
  local credencial=0 interativo=0 entrada=0
  while [[ $# -gt 0 && "$1" != "--" ]]; do
    case "$1" in
      --credencial) credencial=1 ;;
      --interativo) interativo=1 ;;
      --stdin) entrada=1 ;;
      *) falha "opção desconhecida no perfil auditor: $1" ;;
    esac
    shift
  done
  [[ "${1:-}" == "--" ]] || falha "faltou -- antes do comando"
  shift
  local -a a=(docker run "${COMUNS[@]}" --name "ox-auditor-$(basename "$exec_dir")"
    --tmpfs /tmp:rw,nosuid,nodev,size=1g --pids-limit 1024
    -e HOME=/tmp/home -e CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 -e DISABLE_AUTOUPDATER=1
    -e CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 -e MCP_TOOL_TIMEOUT=3700000
    -e OX_PEDIDOS=/pedidos -e OX_RESULTADOS=/resultados
    -v "$exec_dir/pacote/auditor:/auditor:ro,z"
    -v "$exec_dir/pacote/material:/material:ro,z"
    -v "$exec_dir/saida:/saida:rw,z"
    -v "$exec_dir/pedidos:/pedidos:rw,z"
    -v "$exec_dir/resultados:/resultados:ro,z"
    -w /auditor)
  if (( credencial )); then a+=(--env-file "$ENV_FILE"); fi
  if (( interativo )); then a+=(-it); elif (( entrada )); then a+=(-i); fi
  emitir "${a[@]}" "$tag" "$@"
}

argv_executor() {
  local exec_dir="$1" tag="$2"; shift 2
  local nome="ox-executor-$(basename "$exec_dir")" pedido="" entrada=0
  while [[ $# -gt 0 && "$1" != "--" ]]; do
    case "$1" in
      --nome) nome="$2"; shift ;;
      --pedido) pedido="$2"; shift ;;
      --stdin) entrada=1 ;;
      --credencial) falha "a sala de testes nunca recebe credencial" ;;
      *) falha "opção desconhecida no perfil executor: $1" ;;
    esac
    shift
  done
  [[ "${1:-}" == "--" ]] || falha "faltou -- antes do comando"
  shift
  local vendor="${OX_AUDITORIA_VENDOR:-}"
  [[ -n "$vendor" && -d "$vendor" ]] || falha "OX_AUDITORIA_VENDOR não aponta para um diretório"
  local -a a=(docker run "${COMUNS[@]}" --name "$nome" --network none
    --tmpfs /tmp:rw,nosuid,nodev,size=2g --pids-limit 4096
    -e HOME=/trabalho/home -e CARGO_HOME=/trabalho/cargo-home
    -v "$exec_dir/pacote/material:/material:ro,z"
    -v "$vendor:/deps/vendor:ro,z"
    -v "$exec_dir/trabalho:/trabalho:rw,z")
  if [[ -n "$pedido" ]]; then a+=(-v "$pedido:/pedido.sh:ro,z"); fi
  a+=(-w /trabalho)
  if (( entrada )); then a+=(-i); fi
  emitir "${a[@]}" "$tag" "$@"
}

conferir_credencial() {
  local env="$ENV_FILE"
  [[ -f "$env" ]] || falha "credencial ausente: crie $env (ver README)"
  [[ "$(stat -c %a "$env")" == "600" ]] || falha "$env precisa de permissão 600"
  # Só os nomes das variáveis são lidos aqui; o valor nunca é impresso. Exatamente uma linha útil,
  # porque o --env-file repassaria qualquer outra ao container.
  local uteis nomes
  uteis="$(grep -cvE '^[[:space:]]*(#|$)' "$env" || true)"
  nomes="$(grep -vE '^[[:space:]]*(#|$)' "$env" | cut -d= -f1 || true)"
  if [[ "$uteis" != 1 || ! "$nomes" =~ ^(CLAUDE_CODE_OAUTH_TOKEN|ANTHROPIC_API_KEY)$ ]]; then
    falha "$env deve ter uma única linha CLAUDE_CODE_OAUTH_TOKEN=… ou ANTHROPIC_API_KEY=…"
  fi
}

rodar_perfil() {
  local perfil="$1" exec_dir="$2" tag="$3"
  [[ -d "$exec_dir/pacote/auditor" && -d "$exec_dir/pacote/material" ]] || falha "pacote ausente em $exec_dir"
  local d
  for d in saida pedidos resultados trabalho; do
    [[ ! -L "$exec_dir/$d" ]] || falha "$exec_dir/$d é symlink"
    mkdir -p "$exec_dir/$d"
  done
  shift
  if [[ "$perfil" == auditor && " $* " == *" --credencial "* ]]; then conferir_credencial; fi
  local -a cmd
  # argv separado por NUL: scripts `sh -c` de várias linhas continuam um único argumento.
  mapfile -d '' -t cmd < <(ARGV_NUL=1 "argv_$perfil" "$@")
  "${cmd[@]}"
}

remover() {
  local tag="$1" ids
  ids="$(docker ps -aq --filter "label=$ROTULO" --filter "ancestor=$tag" 2>/dev/null || true)"
  [[ -z "$ids" ]] || docker rm -f $ids >/dev/null 2>&1 || true
  docker image rm -f "$tag" >/dev/null 2>&1 || true
}

limpar() {
  local ids
  ids="$(docker ps -aq --filter "label=$ROTULO")"
  [[ -z "$ids" ]] || docker rm -f $ids >/dev/null
  ids="$(docker images -q --filter "label=$ROTULO" | sort -u)"
  [[ -z "$ids" ]] || docker image rm -f $ids >/dev/null
}

case "${1:-}" in
  construir) shift; construir "$@" ;;
  rodar-auditor) shift; rodar_perfil auditor "$@" ;;
  rodar-executor) shift; rodar_perfil executor "$@" ;;
  comando-auditor) shift; argv_auditor "$@" ;;
  comando-executor) shift; argv_executor "$@" ;;
  comando-criar) shift; argv_criar "$@" ;;
  conferir-credencial) conferir_credencial; echo "credencial: formato e permissão ok" ;;
  remover) shift; remover "$@" ;;
  limpar) limpar ;;
  *) sed -n '2,24p' "$0" >&2; exit 2 ;;
esac
