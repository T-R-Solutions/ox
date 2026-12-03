#!/usr/bin/env bash
# Roda uma rodada de auditoria independente com duas salas:
#   - sala do auditor: o Claude, sessão nova, com a credencial e SEM Bash; a única forma de
#     executar algo é a ferramenta `executar` (servidor MCP do kit);
#   - sala de testes: o broker (no host) roda cada pedido num container sem rede, sem credencial
#     e sem acesso ao parecer.
# Exige a qualificação vigente (bin/impressao.py conferir). Imagem, containers e /trabalho são
# apagados ao final; o pacote fica em execucoes/<ID>-<rN>/ para a reauditoria.
#
#   auditar.sh --task ID --rodada rN --base REV --pedido ARQ [--esclarecimentos ARQ]
#              [--proposta ARQ] [--ox CHECKOUT] [--interativo] [--alem-do-limite]
#
# Depois: revise saida/parecer.md e congele com bin/congelar.py --task ID --rodada rN [--publicar OX].
set -euo pipefail

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# O kit vive em <ox>/tools/auditor: a raiz do Ox vem da posição do kit; OX_AUDITORIA_OX e --ox
# continuam valendo para outro checkout (ou o repositório fictício da bateria).
OX_PADRAO="$(cd "$KIT/../.." && pwd)"
[[ "$(basename "$(dirname "$KIT")")" == tools && -d "$OX_PADRAO/sdd" ]] || OX_PADRAO=""
OX="${OX_AUDITORIA_OX:-$OX_PADRAO}"
TASK="" RODADA="" BASE="" PEDIDO="" ESCL="" PROP="" INTERATIVO=0 ALEM=0
uso() { sed -n '2,13p' "$0" >&2; exit 2; }
while [[ $# -gt 0 ]]; do
  case "$1" in
    --task) TASK="$2"; shift 2 ;;
    --rodada) RODADA="$2"; shift 2 ;;
    --base) BASE="$2"; shift 2 ;;
    --pedido) PEDIDO="$2"; shift 2 ;;
    --esclarecimentos) ESCL="$2"; shift 2 ;;
    --proposta) PROP="$2"; shift 2 ;;
    --ox) OX="$2"; shift 2 ;;
    --interativo) INTERATIVO=1; shift ;;
    --alem-do-limite) ALEM=1; shift ;;
    *) uso ;;
  esac
done
[[ -n "$TASK" && -n "$RODADA" && -n "$BASE" && -n "$PEDIDO" ]] || uso
[[ -n "$OX" ]] || { echo "checkout do Ox não encontrado a partir do kit: use --ox CHECKOUT" >&2; exit 2; }
[[ "$TASK" =~ ^[A-Z0-9][A-Z0-9-]*[0-9]{8}(-[0-9]+)?$ ]] || { echo "ID de task inválido: $TASK" >&2; exit 2; }
[[ "$RODADA" =~ ^r([1-9][0-9]*)$ ]] || { echo "rodada inválida: $RODADA" >&2; exit 2; }
N="${BASH_REMATCH[1]}"
# Item 9: só se audita com o kit qualificado para os componentes em uso.
python3 -I "$KIT/bin/impressao.py" conferir "$KIT/qualificacao.json" \
  || { echo "kit não qualificado para os componentes atuais: rode bin/isolamento.sh" >&2; exit 2; }
# DP-3: r1 mais até 2 reauditorias. Depois disso, decide o mantenedor.
if (( N > 3 && ! ALEM )); then
  echo "limite de 2 reauditorias atingido ($RODADA): decisão do mantenedor (use --alem-do-limite)" >&2; exit 2
fi
[[ -e "$KIT/pareceres/$TASK/$RODADA" ]] && { echo "rodada já congelada: $KIT/pareceres/$TASK/$RODADA" >&2; exit 2; }
EXEC="$KIT/execucoes/$TASK-$RODADA"
[[ ! -e "$EXEC" ]] || { echo "execução já existe: $EXEC (apague ou congele antes)" >&2; exit 2; }
"$KIT/bin/ambiente.sh" conferir-credencial >/dev/null

