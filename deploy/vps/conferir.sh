#!/usr/bin/env bash
# Confere o somosnucleo.ai e os redirects do domínio antigo, onde quer que estejam rodando.
# uso: deploy/vps/conferir.sh <http|https> [opções extras do curl]
#   local:  conferir.sh http  --connect-to ::127.0.0.1:8090
#   VPS:    conferir.sh https --resolve <nome>:443:31.97.20.17 ... [-k enquanto não há certificado real]
set -uo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$AQUI/../.." && pwd)"
ESQ="$1"; shift
C=(curl -s -m 30 "$@")
NOVO="$ESQ://somosnucleo.ai"; ANTIGO="$ESQ://nucleodeperformance.com.br"
FALHAS=0
ok()  { printf '  ok    %s\n' "$1"; }
bad() { printf '  FALHA %s\n' "$1"; FALHAS=$((FALHAS+1)); }
igual() { [ "$2" = "$3" ] && ok "$1" || bad "$1 (esperado: $3 | veio: $2)"; }
codigo() { "${C[@]}" -o /dev/null -w '%{http_code}' "$1"; }
destino() { "${C[@]}" -o /dev/null -w '%{http_code} %{redirect_url}' "$1"; }
cabecalhos() { "${C[@]}" -o /dev/null -D - "$@" | tr -d '\r' | tr 'A-Z' 'a-z'; }

echo "== somosnucleo.ai"
# Todas as páginas dos dois sitemaps, menos os artigos do blog agendados para depois de hoje
urls=(); while read -r u; do urls+=(-o /dev/null "$NOVO${u#https://somosnucleo.ai}"); done < <(cat "$ROOT/sitemap.xml" "$ROOT/blog/sitemap.xml" | grep -oE '<loc>[^<]+' | sed 's/<loc>//' | grep -Fxv -f <(python3 -I -c 'import json,sys,datetime; h=(datetime.datetime.utcnow()-datetime.timedelta(hours=3)).date().isoformat(); [print("https://somosnucleo.ai/blog/"+p["s"]+"/") for p in json.load(open(sys.argv[1])) if p["dt"]>h]' "$ROOT/blog/posts.json"))
res="$("${C[@]}" -w '%{http_code} %{url_effective}\n' "${urls[@]}")"; erradas="$(printf '%s\n' "$res" | grep -cv '^200 ' || true)"
[ "$erradas" = 0 ] && ok "$(( ${#urls[@]} / 3 )) páginas dos sitemaps respondem 200" || { bad "$erradas páginas dos sitemaps sem 200"; printf '%s\n' "$res" | grep -v '^200 ' | head -5; }
for p in /auditoria-seo /captura /vsl /blog /blog/ /blog/aeo /blog/aeo/ /blog/categoria/seo-para-receita /blog/feed.xml /js/medicao.js /js/leads.js /css/nucleo.css /_dc/react.js /favicon.svg /robots.txt; do
  igual "$p" "$(codigo "$NOVO$p")" 200
done
igual "/contato.html → /contato" "$(destino "$NOVO/contato.html?a=1")" "301 $NOVO/contato?a=1"
igual "/contato/ → /contato" "$(destino "$NOVO/contato/")" "301 $NOVO/contato"
igual "/index.html → /" "$(destino "$NOVO/index.html")" "301 $NOVO/"
igual "/blog/aeo.html → /blog/aeo" "$(destino "$NOVO/blog/aeo.html")" "301 $NOVO/blog/aeo"
igual "/landing-pages/vsl → /vsl" "$(destino "$NOVO/landing-pages/vsl")" "301 $NOVO/vsl"
"${C[@]}" "$NOVO/vsl" | grep '<title>O maior case de GEO' >/dev/null && ok "/vsl é a landing" || bad "/vsl não é a landing"
"${C[@]}" "$NOVO/contato" | grep 'src="/js/leads.js"' >/dev/null && ok "/contato carrega o envio de leads" || bad "/contato sem js/leads.js"
"${C[@]}" "$NOVO/" | grep 'name="robots" content="noindex' >/dev/null && bad "home com noindex" || ok "home sem noindex"
"${C[@]}" "$NOVO/" | grep 'href="/privacidade"' >/dev/null && ok "rodapé leva à política de privacidade" || bad "rodapé sem o link da política de privacidade"
for p in /build.py /pos_build.py /vercel.json /.gitignore /.vercelignore /api/audit.js /deploy/vps/nginx.conf /landing-pages/js/medicao.js /landing-pages/index.html /404.html; do
  igual "$p não é público" "$(codigo "$NOVO$p")" 404
