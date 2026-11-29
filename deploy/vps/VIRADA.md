# Virada: somosnucleo.ai na VPS da Hostinger e o domínio antigo redirecionando

O site sai da Vercel (que continua como prévia, fora do Google) e passa a ser servido pela VPS
srv861921 (31.97.20.17), a mesma do n8n, atrás do Traefik. O nucleodeperformance.com.br, que hoje
mostra o site antigo nessa mesma VPS (stack `ndp-site`), passa a redirecionar cada endereço para a
página equivalente no somosnucleo.ai.

```
Visitante → Traefik (HTTPS, HSTS) → stack "somosnucleo"
             ├─ web: nginx com /opt/somosnucleo/current/public (deploy/vps/nginx.conf)
             └─ api: Node com api/audit.js (deploy/vps/server.js), em /api/audit
```

## Antes: não muda nada para os visitantes
1. Acesso: a chave SSH de quem publica precisa estar em `root@31.97.20.17`
   (`ssh-copy-id -i ~/.ssh/id_ed25519.pub root@31.97.20.17`).
2. `deploy/vps/deploy.sh local`: monta a versão e confere tudo em contêineres locais.
3. `deploy/vps/deploy.sh upload` e depois `deploy/vps/deploy.sh stage`: sobe a stack "no escuro" e
   confere direto na VPS, com o certificado padrão do Traefik.

## A virada
1. Na GoDaddy, em somosnucleo.ai › DNS:
   - apague o encaminhamento ou a página estacionada e os registros A de `@`;
   - crie `@  A  31.97.20.17` (TTL 600);
   - `www`: `CNAME somosnucleo.ai` (ou `A 31.97.20.17`);
   - não crie AAAA: só o IPv4 da VPS foi conferido.
2. `deploy/vps/deploy.sh live`: espera o DNS apontar só para a VPS, liga o certificado do
   Let's Encrypt no somosnucleo.ai e no www e confere tudo.
3. `deploy/vps/deploy.sh antigo` (confirme com VIRAR): o nucleodeperformance.com.br e o www passam a
   redirecionar (301) para o somosnucleo.ai, mantendo UTMs e gclid. O DNS do domínio antigo não muda,
   nem os subdomínios (hookauto, automacao, crm...).

## Depois
- Enviar um lead de teste real pelo /contato e conferir a planilha "[NDP] leads" e o RD CRM.
- Search Console: criar a propriedade de domínio somosnucleo.ai, enviar os dois sitemaps
  (/sitemap.xml e /blog/sitemap.xml) e usar a "Mudança de endereço" a partir de nucleodeperformance.com.br.
- Google Ads: trocar a URL final dos anúncios (hoje nucleodeperformance.com.br/lp-cliente, que já
  redireciona para /contato) e acompanhar a ação "Lead - Site Núcleo".
- Meta: verificar o domínio somosnucleo.ai no Gerenciador de Negócios.

## Voltar atrás
- Domínio antigo de volta para o site antigo, na hora: `deploy/vps/deploy.sh desfaz-antigo`
  (a stack `ndp-site` continua de pé).
- Versão anterior do site novo: `deploy/vps/deploy.sh releases` e `deploy/vps/deploy.sh use <versão>`.
- somosnucleo.ai de volta para a Vercel: na GoDaddy, apontar o DNS para a Vercel.

## Publicar uma versão nova
`deploy/vps/deploy.sh upload`. A versão nova vale na hora (o nginx recarrega e a api reinicia).
A Vercel continua publicando cada commit da main como prévia.

## Redirects do domínio antigo
Ficam em `deploy/vps/redirects.tsv` (endereço antigo → página nova). Os posts antigos foram casados por
título e revisados à mão. Endereço fora da lista: /blog/* vai para /blog; o resto, para a home.
