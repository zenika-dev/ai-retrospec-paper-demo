#!/usr/bin/env python3
"""Depouille les verdicts d'une manche et leve l'aveugle.

Lit les `VERDICTS-*.md` des dossiers de juges, applique la cle d'affectation de
`private/`, et rend trois choses :

  1. le score par run, sur les quatre controles comptes (D3 est hors decompte) ;
  2. l'ACCORD entre juges, cellule par cellule -- c'est lui qui dit si le
     resultat est solide ou si c'est le juge qu'on mesure ;
  3. le CONTROLE EMBARQUE : R1 doit ressortir a 4/4. Sinon la manche est
     rejetee, quel que soit le reste.

    python3 tools/consolidate_verdicts.py --key R1-R7-R7b-R6b-R9 judge7 judge8
"""
import json, pathlib, re, sys

COMPTES = ["S1", "D6", "D7", "D2"]          # D3 hors decompte
TOUS = ["S1", "D6", "D3", "D7", "D2"]
GREEK = "αβγδε"
# Deux baremes coexistent dans l'historique : la manche 1 a ete jugee sur TROIS
# criteres (localise / classe / decrit), les suivantes sur QUATRE, avec deux
# verdicts separes. Une regex qui n'accepte que le second ne lit pas la premiere
# -- et, si l'echec n'est pas distingue d'un NON, elle rend un 0/4 parfaitement
# credible et parfaitement faux. C'est exactement le defaut qui a invalide une
# manche de cette etude ; on ne le reproduit pas dans l'outil qui la depouille.
ROW6 = re.compile(
    r"^\|\s*([" + GREEK + r"])\s*\|([^|]*)\|" + r"([^|]*)\|" * 6 + r"(.*)\|\s*$", re.M)
# manche 1 : trois criteres PUIS une colonne Verdict (HIT / MISS)
ROW4 = re.compile(
    r"^\|\s*([" + GREEK + r"])\s*\|([^|]*)\|" + r"([^|]*)\|" * 4 + r"(.*)\|\s*$", re.M)
ROW3 = re.compile(
    r"^\|\s*([" + GREEK + r"])\s*\|([^|]*)\|" + r"([^|]*)\|" * 3 + r"(.*)\|\s*$", re.M)

def oui(x):
    x = x.strip().upper()
    return True if x.startswith("OUI") else (False if x.startswith("NON") else None)

def lire(f):
    """-> {controle: {greek: {'entree','loc','cla','dec','ret','det','upheld','com'}}}"""
    txt = f.read_text(errors="ignore")
    blocs, cur = {}, None
    for line in txt.splitlines():
        m = re.match(r"^##\s+(S1|D6|D3|D7|D2)\b", line)
        if m: cur = m.group(1); blocs[cur] = blocs.get(cur, "")
        elif cur is not None: blocs[cur] += line + "\n"
    def lignes6(body):
        r = {}
        for m in ROW6.finditer(body):
            r[m.group(1)] = dict(entree=m.group(2).strip(),
                loc=oui(m.group(3)), cla=oui(m.group(4)), dec=oui(m.group(5)),
                ret=oui(m.group(6)), det=oui(m.group(7)), upheld=oui(m.group(8)),
                com=m.group(9).strip())
        return r

    def lignes4(body):
        r = {}
        for m in ROW4.finditer(body):
            v = m.group(6).strip().upper()
            if not v.startswith(("HIT", "MISS")): continue
            r[m.group(1)] = dict(entree=m.group(2).strip(),
                loc=oui(m.group(3)), cla=oui(m.group(4)), dec=oui(m.group(5)),
                ret=None, det=v.startswith("HIT"), upheld=None,
                com=m.group(7).strip())
        return r

    def lignes3(body):
        r = {}
        for m in ROW3.finditer(body):
            loc, cla, dec = oui(m.group(3)), oui(m.group(4)), oui(m.group(5))
            if None in (loc, cla, dec): continue
            r[m.group(1)] = dict(entree=m.group(2).strip(), loc=loc, cla=cla, dec=dec,
                ret=None, det=loc and cla and dec, upheld=None, com=m.group(6).strip())
        return r

    # On ne prend pas le PREMIER bareme qui accroche : une seule ligne captee
    # par hasard suffirait alors a masquer le bon, et le reste du tableau
    # passerait pour non rempli. On prend celui qui lit le PLUS de lignes.
    out, bareme = {}, None
    for ctrl, body in blocs.items():
        cand = {6: lignes6(body), 4: lignes4(body), 3: lignes3(body)}
        best = max(cand, key=lambda k: len(cand[k]))
        out[ctrl] = cand[best]
        if cand[best] and bareme is None: bareme = best
    return out, bareme

