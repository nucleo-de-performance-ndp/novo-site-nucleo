#!/usr/bin/env bash
# Monta uma versão do site em <destino>: public/ (o que o nginx serve), api/ (função da auditoria)
# e conf/ (nginx.conf e redirects.map). Uso: deploy/vps/montar.sh <destino>
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
DEST="$1"; rm -rf "$DEST"; mkdir -p "$DEST/public" "$DEST/api" "$DEST/conf"
cd "$ROOT"
# Tudo o que está no repositório (inclusive o que ainda não foi commitado), menos o que não é público.
git ls-files -z --cached --others --exclude-standard \
  | grep -zvE '(^|/)\.|\.py$|^vercel\.json$|^deploy/|^api/|^landing-pages/(_dc|js|api)/|^landing-pages/(index\.html|robots\.txt|vercel\.json)$' \
  | while IFS= read -r -d '' f; do [ -f "$f" ] && echo "$f"; done \
  | COPYFILE_DISABLE=1 tar -cf - --no-xattrs -T - | tar -xf - -C "$DEST/public"
cp api/audit.js deploy/vps/server.js "$DEST/api/"
cp deploy/vps/nginx.conf "$DEST/conf/"
python3 -I deploy/vps/redirects.py "$DEST/conf/redirects.map" >/dev/null
echo "$(find "$DEST/public" -type f | wc -l | tr -d ' ') arquivos públicos em $DEST"
