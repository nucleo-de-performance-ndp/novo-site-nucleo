# Virada: somosnucleo.ai na VPS da Hostinger e o domínio antigo redirecionando

O site sai da Vercel (que continua como prévia, fora do Google) e passa a ser servido pela VPS
srv861921 (KVM 4, 31.97.20.17), a mesma do n8n, atrás do Traefik do `/root/docker-compose.yml`. O
nucleodeperformance.com.br, que hoje mostra o site antigo nessa mesma VPS (projeto Compose `nucleo`,
em `/opt/nucleo-sites`), passa a redirecionar cada endereço para a página equivalente no somosnucleo.ai.

```
Visitante → Traefik (HTTPS, HSTS; rede root_default, resolver mytlschallenge)
             └─ projeto Compose "somosnucleo" (/opt/somosnucleo)
                 ├─ web: nginx com /opt/somosnucleo/current/public (deploy/vps/nginx.conf)
                 └─ api: Node com api/audit.js (deploy/vps/server.js), em /api/audit
```

Não pare o projeto `nucleo`: o router do hookauto (webhooks dos formulários, inclusive os do site
novo) está no contêiner dele. Os redirects do domínio antigo passam na frente dele por prioridade.

## Antes: não muda nada para os visitantes
1. Acesso: a chave SSH de quem publica precisa estar no root da VPS. Pelo hPanel, em VPS ›
   Configurações › Chaves SSH, ou pela API da Hostinger (POST /api/vps/v1/virtual-machines/861921/ssh-keys).
2. `deploy/vps/deploy.sh local`: monta a versão e confere tudo em contêineres locais.
3. `deploy/vps/deploy.sh upload` e depois `deploy/vps/deploy.sh stage`: sobe o projeto "no escuro" e
   confere direto na VPS, com o certificado padrão do Traefik.
   Status em 28/11/2026: feito, com a conferência toda ok na VPS.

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
   nem os subdomínios (hookauto, automacao, painel, feeds...).

## Depois
- Enviar um lead de teste real pelo /contato e conferir a planilha "[NDP] leads" e o RD CRM.
- Search Console: criar a propriedade de domínio somosnucleo.ai, enviar os dois sitemaps
  (/sitemap.xml e /blog/sitemap.xml) e usar a "Mudança de endereço" a partir de nucleodeperformance.com.br.
- Google Ads: trocar a URL final dos anúncios (hoje nucleodeperformance.com.br/lp-cliente, que já
  redireciona para /contato) e acompanhar a ação "Lead - Site Núcleo".
- Meta: verificar o domínio somosnucleo.ai no Gerenciador de Negócios.

## Voltar atrás
- Domínio antigo de volta para o site antigo, na hora: `deploy/vps/deploy.sh desfaz-antigo`
  (o projeto `nucleo` continua de pé).
- Versão anterior do site novo: `deploy/vps/deploy.sh releases` e `deploy/vps/deploy.sh use <versão>`.
- somosnucleo.ai de volta para a Vercel: na GoDaddy, apontar o DNS para a Vercel.

## Publicar uma versão nova
`deploy/vps/deploy.sh upload`. A versão nova vale na hora (o nginx recarrega e a api reinicia).
A Vercel continua publicando cada commit da main como prévia.

## Blog com calendário (15 artigos por dia)
Todos os artigos ficam no repositório, cada um com a data de publicação em `blog/posts.json` ("dt").
O `montar.sh` guarda o blog completo em `blog-fonte/` e põe em `public/blog` só o que tem data até hoje
(`blog_publica.py`). Uma vez só, depois do primeiro `upload` com o calendário: `deploy/vps/deploy.sh agenda`,
que instala o cron das 00h05 (horário de São Paulo) e já publica o dia. Log: `/opt/somosnucleo/blog_publica.log`.
Novo `upload` não atrapalha: a versão nova já sai com os artigos do dia, e o cron segue na pasta `current`.

## Redirects do domínio antigo
Ficam em `deploy/vps/redirects.tsv` (endereço antigo → página nova). Os posts antigos foram casados por
título e revisados à mão. Endereço fora da lista: /blog/* vai para /blog; o resto, para a home.
