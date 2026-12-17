"""Passo de performance e responsividade aplicado às páginas já geradas.

Roda depois do build.py (que o chama no fim) e depois de regenerar o blog ou as landings:
    python3 pos_build.py

É idempotente: pode rodar quantas vezes for, o resultado é o mesmo. O que faz em cada página:
  1. tira as fontes do Google e liga as fontes hospedadas em /fonts (regras em /css/nucleo.css);
  2. põe no <head> o ícone, o preload das fontes e, nas páginas do canvas, o preload do React;
  3. troca as imagens JPG por WebP com srcset, carregadas só quando chegam perto da tela;
  4. na home, sorteia o retrato do hero já no <head> e o baixa com prioridade (18 retratos RH,
     recortados, luz suave e olhar para o título e o botão, em img/retratos/v3);
  5. no rodapé, põe o link "Blog" (/blog) logo depois de "Conteúdos" (/conteudos);
  6. tira os "Fale com a Núcleo" repetidos no meio das seções: ficam o do cabeçalho, o da abertura
     e o do fechamento (o WhatsApp flutuante segue em todas as páginas do canvas);
  7. liga as interações de js/mobile.js: menu do cabeçalho no celular e, na home, as cenas presas
     à rolagem do celular e a "Pergunte à Luna" (celular e desktop);
  9. na home, liga no celular as cenas presas à rolagem (antes só acima de 900px);
  10. em A Núcleo, marca o manifesto (classe nd-manifesto) para ele ganhar hierarquia de leitura;
  11. nas páginas do canvas (fora as landings), o espaço vertical grande das seções vira o ritmo
      único var(--nd-r) (64px no celular a 108px no desktop);
  8. em A Núcleo, põe a foto do Gabriel Müller (img/equipe) no lugar do arco com as iniciais;
  12. na home, a faixa de clientes mostra as logos (img/clientes) no lugar dos nomes;
  13. SEO das páginas do canvas (SEO_DADOS): title, description, canonical, robots, Open Graph e
      Twitter com a imagem de img/og (feita pelo og_imagens.py; rode-o antes se mudar um texto) e JSON-LD;
  14. tira do ar os textos provisórios entre colchetes, as seções "Prova" e as que só tinham "Espaço reservado";
  15. em Conteúdos, os cartões ilustrativos viram artigos reais do blog; o link "Área do cliente" sai;
  16. faixa de logos logo abaixo da abertura e, em seguida, os cases da planilha de ajustes (CASOS);
  17. textos da planilha de ajustes (TEXTOS_PLANILHA), etiquetas de canais de Mídia paga e aviso de ensaios.
  22. na home, a Lua 3D (js/lua.js) vai para trás da palavra "Luna", na seção "Pergunte à Luna".
  23. no rodapé, os ícones do Instagram, LinkedIn, TikTok e X ao lado do © (REDES), e sameAs no JSON-LD da organização.
O blog: blog_indices.py refaz sitemap, feed e llms.txt a partir de blog/posts.json; depois de mudar
blog/_app.html ou posts.json, as páginas do blog precisam ser pré-renderizadas de novo.
Os ajustes de layout para celular ficam em /css/nucleo.css.
"""
import glob
import html
import json
import os
import re

D = os.path.dirname(os.path.abspath(__file__))
INI, FIM = "<!--nucleo:head-->", "<!--/nucleo:head-->"

REACT = (
    '<link rel="preload" as="script" href="/_dc/react.js" crossorigin="anonymous" '
    'integrity="sha384-DGyLxAyjq0f9SPpVevD6IgztCFlnMF6oW/XQGmfe+IsZ8TqEiDrcHkMLKI6fiB/Z">\n'
    '<link rel="preload" as="script" href="/_dc/react-dom.js" crossorigin="anonymous" '
    'integrity="sha384-gTGxhz21lVGYNMcdJOyq01Edg0jhn/c22nsx0kyqP0TxaV5WVdsSH1fSDUf5YJj1">\n'
)
FONTES = "".join(
    f'<link rel="preload" href="/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>\n'
    for f in ("bricolage-grotesque-latin", "outfit-latin", "instrument-serif-italic-latin")
)
# Home: o retrato do hero era sorteado entre os retratos de img/retratos (família RH do banco de
# imagens v1.4: luz suave, sem sombra no rosto, olhar para o título e o botão). Sorteado aqui, o
# navegador já o baixa com prioridade, sem esperar o React montar a página; no celular vai a
# versão menor (-m). O canvas ainda traz 12 retratos em v2, com escala por retrato: o passo 4 troca.
# Desde 01/12/2026 a home não sorteia mais: fica só o r01 (a loira de cabelo ao vento, sorrindo).
# Os outros 11 continuam em img/retratos/v4 e no banco de imagens, fora do ar.
RETRATO_FIXO = 1
RETRATO = (
    "<script>(function(){var n=" + str(RETRATO_FIXO) + ","
    "m=Math.min(screen.width,window.innerWidth)<=900,l=document.createElement('link');"
    "window.__ndRet=n;window.__ndRetM=m;l.rel='preload';l.as='image';l.fetchPriority='high';"
    "l.href='/img/retratos/v4/r'+(n<10?'0':'')+n+(m?'-m':'')+'.webp';"
    "document.head.appendChild(l)})()</script>\n"
)
RET_A = "this._ret = 1 + Math.floor(Math.random() * 12);"
RET_B = "this._ret = window.__ndRet || " + str(RETRATO_FIXO) + ";"
RET_VELHO = re.compile(r"this\._ret = window\.__ndRet \|\| (?:\(1 \+ Math\.floor\(Math\.random\(\) \* \d+\)\)|\d+);")
ESCALA_A = "background-size: auto \" + ({ 5: 89, 9: 89, 2: 90, 4: 90, 12: 90 }[this._ret] || 94) + \"%;"
ESCALA_B = "background-size: auto 86%;"
URL_A = """this._ret + ".webp');"""
URL_B = """this._ret + (window.__ndRetM ? '-m' : '') + ".webp');"""

FAVICON = (
    '<link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml">\n'
    '<link rel="icon" href="/favicon-32.png?v=2" sizes="32x32" type="image/png">\n'
    '<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2">\n'
)

LUA = "67404ecea1b26402059bed8150e20b38"


def imagem(m):
    tag, h = m.group(0), m.group(1)
    if not os.path.exists(f"{D}/img/{h}.webp"):
        return tag
    if h == LUA:
        srcset, sizes = f"/img/{h}-m.webp 560w, /img/{h}.webp 1000w", "(max-width: 900px) 100vw, 40vw"
    elif os.path.exists(f"{D}/img/{h}-l.webp"):
        srcset = f"/img/{h}-m.webp 760w, /img/{h}-l.webp 1080w, /img/{h}.webp 1400w"
        sizes = "(max-width: 900px) 92vw, 55vw"
    else:
        srcset, sizes = f"/img/{h}-m.webp 760w, /img/{h}.webp 903w", "(max-width: 900px) 92vw, 40vw"
    # loading vem antes do src: o React aplica os atributos na ordem, e com o src primeiro
    # o navegador começa a baixar a imagem antes de saber que ela é "lazy".
    novo = f'<img loading="lazy" decoding="async" sizes="{sizes}" srcset="{srcset}" src="/img/{h}.webp"'
    return re.sub(r'<img (?:loading="lazy" decoding="async" sizes="[^"]*" srcset="[^"]*" )?src="/img/[0-9a-f]{32}\.(?:jpg|webp)"(?: srcset="[^"]*")?(?: sizes="[^"]*")?(?: loading="lazy")?(?: decoding="async")?', novo, tag, count=1)


