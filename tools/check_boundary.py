#!/usr/bin/env python3
"""Garde-fou de la frontiere (instrument/BOUNDARY.md).

Verifie, de maniere exacte plutot qu'approchee, que le sous-ensemble publie
de l'instrument ne depend pas de la moitie gelee du pipeline de substrat.

Trois controles :

  1. IMPORTS     -- aucun module Python publie n'importe `retrospec_parse`
                    ni une dependance de la moitie gelee (tree_sitter, magika,
                    igraph, leidenalg, pydantic). Analyse de l'AST, pas du
                    texte : un nom cite dans un commentaire ou une docstring
                    ne compte pas, un import conditionnel dans une fonction
                    compte.
  2. APPELS      -- aucun script shell publie n'invoque `parse.sh`/`parse.py`
                    ni ne provisionne le venv du parseur. Les lignes de
                    commentaire sont ignorees.
  3. CLOTURE     -- chaque reference citee par une commande ou une reference
                    est presente.

Sortie : 0 si la frontiere tient, 1 sinon, avec la liste des violations.
"""
import argparse, ast, pathlib, re, sys

INTERDITS = {"retrospec_parse", "tree_sitter", "tree_sitter_language_pack",
             "magika", "igraph", "leidenalg", "pydantic", "pypdf"}
APPELS = re.compile(r"(parse\.sh|parse\.py|RETROSPEC_VENV|\.venv/bin)")
CITE = re.compile(r"references/([a-z-]+\.md)")


def imports_de(chemin):
    """Tout nom de module importe, y compris dans un import local."""
    arbre = ast.parse(chemin.read_text(encoding="utf-8"), filename=str(chemin))
    for n in ast.walk(arbre):
        if isinstance(n, ast.Import):
            for a in n.names:
                yield a.name.split(".")[0], n.lineno
        elif isinstance(n, ast.ImportFrom):
            if n.level == 0 and n.module:
                yield n.module.split(".")[0], n.lineno


def sans_commentaire(ligne):
    """Retire un commentaire shell, en respectant les guillemets simples."""
    hors, q = [], None
    for c in ligne:
        if q:
            hors.append(c)
            if c == q: q = None
        elif c in "\"'":
            q = c; hors.append(c)
        elif c == "#":
            break
        else:
            hors.append(c)
    return "".join(hors)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("instrument", nargs="?", default="instrument")
    a = ap.parse_args()
    I = pathlib.Path(a.instrument)
    if not I.is_dir():
        print(f"repertoire introuvable : {I}", file=sys.stderr); return 2
    viol = []

    # 1. imports
    pys = sorted(list((I / "scripts/python").glob("*.py")) + list((I / "lens").glob("*.py")))
    for f in pys:
        for mod, lno in imports_de(f):
            if mod in INTERDITS:
                viol.append(f"IMPORT  {f}:{lno} importe '{mod}' (moitie gelee)")
    print(f"  1. imports  : {len(pys)} module(s) analyse(s) par AST")

    # 2. appels
    shs = sorted((I / "scripts/bash").glob("*.sh"))
    for f in shs:
        for lno, ligne in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if APPELS.search(sans_commentaire(ligne)):
                viol.append(f"APPEL   {f}:{lno} invoque la moitie gelee")
    print(f"  2. appels   : {len(shs)} script(s) shell analyse(s)")

    # 3. cloture
    docs = sorted(list((I / "commands").glob("*.md")) + list((I / "references").glob("*.md")))
    cites = set()
    for f in docs:
        cites |= set(CITE.findall(f.read_text(encoding="utf-8")))
    for c in sorted(cites):
        if not (I / "references" / c).is_file():
            viol.append(f"CLOTURE reference citee mais absente : references/{c}")
    print(f"  3. cloture  : {len(cites)} reference(s) citee(s), {len(docs)} document(s)")

    print()
    if viol:
        print("FRONTIERE VIOLEE :")
        for v in viol: print("   -", v)
        return 1
    print("FRONTIERE TENUE : le sous-ensemble publie ne depend pas de la moitie gelee.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
