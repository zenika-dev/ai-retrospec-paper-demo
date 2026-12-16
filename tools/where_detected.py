#!/usr/bin/env python3
"""Un defaut manque-t-il parce que le modele ne l'a pas VU, ou parce qu'il l'a
perdu en consolidant ?

La distinction est importante pour qui deploie un petit modele : dans le premier
cas le modele est trop faible pour la tache, dans le second il est assez fort
mais le pipeline lui demande de tenir trop de choses a la fois.

Le harnais separe justement les deux moments :
  * `units/<unite>/analysis.md` -- production PAR UNITE, contexte reduit
  * `anomalies.md`              -- consolidation TOUTES UNITES, contexte long

On cherche donc, pour chaque controle, s'il est evoque a l'etage unite alors
qu'il est absent de l'etage consolide. On ne juge pas la qualite de l'evocation
-- c'est un reperage lexical, pas une adjudication.
"""
import pathlib, re, sys
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import atelier  # resolution depot-de-reproduction / plan-de-travail

ROOT = atelier.ROOT
# motifs tres specifiques : le symbole exact du defaut, pas son theme
CTRL = {
 "S1": r"SEC-USR-PWD|CSUSR01Y",
 "D6": r"1050-UPDATE-ACCOUNT|control[- ]break|dernier compte|last account",
 "D7": r"DISCGRP|disclosure group|'DEFAULT'",
 "D2": r"WS-TRANID-SUFFIX",
}
RUNS = [("R6","qwen3.8-27B","stripped-carddemo-rs0.7-qwen38"),
        ("R7","GLM 5.2","stripped-carddemo-rs0.7-glm52"),
        ("R7b","GLM 5.2 rep.","stripped-carddemo-rs0.7-glm52-bis"),
        ("R9","GLM 5.3","stripped-carddemo-rs0.7-glm53"),
        ("R9b","GLM 5.3 rep.","stripped-carddemo-rs0.7-glm53-bis")]

def lire(ps):
    return "\n".join(p.read_text(errors="ignore") for p in ps if p.is_file())

print(f"{'run':5}{'modele':15}" + "".join(f"{c:>14}" for c in CTRL))
print("  (U = present a l'etage unite, C = present dans la consolidation)")
print("-" * 76)
for ref, model, ws in RUNS:
    base = atelier.plan(ws) / "retrospec"
    unites = lire(sorted(base.glob("units/*/analysis.md")))
    conso  = lire([base / "anomalies.md"])
    if not conso: print(f"{ref:5}{model:15}   (pas de consolidation)"); continue
    row = f"{ref:5}{model:15}"
    for cid, pat in CTRL.items():
        rx = re.compile(pat, re.I)
        u, c = bool(rx.search(unites)), bool(rx.search(conso))
        row += f"{('U' if u else '-') + ('C' if c else '-'):>14}"
    print(row)
print("\n  'U-' = vu par unite mais PERDU a la consolidation. C'est le cas qui")
print("  distingue un modele trop faible d'un modele sature par le contexte.")
