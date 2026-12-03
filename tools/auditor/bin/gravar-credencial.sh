#!/usr/bin/env bash
# Grava a credencial da sala do auditor em KIT/.env sem nunca exibir o valor.
#
#   bin/gravar-credencial.sh [--substituir]
#
# Rode num terminal próprio, fora de sessões de agente (o valor não pode passar por transcrição):
#   1. claude setup-token        (autorize no navegador e copie o token dedicado)
#   2. bin/gravar-credencial.sh  (cole o token quando pedido; nada aparece na tela)
#
# Resultado: uma única linha CLAUDE_CODE_OAUTH_TOKEN=<token>, modo 600, gravada de forma atômica e
# conferida por bin/ambiente.sh conferir-credencial. Recusa sobrescrever um .env existente sem
# --substituir. O token também pode vir pela entrada padrão (sem terminal), nunca por argumento.
set -euo pipefail

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="${OX_AUDITORIA_ENV:-$KIT/.env}"
SUBSTITUIR=0
case "${1:-}" in
  "") ;;
  --substituir) SUBSTITUIR=1 ;;
  *)
    if [[ "$1" =~ ^sk-ant- || ${#1} -ge 40 ]]; then
      # O valor nunca é repetido. Como argumento, ele já ficou no histórico do shell.
      echo "recusado: não passe o token como argumento. Ele já ficou no histórico do shell:" >&2
      echo "  revogue-o em https://claude.ai/settings/claude-code, apague a linha do histórico," >&2
      echo "  gere outro e rode bin/gravar-credencial.sh SEM argumento (o token é pedido no prompt)." >&2
    else
      echo "uso: gravar-credencial.sh [--substituir]   (o token é pedido no prompt, nunca por argumento)" >&2
    fi
    exit 2 ;;
esac

if [[ -e "$ENV_FILE" || -L "$ENV_FILE" ]] && (( ! SUBSTITUIR )); then
  echo "já existe: $ENV_FILE (use --substituir para trocar o token)" >&2; exit 2
fi
[[ ! -L "$ENV_FILE" ]] || { echo "recuso symlink: $ENV_FILE" >&2; exit 2; }

if [[ -t 0 ]]; then printf 'Cole o token dedicado (não aparece na tela) e tecle Enter: ' >&2; fi
token=""
IFS= read -rs token || true
if [[ -t 0 ]]; then echo >&2; fi
# Tolera o fim de linha colado junto; o resto precisa ser um único token sem espaços.
token="${token%$'\r'}"
if [[ -z "$token" ]]; then echo "nenhum token informado; nada gravado" >&2; exit 2; fi
if [[ ! "$token" =~ ^[A-Za-z0-9_.-]{20,}$ ]]; then
  unset token
  echo "o valor colado não parece um token (espaços, aspas, 'CLAUDE_CODE_OAUTH_TOKEN=' ou curto demais); nada gravado" >&2
  exit 2
fi

tmp="$(umask 077; mktemp "$(dirname "$ENV_FILE")/.env.tmp-XXXXXX")"
trap 'rm -f "$tmp"' EXIT
printf 'CLAUDE_CODE_OAUTH_TOKEN=%s\n' "$token" > "$tmp"
unset token
chmod 600 "$tmp"
mv -f "$tmp" "$ENV_FILE"
trap - EXIT
OX_AUDITORIA_ENV="$ENV_FILE" "$KIT/bin/ambiente.sh" conferir-credencial
echo "gravado: $ENV_FILE (o valor não foi exibido)"
