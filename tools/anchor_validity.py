#!/usr/bin/env python3
"""Les ancres d'un rapport pointent-elles vers du code qui existe ?

Mesure de qualite **independante de la verite terrain et des juges** -- donc
immune au biais de selection des cinq controles et aux effets d'instrument de
l'adjudication. Elle ne dit pas si le constat est juste ; elle dit si le lecteur
peut aller verifier. Un rapport de retro-specification dont les ancres ne
resolvent pas n'est pas verifiable, quoi qu'il affirme.

Trois verdicts par ancre :
  resolue   le fichier existe ET la ligne existe
  hors bornes  le fichier existe, la ligne est au-dela de sa fin
  fichier absent   aucun fichier de ce nom dans le corpus

Le harnais possede son propre `lint anchors`, mais il verifie SES artefacts avec
SES conventions. Ce script relit le corpus depuis le disque, sans rien supposer.
"""
import pathlib, re, sys, collections
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import atelier  # resolution depot-de-reproduction / plan-de-travail

ROOT = atelier.ROOT
ANCHOR = re.compile(r"([A-Za-z0-9_-]+\.(?:cbl|cpy|jcl|bms|CBL|CPY|JCL|BMS)):(\d+)")
RUNS = [
    ("R6",  "qwen3.8-27B",        "stripped-carddemo-rs0.7-qwen38"),
    ("R6b", "qwen3.8-27B rep.",   "stripped-carddemo-rs0.7-qwen38-bis"),
    ("R7",  "GLM 5.2",            "stripped-carddemo-rs0.7-glm52"),
    ("R7b", "GLM 5.2 rep.",       "stripped-carddemo-rs0.7-glm52-bis"),
    ("R9",  "GLM 5.3",            "stripped-carddemo-rs0.7-glm53"),
    ("R9b", "GLM 5.3 rep.",       "stripped-carddemo-rs0.7-glm53-bis"),
    ("R8",  "mistral-large",      "stripped-carddemo-rs0.7-mistrallarge3"),
    ("R10", "Fable 5.1",          "stripped-carddemo-rs0.7-fable"),
]

def corpus(ws):
    """nom de fichier (minuscules) -> nombre de lignes."""
    app = atelier.app(ws)
    out = {}
    if not app.is_dir(): return out
    for f in app.rglob("*"):
        if f.is_file():
            try: out[f.name.lower()] = f.read_text(errors="ignore").count("\n") + 1
            except Exception: pass
    return out

print(f"{'run':5}{'modele':18}{'ancres':>8}{'resolues':>10}{'%':>7}"
      f"{'hors bornes':>13}{'fichier absent':>16}")
print("-" * 77)
for ref, model, ws in RUNS:
    f = atelier.plan(ws) / "retrospec" / "anomalies.md"
    if not f.is_file():
        print(f"{ref:5}{model:18}{'—':>8}   (pas d'anomalies.md)"); continue
    lignes = corpus(ws)
    vus = set()
    ok = hors = absent = 0
    for nom, num in ANCHOR.findall(f.read_text(errors="ignore")):
        cle = (nom.lower(), int(num))
        if cle in vus: continue
        vus.add(cle)
        n = lignes.get(nom.lower())
        if n is None: absent += 1
        elif int(num) > n: hors += 1
        else: ok += 1
    tot = len(vus)
    pct = 100 * ok / tot if tot else 0
    print(f"{ref:5}{model:18}{tot:>8}{ok:>10}{pct:>6.0f}%{hors:>13}{absent:>16}")

print("\n  Ancres DISTINCTES (fichier, ligne). Une ancre resolue n'est pas une")
print("  ancre pertinente : ce controle etablit la verifiabilite, pas la justesse.")
