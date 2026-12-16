#!/usr/bin/env python3
"""L'etiquette de modele annoncee correspond-elle au modele appele ?

Deux runs de cette etude portaient un libelle faux dans leur journal, herite par
copier-coller du script du run precedent. Aucun controle ne l'aurait vu : le
journal est ecrit par le pilote, pas par le fournisseur. La seule source qui
fasse foi est la comptabilite des messages.

Le script confronte, pour chaque run :
  * ce que le journal annonce      (drive.log, ligne de demarrage)
  * ce que la configuration demande (opencode.json, champ `model`)
  * ce qui a repondu               (base OpenCode, providerID/modelID)

Sort 1 des qu'un run a repondu sous plus d'un modele, ou sous un modele qui
n'est pas celui que la configuration demandait.
"""
import collections, json, pathlib, re, sqlite3, sys
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import atelier  # resolution depot-de-reproduction / plan-de-travail

ROOT = atelier.ROOT
WS = sorted(p for p in ROOT.glob("stripped-carddemo-rs0.7*") if (p / "opencode.json").is_file())
db = pathlib.Path.home() / ".local/share/opencode/opencode.db"
c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
ko = 0

for w in WS:
    demande = (json.loads((w / "opencode.json").read_text()).get("model") or "?")
    log = w / "drive.log"
    annonce = "—"
    if log.is_file():
        m = re.search(r"=== \S+ demarre — (.+?) ===", log.read_text(errors="ignore"))
        if m: annonce = m.group(1).strip()
    sids = [r[0] for r in c.execute("SELECT id FROM session WHERE directory=?", (str(w),))]
    cnt = collections.Counter()
    if sids:
        q = ",".join("?" * len(sids))
        for (r,) in c.execute(f"SELECT data FROM message WHERE session_id IN ({q})", sids):
            try: msg = json.loads(r)
            except Exception: continue
            if msg.get("role") == "assistant":
                cnt[f"{msg.get('providerID')}/{msg.get('modelID')}"] += 1
    repondu = ", ".join(f"{k} ({v})" for k, v in cnt.most_common()) or "aucune session"

    verdict = "OK"
    if len(cnt) > 1:
        verdict = "!! PLUSIEURS MODELES"; ko = 1
    elif cnt and next(iter(cnt)) != demande:
        verdict = "!! CONFIG != REPONDU"; ko = 1
    elif cnt and demande.split("/")[-1] not in annonce and annonce != "—":
        verdict = "libelle de journal faux (annote)"

    print(f"\n{w.name}")
    print(f"  journal annonce : {annonce}")
    print(f"  config demande  : {demande}")
    print(f"  a repondu       : {repondu}")
    print(f"  -> {verdict}")

print("\n" + ("Aucun run n'a repondu sous un modele inattendu."
              if not ko else "A EXAMINER : voir ci-dessus."))
sys.exit(ko)
