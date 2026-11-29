"""Publica no ar só os artigos do blog com data até hoje (calendário de 15 por dia).

Uso: python3 -I blog_publica.py <blog completo> <pasta publicada do blog> [AAAA-MM-DD]
     (sem data, usa a data de hoje em São Paulo)

<blog completo> é a pasta blog/ do repositório, com todos os artigos já escritos e pré-renderizados,
e a data de cada um em posts.json ("dt"). Monta a versão do dia numa pasta nova e só no fim troca
pela publicada, então o site nunca fica pela metade. O que faz:
  - artigo com data futura fica fora (HTML, data/<slug>.json e og/<slug>.png);
  - home do blog, temas, mapa e busca vêm de _dias/<dia>/, pré-renderizados com só os artigos
    publicados até aquele dia (contagens e paginação batem);
  - nos artigos publicados, cartão para artigo futuro sai e link no texto vira texto simples;
  - posts.json, sitemap.xml, feed.xml e llms.txt só com os publicados.
Roda no deploy (deploy/vps/montar.sh) e todo dia à 00h05 no servidor (cron, ver deploy/vps/VIRADA.md).
Só usa a biblioteca padrão do Python.
"""
import datetime, json, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog_indices  # noqa: E402

LISTAGENS = ("index.html", "mapa.html", "busca.html")


def hoje_sp():
    return (datetime.datetime.utcnow() - datetime.timedelta(hours=3)).date().isoformat()


def limpa(texto, futuros):
    # cartões ("card", "also") que levam a artigo futuro saem inteiros
    texto = re.sub(r'<a class="(?:card|also)[^"]*" href="/blog/([a-z0-9-]+)/?"[^>]*>.*?</a>',
                   lambda m: "" if m.group(1) in futuros else m.group(0), texto, flags=re.S)
    # link no meio do texto vira texto
    return re.sub(r'<a href="/blog/([a-z0-9-]+)/?"[^>]*>(.*?)</a>',
                  lambda m: m.group(2) if m.group(1) in futuros else m.group(0), texto, flags=re.S)


def publicar(fonte, destino, hoje):
    todos = json.load(open(os.path.join(fonte, "posts.json"), encoding="utf-8"))
    pub = [p for p in todos if p["dt"] <= hoje]
    futuros = {p["s"] for p in todos if p["dt"] > hoje}
    dias = sorted(d for d in os.listdir(os.path.join(fonte, "_dias")) if d <= hoje)
    novo = destino.rstrip("/") + ".novo"
    shutil.rmtree(novo, ignore_errors=True)
    shutil.copytree(fonte, novo, ignore=shutil.ignore_patterns("_dias"))
    for s in futuros:
        for f in (f"{s}.html", f"data/{s}.json", f"og/{s}.png"):
            if os.path.exists(os.path.join(novo, f)):
                os.remove(os.path.join(novo, f))
    if dias:
        base = os.path.join(fonte, "_dias", dias[-1])
        for raiz, _, arqs in os.walk(base):
            for a in arqs:
                rel = os.path.relpath(os.path.join(raiz, a), base)
                os.makedirs(os.path.dirname(os.path.join(novo, rel)), exist_ok=True)
                shutil.copyfile(os.path.join(raiz, a), os.path.join(novo, rel))
    for raiz, _, arqs in os.walk(novo):
        for a in arqs:
            f = os.path.join(raiz, a)
            if a.endswith(".html") or (a.endswith(".json") and os.path.basename(raiz) == "data"):
                t = open(f, encoding="utf-8").read()
                if a.endswith(".json"):
                    d = json.loads(t)
                    d["h"] = limpa(d["h"], futuros)
                    d["rel"] = [x for x in d.get("rel", []) if x not in futuros]
                    n = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
                else:
                    n = limpa(t, futuros)
                if n != t:
                    open(f, "w", encoding="utf-8").write(n)
    json.dump(pub, open(os.path.join(novo, "posts.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    blog_indices.gerar(pub, novo)
    velho = destino.rstrip("/") + ".velho"
    shutil.rmtree(velho, ignore_errors=True)
    if os.path.exists(destino):
        os.rename(destino, velho)
    os.rename(novo, destino)
    shutil.rmtree(velho, ignore_errors=True)
    return len(pub), len(futuros), dias[-1] if dias else None


if __name__ == "__main__":
    fonte, destino = sys.argv[1], sys.argv[2]
    hoje = sys.argv[3] if len(sys.argv) > 3 else hoje_sp()
    n, f, dia = publicar(os.path.abspath(fonte), os.path.abspath(destino), hoje)
    print(f"blog_publica {hoje}: {n} artigos no ar, {f} agendados; listagens de {dia}")
