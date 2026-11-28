"""Converte os .dc.html do canvas (claude.ai/artifact/JiZFtqrV1Q3VgKzjLBAzbo) em páginas estáticas.
Uso: python3 build.py <pasta com os .dc.html>   (roda a partir desta pasta)"""
import re,sys,os
SRC=sys.argv[1]; D=os.path.dirname(os.path.abspath(__file__))
slug={"Home":"/","Arkhen":"/arkhen","ComoOperamos":"/como-operamos","Servicos":"/servicos","Conteudos":"/conteudos","ANucleo":"/a-nucleo","Contato":"/contato",
"Svc-MidiaPaga":"/servicos/midia-paga","Svc-SEO":"/servicos/seo","Svc-GEO":"/servicos/geo","Svc-BrandingDesign":"/servicos/branding-design","Svc-SocialConteudo":"/servicos/social-conteudo","Svc-CampanhasAtivacoes":"/servicos/campanhas-ativacoes","Svc-SitesEcommerce":"/servicos/sites-ecommerce","Svc-CRO":"/servicos/cro","Svc-CRM":"/servicos/crm-automacao","Svc-Dados":"/servicos/dados-analytics","Svc-AILabs":"/servicos/ai-labs"}
blobs=set()
for name,u in slug.items():
  s=open(f"{SRC}/{name}.dc.html",encoding="utf-8").read()
  s=s.replace('<script src="./support.js"></script>','<meta name="robots" content="noindex, nofollow, noarchive">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<script src="/_dc/dc-runtime.js"></script>',1)
  blobs|=set(re.findall(r'/_blob/([0-9a-f]{32})',s))
  s=re.sub(r'/_blob/([0-9a-f]{32})',r'/img/\1.jpg',s)
  s=re.sub(r'(?<=["\'])([A-Za-z0-9_-]+)\.dc\.html',lambda m: slug[m.group(1)],s)
  open(f"{D}/index.html" if u=="/" else f"{D}{u}.html","w",encoding="utf-8").write(s)
miss=[b for b in blobs if not os.path.exists(f"{D}/img/{b}.jpg")]
print("ok; imagens faltando:",miss)
