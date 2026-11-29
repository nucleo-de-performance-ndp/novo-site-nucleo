"""Imagens de compartilhamento (Open Graph, 1200x630) do site e do blog, no Sistema Enlace.

Uso: python3 og_imagens.py
- Páginas do site: lê SEO de pos_build.py e grava img/og/<nome>.png
- Blog: lê blog/posts.json e grava blog/og/<slug>.png (o _app.html aponta para lá),
  blog/og/blog.png e blog/og/c-<categoria>.png
Só regrava a imagem quando o texto muda; a versão de cada uma fica em og_imagens.json (o ?v= do HTML).

Fontes: as do pacote de identidade (~/Projects/nucleo-identidade-visual/_fonte/fonts) e a
Instrument Serif do próprio site (fonts/), convertida de woff2 na primeira execução.
"""
import json, os, hashlib, io
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

D = os.path.dirname(os.path.abspath(__file__))
PACOTE = os.path.expanduser("~/Projects/nucleo-identidade-visual")
NAVY, GELO, PINK, CINZA = (0, 27, 46), (238, 243, 247), (255, 141, 198), (157, 180, 200)
W, H = 1200, 630


def fonte_var(caminho, tamanho, **eixos):
    f = ImageFont.truetype(caminho, tamanho)
    f.set_variation_by_axes([eixos.get(_tag(a), a["default"]) for a in f.get_variation_axes()])
    return f


def _tag(a):
    n = a["name"] if isinstance(a["name"], str) else a["name"].decode()
    return {"Weight": "wght", "Optical size": "opsz", "Width": "wdth"}.get(n, n)


def serif(tamanho):
    destino = os.path.join(os.path.expanduser("~/.cache"), "nucleo-instrument-serif-italic.ttf")
    if not os.path.exists(destino):
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        t = TTFont(os.path.join(D, "fonts/instrument-serif-italic-latin.woff2"))
        t.flavor = None
        t.save(destino)
    return ImageFont.truetype(destino, tamanho)


BRIC = os.path.join(PACOTE, "_fonte/fonts/Bricolage.ttf")
OUTF = os.path.join(PACOTE, "_fonte/fonts/Outfit.ttf")
LOGO = Image.open(os.path.join(PACOTE, "01-logotipo/png/nucleo-logotipo-gelo-512px.png")).convert("RGBA")


def quebra(d, texto, fonte, largura):
    linhas, atual = [], ""
    for p in texto.split():
        t = (atual + " " + p).strip()
        if d.textlength(t, font=fonte) <= largura or not atual:
            atual = t
        else:
            linhas.append(atual)
            atual = p
    return linhas + [atual] if atual else linhas


def imagem(titulo, rotulo):
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    # arco Chiclete à direita, o mesmo da home
    ax0, ax1, atopo = 880, 1130, 214
    r = (ax1 - ax0) // 2
    d.rounded_rectangle((ax0, atopo, ax1, H + r), radius=r, fill=PINK)
    # logotipo
    lw = 190
    logo = LOGO.resize((lw, round(LOGO.height * lw / LOGO.width)), Image.LANCZOS)
    im.paste(logo, (72, 66), logo)
    # rótulo com o traço a 43°
    f_rot = fonte_var(OUTF, 26, wght=500)
    d.line((72, 214, 86, 200), fill=PINK, width=4)
    d.text((100, 191), rotulo, font=f_rot, fill=CINZA)
    # título: diminui até caber em 4 linhas
    larg = 760
    for tam in (66, 60, 54, 48, 44, 40):
        f_t = fonte_var(BRIC, tam, wght=800, opsz=96, wdth=100)
        linhas = quebra(d, titulo, f_t, larg)
        if len(linhas) <= 4:
            break
    alt = round(tam * 1.06)
    y = 250
    for ln in linhas:
        d.text((70, y), ln, font=f_t, fill=GELO)
        y += alt
    d.text((72, H - 66), "somosnucleo.ai", font=fonte_var(OUTF, 24, wght=500), fill=CINZA)
    return im


MANIFESTO = os.path.join(D, "og_imagens.json")  # caminho da imagem → versão (vai no ?v= do HTML)
VERSOES = json.load(open(MANIFESTO)) if os.path.exists(MANIFESTO) else {}


def gravar(titulo, rotulo, destino):
    chave = hashlib.sha1((titulo + "|" + rotulo + "|v1").encode()).hexdigest()[:10]
    rel = os.path.relpath(destino, D)
    if os.path.exists(destino) and VERSOES.get(rel) == chave:
        return chave, False
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    buf = io.BytesIO()
    imagem(titulo, rotulo).quantize(colors=64, method=Image.Quantize.MEDIANCUT).save(buf, "PNG", optimize=True)
    open(destino, "wb").write(buf.getvalue())
    VERSOES[rel] = chave
    return chave, True


if __name__ == "__main__":
    import importlib.util
    spec = importlib.util.spec_from_file_location("pos_build", os.path.join(D, "pos_build.py"))
    pb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pb)
    novas = 0
    for rota, s in pb.SEO.items():
        novas += gravar(s["og"], s["rotulo"], os.path.join(D, "img/og", s["img"] + ".png"))[1]
    posts = json.load(open(os.path.join(D, "blog/posts.json")))
    app = open(os.path.join(D, "blog/_app.html"), encoding="utf-8").read()
    import re
    cats = dict(re.findall(r'"([a-z0-9-]+)":\{n:"([^"]+)",k:"', app))
    novas += gravar("Marketing explicado por quem opera.", "Blog da Núcleo", os.path.join(D, "blog/og/blog.png"))[1]
    for k, n in cats.items():
        novas += gravar(n, "Blog da Núcleo · tema", os.path.join(D, f"blog/og/c-{k}.png"))[1]
    for p in posts:
        novas += gravar(p["t"], "Blog · " + cats.get(p["c"], ""), os.path.join(D, f"blog/og/{p['s']}.png"))[1]
    json.dump(dict(sorted(VERSOES.items())), open(MANIFESTO, "w"), indent=0)
    print("og_imagens:", novas, "imagens novas ou refeitas")