done
igual "página inexistente: 404" "$(codigo "$NOVO/pagina-que-nao-existe")" 404
"${C[@]}" "$NOVO/pagina-que-nao-existe" | grep 'Esta página não' >/dev/null && ok "404 com a página do site" || bad "404 sem a página do site"
igual "/api/audit GET" "$(codigo "$NOVO/api/audit")" 405
igual "/api/audit sem URL" "$("${C[@]}" -X POST -H 'Content-Type: application/json' -d '{}' "$NOVO/api/audit")" '{"error":"Informe uma URL."}'
h="$(cabecalhos -H 'Accept-Encoding: gzip' "$NOVO/")"
grep -q '^x-robots-tag' <<<"$h" && bad "X-Robots-Tag na produção" || ok "sem X-Robots-Tag"
grep -q '^content-encoding: gzip' <<<"$h" && ok "gzip" || bad "sem gzip"
grep -q '^cache-control: no-cache' <<<"$h" && ok "HTML revalidado sempre" || bad "cache do HTML"
# Assinatura de e-mail: 200 direto, tipo certo e o arquivo idêntico ao do git (nada de conversão).
for a in assinatura-cartao.gif:image/gif assinatura-traco.png:image/png; do
  f="${a%%:*}"; t="${a#*:}"
  igual "/assinatura/$f" "$("${C[@]}" -o /dev/null -w '%{http_code} %{content_type}' "$NOVO/assinatura/$f")" "200 $t"
  [ "$("${C[@]}" "$NOVO/assinatura/$f" | shasum -a 256 | cut -d' ' -f1)" = "$(shasum -a 256 < "$ROOT/assinatura/$f" | cut -d' ' -f1)" ] && ok "/assinatura/$f idêntico ao do git" || bad "/assinatura/$f diferente do git"
done
h="$(cabecalhos "$NOVO/fonts/outfit-latin.woff2")"; grep -q '^cache-control: public, max-age=31536000, immutable' <<<"$h" && ok "fontes em cache longo" || bad "cache das fontes"
if [ "$ESQ" = https ]; then
  h="$(cabecalhos "$NOVO/")"
  grep -q '^strict-transport-security' <<<"$h" && ok "HSTS" || bad "sem HSTS"
  igual "http → https" "$(curl -s -m 20 "$@" -o /dev/null -w '%{http_code} %{redirect_url}' http://somosnucleo.ai/contato)" "301 https://somosnucleo.ai/contato"
fi
igual "www → domínio principal" "$(destino "$ESQ://www.somosnucleo.ai/contato?utm_source=x")" "301 https://somosnucleo.ai/contato?utm_source=x"

# O domínio antigo só é conferido quando já redireciona (CONFERIR_ANTIGO=1; padrão: 1).
if [ "${CONFERIR_ANTIGO:-1}" = 1 ]; then
echo "== nucleodeperformance.com.br → somosnucleo.ai"
igual "anúncio de SEO (/lp-cliente, utm_campaign=seo) → auditoria" "$(destino "$ANTIGO/lp-cliente?utm_source=google&utm_medium=cpc&utm_campaign=seo&utm_term=agencia%20de%20seo&gclid=teste")" "301 https://somosnucleo.ai/auditoria-seo?utm_source=google&utm_medium=cpc&utm_campaign=seo&utm_term=agencia%20de%20seo&gclid=teste"
igual "anúncio de Mídia Paga (/lp-cliente, utm_campaign=midia-paga) → auditoria" "$(destino "$ANTIGO/lp-cliente?utm_source=google&utm_medium=cpc&utm_campaign=midia-paga&gclid=teste")" "301 https://somosnucleo.ai/auditoria-seo?utm_source=google&utm_medium=cpc&utm_campaign=midia-paga&gclid=teste"
igual "/lp-cliente com outra campanha → contato" "$(destino "$ANTIGO/lp-cliente?utm_campaign=outra")" "301 https://somosnucleo.ai/contato?utm_campaign=outra"
igual "/lp-cliente-2 com utm_campaign=seo continua no contato" "$(destino "$ANTIGO/lp-cliente-2?utm_campaign=seo")" "301 https://somosnucleo.ai/contato?utm_campaign=seo"
igual "/lp-cliente/" "$(destino "$ANTIGO/lp-cliente/")" "301 https://somosnucleo.ai/contato"
igual "www do domínio antigo" "$(destino "$ESQ://www.nucleodeperformance.com.br/contrate-seo")" "301 https://somosnucleo.ai/servicos/seo"
igual "post com acento no endereço" "$(destino "$ANTIGO/blog/como-acelerar-o-ciclo-de-vendas-em-neg%C3%B3cios-b2b")" "301 https://somosnucleo.ai/blog/pipeline-de-vendas"
igual "post desconhecido → /blog" "$(destino "$ANTIGO/blog/post-que-nao-existe")" "301 https://somosnucleo.ai/blog"
igual "endereço desconhecido → home" "$(destino "$ANTIGO/qualquer-coisa?x=1")" "301 https://somosnucleo.ai/?x=1"
# Cada endereço do redirects.tsv redireciona para o destino previsto, e o destino responde 200.
n=0; while IFS=$'\t' read -r velho novo; do
  case "$velho" in \#*|'') continue;; esac
  enc="$(python3 -I -c 'import sys,urllib.parse; print(urllib.parse.quote(sys.argv[1]))' "$velho")"
  r="$(destino "$ANTIGO$enc")"
  [ "$r" = "301 https://somosnucleo.ai$novo" ] || { bad "$velho → $r (esperado $novo)"; continue; }
  [ "$(codigo "$NOVO$novo")" = 200 ] || { bad "destino $novo não responde 200"; continue; }
  n=$((n+1))
done < "$AQUI/redirects.tsv"
ok "$n endereços antigos redirecionam para páginas que respondem 200"
else
  echo "== nucleodeperformance.com.br: ainda no site antigo (não conferido)"
fi

[ "$FALHAS" = 0 ] && echo "Tudo certo." || { echo "$FALHAS falha(s)."; exit 1; }
