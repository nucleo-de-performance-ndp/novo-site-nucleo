"""Refaz blog/sitemap.xml, blog/feed.xml e blog/llms.txt a partir de blog/posts.json.
Também é usado pelo blog_publica.py, que chama gerar() só com os artigos já publicados.

Mesma saída do gera.py do gerador do blog, que lia arquivos que não existem mais; aqui a fonte é o
próprio posts.json do site. A ordem de posts.json é a de publicação (a fila B2B primeiro).
Uso: python3 blog_indices.py
"""
import datetime, email.utils, html, json, os, re, unicodedata

B = "https://somosnucleo.ai/blog/"
ORDEM = ["GEO e busca em IA", "SEO para receita", "Mídia paga pela margem", "IA e operação de marketing",
         "Dados e medição", "CRM e receita", "Marca e conteúdo", "Conversão e sites"]


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


NOME = {slugify(p): p for p in ORDEM}
e = lambda t: html.escape(t, quote=False)


def rfc(d):
    y, m, dd = map(int, d.split("-"))
    return email.utils.format_datetime(datetime.datetime(y, m, dd, 9, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=-3))))


def gerar(posts, D):
    hoje = max(p["dt"] for p in posts)
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">', "  <channel>",
         "    <title>Blog da Núcleo</title>", f"    <link>{B}</link>",
         f'    <atom:link href="{B}feed.xml" rel="self" type="application/rss+xml"/>',
         "    <description>Artigos sobre mídia paga, SEO, GEO, dados e CRM para quem responde pelo orçamento e pela operação.</description>",
         "    <language>pt-BR</language>"]
    for p in posts[:50]:
        u = B + p["s"] + "/"
        x.append(f'    <item><title>{e(p["t"])}</title><link>{u}</link><guid>{u}</guid><pubDate>{rfc(p["dt"])}</pubDate>'
                 f'<category>{e(NOME[p["c"]])}</category><description>{e(p["d"])}</description></item>')
    open(D + "/feed.xml", "w").write("\n".join(x + ["  </channel>", "</rss>", ""]))

    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
         f'  <url><loc>{B}</loc><lastmod>{hoje}</lastmod></url>']
    for c in map(slugify, ORDEM):
        x.append(f'  <url><loc>{B}categoria/{c}/</loc><lastmod>{max((p["dt"] for p in posts if p["c"] == c), default=hoje)}</lastmod></url>')
    x += [f'  <url><loc>{B}{p["s"]}/</loc><lastmod>{p["dt"]}</lastmod></url>' for p in posts]
    open(D + "/sitemap.xml", "w").write("\n".join(x + ["</urlset>", ""]))

    x = ["# Blog da Núcleo", "",
         "> Artigos da Núcleo, AI Marketing Agency com sede em São Paulo, sobre mídia paga, SEO, GEO, dados, CRM e operação de marketing com IA. Cada artigo traz método, fontes consultadas e os limites do que afirma.", ""]
    for nome in ORDEM:
        x += ["## " + nome, ""] + [f'- [{p["t"]}]({B}{p["s"]}/): {p["d"]}' for p in posts if p["c"] == slugify(nome)] + [""]
    open(D + "/llms.txt", "w").write("\n".join(x))


if __name__ == "__main__":
    D = os.path.dirname(os.path.abspath(__file__)) + "/blog"
    todos = json.load(open(D + "/posts.json"))
    gerar(todos, D)
    print("blog_indices:", len(todos), "posts")
