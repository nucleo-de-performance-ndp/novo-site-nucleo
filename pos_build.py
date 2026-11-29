"""Passo de performance e responsividade aplicado às páginas já geradas.

Roda depois do build.py (que o chama no fim) e depois de regenerar o blog ou as landings:
    python3 pos_build.py

É idempotente: pode rodar quantas vezes for, o resultado é o mesmo. O que faz em cada página:
  1. tira as fontes do Google e liga as fontes hospedadas em /fonts (regras em /css/nucleo.css);
  2. põe no <head> o ícone, o preload das fontes e, nas páginas do canvas, o preload do React;
  3. troca as imagens JPG por WebP com srcset, carregadas só quando chegam perto da tela;
  4. na home, sorteia o retrato do hero já no <head> e o baixa com prioridade;
  5. no rodapé, põe o link "Blog" (/blog) logo depois de "Conteúdos" (/conteudos).
Os ajustes de layout para celular ficam em /css/nucleo.css.
"""
import glob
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
# Home: o retrato do hero é sorteado entre 12. Sorteado aqui, o navegador já o baixa com
# prioridade, sem esperar o React montar a página; no celular vai a versão menor (-m).
RETRATO = (
    "<script>(function(){var n=1+Math.floor(Math.random()*12),"
    "m=Math.min(screen.width,window.innerWidth)<=900,l=document.createElement('link');"
    "window.__ndRet=n;window.__ndRetM=m;l.rel='preload';l.as='image';l.fetchPriority='high';"
    "l.href='/img/retratos/v2/r'+(n<10?'0':'')+n+(m?'-m':'')+'.webp';"
    "document.head.appendChild(l)})()</script>\n"
)
RET_A = "this._ret = 1 + Math.floor(Math.random() * 12);"
RET_B = "this._ret = window.__ndRet || (1 + Math.floor(Math.random() * 12));"
URL_A = """this._ret + ".webp');"""
URL_B = """this._ret + (window.__ndRetM ? '-m' : '') + ".webp');"""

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
    if 'rel="icon"' not in s:
        bloco += '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
    bloco += FONTES + '<link rel="stylesheet" href="/css/nucleo.css">\n'
    if canvas:
        bloco += REACT
    if home:
        bloco += RETRATO
    bloco += FIM + "\n"
    s, n = re.subn(r'(<meta charset="?utf-8"?\s*/?>\n?)', lambda m: m.group(1) + bloco, s, count=1, flags=re.I)
    if not n:
        s = s.replace("<head>", "<head>" + bloco, 1)
    # 3. imagens
    s = re.sub(r'<img [^>]*?src="/img/([0-9a-f]{32})\.(?:jpg|webp)"[^>]*>', imagem, s)
    # 4. retrato da home
    if home:
        s = s.replace(RET_A, RET_B)
        if URL_B not in s:
            s = s.replace(URL_A, URL_B)
    # 5. rodapé: "Conteúdos" leva a /conteudos e "Blog" vem logo depois, levando a /blog
    s = re.sub(r'(<nav aria-label="Rodapé".*?</nav>)', rodape, s, flags=re.S)
    if s != o:
        open(caminho, "w", encoding="utf-8").write(s)
    return s != o


BLOG = '<a href="/blog" style="text-decoration: none;">Blog</a>'


def rodape(m):
    nav = m.group(1)
    nav = nav.replace('<a href="/blog" style="text-decoration: none;">Conteúdos</a>',
                      '<a href="/conteudos" style="text-decoration: none;">Conteúdos</a>')
    if BLOG not in nav:
        nav = nav.replace('<a href="/conteudos" style="text-decoration: none;">Conteúdos</a>',
                          '<a href="/conteudos" style="text-decoration: none;">Conteúdos</a>' + BLOG, 1)
    return nav


if __name__ == "__main__":
    arquivos = (
        glob.glob(f"{D}/*.html") + glob.glob(f"{D}/servicos/*.html")
        + [f for f in glob.glob(f"{D}/landing-pages/*.html") if not f.endswith("/index.html")]
        + glob.glob(f"{D}/blog/**/*.html", recursive=True)
    )
    mudou = sum(pagina(f) for f in sorted(arquivos))
    print(f"pos_build: {len(arquivos)} páginas lidas, {mudou} alteradas")
