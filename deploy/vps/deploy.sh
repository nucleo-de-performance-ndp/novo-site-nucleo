#!/usr/bin/env bash
# somosnucleo.ai — publicação na VPS da Hostinger (srv861921: Docker Compose atrás do Traefik do /root).
# Roteiro da virada e caminho de volta: deploy/vps/VIRADA.md
#
# uso: deploy/vps/deploy.sh <comando>
#   local          monta a versão e testa nginx + api em contêineres locais (não toca na VPS)
#   upload         envia a origin/main para /opt/somosnucleo (com o site no ar, vale na hora).
#                  Só sai o que está commitado; REF=<commit> deploy.sh upload envia outra ref.
#   publish        publica como upload, confere pelo HTTPS e restaura a versão anterior se falhar
#   stage          sobe o projeto "no escuro": responde na VPS, sem certificado real
#   live           espera o DNS do somosnucleo.ai apontar para a VPS e liga o certificado
#   antigo         nucleodeperformance.com.br e www passam a redirecionar para o somosnucleo.ai
#   desfaz-antigo  devolve o domínio antigo ao site antigo (projeto "nucleo", que fica de pé)
#   agenda         instala o cron diário que publica os artigos agendados do blog (rodar uma vez)
#   check          confere tudo direto na VPS
#   dns            mostra para onde os nomes apontam (não muda nada)
#   releases       lista as versões enviadas
#   use <versão>   volta para (ou avança até) uma versão já enviada
set -euo pipefail

AQUI="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$AQUI/../.." && pwd)"
VPS=31.97.20.17
VPS_USER=root
PROJETO=somosnucleo   # projeto Compose: contêineres somosnucleo-web-1 e somosnucleo-api-1
DIR=/opt/somosnucleo
KEEP=5
# Traefik da VPS (conferido em 28/11/2026): rede root_default, entrada websecure, resolver mytlschallenge.
# Estão fixos em docker-compose.yml, compose.live.yml e compose.antigo.yml.

ssh_vps() { ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=yes "$VPS_USER@$VPS" "$@"; }
remote() { ssh_vps "$@" </dev/null; }
confirm() { [ "${YES:-}" = 1 ] && return; read -r -p "$1 Digite '$2' para continuar: " r; [ "$r" = "$2" ] || { echo "Cancelado."; exit 1; }; }
estado() { remote "cat $DIR/estado 2>/dev/null || echo 'LIVE=0 ANTIGO=0'"; }
flag() { estado | tr ' ' '\n' | grep "^$1=" | cut -d= -f2; }

# subir <live 0|1> <antigo 0|1>: recria os contêineres com os rótulos do Traefik de cada estado.
subir() {
  local f="-f docker-compose.yml"
  [ "$1" = 1 ] && f="$f -f compose.live.yml"
  [ "$2" = 1 ] && f="$f -f compose.antigo.yml"
  remote "set -e; cd $DIR; docker compose $f up -d --wait --remove-orphans >/dev/null 2>&1 || { docker compose $f ps; exit 1; }; echo 'LIVE=$1 ANTIGO=$2' > estado"
  echo "Projeto $PROJETO: certificado do somosnucleo.ai=$1, domínio antigo redirecionando=$2"
}

conferir_vps() {
  local extra=() h p live antigo
  live="$(flag LIVE)" || return
  antigo="$(flag ANTIGO)" || return
  for h in somosnucleo.ai www.somosnucleo.ai nucleodeperformance.com.br www.nucleodeperformance.com.br; do
    for p in 80 443; do extra+=(--resolve "$h:$p:$VPS"); done
  done
  [ "$live" = 1 ] || extra+=(-k)
  CONFERIR_ANTIGO="$antigo" "$@" "$AQUI/conferir.sh" https --noproxy '*' "${extra[@]}"
}