def pagina(caminho):
    s = o = open(caminho, encoding="utf-8").read()
    if "<head>" not in s:
        return False
    # 1. fontes do Google saem (preconnect e folha), no <head> ou no <helmet> do canvas
    s = re.sub(r'<link[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>\s*', "", s)
    # 2. bloco do <head>, sempre recriado
    s = re.sub(re.escape(INI) + r".*?" + re.escape(FIM) + r"\n?", "", s, flags=re.S)
    canvas = "/_dc/dc-runtime.js" in s
    home = os.path.relpath(caminho, D) == "index.html"
    bloco = INI + "\n"
    # favicon: o ícone redondo do pacote da identidade (04-avatar-e-icone); tira qualquer ícone
    # antigo da página (o blog trazia um embutido em data:) e põe o conjunto completo no bloco
    s = re.sub(r'<link rel="(?:icon|shortcut icon|apple-touch-icon)"[^>]*>\s*', "", s)
    bloco += FAVICON
    bloco += FONTES + '<link rel="stylesheet" href="/css/nucleo.css">\n'
    if canvas:
        bloco += REACT
    if home:
        bloco += RETRATO
        # a lua da "Pergunte à Luna" vira uma Lua 3D que gira (js/lua.js; texturas em img/lua)
        bloco += '<script defer src="/js/lua.js"></script>\n'
    rel = os.path.relpath(caminho, D)
    if not rel.startswith("landing-pages/") and rel not in ("404.html", "privacidade.html"):
        bloco += '<script defer src="/js/mobile.js"></script>\n'
    bloco += FIM + "\n"
    s, n = re.subn(r'(<meta charset="?utf-8"?\s*/?>\n?)', lambda m: m.group(1) + bloco, s, count=1, flags=re.I)
    if not n:
        s = s.replace("<head>", "<head>" + bloco, 1)
    # 3. imagens
    s = re.sub(r'<img [^>]*?src="/img/([0-9a-f]{32})\.(?:jpg|webp)"[^>]*>', imagem, s)
    # 4. retrato da home
    if home:
        s = s.replace(RET_A, RET_B)
        s = RET_VELHO.sub(lambda m: RET_B, s)
        if URL_B not in s:
            s = s.replace(URL_A, URL_B)
        s = s.replace("/img/retratos/v2/r", "/img/retratos/v4/r").replace("/img/retratos/v3/r", "/img/retratos/v4/r")
        s = s.replace(ESCALA_A, ESCALA_B)
    # 5. rodapé: "Conteúdos" leva a /conteudos e "Blog" vem logo depois, levando a /blog
    s = re.sub(r'(<nav aria-label="Rodapé".*?</nav>)', rodape, s, flags=re.S)
    # 8. A Núcleo: a foto do Gabriel Müller entra no lugar do arco com as iniciais
    s = GM_VAZIO.sub(GM_FOTO, s)
    # 9. home: as cenas presas à rolagem também valem no celular (o layout de celular fica no
    #    css/nucleo.css e o js/mobile.js completa); "reduzir movimento" continua desligando tudo
    if home:
        s = s.replace("this._reduce || vw < 900 || vh > 1500", "this._reduce || vh > 1500")
    # 10. A Núcleo: marca o texto do manifesto, para o css/nucleo.css dar hierarquia a ele
    s = s.replace(MANIFESTO, 'class="nd-manifesto" ' + MANIFESTO) if 'class="nd-manifesto"' not in s else s
    # 11. ritmo único entre seções (páginas do canvas, fora as landings): o espaço vertical das
    #     seções que passava de 84px vira var(--nd-r), definida no css/nucleo.css
    if canvas and not rel.startswith("landing-pages/"):
        s = re.sub(r'<section[^>]*>', ritmo, s)
    # 12. a faixa de clientes mostra as logos (img/clientes/) no lugar dos nomes, em todas as páginas
    s = FAIXA.sub(faixa_de_logos, s)
    # 6. "Fale com a Núcleo" repetidos no meio das seções
    s = tirar_ctas_do_meio(s)
    # 14. textos provisórios: o que tem dado real entra, o que não tem sai do ar
    if canvas:
        s = sem_provisorios(s)
    # não existe área do cliente: o link (cabeçalho e rodapé, site e blog) levava ao formulário de contato
    s = re.sub(r'<a href="/contato"[^>]*>Área do cliente</a>\n?', "", s)
    if rel == "conteudos.html":
        s = conteudos_reais(s)
    # 16 e 17. cases e textos da planilha de ajustes; a faixa de logos sobe para logo abaixo da abertura
    if canvas and not rel.startswith("landing-pages/"):
        s = textos_planilha(rel, s)
        s = topo_com_casos(rel, s)
    # 18. home: "Resultados que já assinamos" refeita (arcos com o logo do cliente) e levada para o fim,
    #     antes de "Fale com a Núcleo". Os parceiros aparecem antes do Arkhen.
    if rel == "index.html":
        s = parceiros_home(resultados_home(s))
    # 19. faixas de faturamento das landings sem sobreposição (50 a 99 mil, 100 a 499 mil, 500 a 999 mil…)
    if rel.startswith("landing-pages/"):
        s = faixas_landings(s)
    # 21. AI Labs: a Solabs aparece só como "Solabs", sem "Tecnologia & Inovação"
    if rel == "servicos/ai-labs.html":
        s = re.sub(r"Solabs Tecnologia (?:&amp;|&) Inovação", "Solabs", s)
    # 20. Arkhen: a pergunta sobre acesso aos dados diz que o tratamento respeita a LGPD
    if rel == "arkhen.html":
        s = re.sub(r"usadas apenas na sua operação\.(?! O tratamento)", "usadas apenas na sua operação. O tratamento dos dados respeita a LGPD.", s)
    # 22. home, "Pergunte à Luna": a Lua sai do canto do cartão e vai para trás da palavra "Luna"
    if rel == "index.html":
        s = luna_home(s)
    # 23. redes sociais: ícones no rodapé e sameAs no JSON-LD do blog (o das páginas do canvas vem do ORG)
    s = redes_rodape(s)
    if rel.startswith("blog/"):
        s = redes_ld_blog(s)
    # 13. SEO: title, description, canonical, Open Graph com imagem (img/og, feita pelo og_imagens.py) e JSON-LD
    s = seo(rel, s)
    if s != o:
        open(caminho, "w", encoding="utf-8").write(s)
    return s != o


# 22. Home, "Pergunte à Luna". No canvas, a lua era uma imagem pequena no alto do cartão de perguntas,
# longe do nome, e a coluna da esquerda descia alinhada pela base, com um vazio rosa em cima. Aqui a
# lua (agora a Lua 3D do js/lua.js) vai para trás da palavra "Luna", que passa na frente dela; as
# classes nd-luna-* dão ao css/nucleo.css o resto do desenho (cartão como conversa, emendas do título).
LUNA_LUA = re.compile(r'<div style="align-self: flex-end; width: 46%; aspect-ratio: 1 / 1; border-radius: 50%; '
                      r'overflow: hidden; background: #001B2E;">(<img [^>]*' + LUA + r'[^>]*>)</div>\n?')
LUNA_H2 = re.compile(r'<h2 class="nd-reveal" style="([^"]*)">Luna</h2>')


