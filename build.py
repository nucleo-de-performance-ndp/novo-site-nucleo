"""Converte os .dc.html do canvas (claude.ai/artifact/JiZFtqrV1Q3VgKzjLBAzbo) em páginas estáticas.
Uso: python3 build.py <pasta com os .dc.html>   (roda a partir desta pasta)"""
import re,sys,os
SRC=sys.argv[1]; D=os.path.dirname(os.path.abspath(__file__))
slug={"Home":"/","Arkhen":"/arkhen","ComoOperamos":"/como-operamos","Servicos":"/servicos","Conteudos":"/conteudos","ANucleo":"/a-nucleo","Contato":"/contato",
"Svc-MidiaPaga":"/servicos/midia-paga","Svc-SEO":"/servicos/seo","Svc-GEO":"/servicos/geo","Svc-BrandingDesign":"/servicos/branding-design","Svc-SocialConteudo":"/servicos/social-conteudo","Svc-CampanhasAtivacoes":"/servicos/campanhas-ativacoes","Svc-SitesEcommerce":"/servicos/sites-ecommerce","Svc-CRO":"/servicos/cro","Svc-CRM":"/servicos/crm-automacao","Svc-Dados":"/servicos/dados-analytics","Svc-AILabs":"/servicos/ai-labs"}
blobs=set()
for name,u in slug.items():
  s=open(f"{SRC}/{name}.dc.html",encoding="utf-8").read()
  s=s.replace('<script src="./support.js"></script>','<meta name="viewport" content="width=device-width, initial-scale=1">\n<script src="/_dc/dc-runtime.js"></script>',1)
  # medição (GA4): ver js/medicao.js
  s=re.sub(r'(<meta charset="utf-8">\n)',r'\1<script async src="/js/medicao.js"></script>\n',s,count=1)
  assert "/js/medicao.js" in s, f"{name}: <meta charset> não encontrado para inserir a medição"
  if name=="Contato":
    # leads (n8n → planilha + RD CRM): ver js/leads.js
    s=s.replace('<script async src="/js/medicao.js"></script>\n','<script async src="/js/medicao.js"></script>\n<script async src="/js/leads.js"></script>\n',1)
    envio="self.setState({ sent: true }); },"
    assert s.count(envio)==1, "Contato: o envio do formulário mudou; refaça o evento lead_contato_site e o envio do lead"
    s=s.replace(envio,"try { (window.dataLayer = window.dataLayer || []).push({ event: 'lead_contato_site', faixa_investimento: fx[st.faixa] }); } catch (err) {} "
      "try { var fm = e && (e.currentTarget || e.target); fm = fm && fm.elements; if (window.nucleoLead && fm) window.nucleoLead({ origem: 'lead_contato_site', "
      "nome: fm.nome.value, email: fm.email.value, telefone: fm.telefone.value, empresa: fm.empresa.value, cargo: fm.cargo.value, "
      "site: fm.site.value, mensagem: fm.mensagem.value, investimento: fx[st.faixa] }); } catch (err) {} "+envio,1)
    # Confirmação do envio: o canvas traz o texto do protótipo ("nada foi enviado").
    s=s.replace("pronta para envio.</span>","enviada.</span>",1).replace("Isto é um protótipo: nada foi enviado. No site publicado, este é o momento em que a mensagem chega ao time comercial e a confirmação aparece aqui.","Recebemos o seu contato. Um especialista da Núcleo vai falar com você pelo e-mail ou pelo telefone que você deixou.",1)
  blobs|=set(re.findall(r'/_blob/([0-9a-f]{32})',s))
  s=re.sub(r'/_blob/([0-9a-f]{32})',r'/img/\1.jpg',s)
  s=re.sub(r'(?<=["\'])([A-Za-z0-9_-]+)\.dc\.html',lambda m: slug[m.group(1)],s)
  open(f"{D}/index.html" if u=="/" else f"{D}{u}.html","w",encoding="utf-8").write(s)
miss=[b for b in blobs if not os.path.exists(f"{D}/img/{b}.jpg")]
print("ok; imagens faltando:",miss)
# fontes locais, preloads, imagens WebP e ajustes de celular (ver pos_build.py)
import subprocess;subprocess.run([sys.executable,os.path.join(D,"pos_build.py")],check=True)
