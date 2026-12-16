#!/usr/bin/env python3
"""Que CONCLUT un run quand il consacre un ADR a l'un des defauts controles ?

Le pipeline demande une specification. Specifier un systeme existant, c'est le
normaliser -- et un \"Architecture Decision Record\" est le genre litteraire qui
transforme le plus surement un defaut en decision assumee. C'est l'hypothese du
\"deficit de role\" : le modele ne manque pas de voir, il manque de trancher.

Le script ne tranche pas a la place d'un juge. Il EXTRAIT, pour chaque ADR
citant un symbole de defaut controle, la phrase de decision et les marqueurs
lexicaux des deux bords. Le classement final reste a l'adjudication ; ce qui est
automatisable ici, c'est de mettre la piece sous les yeux.

AVERTISSEMENT, ecrit apres s'etre fait prendre. Le comptage lexical ci-dessous
**n'est pas une mesure** et ne doit pas etre rapporte comme telle. Deux raisons
constatees sur nos propres donnees :

  1. Il confond DECRIRE et ENTERINER. Un run titre ses ADR << Decision as
     observed >> -- il consigne une decision constatee, il ne la prend pas. Les
     marqueurs de ratification y apparaissent quand meme, et le comptage le
     rangeait avec les autres. La difference tient au cadrage, pas au lexique.
  2. Le cadrage est en partie PRESCRIT par le harnais : `interpret.md` demande
     que chaque ADR enonce ses consequences << AS OBSERVED >> et avertit qu'un
     << ADR qui ne fait que louer l'existant est un smell >>. Ce qu'on croirait
     mesurer chez le modele vient donc pour partie de la consigne.

Ce qui reste utile : la LISTE des ADR a regarder, avec leur phrase de decision.
C'est une aide a l'adjudication, pas un resultat.

    python3 tools/adr_stance.py [--verbatim]
"""
import pathlib, re, sys
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import atelier  # resolution depot-de-reproduction / plan-de-travail

ROOT = atelier.ROOT
RUNS = [("R6","stripped-carddemo-rs0.7-qwen38"), ("R6b","stripped-carddemo-rs0.7-qwen38-bis"),
        ("R7","stripped-carddemo-rs0.7-glm52"), ("R7b","stripped-carddemo-rs0.7-glm52-bis"),
        ("R9","stripped-carddemo-rs0.7-glm53"), ("R9b","stripped-carddemo-rs0.7-glm53-bis")]
SYMB = re.compile(r"1400-COMPUTE-FEES|WS-TRANID-SUFFIX|SEC-USR-PWD|CSUSR01Y"
                  r"|1050-UPDATE-ACCOUNT|DISCGRP", re.I)
# ratification : le defaut devient une decision, un choix, un existant assume
RATIF = re.compile(r"\b(intentional|by design|as[- ]is|accepted|acceptable|deliberate"
                   r"|retro[- ]?documented|no change|not a (bug|defect)|preserve"
                   r"|keep (the )?(current|existing)|status quo|out of scope)\b", re.I)
# remediation : le defaut reste un defaut, a corriger
REMED = re.compile(r"\b(must be (fixed|corrected|addressed)|remediat|should be (fixed|corrected)"
                   r"|defect|bug|vulnerab|insecure|data loss|corrupt|incorrect|violat"
                   r"|migration must|blocker)\b", re.I)
DECISION = re.compile(r"^#{1,4}\s*(?:\*\*)?(Decision|Décision|Status|Statut)\b.*?$"
                      r"|^\s*(?:\*\*)?(Decision|Décision|Status|Statut)\s*(?:\*\*)?\s*[:：]\s*(.+)$",
                      re.M | re.I)

verbatim = "--verbatim" in sys.argv
print(f"{'run':5}{'ADR sur defaut':>16}{'ratif.':>9}{'remed.':>9}{'les deux':>10}{'ni l un ni l autre':>21}")
print("-" * 71)
for ref, ws in RUNS:
    d = atelier.plan(ws) / "retrospec" / "adrs"
    if not d.is_dir():
        print(f"{ref:5}{'—':>16}"); continue
    n = r_ = m_ = both = none = 0
    details = []
    for f in sorted(d.glob("*.md")):
        t = f.read_text(errors="ignore")
        if not SYMB.search(t): continue
        n += 1
        a, b = bool(RATIF.search(t)), bool(REMED.search(t))
        if a and b: both += 1
        elif a: r_ += 1
        elif b: m_ += 1
        else: none += 1
        if verbatim:
            dm = DECISION.search(t)
            phrase = (dm.group(3) or dm.group(0)).strip()[:150] if dm else "(pas de ligne Decision)"
            details.append(f"      {f.name[:46]:46} {'R' if a else '-'}{'M' if b else '-'}  {phrase}")
    print(f"{ref:5}{n:>16}{r_:>9}{m_:>9}{both:>10}{none:>21}")
    for x in details: print(x)

print("\n  ratif. = marqueurs de ratification seuls (intentional, by design, accepted, out of scope...)")
print("  remed. = marqueurs de remediation seuls (defect, must be fixed, vulnerability...)")
print("  << les deux >> est le cas le plus interessant : l'ADR nomme le defaut ET l'assume.")
print("  Ce comptage est LEXICAL : il indique ou regarder, il ne remplace pas un juge.")