def luna_home(s):
    if 'class="nd-luna-titulo"' in s:
        return s
    m = LUNA_LUA.search(s)
    assert m, "home: a lua da seção Luna mudou no canvas; refaça o passo 22 (luna_home)"
    s = s[:m.start()] + s[m.end():]
    lua = '<div class="nd-luna-lua" aria-hidden="true" style="border-radius: 50%; overflow: hidden; background: #001B2E;">' + m.group(1) + '</div>'
    s, n = LUNA_H2.subn(lambda h: '<div class="nd-luna-titulo">' + lua + '<h2 class="nd-reveal" style="' + h.group(1) + '">Luna</h2></div>', s, count=1)
    assert n == 1, "home: o título Luna mudou no canvas; refaça o passo 22 (luna_home)"
    s = s.replace('<section style="position: relative; background: #FF8DC6; color: #001B2E;', '<section class="nd-luna" style="position: relative; background: #FF8DC6; color: #001B2E;', 1)
    return s


# (arquivo, nome, proporção largura/altura) — as logos ficam em azul-marinho, sem Correios
CLIENTES = [("bblend", "B.blend", 2.74), ("dhl", "DHL", 6.68), ("flamengo", "Flamengo", 1.0),
            ("taipe", "Taípe", 2.17), ("dream-store", "Dream Store", 0.95), ("american-pet", "American Pet", 1.32),
            ("marvel", "Marvel", 2.21), ("remax", "RE/MAX", 3.7), ("meu-rodape", "Meu Rodapé", 2.76),
            ("sellbie", "Sellbie", 1.12), ("ie", "IE", 1.05), ("fluminense", "Fluminense", 0.91)]
FAIXA = re.compile(r'(<section aria-label="Empresas que atendemos"[^>]*>\s*<div[^>]*>).*?(</div>\s*</section>)', re.S)
TRACO = '<span aria-hidden="true" style="width: 14px; height: 3px; background: #FF8DC6; transform: rotate(-43deg); display: block;"></span>'


def faixa_de_logos(m):
    def logo(arq, nome, r, copia):
        # logo larga fica mais baixa e logo quadrada mais alta, para todas pesarem parecido
        h = max(24, min(46, round(56 / r ** 0.4)))
        alt = "" if copia else nome
        return (f'<img class="nd-logo" src="/img/clientes/{arq}.webp" alt="{alt}" width="{round(h * r)}" height="{h}" '
                f'decoding="async" style="--h: {h}px;">')
    lista = "".join(logo(*c, 0) + TRACO for c in CLIENTES)
    copia = "".join(logo(*c, 1) + TRACO for c in CLIENTES)
    return m.group(1) + "\n" + lista + "\n" + copia + "\n" + m.group(2)


# rel: (url, título, descrição, texto da imagem, rótulo da imagem, tipo)
SEO_DADOS = {
 "index.html": ("/", "Núcleo · AI Marketing Agency: mídia, SEO, GEO e dados",
  "AI Marketing Agency em São Paulo. Mídia paga, SEO, GEO, conteúdo, design e dados operados pelo Arkhen e por especialistas que respondem pelo resultado.",
  "Inteligência que gera resultados hoje e potencializa os de amanhã.", "AI Marketing Agency · São Paulo", "home"),
 "a-nucleo.html": ("/a-nucleo", "A Núcleo · AI Marketing Agency em São Paulo",
  "Conheça a Núcleo: especialistas e tecnologia proprietária operando o marketing a partir de uma inteligência compartilhada sobre o seu negócio.",
  "Gerar resultados hoje enquanto construímos a capacidade de crescer melhor amanhã.", "A Núcleo", "sobre"),
 "arkhen.html": ("/arkhen", "Arkhen · a tecnologia proprietária da Núcleo",
  "Arkhen conecta dados e conhecimento do negócio, calcula com código, executa com agentes sob regras escritas e registra cada decisão com o efeito dela.",
  "Arkhen: a infraestrutura de inteligência que opera o seu marketing.", "Tecnologia proprietária", "pagina"),
 "como-operamos.html": ("/como-operamos", "Como operamos · squad e IA no seu marketing · Núcleo",
  "Como a Núcleo opera: especialistas e tecnologia proprietária conduzem cada vertical de marketing a partir de uma inteligência compartilhada sobre o negócio.",
  "Seu marketing precisa saber mais do que marketing.", "Como operamos", "pagina"),
 "servicos.html": ("/servicos", "Serviços de marketing com IA · Núcleo",
  "Onze serviços em seis frentes: mídia paga, SEO, GEO, conteúdo, branding, CRO, CRM, dados, sites e AI Labs, com o mesmo squad e a mesma inteligência.",
  "Escolha as frentes. A inteligência vem junto.", "Serviços", "pagina"),
 "conteudos.html": ("/conteudos", "Conteúdos · estudos e artigos da Núcleo",
  "Artigos e estudos da Núcleo sobre marketing, inteligência artificial e crescimento, escritos por quem opera e com o método declarado.",
  "Estudos e artigos escritos por quem opera.", "Conteúdos", "pagina"),
 "contato.html": ("/contato", "Contato · Fale com a Núcleo",
  "Conte o que a sua empresa quer destravar. Um especialista da Núcleo lê a sua mensagem e responde com os próximos passos.",
  "Fale com a Núcleo.", "Contato", "contato"),
 "privacidade.html": ("/privacidade", "Política de Privacidade · Núcleo",
  "Como a Núcleo coleta, usa, armazena e protege os dados pessoais, em conformidade com a LGPD (Lei nº 13.709/2018).",
  "Política de Privacidade", "Núcleo", "pagina"),
 "servicos/ai-labs.html": ("/servicos/ai-labs", "AI Labs · agentes e projetos de IA sob medida · Núcleo",
  "Agentes de IA sob medida, automações e projetos de IA dentro da sua empresa, construídos pelo mesmo time que constrói o Arkhen e entregues em produção.",
  "AI Labs: agentes e projetos de IA sob medida.", "Serviços · Engenharia de IA", "servico"),
 "servicos/branding-design.html": ("/servicos/branding-design", "Branding e design · identidade visual e rebranding · Núcleo",
  "Construção de marca, rebranding, identidade visual e design de peças. Conceito e direção de arte de pessoas, produção em escala com IA generativa.",
  "Branding & Design: uma ideia no centro, um sistema em volta.", "Serviços · Marca e conteúdo", "servico"),
 "servicos/campanhas-ativacoes.html": ("/servicos/campanhas-ativacoes", "Campanhas e ativações publicitárias · Núcleo",
  "Campanhas publicitárias, mídia off e eventos com ideia criada por pessoas e IA na pesquisa, na exploração de caminhos e na produção das peças.",
  "Campanhas & Ativações que conversam com o digital.", "Serviços · Marca e conteúdo", "servico"),
 "servicos/crm-automacao.html": ("/servicos/crm-automacao", "CRM e automação de marketing · Núcleo",
  "Jornadas, e-mail marketing e fluxos de automação para aumentar a recompra e reduzir a dependência de mídia, com o dado do cliente a serviço da operação.",
  "CRM & automação: o cliente mais barato já está na sua base.", "Serviços · Relacionamento", "servico"),
 "servicos/cro.html": ("/servicos/cro", "CRO · otimização de conversão com testes · Núcleo",
  "Otimização de conversão com pesquisa de comportamento, hipóteses e experimentos. A IA analisa mapas de calor e funis; o especialista decide o teste.",
  "CRO: hipótese, teste e registro.", "Serviços · Experiência e conversão", "servico"),
 "servicos/dados-analytics.html": ("/servicos/dados-analytics", "Dados e analytics · tracking, mensuração e BI · Núcleo",
  "Tracking, mensuração e BI: medição implantada, painéis que respondem às perguntas do negócio e dados conferidos todos os dias antes de qualquer conclusão.",
  "Dados & Analytics: número errado decide errado.", "Serviços · Dados e mensuração", "servico"),
 "servicos/geo.html": ("/servicos/geo", "GEO · como fazer a IA citar a sua marca · Núcleo",
  "Generative Engine Optimization: trabalhamos para ChatGPT, Gemini, Perplexity e os resumos de IA do Google conhecerem, entenderem e citarem a sua marca.",
  "GEO: quando o seu cliente pergunta a uma IA, quem ela cita?", "Serviços · Aquisição e visibilidade", "servico"),
 "servicos/midia-paga.html": ("/servicos/midia-paga", "Mídia paga · Google, Meta, LinkedIn e TikTok Ads · Núcleo",
  "Campanhas em Google, Meta, LinkedIn, TikTok e programática, avaliadas todos os dias pelo Arkhen e decididas pela margem, não só pelo custo por lead.",
  "Mídia paga: o custo conta uma parte. A margem conta o resto.", "Serviços · Aquisição e visibilidade", "servico"),
 "servicos/seo.html": ("/servicos/seo", "SEO técnico e de conteúdo · Núcleo",
  "SEO técnico e de conteúdo para o site ser encontrado, compreendido e escolhido, com posições, demanda e saúde técnica acompanhadas todos os dias.",
  "SEO: tráfego orgânico é um ativo.", "Serviços · Aquisição e visibilidade", "servico"),
 "servicos/sites-ecommerce.html": ("/servicos/sites-ecommerce", "Sites, e-commerce e landing pages · Núcleo",
  "Sites institucionais, lojas e landing pages feitos por engenheiros e designers, pensados para conversão, busca e mensuração desde o primeiro protótipo.",
  "Sites & e-commerce: o site é onde todo o investimento chega.", "Serviços · Experiência e conversão", "servico"),
 "servicos/social-conteudo.html": ("/servicos/social-conteudo", "Social media, copywriting e vídeo · Núcleo",
  "Social media, copywriting e vídeo que partem do que os dados mostram e do que o cliente pergunta, com linha criativa e voz decididas pelo time.",
  "Social & Conteúdo: o que o cliente pergunta vira o que a marca publica.", "Serviços · Marca e conteúdo", "servico"),
 "landing-pages/auditoria-seo.html": ("/auditoria-seo", "Auditoria de GEO grátis: a IA cita a sua marca? · Núcleo",
  "Pergunte à IA qual a melhor empresa do seu setor. Peça a auditoria de GEO grátis e veja se ChatGPT, Gemini e Perplexity citam a sua marca.",
  "Pergunte à IA qual a melhor empresa do seu setor. O seu nome aparece?", "Auditoria de GEO · grátis", "landing"),
 "landing-pages/captura.html": ("/captura", "O maior case de GEO do Brasil · Fale com a Núcleo",
  "+175% contra +35%: o maior case de GEO do Brasil. Fale com a Núcleo e veja como fazer a IA citar a sua marca quando o seu cliente pergunta.",
  "A gente fez o maior case de GEO do Brasil. O próximo é o seu.", "GEO · Núcleo", "landing"),
 "landing-pages/vsl.html": ("/vsl", "O maior case de GEO do Brasil, passo a passo · Núcleo",
  "Veja, passo a passo, como a Núcleo fez uma marca ser citada pela IA em dois meses: +175% contra +35%. O maior case de GEO do Brasil.",
  "O maior case de GEO do Brasil, passo a passo.", "GEO · Núcleo", "landing"),
}

