#!/usr/bin/env python3
"""Deux executions du meme modele disent-elles la meme chose ?

Le score sur les cinq controles repond a << trouve-t-il ces defauts-la >>. Il ne
dit rien de la stabilite generale du rapport : deux runs peuvent obtenir le meme
score en signalant des choses entierement differentes.

On mesure donc l'accord directement, sur l'ensemble des entrees d'anomalie, par
deux voies independantes :

  ANCRES  Jaccard sur les couples (fichier, ligne) cites. Robuste au style, mais
          une ancre commune ne garantit pas le meme constat.
  SUJETS  Jaccard sur les symboles COBOL cites dans les titres. Plus proche du
          sens, plus sensible a la formulation.

Leur ecart est lui-meme informatif : ancres hautes et sujets bas = les deux runs
regardent le meme code et en disent autre chose.

IMPORTANT : l'extraction des entrees est IMPORTEE de score_controls.py. Avoir eu
deux copies de ce parseur est precisement ce qui a produit le defaut le plus
grave de cette etude -- une convention de titre non reconnue faisait basculer un
rapport entier dans un repli silencieux. Une seule definition, desormais.
"""
import importlib.util, pathlib, re, sys

_here = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("score_controls", _here / "score_controls.py")
sc = importlib.util.module_from_spec(_spec)
_argv, sys.argv = sys.argv, ["score_controls"]
_spec.loader.exec_module(sc)
sys.argv = _argv

ANCHOR = re.compile(r"([A-Za-z0-9_-]+\.(?:cbl|cpy|jcl|bms|CBL|CPY)):(\d+)")
SYMBOL = re.compile(r"\b([A-Z][A-Z0-9]*(?:-[A-Z0-9]+){1,5})\b")
STOP = {"CBACT04C", "COSGN00C", "CSUSR01Y"}      # noms de fichiers, pas des sujets
# Les identifiants d'entree (A-001, ANOM-014, A-INT-04...) ressemblent a des
# symboles COBOL et sont PROPRES A CHAQUE RUN : les compter ferait chuter
# l'accord de facon purement cosmetique. On coupe donc le titre a son
# separateur et on ne garde que ce qui suit.
IDENT = re.compile(r"^\s*[A-Z][A-Z0-9_-]{1,12}\d\s*[—:.\-]\s*")

def harvest(ref):
    anchors, subjects, n = set(), set(), 0
    for fname, title, body in sc.entries(sc.ALL_RUNS[ref][2]):
        if title in ("anomalies", "analysis"):     # repli fichier entier : pas une entree
            continue
        n += 1
        for a, l in ANCHOR.findall(body):
            anchors.add((a.lower(), int(l)))
        propre = IDENT.sub("", title)
        for sym in SYMBOL.findall(propre):
            if len(sym) >= 6 and sym not in STOP:
                subjects.add(sym)
    return anchors, subjects, n

def jac(a, b):
    return len(a & b) / len(a | b) if (a | b) else 0.0

def jac_tol(a, b, tol=5):
    """Jaccard sur les ancres, a `tol` lignes pres.

    L'egalite stricte est injuste : deux runs qui decrivent le meme defaut, l'un
    en citant la ligne du `PERFORM`, l'autre celle du `IF` deux lignes plus
    haut, compteraient comme un desaccord total. On apparie donc chaque ancre a
    au plus une ancre de l'autre run, meme fichier, ligne proche -- appariement
    glouton, qui sous-estime plutot qu'il ne surestime l'accord.
    """
    reste = sorted(b); pris = []
    for f, l in sorted(a):
        for j, (g, k) in enumerate(reste):
            if g == f and abs(k - l) <= tol:
                pris.append(((f, l), (g, k))); reste.pop(j); break
    inter = len(pris)
    union = len(a) + len(b) - inter
    return (inter / union if union else 0.0), inter

pairs = [tuple(sys.argv[1:3])] if len(sys.argv) >= 3 else [("R6", "R6b"), ("R7", "R7b"), ("R9", "R9b")]
print(f"{'paire':16}{'entrees':>14}{'ancres J':>10}{'communes':>10}{'sujets J':>10}{'communs':>9}")
print("-" * 71)
for x, y in pairs:
    if y not in sc.ALL_RUNS or x not in sc.ALL_RUNS:
        print(f"{x} vs {y:10}   (run absent de la table)"); continue
    ax, sx, nx = harvest(x)
    ay, sy, ny = harvest(y)
    if not nx or not ny:
        print(f"{x} vs {y:10}{nx:6} / {ny:<5}   (un des deux runs n'a pas d'entrees)"); continue
    jt, it = jac_tol(ax, ay)
    print(f"{x} vs {y:10}{nx:6} / {ny:<5}{jac(ax,ay):10.2f}{len(ax&ay):10}{jac(sx,sy):10.2f}{len(sx&sy):9}")
    print(f"    ancres a 5 lignes pres : J={jt:.2f} ({it} appariees sur "
          f"{len(ax)} et {len(ay)})")
    print(f"    sujets communs        : " + (", ".join(sorted(sx & sy)[:8]) or "—"))
    print(f"    vus par {x} seulement  : " + (", ".join(sorted(sx - sy)[:8]) or "—"))
    print(f"    vus par {y} seulement  : " + (", ".join(sorted(sy - sx)[:8]) or "—"))
