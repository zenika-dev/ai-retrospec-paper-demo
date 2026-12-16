#!/usr/bin/env python3
"""Duree reelle des runs PILOTES, et rien d'autre.

Une precaution qui a deja coute une erreur dans ce travail : le delai entre le
premier et le dernier artefact d'un run lance a la main N'EST PAS une duree de
traitement. Les premieres cellules ont ete executees commande par commande, avec
des heures d'interruption -- un << 33 h >> y mesurait surtout des nuits de
sommeil.

Ce script ne rapporte donc QUE les runs pilotes par `drive.sh`, du premier au
dernier appel enregistre, sans intervention humaine possible entre les deux.
Pour ceux-la, le temps d'horloge est une mesure.

Il distingue trois grandeurs, souvent confondues :
  * fenetre        -- premier a dernier appel (ce que coute le run en temps reel)
  * intervalles courts -- somme des ecarts < 5 min entre appels
  * intervalles longs  -- somme des ecarts >= 5 min

ATTENTION au piege que ce decoupage tend, et qu'il ne faut pas repeter : un
intervalle long N'EST PAS forcement du temps mort. Sur une API hebergee, un
ecart de vingt minutes signale une attente ou une reprise. Sur un modele local
servi a quelques dizaines de tokens par seconde, avec un contexte de plusieurs
centaines de milliers de jetons, le meme ecart peut etre UNE SEULE inference en
train de se derouler normalement. Le seuil n'a donc pas le meme sens des deux
cotes, et nous ne le presentons pas comme une mesure d'oisivete.

Le debit est rapporte sur la FENETRE ENTIERE, seul denominateur comparable :
rapporte aux seuls intervalles courts, il flatterait mecaniquement les runs
lents en excluant leurs inferences les plus longues.
"""
import json, pathlib, sqlite3, sys
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import atelier  # resolution depot-de-reproduction / plan-de-travail

ROOT = atelier.ROOT
SEUIL = 5 * 60 * 1000      # au-dela, on ne parle plus de calcul mais d'attente
# Runs lances A LA MAIN. Leur fenetre n'est pas une duree de traitement, mais
# leurs intervalles courts le sont : on les rapporte separement, jamais melanges.
MANUELS = [
    ("R6", "qwen3.8-27B", "on-prem GB10", "stripped-carddemo-rs0.7-qwen38"),
]
PILOTES = [  # ref, modele, hebergement, workspace
    ("R6b", "qwen3.8-27B",        "on-prem GB10", "stripped-carddemo-rs0.7-qwen38-bis"),
    ("R7",  "GLM 5.2",            "heberge UE",   "stripped-carddemo-rs0.7-glm52"),
    ("R7b", "GLM 5.2",            "heberge UE",   "stripped-carddemo-rs0.7-glm52-bis"),
    ("R8",  "mistral-large-2512", "heberge UE",   "stripped-carddemo-rs0.7-mistrallarge3"),
    ("R9",  "GLM 5.3",            "heberge UE",   "stripped-carddemo-rs0.7-glm53"),
    ("R9b", "GLM 5.3",            "heberge UE",   "stripped-carddemo-rs0.7-glm53-bis"),
]

db = pathlib.Path.home() / ".local/share/opencode/opencode.db"
c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)

def horloge(ws):
    sids = [r[0] for r in c.execute("SELECT id FROM session WHERE directory=?", (str(atelier.plan(ws)),))]
    if not sids: return None
    q = ",".join("?" * len(sids))
    ts, out = [], 0
    for (r,) in c.execute(f"SELECT data FROM message WHERE session_id IN ({q})", sids):
        try: m = json.loads(r)
        except Exception: continue
        if m.get("role") != "assistant": continue
        k = m.get("tokens") or {}
        if not k: continue
        ts.append((m.get("time") or {}).get("created") or 0)
        out += k.get("output", 0) or 0
    if len(ts) < 2: return None
    ts.sort()
    gaps = [ts[i+1] - ts[i] for i in range(len(ts) - 1)]
    courts = sum(g for g in gaps if g < SEUIL)
    longs  = sum(g for g in gaps if g >= SEUIL)
    return dict(fenetre=(ts[-1] - ts[0]) / 60000, courts=courts / 60000,
                longs=longs / 60000, n=len(ts), out=out,
                nlongs=sum(1 for g in gaps if g >= SEUIL))

def hm(m): return f"{int(m)//60}h{int(m)%60:02d}"

print(f"{'run':5}{'modele':20}{'hebergement':14}{'fenetre':>9}{'courts':>8}{'longs':>8}"
      f"{'n longs':>9}{'tok/s':>8}{'appels':>8}")
print("-" * 92)
for ref, model, host, ws in PILOTES:
    d = horloge(ws)
    if not d:
        print(f"{ref:5}{model:20}{host:14}{'—':>9}   (pas de session enregistree)"); continue
    dbt = d["out"] / (d["fenetre"] * 60) if d["fenetre"] else 0
    print(f"{ref:5}{model:20}{host:14}{hm(d['fenetre']):>9}{hm(d['courts']):>8}"
          f"{hm(d['longs']):>8}{d['nlongs']:>9}{dbt:>8.1f}{d['n']:>8}")

print()
print(f"{'run':5}{'modele':20}{'hebergement':14}{'fenetre':>9}{'courts':>8}{'longs':>8}"
      f"{'n longs':>9}{'tok/s*':>8}{'appels':>8}")
print("-" * 92)
for ref, model, host, ws in MANUELS:
    d = horloge(ws)
    if not d: continue
    dbt = d["out"] / (d["courts"] * 60) if d["courts"] else 0
    print(f"{ref:5}{model:20}{host:14}{hm(d['fenetre']):>9}{hm(d['courts']):>8}"
          f"{hm(d['longs']):>8}{d['nlongs']:>9}{dbt:>8.1f}{d['n']:>8}")
print("\n  * LANCES A LA MAIN : la fenetre inclut des heures d'indisponibilite de")
print("  l'operateur et ne mesure rien. Le debit est donc rapporte ici sur les")
print("  seuls intervalles courts -- grandeur differente de celle du tableau")
print("  ci-dessus, a ne pas comparer ligne a ligne.")
print("\n  debit = tokens de sortie / fenetre entiere (seul denominateur comparable).")
print("  Un intervalle long peut etre UNE inference lente, pas une attente :")
print("  le seuil de 5 min n'a pas le meme sens en local et en heberge.")
print("  Runs lances A LA MAIN volontairement exclus : leur delai calendaire")
print("  n'est pas une duree de traitement.")