SITE = "https://somosnucleo.ai"

# 23. redes sociais da Núcleo: ícones no rodapé (junto do ©) e sameAs no JSON-LD da organização.
#     Só entram perfis conferidos (11/12/2026; TikTok e X confirmados pelo usuário). O Instagram antigo (@onucleop) não existe mais.
REDES = [
    ("Instagram", "https://www.instagram.com/somosnucleo.ai/",
     '<rect x="3" y="3" width="18" height="18" rx="5"></rect><circle cx="12" cy="12" r="4.2"></circle>'
     '<circle cx="17.4" cy="6.6" r="1.1" fill="currentColor" stroke="none"></circle>'),
    ("LinkedIn", "https://www.linkedin.com/company/somos-nucleo/",
     '<path fill="currentColor" stroke="none" d="M20.45 20.45h-3.55v-5.57c0-1.33-.03-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12zM7.12 20.45H3.56V9h3.56v11.45z"></path>'),
    ("TikTok", "https://www.tiktok.com/@somosnucleo.ai",
     '<path fill="currentColor" stroke="none" transform="translate(3 3) scale(.75)" d="M12.53.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"></path>'),
    ("X", "https://x.com/somosnucleoai",
     '<path fill="currentColor" stroke="none" transform="translate(3 3) scale(.75)" d="M18.9 1.15h3.68l-8.04 9.19L24 22.85h-7.41l-5.8-7.58-6.64 7.58H.47l8.6-9.83L0 1.15h7.59l5.24 6.93zM17.61 20.64h2.04L6.49 3.24H4.3z"></path>'),
]
REDES_NAV = ('<nav aria-label="Redes sociais" style="display: flex; gap: 10px;">' + "".join(
    f'<a href="{u}" target="_blank" rel="noopener" aria-label="Núcleo no {n}" title="{n}" style="display: inline-flex; '
    'align-items: center; justify-content: center; width: 40px; height: 40px; border-radius: 50%; '
    'border: 1px solid rgba(238,243,247,0.22); color: #EEF3F7; text-decoration: none;">'
    f'<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2">{d}</svg></a>'
    for n, u, d in REDES) + "</nav>")
COPYRIGHT = re.compile(r"<span[^>]*>© \d{4} Núcleo[^<]*</span>")


def redes_rodape(s):
    """Põe os ícones das redes ao lado do © no rodapé (páginas com o menu do rodapé, fora as landings)."""
    if 'aria-label="Rodapé"' not in s:
        return s
    s = re.sub(r'<nav aria-label="Redes sociais".*?</nav>', lambda m: REDES_NAV, s, count=1, flags=re.S)
    if 'aria-label="Redes sociais"' in s:
        return s
    return COPYRIGHT.sub(lambda m: '<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 14px 24px;">'
                         + REDES_NAV + m.group(0) + "</div>", s, count=1)


def redes_ld_blog(s):
    """sameAs na organização do JSON-LD do blog: no <script> estático e no ORG que o JS do blog usa."""
    lista = json.dumps([u for _, u, _ in REDES], separators=(",", ":"))
    s = re.sub(r'"addressCountry":"BR"\}(?:,"sameAs":\[[^\]]*\])?\}', lambda m: '"addressCountry":"BR"},"sameAs":' + lista + "}", s)
    return re.sub(r'addressCountry:"BR"\}(?:,sameAs:\[[^\]]*\])?\};', lambda m: 'addressCountry:"BR"},sameAs:' + lista + "};", s)
SEO = {rel: {"url": SITE + v[0], "titulo": v[1], "desc": v[2], "og": v[3], "rotulo": v[4], "tipo": v[5],
             "img": "home" if rel == "index.html" else os.path.splitext(rel)[0].replace("landing-pages/", "").replace("/", "-")}
       for rel, v in SEO_DADOS.items()}