ref_site() {
  local ref="${REF:-origin/main}"
  if [[ "$ref" == origin/* ]]; then git -C "$ROOT" fetch -q origin || return; fi
  git -C "$ROOT" rev-parse --verify --end-of-options "$ref^{commit}"
}

# Em stdout sai apenas o alvo anterior. O segundo argumento protege o rollback de
# sobrescrever outra publicação ou restauração feita durante a conferência.
ativar_release() {
  if [[ ! "$1" =~ ^[0-9]{8}-[0-9]{6}(-[0-9]+)?$ ]]; then
    echo "Identificador de versão inválido: $1" >&2
    return 1
  fi
  ssh_vps bash -s -- "$DIR" "$PROJETO" "$1" "${2:--}" <<'REMOTO'
set -euo pipefail
cd "$1"
projeto="$2"; nova="releases/$3"; esperada="$4"
exec 9>.publicacao.lock
flock 9
anterior="$(readlink current || true)"
if [ "$esperada" != - ] && [ "$anterior" != "releases/$esperada" ]; then
  echo "A versão ativa mudou durante a conferência: $anterior." >&2
  exit 1
fi

apontar() {
  test -d "$1" &&
    cp "$1"/conf/* conf/ &&
    ln -sfn "$1" current.new &&
    mv -T current.new current
}

recarregar() {
  if docker inspect "${projeto}-web-1" >/dev/null 2>&1; then
    docker exec "${projeto}-web-1" nginx -t &&
      docker exec "${projeto}-web-1" nginx -s reload &&
      docker restart "${projeto}-api-1" >/dev/null
  else
    echo "O projeto ainda não está rodando na VPS. Próximo passo: stage."
  fi
}

if apontar "$nova" && recarregar >&2; then
  printf '%s\n' "$anterior"
  exit 0
fi
if [ -n "$anterior" ] && apontar "$anterior" && recarregar >&2; then
  echo "Versão restaurada: $anterior." >&2
else
  echo "Falha ao ativar $nova. Confira a configuração e o link current na VPS." >&2
fi
exit 1
REMOTO
}

# O Let's Encrypt valida pelo DNS público: os dois nomes precisam apontar só para a VPS.
dns_ok() {
  local ok=0 ns name ips
  # Servidores de nome da GoDaddy e o resolvedor público do Google (o 1.1.1.1 não responde em algumas redes).
  for ns in $(dig +short NS somosnucleo.ai) 8.8.8.8; do
    for name in somosnucleo.ai www.somosnucleo.ai; do
      ips="$(dig +short +time=3 +tries=2 A "$name" "@$ns" | grep -E '^[0-9.]+$' | sort -u | tr '\n' ' ')"
      [ "$ips" = "$VPS " ] || ok=1
      printf '  %-20s %-24s %s\n' "$name" "$ns" "${ips:-(nenhum)}"
    done
  done
  return $ok
}

case "${1:-}" in
  local)
    ref="$(ref_site)"
    tmp="$(mktemp -d)"
    trap '
      docker rm -f ${local_web:+"$local_web"} ${local_api:+"$local_api"} >/dev/null 2>&1 || true
      docker network rm ${local_rede:+"$local_rede"} >/dev/null 2>&1 || true
      rm -rf "$tmp"
    ' EXIT
    chmod a+x "$tmp" # Permite que o processo do nginx atravesse o diretório montado no Linux.
    "$AQUI/montar.sh" "$tmp/current" "$ref"
    local_rede="$(docker network create sn-local)"
    local_api="$(docker create --name sn-local-api --network "$local_rede" --network-alias somosnucleo-api -v "$tmp:/srv/somosnucleo:ro" node:22-alpine node /srv/somosnucleo/current/api/server.js)"
    local_web="$(docker create --name sn-local-web --network "$local_rede" -p 127.0.0.1:8091:80 -v "$tmp:/srv/somosnucleo:ro" -v "$tmp/current/conf:/etc/nginx/conf.d:ro" nginx:alpine)"
    docker start "$local_api" "$local_web" >/dev/null
    for _ in $(seq 1 20); do
      status="$(curl --noproxy '*' -s -m 2 -o /dev/null -w '%{http_code}' http://127.0.0.1:8091/api/audit || true)"
      [ "$status" = 405 ] && break
      sleep 1
    done
    if [ "$status" != 405 ]; then
      docker logs "$local_web"
      docker logs "$local_api"
      exit 1
    fi
    docker exec "$local_web" nginx -t
    "$AQUI/conferir.sh" http --noproxy '*' --connect-to ::127.0.0.1:8091
    ;;
  upload|publish)
    if [ "$1" = publish ]; then
      [ "$(flag LIVE)" = 1 ] || { echo "A produção precisa estar ativa para publicar."; exit 1; }
      remote "test -d $DIR/current"
    fi
    ref="$(ref_site)"
    ver="$(date +%Y%m%d-%H%M%S)-$RANDOM"; tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
    "$AQUI/montar.sh" "$tmp/$ver" "$ref"
    n="$(find "$tmp/$ver" -type f | wc -l | tr -d ' ')"
    echo "Enviando a versão $ver ($n arquivos)..."
    COPYFILE_DISABLE=1 tar -C "$tmp/$ver" --no-xattrs -czf - . | ssh_vps "set -e; mkdir -p $DIR/releases $DIR/conf; mkdir $DIR/releases/$ver; tar -xzf - --no-same-owner -C $DIR/releases/$ver; chmod -R a+rX $DIR/releases/$ver"
    enviados="$(remote "find $DIR/releases/$ver -type f | wc -l")"
    [ "$enviados" = "$n" ] || { echo "Envio incompleto: $enviados de $n. A versão ativa não mudou."; exit 1; }
    git -C "$ROOT" archive --format=tar "$ref" deploy/vps/{docker-compose.yml,compose.live.yml,compose.antigo.yml} | ssh_vps "tar -xf - --no-same-owner --strip-components=2 -C $DIR"
    anterior="$(ativar_release "$ver")"
    echo "Versão $ver ativa em $DIR/current."
    if [ "$1" = publish ]; then
      limite=()
      if command -v timeout >/dev/null; then limite=(timeout 6m); fi
      if ! conferir_vps "${limite[@]}"; then
        if [ -n "$anterior" ] && ativar_release "${anterior#releases/}" "$ver" >/dev/null; then
          echo "A conferência falhou. Versão restaurada: $anterior." >&2
        else
          echo "A conferência falhou e a versão anterior não foi restaurada automaticamente." >&2
        fi
        exit 1
      fi
    fi
    ssh_vps flock "$DIR/.publicacao.lock" bash -s -- "$DIR" "$KEEP" <<'REMOTO'
set -euo pipefail
cd "$1/releases"
ativa="$(readlink ../current)"
ls -1d 20* | sort | head -n "-$2" | while IFS= read -r versao; do
  [ "releases/$versao" = "$ativa" ] || rm -rf -- "$versao"
done
REMOTO
    ;;
  stage)
    [ "$(flag LIVE)" = 1 ] && { echo "O somosnucleo.ai já está com certificado real; use 'live' ou 'check'."; exit 1; }
    remote "test -e $DIR/current" || { echo "Rode 'upload' antes."; exit 1; }
    subir 0 "$(flag ANTIGO)"
    for _ in $(seq 1 20); do [ "$(curl -sk -o /dev/null -m 5 -w '%{http_code}' --resolve "somosnucleo.ai:443:$VPS" https://somosnucleo.ai/robots.txt)" = 200 ] && break; sleep 3; done
    conferir_vps
    ;;
  live)
    remote "test -e $DIR/current" || { echo "Rode 'upload' antes."; exit 1; }
    for i in $(seq 1 180); do
      st="$(dns_ok)" && break
      [ "$i" = 1 ] && printf 'Aguardando o DNS do somosnucleo.ai apontar só para %s (Ctrl+C cancela sem mudar nada):\n%s\n' "$VPS" "$st"
      [ "$i" = 180 ] && { echo "O DNS não virou em 30 minutos."; exit 1; }
      sleep 10
    done
    echo "DNS conferido."
    subir 1 "$(flag ANTIGO)"
    echo "Aguardando o certificado..."
    for i in $(seq 1 40); do
      curl -s -m 10 -o /dev/null --resolve "somosnucleo.ai:443:$VPS" https://somosnucleo.ai/ && curl -s -m 10 -o /dev/null --resolve "www.somosnucleo.ai:443:$VPS" https://www.somosnucleo.ai/ && { echo "Certificado válido."; break; }
      [ "$i" = 40 ] && { echo "Certificado não emitido. Veja o log do Traefik (acme) antes de insistir."; exit 1; }
      sleep 3
    done
    conferir_vps
    ;;
  antigo)
    [ "$(flag LIVE)" = 1 ] || { echo "Ligue o somosnucleo.ai antes ('live'): o domínio antigo vai redirecionar para ele."; exit 1; }
    confirm "nucleodeperformance.com.br e www vão redirecionar para o somosnucleo.ai (o site antigo sai do ar para os visitantes)." VIRAR
    subir 1 1
    sleep 5; conferir_vps
    ;;
  desfaz-antigo)
    subir "$(flag LIVE)" 0
    echo "nucleodeperformance.com.br voltou para o site antigo (projeto nucleo)."
    ;;
  agenda)
    # Cron diário (00h05 de São Paulo): publica os artigos do blog com data de hoje. Usa o python3 da VPS
    # ou, se não houver, um contêiner python:3-alpine. Log em $DIR/blog_publica.log.
    if remote "command -v python3 >/dev/null"; then py="python3"; else py="docker run --rm -v $DIR:$DIR -w $DIR/current python:3-alpine python3"; fi
    linha="5 3 * * * cd $DIR/current && $py -I blog_publica.py blog-fonte public/blog >> $DIR/blog_publica.log 2>&1"
    remote "(crontab -l 2>/dev/null | grep -v 'blog_publica.py'; echo '$linha') | crontab - && crontab -l | grep blog_publica"
    remote "cd $DIR/current && $py -I blog_publica.py blog-fonte public/blog"
    echo "Agendado: todo dia às 00h05 (03h05 UTC) o blog publica os artigos com data do dia."
    ;;
  check) conferir_vps ;;
  dns) dns_ok && echo "somosnucleo.ai e www já apontam só para $VPS." || echo "Ainda não apontam só para $VPS." ;;
  releases) remote "cd $DIR && echo \"ativa: \$(readlink current)\" && ls -1 releases" ;;
  use)
    [ -n "${2:-}" ] || { echo "uso: deploy.sh use <versão>"; exit 1; }
    ativar_release "$2" >/dev/null
    echo "ativa: releases/$2"
    ;;
  *) sed -n '2,16p' "$0"; exit 1 ;;
esac
