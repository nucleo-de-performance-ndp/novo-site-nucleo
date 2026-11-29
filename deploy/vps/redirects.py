"""Gera o redirects.map do nginx a partir do redirects.tsv (endereço antigo → página nova).
Cada endereço entra com e sem a barra no fim. Uso: python3 deploy/vps/redirects.py <saída>"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
linhas = []
for bruta in open(os.path.join(AQUI, "redirects.tsv"), encoding="utf-8"):
    bruta = bruta.rstrip("\n")
    if not bruta or bruta.startswith("#"):
        continue
    antigo, novo = bruta.split("\t")
    assert antigo.startswith("/") and novo.startswith("/"), bruta
    assert '"' not in antigo + novo and " " not in antigo + novo, bruta
    for chave in {antigo, antigo.rstrip("/") or "/", (antigo.rstrip("/") + "/")}:
        linhas.append(f'"{chave}" "{novo}";')
saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "redirects.map")
with open(saida, "w", encoding="utf-8") as f:
    f.write("# Gerado por deploy/vps/redirects.py a partir de redirects.tsv. Não edite à mão.\n")
    f.write("\n".join(sorted(set(linhas))) + "\n")
print(f"{saida}: {len(set(linhas))} entradas")
