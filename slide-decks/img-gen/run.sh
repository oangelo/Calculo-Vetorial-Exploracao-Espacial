#!/usr/bin/env bash
# run.sh — o único comando que o agente chama. Sincroniza, gera no Oráculo, traz de volta.
#
#   ./run.sh cenas-cap2.tsv                       # gera e traz de volta
#   ./run.sh cenas-cap2.tsv --only c2-h1          # só o que começa com c2-h1
#   ./run.sh --fetch cenas-cap2.tsv               # só traz de volta, sem gerar
#
# DEST é o diretório local que recebe os PNG. Default: imagens do capítulo 2.
# REF é a imagem de referência (estilizar/editar uma foto existente), caminho no
# Oráculo. Manifesto com ref=y usa esta imagem; sem REF, a linha é gerada do zero.
set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SLIDES="$(cd "$HERE/.." && pwd)"
REMOTE=/mnt/Volatil/sdcpp
DEST="${DEST:-$SLIDES/capitulo-2-integrais-duplas/imagens}"

FETCH_ONLY=0
if [ "${1:-}" = "--fetch" ]; then FETCH_ONLY=1; shift; fi

MAN="${1:?uso: ./run.sh [--fetch] <manifesto.tsv> [--only prefixo]}"
shift || true
NAME="$(basename "$MAN")"

fetch_back() {
  local n=0 name _rest
  mkdir -p "$DEST"
  while IFS=$'\t' read -r name _rest; do
    case "$name" in ''|\#*) continue ;; esac
    if scp -q "oraculo:$REMOTE/out/$name.png" "$DEST/$name.png" 2>/dev/null; then
      echo "[run] ok    $name"
      n=$((n+1))
    else
      echo "[run] FALTA $name"
    fi
  done < "$HERE/$NAME"
  echo "[run] fim: $n arquivo(s) em $DEST"
}

if [ "$FETCH_ONLY" = "1" ]; then
  fetch_back
  exit 0
fi

scp -q "$HERE/$NAME" "oraculo:$REMOTE/"
echo "[run] $NAME -> $DEST"
ssh -o BatchMode=yes oraculo "cd $REMOTE && REF='${REF:-}' ./gen.sh '$NAME' $*" \
  | grep -E '^\[gen\]'
fetch_back
