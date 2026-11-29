#!/usr/bin/env bash
# Monta uma versão do site em <destino>: public/ (o que o nginx serve), api/ (função da auditoria)
# e conf/ (nginx.conf e redirects.map).
# Uso: deploy/vps/montar.sh <destino> [ref do git; padrão: origin/main]
# A versão sai do que está commitado na ref (git archive), nunca da pasta de trabalho: alteração
# local em andamento não vai para o ar por acidente.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
DEST="$1"; REF="${2:-origin/main}"
SRC="$(mktemp -d)"; trap 'rm -rf "$SRC"' EXIT
git -C "$ROOT" archive --format=tar "$REF" | tar -xf - -C "$SRC"
rm -rf "$DEST"; mkdir -p "$DEST/public" "$DEST/api" "$DEST/conf"
cd "$SRC"
# Tudo o que está na ref, menos o que não é público.
find . -type f | sed 's#^\./##' \
  | grep -vE '(^|/)\.|\.py$|^vercel\.json$|^deploy/|^api/|^landing-pages/(_dc|js|api)/|^landing-pages/(index\.html|robots\.txt|vercel\.json)$' \
  | COPYFILE_DISABLE=1 tar -cf - --no-xattrs -T - | tar -xf - -C "$DEST/public"
cp api/audit.js deploy/vps/server.js "$DEST/api/"
cp deploy/vps/nginx.conf "$DEST/conf/"
python3 -I deploy/vps/redirects.py "$DEST/conf/redirects.map" >/dev/null
git -C "$ROOT" rev-parse --short "$REF" > "$DEST/VERSAO"
echo "$(find "$DEST/public" -type f | wc -l | tr -d ' ') arquivos públicos de $REF ($(cat "$DEST/VERSAO")) em $DEST"
