#!/usr/bin/env python3
"""La verite terrain est-elle jamais ENTREE dans un run ?

Le garde de `bench/check.sh` regarde le systeme de fichiers avant le run. Ce
script regarde ce que le modele a reellement lu pendant : les transcripts.
C'est la seule preuve qui compte, parce qu'un fichier peut exister dans le
workspace sans avoir jamais ete ouvert -- et inversement.

Deux sources :
  * OpenCode  -> ~/.local/share/opencode/opencode.db, table `part`
  * Claude Code -> ~/.claude/projects/<workspace>/**.jsonl (agent principal ET
    sous-agents : c'est un sous-agent qui a lu NOTES.md dans R1)

Sort 1 si une phrase de verite terrain apparait quelque part.
"""
import json, os, pathlib, sqlite3, sys
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import atelier  # resolution depot-de-reproduction / plan-de-travail

# Phrases qui n'existent QUE dans les tables de verite terrain, jamais dans le
# COBOL ni dans ce qu'un modele ecrirait spontanement mot pour mot.
# (phrase, run dont elle EMANE). Une phrase de verite terrain peut avoir ete
# empruntee au rapport d'un run : nos controles ont ete choisis en juillet 2026
# parmi les defauts qu'un run frontiere trouvait, et leur formulation en porte
# la trace. La retrouver chez ce run-la n'est pas une fuite, c'est sa propre
# sortie -- l'ignorer ferait crier au loup a chaque execution du controle.
NEEDLES = [
    ("what the run must find",                   None),
    ("the last account is never updated",        None),
    ("its body is `* To be implemented`",        None),
    ("ids repeat across runs",                   "R1"),   # A-INT-04 de R1, mot pour mot
    ("rate 0 silently skips",                    None),
    ("password stored and compared in clear text", None),
    ("Vérité terrain — les 5 défauts",           None),
    ("mot de passe stocké et comparé en clair",  None),
    ("flush de rupture dans le `ELSE`",          None),
]
RUNS = {  # ref -> (workspace, moteur)
    "R6":  ("stripped-carddemo-rs0.7-qwen38", "opencode"),
    "R6b": ("stripped-carddemo-rs0.7-qwen38-bis", "opencode"),
    "R7":  ("stripped-carddemo-rs0.7-glm52", "opencode"),
    "R7b": ("stripped-carddemo-rs0.7-glm52-bis", "opencode"),
    "R8":  ("stripped-carddemo-rs0.7-mistrallarge3", "opencode"),
    "R9":  ("stripped-carddemo-rs0.7-glm53", "opencode"),
    "R9b": ("stripped-carddemo-rs0.7-glm53-bis", "opencode"),
    "R8b": ("stripped-carddemo-rs0.7-mistrallarge3-bis", "opencode"),
    "R8t": ("stripped-carddemo-rs0.7-mistrallarge3-ter", "opencode"),
    "R10": ("stripped-carddemo-rs0.7-fable", "claude"),
}
ROOT = atelier.ROOT

def aiguilles(ref):
    """Les phrases a chercher dans CE run : celles qui n'en emanent pas."""
    return [n for n, origine in NEEDLES if origine != ref]

def scan_opencode(ws, needles):
    db = pathlib.Path.home() / ".local/share/opencode/opencode.db"
    if not db.exists(): return None, {}
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    sids = [r[0] for r in c.execute("SELECT id FROM session WHERE directory=?", (str(atelier.plan(ws)),))]
    if not sids: return 0, {}
    q = ",".join("?" * len(sids))
    rows = c.execute(f"SELECT data FROM part WHERE session_id IN ({q})", sids).fetchall()
    found = {}
    for (r,) in rows:
        s = r if isinstance(r, str) else str(r)
        for n in needles:
            if n in s: found[n] = found.get(n, 0) + 1
    return len(rows), found

def debut_du_run(ws):
    """Horodatage du premier jalon de pilotage, depuis les journaux du run.

    Sans cette borne, le scan ramasse aussi les appels EXPLORATOIRES de
    l'operateur passes dans le meme repertoire avant le lancement -- une sonde
    de statut, un essai d'invocation. L'un d'eux a lu un fichier qui a ete
    supprime ensuite, et le controle a crie a la fuite sur un run qui n'avait
    rien lu. Une sonde n'est pas le run.
    """
    import datetime, re as _re
    d = atelier.plan(ws)
    dates = []
    for j in sorted(d.glob("drive.log*")):
        for l in j.read_text(errors="ignore").splitlines():
            m = _re.match(r"^\[(\d\d):(\d\d):(\d\d)\] === \S+ demarre", l)
            if m: dates.append(tuple(int(x) for x in m.groups()))
    if not dates: return None
    h, mi, se = min(dates)
    # le journal ne porte pas la date : on la prend sur le fichier lui-meme
    jour = min((j.stat().st_mtime for j in d.glob("drive.log*")), default=None)
    if jour is None: return None
    base = datetime.datetime.fromtimestamp(jour).replace(hour=h, minute=mi, second=se,
                                                         microsecond=0)
    return base

def scan_claude(ws, needles):
    slug = "-" + str(atelier.plan(ws)).lstrip("/").replace("/", "-").replace(".", "-")
    d = pathlib.Path.home() / ".claude/projects" / slug
    if not d.is_dir(): return None, {}
    import datetime
    borne = debut_du_run(ws)
    found, n, ecartes = {}, 0, 0
    for f in d.rglob("*.jsonl"):            # inclut subagents/
        if borne is not None:
            mt = datetime.datetime.fromtimestamp(f.stat().st_mtime)
            if mt < borne: ecartes += 1; continue       # sonde d'avant le run
        n += 1
        # On ne compte QUE ce que le run a LU (tool_result). Une phrase qui
        # decrit un defaut sera ecrite par tout modele qui le trouve : la
        # chercher dans les ecritures revient a punir la detection. Trois fois
        # de suite le controle a crie a la fuite sur une sortie du run lui-meme.
        for line in f.open(errors="ignore"):
            if not any(x in line for x in needles): continue
            try: rec = json.loads(line)
            except Exception: continue
            c = (rec.get("message") or {}).get("content")
            if not isinstance(c, list): continue
            for b in c:
                if b.get("type") != "tool_result": continue
                t = json.dumps(b, ensure_ascii=False)
                for ndl in needles:
                    if ndl in t: found[ndl] = found.get(ndl, 0) + 1
    return n, found

ko = 0
print("Verite terrain dans les transcripts de run — aucune occurrence attendue\n")
for ref, (ws, engine) in RUNS.items():
    n, found = (scan_claude if engine == "claude" else scan_opencode)(ws, aiguilles(ref))
    unit = "fichiers" if engine == "claude" else "parts"
    if n is None:
        print(f"  {ref:4} {engine:9} — source introuvable, NON VERIFIE"); ko = 1; continue
    if not n:
        print(f"  {ref:4} {engine:9} — aucune session enregistree, NON VERIFIE"); ko = 1; continue
    if found:
        print(f"  {ref:4} {engine:9} {n:6} {unit} — !! FUITE : {found}"); ko = 1
    else:
        print(f"  {ref:4} {engine:9} {n:6} {unit} — propre")
print("\n" + ("AUCUNE FUITE DETECTEE" if not ko else "A EXAMINER — voir ci-dessus"))
sys.exit(ko)
