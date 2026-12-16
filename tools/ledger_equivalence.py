#!/usr/bin/env python3
"""Equivalence de ledger entre deux cellules, modulo le bruit de fabrication.

Les cinq empreintes de comparabilite (app/, units.json, excavate.md,
interpret.md, retrospec-config.yml) ne couvrent PAS le ledger gele : le
substrat, le graphe et le plan de paquets sont construits avant le run et
peuvent differer sans que l'une des cinq bouge. R10, clone d'une autre
lignee, a exhibe sept hachages de ledger divergents.

Cet outil separe deux choses que le hachage brut confond :

  - le BRUIT DE FABRICATION : horodatages, chemin absolu de construction.
    Deux constructions du meme substrat a deux instants donnent deux
    hachages. Cela ne change rien a ce que le modele lit.
  - la DIVERGENCE REELLE : un contenu qui differe. Elle n'est materielle
    que si elle touche une unite du perimetre effectivement executee.

Usage :
  ledger_equivalence.py REF CELL [--unites u1,u2,...] [--latex]
"""
import argparse, hashlib, json, pathlib, sys

# Cles dont la valeur est un artefact de fabrication, pas un contenu.
BRUIT = {"generated_at", "updated_at", "root", "path", "source_root"}

FICHIERS = [
    "substrate/files.json", "substrate/pass1-code.json",
    "substrate/parser-coverage.json", "substrate/substrate-report.json",
    "graph.json", "inventory.json", "communities.json",
    "units.json", "packets.json",
]


def h(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True).encode()).hexdigest()[:8]


def epure(o):
    """Retire recursivement les cles de bruit."""
    if isinstance(o, dict):
        return {k: epure(v) for k, v in o.items() if k not in BRUIT}
    if isinstance(o, list):
        return [epure(x) for x in o]
    return o


def unites_de(paquets):
    return {u["name"]: u for u in paquets.get("units", [])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ref"); ap.add_argument("cell")
    ap.add_argument("--unites", default="interest-calculation,transaction-posting,"
                                         "authentication-and-session")
    ap.add_argument("--latex", action="store_true")
    a = ap.parse_args()
    perimetre = {u.strip() for u in a.unites.split(",")}

    lignes, materiel = [], []
    for f in FICHIERS:
        pa = pathlib.Path(a.ref) / "retrospec/ledger" / f
        pb = pathlib.Path(a.cell) / "retrospec/ledger" / f
        if not (pa.is_file() and pb.is_file()):
            lignes.append((f, "--", "--", "absent")); continue
        da, db = json.load(open(pa)), json.load(open(pb))
        brut = "=" if h(da) == h(db) else "DIFF"
        net = "=" if h(epure(da)) == h(epure(db)) else "DIFF"
        detail = ""
        if net == "DIFF" and f.endswith("packets.json"):
            ua, ub = unites_de(epure(da)), unites_de(epure(db))
            dedans = [u for u in sorted(perimetre) if h(ua.get(u)) != h(ub.get(u))]
            dehors = [u for u in sorted(set(ua) | set(ub))
                      if u not in perimetre and h(ua.get(u)) != h(ub.get(u))]
            detail = f"{len(dedans)} dans le perimetre, {len(dehors)} hors perimetre"
            if dedans:
                materiel.append(f"{f}: unites executees divergentes : {', '.join(dedans)}")
        elif net == "DIFF":
            materiel.append(f"{f}: contenu divergent hors bruit de fabrication")
        lignes.append((f, brut, net, detail))

    if a.latex:
        print(r"\begin{tabular}{lcc l}")
        print(r"\toprule")
        print(r"Artefact du ledger & brut & epure & portee \\")
        print(r"\midrule")
        for f, b, n, d in lignes:
            f = f.replace("_", r"\_")
            print(f"\\texttt{{{f}}} & {b} & {n} & {d} \\\\")
        print(r"\bottomrule"); print(r"\end{tabular}")
    else:
        print(f"REF  {a.ref}\nCELL {a.cell}\nperimetre execute : {', '.join(sorted(perimetre))}\n")
        print(f"  {'artefact':36} {'brut':>6} {'epure':>7}  portee")
        for f, b, n, d in lignes:
            print(f"  {f:36} {b:>6} {n:>7}  {d}")
        print()
        if materiel:
            print("VERDICT : divergence MATERIELLE")
            for m in materiel: print("   -", m)
            return 1
        brut_diff = sum(1 for _, b, _, _ in lignes if b == "DIFF")
        print(f"VERDICT : equivalent sur le perimetre execute "
              f"({brut_diff} hachage(s) brut(s) divergent(s), tous imputables "
              f"au bruit de fabrication ou a des unites non executees)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
