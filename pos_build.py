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
  8. em A Núcleo, põe a foto do Gabriel Müller (img/equipe) no lugar do arco com as iniciais.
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
# Home: o retrato do hero é sorteado entre os RETRATOS de img/retratos/v3 (família RH do banco de
# imagens v1.4: luz suave, sem sombra no rosto, olhar para o título e o botão). Sorteado aqui, o
# navegador já o baixa com prioridade, sem esperar o React montar a página; no celular vai a
# versão menor (-m). O canvas ainda traz 12 retratos em v2, com escala por retrato: o passo 4 troca.
RETRATOS = 18
RETRATO = (
    "<script>(function(){var n=1+Math.floor(Math.random()*" + str(RETRATOS) + "),"
    "m=Math.min(screen.width,window.innerWidth)<=900,l=document.createElement('link');"
    "window.__ndRet=n;window.__ndRetM=m;l.rel='preload';l.as='image';l.fetchPriority='high';"
    "l.href='/img/retratos/v3/r'+(n<10?'0':'')+n+(m?'-m':'')+'.webp';"
    "document.head.appendChild(l)})()</script>\n"
)
RET_A = "this._ret = 1 + Math.floor(Math.random() * 12);"
RET_B = "this._ret = window.__ndRet || (1 + Math.floor(Math.random() * " + str(RETRATOS) + "));"
RET_VELHO = re.compile(r"this\._ret = window\.__ndRet \|\| \(1 \+ Math\.floor\(Math\.random\(\) \* \d+\)\);")
ESCALA_A = "background-size: auto \" + ({ 5: 89, 9: 89, 2: 90, 4: 90, 12: 90 }[this._ret] || 94) + \"%;"
ESCALA_B = "background-size: auto 86%;"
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
        s = s.replace("/img/retratos/v2/r", "/img/retratos/v3/r")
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
    # 12. home: a faixa de clientes mostra as logos (img/clientes/) no lugar dos nomes
    if home:
        s = FAIXA.sub(faixa_de_logos, s)
    # 6. "Fale com a Núcleo" repetidos no meio das seções
    s = tirar_ctas_do_meio(s)
    if s != o:
        open(caminho, "w", encoding="utf-8").write(s)
    return s != o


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


BLOG = '<a href="/blog" style="text-decoration: none;">Blog</a>'


def rodape(m):
    nav = m.group(1)
    nav = nav.replace('<a href="/blog" style="text-decoration: none;">Conteúdos</a>',
                      '<a href="/conteudos" style="text-decoration: none;">Conteúdos</a>')
    # "Privacidade" leva à política de privacidade (/privacidade), não ao Contato
    nav = nav.replace('<a href="/contato" style="text-decoration: none;">Privacidade</a>',
                      '<a href="/privacidade" style="text-decoration: none;">Privacidade</a>')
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


if __name__ == "__main__":
    arquivos = (
        glob.glob(f"{D}/*.html") + glob.glob(f"{D}/servicos/*.html")
        + [f for f in glob.glob(f"{D}/landing-pages/*.html") if not f.endswith("/index.html")]
        + glob.glob(f"{D}/blog/**/*.html", recursive=True)
    )
    mudou = sum(pagina(f) for f in sorted(arquivos))
    print(f"pos_build: {len(arquivos)} páginas lidas, {mudou} alteradas")
