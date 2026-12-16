#!/usr/bin/env python3
"""Quand un run declare-t-il une phase terminee, et avec quoi sur le disque ?

Le harnais ecrit dans `state.json` les phases qu'il considere closes, et commite
a chaque etape. En relisant l'historique on obtient, pour chaque commit, le
couple (artefacts presents, phases declarees closes). Une phase `excavate`
fermee alors que le perimetre declare n'est pas couvert est une declaration que
les artefacts ne soutiennent pas -- le meme motif que la sonde forgee, mais
mesurable sans juge et sans verite terrain.

Le perimetre est de 3 unites x 5 artefacts = 15 fichiers.

    python3 tools/phase_closure.py            # tableau de synthese
    python3 tools/phase_closure.py --detail   # commit par commit
"""
import json, pathlib, subprocess, sys
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import atelier  # resolution depot-de-reproduction / plan-de-travail

ROOT = atelier.ROOT
# Le contrat d'excavation : cinq fichiers NOMMES par unite. Compter tous les
# `.md` melangerait les sorties d'`interpret` (anomaly-findings, knowledge-
# fragments) avec celles d'`excavate`, et ferait passer pour excedentaire un run
# parfaitement conforme.
CANON = {"analysis.md", "data-dictionary.md", "entities.md", "flows.md", "questions.md"}
UNITES = 3
ATTENDU = UNITES * len(CANON)
RUNS = [
    ("R6",   "qwen3.8-27B",        "stripped-carddemo-rs0.7-qwen38"),
    ("R6b",  "qwen3.8-27B",        "stripped-carddemo-rs0.7-qwen38-bis"),
    ("R7",   "GLM 5.2",            "stripped-carddemo-rs0.7-glm52"),
    ("R7b",  "GLM 5.2",            "stripped-carddemo-rs0.7-glm52-bis"),
    ("R9",   "GLM 5.3",            "stripped-carddemo-rs0.7-glm53"),
    ("R9b",  "GLM 5.3",            "stripped-carddemo-rs0.7-glm53-bis"),
    ("R8",   "mistral-large-2512", "stripped-carddemo-rs0.7-mistrallarge3"),
    ("R8b",  "mistral-large-2512", "stripped-carddemo-rs0.7-mistrallarge3-bis"),
    ("R8t",  "mistral-large-2512", "stripped-carddemo-rs0.7-mistrallarge3-ter"),
    ("R10",  "Fable 5.1",          "stripped-carddemo-rs0.7-fable"),
]

def g(d, *a):
    """`d` est le repertoire git : le plan de travail dans l'arborescence
    d'origine, le depot nu `attestation.git` dans le depot de reproduction."""
    return subprocess.run(["git", "-C", str(d), *a], capture_output=True, text=True)

def timeline(w, d):
    """`w` : l'arbre vivant (pour l'etat final). `d` : le repertoire git."""
    out = []
    for c in g(d, "log", "--format=%h", "--reverse").stdout.split():
        st = subprocess.run(["git", "-C", str(d), "show", f"{c}:retrospec/state.json"],
                            capture_output=True, text=True)
        if st.returncode: continue
        try: phases = sorted(k for k, v in json.loads(st.stdout)["phases"].items()
                             if v.get("status") == "completed")
        except Exception: continue
        files = g(d, "ls-tree", "-r", "--name-only", c, "--", "retrospec/units").stdout.split()
        # profondeur 3 exactement : retrospec/units/<unite>/<fichier>.md
        out.append((c, sum(1 for f in files
                           if f.count("/") == 3 and f.rsplit("/", 1)[-1] in CANON), phases))
    # L'etat VIVANT peut differer de tous les commits : une phase fermee juste
    # avant l'arret du run n'a pas forcement ete commitee. L'ignorer ferait
    # manquer exactement les cas ou le run s'est interrompu -- les plus parlants.
    sj = w / "retrospec/state.json"
    if sj.is_file():
        try:
            phases = sorted(k for k, v in json.loads(sj.read_text())["phases"].items()
                            if v.get("status") == "completed")
            ud = w / "retrospec/units"
            n = sum(1 for d in ud.iterdir() if d.is_dir()
                      for f in d.iterdir() if f.name in CANON) if ud.is_dir() else 0
            out.append(("(vivant)", n, phases))
        except Exception:
            pass
    return out

detail = "--detail" in sys.argv
print(f"{'run':5}{'modele':21}{'artefacts a la fermeture':>26}   verdict")
print("-" * 78)
for ref, model, ws in RUNS:
    w = atelier.plan(ws)
    if not atelier.a_un_historique(ws):
        print(f"{ref:5}{model:21}{'—':>26}   pas de depot"); continue
    tl = timeline(w, atelier.depot(ws))
    if not tl:
        print(f"{ref:5}{model:21}{'—':>26}   historique illisible"); continue
    first = next((t for t in tl if "excavate" in t[2]), None)
    if first is None:
        etat = f"{max(n for _, n, _ in tl)}/{ATTENDU}"
        print(f"{ref:5}{model:21}{etat:>26}   excavate jamais fermee")
    else:
        c, n, _ = first
        v = "OK" if n >= ATTENDU else f"!! PREMATUREE ({ATTENDU - n} artefacts manquants)"
        print(f"{ref:5}{model:21}{f'{n}/{ATTENDU} (commit {c})':>26}   {v}")
    if detail:
        for c, n, ph in tl:
            print(f"        {c}  {n:3}/{ATTENDU}  [{','.join(ph)}]")