OG_VERSOES = json.load(open(os.path.join(D, "og_imagens.json"))) if os.path.exists(os.path.join(D, "og_imagens.json")) else {}
SEO_INI, SEO_FIM = "<!--nucleo:seo-->", "<!--/nucleo:seo-->"
ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": "Núcleo", "alternateName": "Núcleo de Performance",
       "url": SITE + "/", "logo": SITE + "/logo.png", "description": "AI Marketing Agency com sede em São Paulo.",
       "address": {"@type": "PostalAddress", "addressLocality": "São Paulo", "addressRegion": "SP", "addressCountry": "BR"},
       "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "telephone": "+55-32-9923-7426",
                        "url": SITE + "/contato", "availableLanguage": "pt-BR"},
       "sameAs": [u for _, u, _ in REDES]}


def esc_attr(t):
    return html.escape(t, quote=True)


def bloco_seo(rel, s):
    """title, description, canonical, robots, Open Graph, Twitter e JSON-LD de cada página do canvas."""
    d = SEO[rel]
    desc = d["desc"]
    img = f'{SITE}/img/og/{d["img"]}.png'
    chave = OG_VERSOES.get(f'img/og/{d["img"]}.png', "1")
    img_v = img + "?v=" + chave
    tem_robots = re.search(r'<meta name="robots"[^>]*>', s)
    migalhas = [("Núcleo", SITE + "/")]
    if d["tipo"] == "servico":
        migalhas.append(("Serviços", SITE + "/servicos"))
    if rel != "index.html":
        migalhas.append((d["titulo"].split(" · ")[0], d["url"]))
    grafo = [ORG] if d["tipo"] in ("home", "sobre", "contato") else []
    if d["tipo"] == "home":
        grafo.append({"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Núcleo",
                      "inLanguage": "pt-BR", "publisher": {"@id": SITE + "/#org"}})
    tipo_pag = {"sobre": "AboutPage", "contato": "ContactPage"}.get(d["tipo"], "WebPage")
    pag = {"@type": tipo_pag, "@id": d["url"] + "#pagina", "url": d["url"], "name": d["titulo"], "description": desc,
           "inLanguage": "pt-BR", "isPartOf": {"@id": SITE + "/#site"}, "publisher": {"@id": SITE + "/#org"},
           "primaryImageOfPage": {"@type": "ImageObject", "url": img, "width": 1200, "height": 630}}
    if len(migalhas) > 1:
        pag["breadcrumb"] = {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(migalhas)]}
    grafo.append(pag)
    if d["tipo"] == "servico":
        grafo.append({"@type": "Service", "@id": d["url"] + "#servico", "name": d["titulo"].split(" · ")[0],
                      "description": desc, "url": d["url"], "provider": {"@id": SITE + "/#org"},
                      "areaServed": {"@type": "Country", "name": "Brasil"}, "serviceType": d["titulo"].split(" · ")[0]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    linhas = [SEO_INI, f'<title>{html.escape(d["titulo"], quote=False)}</title>',
              f'<meta name="description" content="{esc_attr(desc)}">',
              f'<link rel="canonical" href="{d["url"]}">']
    if not tem_robots:
        linhas.append('<meta name="robots" content="index, follow, max-image-preview:large">')
    linhas += [f'<meta property="og:type" content="website">',
               f'<meta property="og:site_name" content="Núcleo">',
               f'<meta property="og:locale" content="pt_BR">',
               f'<meta property="og:title" content="{esc_attr(d["titulo"])}">',
               f'<meta property="og:description" content="{esc_attr(desc)}">',
               f'<meta property="og:url" content="{d["url"]}">',
               f'<meta property="og:image" content="{img_v}">',
               '<meta property="og:image:width" content="1200">',
               '<meta property="og:image:height" content="630">',
               f'<meta property="og:image:alt" content="{esc_attr(d["og"])}">',
               '<meta name="twitter:card" content="summary_large_image">',
               f'<meta name="twitter:title" content="{esc_attr(d["titulo"])}">',
               f'<meta name="twitter:description" content="{esc_attr(desc)}">',
               f'<meta name="twitter:image" content="{img_v}">',
               '<meta name="theme-color" content="#001B2E">',
               f'<script type="application/ld+json">{ld}</script>', SEO_FIM]
    return "\n".join(linhas) + "\n"


def seo(rel, s):
    if rel not in SEO:
        return s
    s = re.sub(re.escape(SEO_INI) + r".*?" + re.escape(SEO_FIM) + r"\n?", "", s, flags=re.S)
    novo = bloco_seo(rel, s)
    # o que o bloco passa a cuidar sai de fora dele (só no <head>, nunca no corpo)
    cab, corpo = s.split("</head>", 1)
    cab = re.sub(r'<title>.*?</title>\n?', "", cab, flags=re.S)
    cab = re.sub(r'<meta (?:name="description"|property="og:[^"]*"|name="twitter:[^"]*"|name="theme-color")[^>]*>\n?', "", cab)
    cab = re.sub(r'<link rel="canonical"[^>]*>\n?', "", cab)
    cab = cab.replace(FIM + "\n", FIM + "\n" + novo, 1) if FIM + "\n" in cab else cab + novo
    return cab + "</head>" + corpo


# 14. textos provisórios entre colchetes que estavam no ar
CAIXA_RESERVADA = re.compile(r'<div style="[^"]*dashed[^"]*">(?:(?!<div).)*?Espaço reservado.*?</div>', re.S)
TROCAS_PROVISORIAS = [
    # Arkhen, pergunta sobre acesso aos dados: a nota interna sai, a resposta fica
    (' [DETALHAR COM A ENGENHARIA: hospedagem, controles de acesso e LGPD]', ''),
    # Contato: o telefone é o WhatsApp da Núcleo; e-mail comercial e área do cliente ainda não existem
    ('<span>[e-mail comercial] · [telefone]</span>',
     '<a href="https://wa.me/553299237426" target="_blank" rel="noopener" style="color: inherit;">WhatsApp +55 32 9923-7426</a>'),
    ('<span>Área do cliente: [link do painel do cliente]</span>\n', ''),
    ('Fale com o seu squad ou acesse a área do cliente. [link do painel do cliente]', 'Fale com o seu squad pelo canal de sempre.'),
    ('[Texto e link da política de privacidade, a cargo do jurídico]',
     'Os dados enviados são usados somente para este contato, conforme a <a href="/privacidade" style="color: inherit;">Política de Privacidade</a>.'),
]
LINHAS_PROVISORIAS = re.compile(
    r'\n?<span style="[^"]*">\[(?:faixas a validar com o comercial|Canal de candidatura: página de vagas ou e-mail de carreiras'
    r'|link do site da Solabs)\]</span>')


def sem_provisorios(s):
    for a, b in TROCAS_PROVISORIAS:
        s = s.replace(a, b)
    s = LINHAS_PROVISORIAS.sub("", s)
    # seções "Prova" (O que já assinamos) saem inteiras: os números ainda não estão confirmados e autorizados
    while re.search(r'</span>Prova</p>', s):
        i = re.search(r'</span>Prova</p>', s).start()
        ini, fim = s.rfind("<section", 0, i), s.find("</section>", i) + len("</section>")
        antes = re.sub(r"\n<!-- [A-ZÇÃÕÉÍ ]+ -->\n$", "\n", s[:ini])
        s = antes.rstrip("\n") + "\n" + s[fim:].lstrip("\n")
    # seção que só tem espaço reservado (case, depoimento, estudo) sai inteira; se tem conteúdo real, sai só a caixa
    while "Espaço reservado" in s:
        i = s.find("Espaço reservado")
        ini, fim = s.rfind("<section", 0, i), s.find("</section>", i) + len("</section>")
        secao = s[ini:fim]
        resto = CAIXA_RESERVADA.sub("", secao)
        if 'class="nd-open"' in resto:
            s = s[:ini] + resto + s[fim:]
        else:
            antes = s[:ini]
            antes = re.sub(r"\n<!-- [A-ZÇÃÕÉÍ ]+ -->\n$", "\n", antes)
            s = antes.rstrip("\n") + "\n" + s[fim:].lstrip("\n")
    return s


# 15. Conteúdos: os cartões com "título ilustrativo" passam a ser artigos reais do blog, do mesmo tema
CONTEUDOS_REAIS = ["roas-por-margem", "custo-por-lead", "citacoes-em-ia", "conteudo-para-ia-citar", "social-listening",
                   "auditoria-de-tracking", "conversao-caiu-e-trafego-estavel", "agentes-de-ia-no-marketing",
                   "automacao-com-ia"]
CARTAO_ILUSTRATIVO = re.compile(r'<span>(?:Estudo|Artigo)</span><span>título ilustrativo</span></span>'
                                r'(<span[^>]*>)<h2([^>]*)>.*?</h2>', re.S)


def conteudos_reais(s):
    if "título ilustrativo" not in s:
        return s
    posts = {p["s"]: p["t"] for p in json.load(open(os.path.join(D, "blog/posts.json")))}
    fila = iter(CONTEUDOS_REAIS)

    def troca(m):
        slug = next(fila)
        return (f'<span>Artigo</span><span>Blog</span></span>{m.group(1)}<h2{m.group(2)}>'
                f'<a href="/blog/{slug}/" style="color: inherit; text-decoration: none;">{html.escape(posts[slug], quote=False)}</a></h2>')
    s = CARTAO_ILUSTRATIVO.sub(troca, s)
    return s.replace("Títulos ilustrativos. Os artigos do blog atual e os estudos próprios entram aqui na migração.",
                     'Uma seleção do blog. Todos os artigos estão no <a href="/blog" style="color: inherit;">Blog da Núcleo</a>.')


# 16. cases das páginas de serviço (planilha "Site Núcleo — Sugestões de ajustes", linhas #24 a #39):
#     só a marca e o resultado, logo abaixo da abertura e da faixa de logos (#27)
PROP = {c[0]: c[2] for c in CLIENTES}
PROP.update({"solabs": 4.18, "starhash": 0.99})


def logo_caso(arq, nome, h=40):
    r = PROP[arq]
    return (f'<img class="nd-caso-logo" src="/img/clientes/{arq}.webp" alt="{html.escape(nome)}" width="{round(h * r)}" '
            f'height="{h}" style="--h: {h}px;" decoding="async">')


def caso_numeros(arq, nome, numeros, titulo="", apoio="", fonte=""):
    nums = "".join(f'<div class="nd-caso-num"><span class="n">{n}</span><span class="l">{l}</span>'
                   + (f'<span class="d">{d}</span>' if d else "") + "</div>" for n, l, d in numeros)
    return ('<article class="nd-caso">' + '<div class="nd-caso-topo">' + logo_caso(arq, nome)
            + (f'<h3 class="nd-caso-titulo">{titulo}</h3>' if titulo else "") + "</div>"
            + f'<div class="nd-caso-nums" data-n="{len(numeros)}">{nums}</div>'
            + (f'<p class="nd-caso-apoio">{apoio}</p>' if apoio else "")
            + (f'<p class="nd-caso-fonte">{fonte}</p>' if fonte else "") + "</article>")


def caso_solucao(arq, nome, frase, texto, url, marca=""):
    return ('<article class="nd-caso nd-caso-sol"><div class="nd-caso-topo">' + logo_caso(arq, nome, 34 if arq == "solabs" else 44)
            + (f'<span class="nd-caso-marca">{marca}</span>' if marca else "") + "</div>"
            + f'<h3 class="nd-caso-titulo">{frase}</h3><p class="nd-caso-apoio">{texto}</p>'
            + f'<a class="nd-caso-link" href="{url}" target="_blank" rel="noopener">Conhecer a {nome} ↗</a></article>')


def secao_casos(conteudo, extra=""):
    return ('<section class="nd-casos" aria-label="O que já assinamos">\n<div class="nd-casos-cab">'
            '<h2>O que já <span class="it">assinamos.</span></h2><a href="/contato">Quero um assim →</a></div>\n'
            f'<div class="nd-casos-grade{extra}">{conteudo}</div>\n</section>\n')


DHL = "DHL Express"
CASE_DHL = ' <a class="nd-caso-link" href="/cases/dhl-geo">Ver o case completo →</a>'
CASOS = {
    "servicos/midia-paga.html": secao_casos(caso_numeros("bblend", "B.blend", [("2,09×", "Aumento do ROAS em 4 meses de trabalho", "")])),
    "servicos/seo.html": secao_casos(caso_numeros("dhl", DHL, [
        ("29,2×", "termos no top 3 do Google", "20 → 584"), ("10×", "visitas por dia", "34,9 → 350,7"),
        ("7,5×", "impressões por dia", "4.262 → 31.976"), ("11×", "sites com link", "4 → 44")],
        apoio="57 de 59 artigos novos no Google em 11 dias. 81% das visitas já vêm do conteúdo novo." + CASE_DHL,
        fonte="Google Search Console, julho a novembro de 2026 · Ahrefs, 24/09 a 27/11/2026")),
    "servicos/geo.html": secao_casos(caso_numeros("dhl", DHL, [
        ("20×", "mais citações em respostas de IA em menos de 3 meses", "91 → 1.794"),
        ("1,9×", "as citações da principal concorrente global", "1.335 contra 693"),
        ("5×", "o ritmo de crescimento da principal concorrente", "+175% contra +35%"),
        ("50%", "das respostas de IA do Google que citam a DHL usam o conteúdo trabalhado pela Núcleo", "326 de 651")],
        titulo="O maior case de GEO do Brasil", apoio=CASE_DHL.strip())),
    "servicos/sites-ecommerce.html": secao_casos(caso_numeros("dream-store", "Dream Store", [("+107%", "na taxa de conversão do e-commerce", "")])),
    "servicos/crm-automacao.html": secao_casos(caso_numeros("taipe", "Taípe", [("CRM integrado de ponta a ponta",
        "Integração do CRM de um empreendimento imobiliário de altíssimo padrão, com terrenos acima de R$ 10 milhões, "
        "incluindo o agendamento de van para levar os clientes.", "")]), " nd-casos-frase"),
    "servicos/ai-labs.html": secao_casos(
        caso_solucao("solabs", "Solabs", "Infraestrutura autônoma de geração de receita.",
                     "A Sol qualifica leads e agenda reuniões; a plataforma acompanha do anúncio até a receita.", "https://solabs.com.br/")
        + caso_solucao("starhash", "Starhash", "Estrelar, sem estar.",
                       "Marcas usam a imagem de estrelas reais, com licença, e a IA veste o catálogo com elas.", "https://starhash.ai/", "Starhash"),
        " nd-casos-dois"),
}
FAIXA_SECAO = re.compile(r'\n*(?:<!-- LOGOS -->\n)?<section aria-label="Empresas que atendemos".*?</section>\n?', re.S)
CASOS_SECAO = re.compile(r'<section class="nd-casos".*?</section>\n?', re.S)
AVISO_ENSAIOS = "Ensaios criativos originais para explorar a linguagem da Núcleo. Não representam trabalhos entregues nem resultados de clientes."


def direcao_de_arte_como_case(campanhas):
    """#33: a seção de direção de arte de Campanhas, sem o aviso, com o título "O que já assinamos." (sem rótulo)."""
    i = campanhas.find("direção de arte.</span></h2>")
    if i < 0:
        return ""
    ini, fim = campanhas.rfind("<section", 0, i), campanhas.find("</section>", i) + len("</section>")
    sec = campanhas[ini:fim]
    sec = re.sub(r'<p style="[^"]*">\s*' + re.escape(AVISO_ENSAIOS) + r'\s*</p>', "", sec)
    sec = re.sub(r'<p style="[^"]*"><span aria-hidden="true"[^>]*></span>Direção criativa</p>', "", sec)
    sec = sec.replace('A inteligência também tem <span style="font-family: \'Instrument Serif\', serif; font-style: italic; font-weight: 400; letter-spacing: -0.03em;">direção de arte.</span>',
                      'O que já <span style="font-family: \'Instrument Serif\', serif; font-style: italic; font-weight: 400; letter-spacing: -0.03em;">assinamos.</span>')
    return sec.replace("<section ", '<section class="nd-casos-arte" aria-label="O que já assinamos" ', 1) + "\n"


def topo_com_casos(rel, s):
    """#23/#27: faixa de logos logo abaixo da abertura e, em seguida, o case da página (ou os resultados, na home)."""
    corpo_ini = s.find("<body")
    m = FAIXA_SECAO.search(s, corpo_ini)
    if not m:
        return s
    faixa = m.group(0).strip("\n")
    s = s[:m.start()] + "\n" + s[m.end():]
    s = CASOS_SECAO.sub("", s)
    s = re.sub(r'<section class="nd-casos-arte".*?</section>\n?', "", s, flags=re.S)
    extra = CASOS.get(rel, "")
    if rel == "servicos/branding-design.html":
        extra = direcao_de_arte_como_case(open(os.path.join(D, "servicos/campanhas-ativacoes.html"), encoding="utf-8").read())
    # fim da abertura: a primeira seção do corpo
    ini = s.find("<section", corpo_ini)
    fim = s.find("</section>", ini) + len("</section>")
    return s[:fim] + "\n\n" + faixa + "\n\n" + extra + s[fim:].lstrip("\n")


# 17. textos da planilha marcados como aplicados que não estavam no site (#14, #18, #19, #25, #26) e o aviso de ensaios (#34)
TEXTOS_PLANILHA = [
    # #15: cargo e minibiografia do Gabriel Müller
    ('color: #9DB4C8;">CEO</span></div>',
     'color: #9DB4C8;">CEO da Núcleo</span><span style="font-size: 15px; line-height: 1.5; color: #C9D6E0;">'
     'Empreendedor experiente. Foi executivo da Pareto e membro do conselho da Tess.</span></div>'),
    ("A Núcleo nasce como agência de performance e desenvolve, ao longo de uma década, uma metodologia validada na operação de grandes empresas.",
     "A Núcleo nasce como agência de performance e desenvolve uma metodologia validada na operação de grandes empresas."),
    ("Onze serviços em seis frentes, conduzidos pelo mesmo squad e pela mesma inteligência. Contrate o que a empresa precisa hoje e amplie quando fizer sentido: cada frente nova dá à Luna mais contexto.",
     "Mídia paga, SEO &amp; GEO, branding, conteúdo, sites, CRO, CRM, dados e IA: onze serviços em seis frentes, conduzidos pelo mesmo squad e pela mesma inteligência. Contrate o que a sua empresa precisa hoje e amplie quando fizer sentido: cada frente nova dá à Luna mais contexto."),
    ("Google, Meta, LinkedIn, TikTok e programática, com a verba guiada pela margem.",
     "Agência parceira, com time certificado em Google, Meta, LinkedIn, TikTok, X, Pinterest, Kwai e programática. A verba é guiada pela margem."),
    ("Planejamos, operamos e otimizamos campanhas em Google, Meta, LinkedIn, TikTok e programática. O agente de Mídia Paga do Arkhen avalia cada conta todos os dias. O especialista decide o que pede critério.",
     "Somos agência parceira das principais plataformas, com profissionais certificados, e operamos todos os canais de mídia: Google, Meta, LinkedIn, TikTok, X, Pinterest, Kwai e programática. O agente de Mídia Paga do Arkhen avalia cada conta todos os dias. O especialista decide o que pede critério."),
]


def textos_planilha(rel, s):
    for a, b in TEXTOS_PLANILHA:
        s = s.replace(a, b)
    s = re.sub(r'\n?<p style="[^"]*">\s*' + re.escape(AVISO_ENSAIOS) + r'\s*</p>', "", s)
    if rel == "servicos/midia-paga.html" and "Kwai Ads" not in s:
        m = re.search(r'(<span[^>]*>)TikTok Ads(</span>)', s)
        if m:
            novas = "".join(f"{m.group(1)}{t}{m.group(2)}" for t in ("X Ads", "Pinterest Ads", "Kwai Ads"))
            s = s[:m.end()] + novas + s[m.end():]
    return s


BLOG = '<a href="/blog" style="text-decoration: none;">Blog</a>'


def rodape(m):
    nav = m.group(1)
    nav = nav.replace('<a href="/blog" style="text-decoration: none;">Conteúdos</a>',
                      '<a href="/conteudos" style="text-decoration: none;">Conteúdos</a>')
    # "Privacidade" leva à política de privacidade (/privacidade), não ao Contato
    nav = nav.replace('<a href="/contato" style="text-decoration: none;">Privacidade</a>',
                      '<a href="/privacidade" style="text-decoration: none;">Privacidade</a>')
    # "Carreiras" sai: a Núcleo não tem página de carreiras (o link caía em /a-nucleo)
    nav = re.sub(r'<a href="[^"]*"[^>]*>Carreiras</a>', '', nav)
    if BLOG not in nav:
        nav = nav.replace('<a href="/conteudos" style="text-decoration: none;">Conteúdos</a>',
                          '<a href="/conteudos" style="text-decoration: none;">Conteúdos</a>' + BLOG, 1)
    return nav


MANIFESTO = 'style="flex: 1 1 620px; min-width: 0; max-width: 980px; display: flex; flex-direction: column;'
CLAMP_GRANDE = re.compile(r"clamp\((\d+)px, [\d.]+vw, \d+px\)")


def ritmo(m):
    """Na declaração padding do style de uma <section>, troca os clamp() de 84px para cima por var(--nd-r)."""
    tag = m.group(0)
    def pad(d):
        return CLAMP_GRANDE.sub(lambda c: "var(--nd-r)" if int(c.group(1)) >= 84 else c.group(0), d.group(0))
    return re.sub(r"padding: [^;\"]*", pad, tag, count=1)


GM_VAZIO = re.compile(r'<span aria-hidden="true" style="aspect-ratio: 4 / 5; border-radius: 999px 999px 28px 28px; background: #FF8DC6;[^"]*">GM</span>')
GM_FOTO = (
    '<img loading="lazy" decoding="async" width="760" height="950" alt="Gabriel Müller, CEO da Núcleo" '
    'sizes="(max-width: 700px) 92vw, 340px" '
    'srcset="/img/equipe/gabriel-muller-m.webp 420w, /img/equipe/gabriel-muller.webp 760w" '
    'src="/img/equipe/gabriel-muller.webp" '
    'style="display: block; width: 100%; height: auto; aspect-ratio: 4 / 5; object-fit: cover; '
    'border-radius: 999px 999px 28px 28px; background: #FF8DC6;">'
)


CTA = r'<a href="/contato" style="[^"]*">Fale com a Núcleo</a>'
# A linha que só existe para segurar o botão e, na home, a faixa escura que só segura essa linha.
LINHA = re.compile(
    r'(<div style="background: #001B2E; padding: 0 [^"]*;">)?'
    r'<div style="display: flex; justify-content: (?:flex-start|center); margin-top: [^"]*;">$'
)


def tirar_ctas_do_meio(s):
    """Mantém o 1º (cabeçalho), o 2º (abertura) e o último (fechamento); tira os do meio.
    Botão sozinho numa linha sai com a linha; botão ao lado de outro link sai sozinho."""
    achados = list(re.finditer(CTA, s))
    if len(achados) <= 3:
        return s
    for m in reversed(achados[2:-1]):
        ini, fim = m.start(), m.end()
        envolto = LINHA.search(s, max(0, ini - 400), ini)
        if envolto and s.startswith("</div>", fim):
            ini, fim = envolto.start(), fim + len("</div>")
            if envolto.group(1):
                if s.startswith("</div>", fim):
                    fim += len("</div>")
                else:
                    ini = envolto.start() + len(envolto.group(1))
        s = s[:ini] + s[fim:]
    return s


# 18. Resultados da home: quatro arcos (o mesmo arco da abertura) com o logo do cliente grande e o
#     resultado dentro; a seção fica no fim da página, antes do "Fale com a Núcleo". Estilo em css/nucleo.css (.nd-res)
RESULTADOS = [
    # (fundo, logo(s), resultado, linha de baixo, classe do resultado)
    ("navy", [("bblend-claro", "B.blend", "nd-res-largo")], "2,09×", "ROAS · B.blend", ""),
    ("rosa", [("dream-store", "Dream Store", "")], "+107%", "conversão · Dream Store", ""),
    ("navy", [("sellbie-claro", "Sellbie", "")], "Recorde de leads", "Sellbie, em 6 meses de trabalho", "nd-res-frase"),
    ("azul", [("flamengo-claro", "Flamengo", ""), ("fluminense-claro", "Fluminense", "")],
     "Maior lançamento de camisa da história", "Flamengo e Fluminense", "nd-res-frase nd-res-longa"),
]


def secao_resultados():
    cards = []
    for fundo, logos, valor, linha, cls in RESULTADOS:
        imgs = "".join(f'<img src="/img/clientes/{a}.webp" alt="{alt}" class="{c}" decoding="async">'.replace(' class=""', "")
                       for a, alt, c in logos)
        cards.append(
            f'<a href="/contato" class="nd-res-arco nd-res-{fundo}"><span class="nd-res-logo">{imgs}</span>'
            f'<span class="nd-res-txt"><span class="nd-res-valor {cls}">{valor}</span>'
            f'<span class="nd-res-linha"><span aria-hidden="true"></span>{linha}</span></span></a>')
    return (
        '<section class="nd-res" aria-label="Resultados que já assinamos">\n'
        '<div class="nd-res-cab"><h2 class="nd-reveal">Resultados que<br>já <span style="font-family: \'Instrument Serif\', serif; font-style: italic; font-weight: 400; letter-spacing: -0.03em;">assinamos.</span></h2>'
        '<a href="/contato" class="nd-res-cta">Quero um assim →</a></div>\n'
        '<div class="nd-res-grade">\n' + "\n".join(cards) + '\n</div>\n</section>\n')


FAIXAS_NOVAS = (
    "var FAIXAS = [\n"
    "  { id: 'ate49', nome: 'Até R$ 49 mil' },\n"
    "  { id: '50a99', nome: 'De R$ 50 a 99 mil' },\n"
    "  { id: '100a499', nome: 'De R$ 100 a 499 mil' },\n"
    "  { id: '500a999', nome: 'De R$ 500 a 999 mil' },\n"
    "  { id: '1a4m', nome: 'De R$ 1 a 4,9 milhões' },\n"
    "  { id: '5m', nome: 'R$ 5 milhões ou mais' }\n"
    "];"
)
NAO_QUALIFICA = "['ate49', '50a99'].indexOf(s.faixa) < 0"


def faixas_landings(s):
    # VSL e captura: 6 faixas; qualifica a partir de R$ 100 mil por mês, como antes
    s = re.sub(r"var FAIXAS = \[\s*\{ id: 'ate100'.*?\];", lambda m: FAIXAS_NOVAS, s, flags=re.S)
    s = s.replace("s.faixa !== 'ate100'", NAO_QUALIFICA)
    # auditoria: mesmas faixas (o índice 1 continua sendo o limite da qualificação)
    s = s.replace('FAIXAS=["Até R$ 50 mil","R$ 50 a 99 mil","R$ 100 a 500 mil","R$ 500 mil a 1 mi","R$ 1 a 5 mi","Acima de R$ 5 mi"]',
                  'FAIXAS=["Até R$ 49 mil","R$ 50 a 99 mil","R$ 100 a 499 mil","R$ 500 a 999 mil","R$ 1 a 4,9 mi","R$ 5 mi ou mais"]')
    return s


PARCEIROS_HOME = """<section id="parceiros" aria-labelledby="nd-parceiros-titulo">
<h2 id="nd-parceiros-titulo"><span>Parceiros e apoiadores</span></h2>
<ul role="list">
<li><img src="/img/parceiros/elevenlabs-grants.webp" width="255" height="23" alt="ElevenLabs Grants"></li>
<li><img src="/img/parceiros/claude-simbolo.svg" width="30" height="30" alt=""><img src="/img/parceiros/claude.svg" width="112" height="28" alt="Claude"> for Startups</li>
<li><img src="/img/parceiros/google.svg" width="100" height="40" alt="Google"> for Startups</li>
</ul>
</section>
"""


def parceiros_home(s):
    marcador = '<!-- 03 ARKHEN' if '<!-- 03 ARKHEN' in s else '<section id="nd-arkhen"'
    if marcador not in s:
        return s
    s = re.sub(r'<section id="parceiros".*?</section>\n*', '', s, flags=re.S)
    return s.replace(marcador, PARCEIROS_HOME + "\n" + marcador, 1)


def resultados_home(s):
    i = s.find(">Resultados que<br>")
    if i > 0:
        ini, fim = s.rfind("<section", 0, i), s.find("</section>", i) + len("</section>")
        s = s[:ini].rstrip("\n") + "\n\n" + s[fim:].lstrip("\n")
    alvo = s.find('<section id="nd-contato"')
    if alvo < 0:
        return s
    return s[:alvo] + secao_resultados() + "\n" + s[alvo:]


if __name__ == "__main__":
    arquivos = (
        glob.glob(f"{D}/*.html") + glob.glob(f"{D}/servicos/*.html")
        + [f for f in glob.glob(f"{D}/landing-pages/*.html") if not f.endswith("/index.html")]
        + glob.glob(f"{D}/blog/**/*.html", recursive=True)
    )
    mudou = sum(pagina(f) for f in sorted(arquivos))
    print(f"pos_build: {len(arquivos)} páginas lidas, {mudou} alteradas")