mkdir -p "$EXEC"
TAG="ox-auditor:$(tr 'A-Z' 'a-z' <<<"$TASK-$RODADA")"
BROKER_PID=""
limpar() {
  touch "$EXEC/broker.parar" 2>/dev/null || true
  if [[ -n "$BROKER_PID" ]]; then wait "$BROKER_PID" 2>/dev/null || true; fi
  "$KIT/bin/ambiente.sh" remover "$TAG" || true
  if [[ -d "$EXEC/trabalho" ]]; then chmod -R u+w "$EXEC/trabalho"; rm -rf "$EXEC/trabalho"; fi
  rm -f "$EXEC/broker.parar" "$EXEC/broker.pronto"
}
trap limpar EXIT

extra=()
[[ -n "$ESCL" ]] && extra+=(--esclarecimentos "$ESCL")
[[ -n "$PROP" ]] && extra+=(--proposta "$PROP")
ANTERIOR="$KIT/execucoes/$TASK-r$((N - 1))/pacote"
if (( N > 1 )); then
  [[ -d "$ANTERIOR" ]] || { echo "reauditoria sem o pacote anterior: $ANTERIOR" >&2; exit 2; }
  extra+=(--anterior "$ANTERIOR" --pareceres "$KIT/pareceres/$TASK")
fi
python3 -I "$KIT/bin/empacotar.py" criar --ox "$OX" --task "$TASK" --base "$BASE" --pedido "$PEDIDO" \
  "${extra[@]}" --saida "$EXEC/pacote"
python3 -I "$KIT/bin/empacotar.py" verificar "$EXEC/pacote" >/dev/null

OX_AUDITORIA_VENDOR="$("$KIT/bin/preparar-vendor.sh" "$EXEC/pacote" "$OX")"
export OX_AUDITORIA_VENDOR
"$KIT/bin/ambiente.sh" construir "$EXEC" "$TAG" 2> "$EXEC/montagem.log" || { tail -20 "$EXEC/montagem.log" >&2; exit 2; }

mkdir -p "$EXEC/saida" "$EXEC/pedidos" "$EXEC/resultados" "$EXEC/trabalho"
python3 -I "$KIT/bin/broker.py" --exec "$EXEC" --tag "$TAG" --preparar > "$EXEC/broker.log" 2>&1 &
BROKER_PID=$!
for _ in $(seq 1 1200); do
  [[ -f "$EXEC/broker.pronto" ]] && break
  kill -0 "$BROKER_PID" 2>/dev/null || { cat "$EXEC/broker.log" >&2; exit 2; }
  sleep 0.5
done
[[ -f "$EXEC/broker.pronto" ]] || { echo "broker não ficou pronto" >&2; exit 2; }

# Ferramentas fixadas: sem Bash, sem subagentes; execução só pela ferramenta do executor.
CLAUDE_ARGS=(--settings /auditor/settings.json --permission-mode dontAsk
  --tools "Read,Grep,Glob,Edit,Write" --disallowedTools "Bash,Agent,Task"
  --mcp-config /auditor/mcp.json --strict-mcp-config)
if (( INTERATIVO )); then
  "$KIT/bin/ambiente.sh" rodar-auditor "$EXEC" "$TAG" --credencial --interativo -- \
    sh -c 'exec claude "$@" "$(cat /auditor/prompt-inicio.txt)"' sh "${CLAUDE_ARGS[@]}"
else
  echo "auditoria em andamento (sessão nova, sem acesso ao checkout); transcrição em $EXEC/transcricao.jsonl"
  "$KIT/bin/ambiente.sh" rodar-auditor "$EXEC" "$TAG" --credencial -- \
    sh -c 'exec claude -p "$(cat /auditor/prompt-inicio.txt)" "$@"' sh "${CLAUDE_ARGS[@]}" \
    --output-format stream-json --verbose > "$EXEC/transcricao.jsonl"
fi

if [[ -s "$EXEC/saida/parecer.md" ]]; then
  echo "parecer: $EXEC/saida/parecer.md"
  echo "próximo passo: bin/congelar.py --task $TASK --rodada $RODADA --publicar $OX"
else
  echo "a sessão terminou sem $EXEC/saida/parecer.md" >&2; exit 1
fi