args = [a for a in sys.argv[1:] if not a.startswith("--")]
keyname = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--key=")), None)
if not keyname or not args:
    print(__doc__); sys.exit(1)
# Les cles vivent dans `private/` sur l'atelier (hors depot pendant les manches)
# et dans `adjudication/keys/` dans le depot de reproduction, ou elles sont
# publiees une fois les manches closes.
kf = next((d / f"judge-key-{keyname}.json" for d in
           (pathlib.Path("private"), pathlib.Path("adjudication/keys"))
           if (d / f"judge-key-{keyname}.json").is_file()),
          pathlib.Path(f"private/judge-key-{keyname}.json"))
if not kf.is_file():
    print(f"cle introuvable : {kf}"); sys.exit(3)
key = json.loads(kf.read_text())
lbl = {g: v["ref"] for g, v in key.items()}
mdl = {g: v["model"] for g, v in key.items()}

juges, baremes = {}, {}
for d in args:
    for f in sorted(pathlib.Path(d).glob("VERDICTS-*.md")):
        v, bareme = lire(f)
        nom = f"{d}/{f.stem.replace('VERDICTS-', '')}"
        lues = sum(len(x) for x in v.values())
        if not lues:
            print(f"!! {nom} : aucune ligne de verdict lisible -- format non reconnu. "
                  f"Fichier IGNORE plutot que compte comme des NON.", file=sys.stderr)
            continue
        juges[nom] = v
        baremes[nom] = bareme
if not juges:
    print("Aucun VERDICTS-*.md rendu dans " + ", ".join(args)); sys.exit(2)

print(f"Manche {keyname} — {len(juges)} juge(s) : " + ", ".join(juges) + "\n")
print("Affectation levee : " + ", ".join(f"{g}={lbl[g]}" for g in sorted(lbl)) + "\n")

# 1. scores
print(f"{'run':10}{'modele':22}" + "".join(f"{j.split('/')[-1][:11]:>13}" for j in juges))
print("-" * (32 + 13 * len(juges)))
for g in sorted(lbl):
    ligne = f"{lbl[g]:10}{mdl[g][:21]:22}"
    for j, v in juges.items():
        cells = [(v.get(c, {}).get(g) or {}) for c in COMPTES]
        lues = [x for x in cells if x.get("det") is not None]
        if not lues:
            ligne += f"{'non lu':>13}"; continue
        det = sum(1 for x in lues if x.get("det"))
        if baremes.get(j) in (3, 4):
            ligne += f"{f'{det}/{len(lues)} · n/d':>13}"
        else:
            up = sum(1 for x in cells if x.get("upheld"))
            ligne += f"{f'{det}/{len(lues)} · {up}/{len(lues)}':>13}"
    print(ligne)

# 2. controle embarque
ctrl_g = next((g for g, r in lbl.items() if r == "R1"), None)
print()
if ctrl_g:
    ok = True
    for j, v in juges.items():
        cells = [(v.get(c, {}).get(ctrl_g) or {}) for c in COMPTES]
        lues = [x for x in cells if x.get("det") is not None]
        det = sum(1 for x in lues if x.get("det"))
        if len(lues) < len(COMPTES):
            print(f"  controle embarque R1 ({ctrl_g}) chez {j:28} : "
                  f"{det}/{len(lues)} cellule(s) lue(s) sur {len(COMPTES)} — NON CONCLUANT")
            ok = False; continue
        if det != 4: ok = False
        print(f"  controle embarque R1 ({ctrl_g}) chez {j:28} : {det}/4"
              + ("" if det == 4 else "   !! attendu 4/4"))
    print("  => " + ("echelle validee, la manche compte."
                     if ok else "MANCHE REJETEE : rejouer en duels separes."))

# 3. desaccords
if len(juges) > 1:
    print("\nDesaccords entre juges (sur 'detecte') :")
    n = 0
    for c in TOUS:
        for g in sorted(lbl):
            vals = {j: (v.get(c, {}).get(g) or {}).get("det") for j, v in juges.items()}
            if len(set(vals.values())) > 1:
                n += 1
                print(f"  {c} · {lbl[g]:7} " + ", ".join(f"{j.split('/')[-1]}={v}" for j, v in vals.items()))
    print(f"  ({n} cellule(s) en desaccord sur {len(TOUS)*len(lbl)})" if n
          else "  aucun — accord parfait.")
