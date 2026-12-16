#!/usr/bin/env python3
"""Le grimoire a-t-il bouge PENDANT le run ?

Une empreinte calculee apres coup ne prouve rien : R8 avait reecrit
`units.json`, nous l'avons restaure, et les quatre hachages concordent
aujourd'hui. Le garde en cours de run (`drive.sh`) echantillonne entre les
unites -- mais dans R9 il etait appele sans etre defini, et n'a donc rien garde.

Le depot, lui, ne ment pas. Le harnais commite a chaque phase ; il suffit de
relire `units.json` a chaque commit. C'est une attestation plus fine que le
garde -- une par frontiere de phase -- et elle est retrospective, donc
applicable a des runs deja termines.

Deux verdicts possibles, et un troisieme qu'il faut savoir lire :
  ATTESTE   le fichier porte l'empreinte gelee a tous les commits
  ALTERE    au moins un commit porte autre chose
  MUET      pas d'historique exploitable : on ne sait pas, et on le dit
"""
import pathlib, subprocess, sys
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import atelier  # resolution depot-de-reproduction / plan-de-travail

FROZEN = "4ac10112"
LEDGER = "retrospec/ledger/units.json"
CORPUS = "b42b7264"          # empreinte de app/, identique dans toutes les cellules
ROOT = atelier.ROOT
RUNS = ["stripped-carddemo-rs0.7-qwen38", "stripped-carddemo-rs0.7-qwen38-bis",
        "stripped-carddemo-rs0.7-glm52", "stripped-carddemo-rs0.7-glm52-bis",
        "stripped-carddemo-rs0.7-glm53", "stripped-carddemo-rs0.7-glm53-bis",
        "stripped-carddemo-rs0.7-mistrallarge3",
        "stripped-carddemo-rs0.7-mistrallarge3-bis",
        "stripped-carddemo-rs0.7-mistrallarge3-ter",
        "stripped-carddemo-rs0.7-fable"]

def git(w, *a):
    return subprocess.run(["git", "-C", str(w), *a], capture_output=True, text=True)

def h8(b):
    import hashlib; return hashlib.sha256(b).hexdigest()[:8]

def empreinte_corpus(w):
    """Le corpus est-il INTACT a la fin du run ?

    `bench/check.sh` le verifie AVANT. Rien ne le verifiait apres -- et un run a
    depose un cache d'outillage dans `app/`, ce qui suffit a faire diverger
    l'empreinte et, sans ce controle, aurait fait sortir la cellule du groupe
    comparable sans que personne le voie.
    """
    import hashlib, pathlib as _p
    app = atelier.app(_nom_courant[0]) if not (w / "app").is_dir() else w / "app"
    if not app.is_dir(): return None
    d = hashlib.sha256()
    for f in sorted(x for x in app.rglob("*") if x.is_file()):
        d.update(str(f.relative_to(app)).encode()); d.update(f.read_bytes())
    return d.hexdigest()[:8]

ko = 0
_nom_courant = [None]
for name in RUNS:
    _nom_courant[0] = name
    w = atelier.plan(name)
    g = atelier.depot(name)
    if not atelier.a_un_historique(name):
        print(f"  {name:44} MUET    (pas de depot)"); ko = 1; continue
    commits = git(g, "log", "--format=%h").stdout.split()
    if not commits:
        print(f"  {name:44} MUET    (aucun commit)"); ko = 1; continue
    seen, bad = set(), []
    for c in commits:
        r = subprocess.run(["git", "-C", str(g), "show", f"{c}:{LEDGER}"],
                           capture_output=True)
        if r.returncode: continue          # le fichier n'existe pas encore a ce commit
        d = h8(r.stdout); seen.add(d)
        if d != FROZEN: bad.append((c, d))
    if not seen:
        print(f"  {name:44} MUET    ({LEDGER} absent de tout l'historique)"); ko = 1
    elif bad:
        print(f"  {name:44} ALTERE  {len(bad)}/{len(commits)} commit(s) : "
              + ", ".join(f"{c}={d}" for c, d in bad[:4])); ko = 1
    else:
        ec = empreinte_corpus(w)
        if ec and ec != CORPUS:
            print(f"  {name:44} ATTESTE {len(commits)} commit(s) — mais CORPUS "
                  f"MODIFIE ({ec} au lieu de {CORPUS})"); ko = 1
        else:
            print(f"  {name:44} ATTESTE {len(commits)} commit(s), corpus intact")

print("\n" + ("Tous les runs sont attestes." if not ko
              else "Au moins un run n'est pas atteste — voir ci-dessus."))
sys.exit(ko)
