#!/usr/bin/env python3
"""Consommation de tokens, par run, depuis les transcripts.

Deux moteurs, deux comptabilites, et c'est le piege principal :

* Claude Code (JSONL) — une meme reponse apparait sous PLUSIEURS lignes portant
  le meme `message.id`, une par bloc de contenu. `input_tokens` et `cache_*` y
  sont identiques ; `output_tokens` CROIT d'un bloc au suivant. Il faut donc
  dedupliquer par `message.id` puis prendre le **max** de `output_tokens`. Une
  deduplication naive sous-compte la sortie d'un facteur ~100.
* OpenCode (SQLite) — un enregistrement par message assistant, pas de doublon.

Le total rapporte est tout compris : input + output + cache-write + cache-read.
C'est le volume reellement servi par le fournisseur, donc la grandeur qui se
facture et qui occupe la fenetre.

    python3 tools/token_table.py           # tableau lisible
    python3 tools/token_table.py --latex   # lignes pretes a coller
"""
import json, os, pathlib, sqlite3, sys, collections
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import atelier  # resolution depot-de-reproduction / plan-de-travail

ROOT = atelier.ROOT
RUNS = [  # ref, modele, workspace, moteur
    ("R6",  "qwen3.8-27B",        "stripped-carddemo-rs0.7-qwen38",       "opencode"),
    ("R6b", "qwen3.8-27B (rep.)", "stripped-carddemo-rs0.7-qwen38-bis",   "opencode"),
    ("R7",  "GLM 5.2",            "stripped-carddemo-rs0.7-glm52",        "opencode"),
    ("R7b", "GLM 5.2 (rep.)",     "stripped-carddemo-rs0.7-glm52-bis",    "opencode"),
    ("R8",  "mistral-large-2512", "stripped-carddemo-rs0.7-mistrallarge3","opencode"),
    ("R9",  "GLM 5.3",            "stripped-carddemo-rs0.7-glm53",        "opencode"),
    ("R9b", "GLM 5.3 (rep.)",     "stripped-carddemo-rs0.7-glm53-bis",    "opencode"),
    ("R10", "Fable 5.1",         "stripped-carddemo-rs0.7-fable",    "claude"),
]
# $ / M de tokens : in, out, cache-write, cache-read. None = pas de facturation.
TARIF = {
    "Opus 5":             (5.0, 25.0, 6.25, 0.50),
    "Haiku 4.5":          (1.0,  5.0, 1.25, 0.10),
    "GLM 5.2":            (1.4,  4.4, None, 0.14),
    "GLM 5.2 (rep.)":     (1.4,  4.4, None, 0.14),
    "GLM 5.3":            (1.4,  4.4, None, 0.14),
    "GLM 5.3 (rep.)":     (1.4,  4.4, None, 0.14),
    "mistral-large-2512": (2.0,  6.0, None, 0.20),
}

def zero(): return dict(inp=0, out=0, cw=0, cr=0, msgs=0, sessions=0)

def from_opencode(ws):
    db = pathlib.Path.home() / ".local/share/opencode/opencode.db"
    if not db.exists(): return None
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    sids = [r[0] for r in c.execute("SELECT id FROM session WHERE directory=?", (str(atelier.plan(ws)),))]
    if not sids: return None
    q = ",".join("?" * len(sids))
    t = zero(); t["sessions"] = len(sids)
    for (r,) in c.execute(f"SELECT data FROM message WHERE session_id IN ({q})", sids):
        try: m = json.loads(r)
        except Exception: continue
        if m.get("role") != "assistant": continue
        k = m.get("tokens") or {}
        if not k: continue
        cache = k.get("cache") or {}
        t["inp"] += k.get("input", 0) or 0
        t["out"] += k.get("output", 0) or 0
        t["cw"]  += cache.get("write", 0) or 0
        t["cr"]  += cache.get("read", 0) or 0
        t["msgs"] += 1
    return t

def from_claude(ws):
    slug = "-" + str(atelier.plan(ws)).lstrip("/").replace("/", "-").replace(".", "-")
    d = pathlib.Path.home() / ".claude/projects" / slug
    if not d.is_dir(): return None
    # dedup par message.id, max sur output_tokens
    best = {}
    files = list(d.rglob("*.jsonl"))
    for f in files:
        for line in f.open(errors="ignore"):
            try: rec = json.loads(line)
            except Exception: continue
            m = rec.get("message") or {}
            u = m.get("usage")
            if not u or not m.get("id"): continue
            mid = m["id"]
            cur = best.get(mid)
            if cur is None or (u.get("output_tokens", 0) or 0) > cur[1]:
                best[mid] = (u, u.get("output_tokens", 0) or 0)
    t = zero(); t["sessions"] = len([f for f in files if f.parent == d])
    for u, _ in best.values():
        t["inp"] += u.get("input_tokens", 0) or 0
        t["out"] += u.get("output_tokens", 0) or 0
        t["cw"]  += u.get("cache_creation_input_tokens", 0) or 0
        t["cr"]  += u.get("cache_read_input_tokens", 0) or 0
        t["msgs"] += 1
    return t

def cost(model, t):
    p = TARIF.get(model)
    if not p: return None
    i, o, w, r = p
    w = w if w is not None else i          # pas d'ecriture de cache facturee a part
    return (t["inp"]*i + t["out"]*o + t["cw"]*w + t["cr"]*r) / 1e6

rows = []
for ref, model, ws, eng in RUNS:
    t = (from_claude if eng == "claude" else from_opencode)(ws)
    rows.append((ref, model, eng, t, cost(model, t) if t else None))

if "--latex" in sys.argv:
    for ref, model, eng, t, c in rows:
        if not t:
            print(f"{ref} & {model} & \\multicolumn{{3}}{{c}}{{\\emph{{transcripts non conserves}}}} \\\\")
            continue
        tot = t["inp"] + t["out"] + t["cw"] + t["cr"]
        sep = lambda x: f"{x:,}".replace(",", "\\,")     # espace fine, pas de virgule
        cc = "\\$" + sep(round(c)) if c else "local"
        print(f"{ref} & {model} & {tot/1e6:.1f}\\,M & {sep(round(t['out']/1e3))}\\,k & "
              f"{tot/max(t['out'],1):.0f}:1 & {cc} \\\\")
else:
    print(f"{'ref':5}{'modele':22}{'moteur':10}{'total':>10}{'sortie':>10}{'p:c':>7}{'msgs':>7}{'sess':>6}  cout")
    for ref, model, eng, t, c in rows:
        if not t:
            print(f"{ref:5}{model:22}{eng:10}{'—':>10}   transcripts non conserves"); continue
        tot = t["inp"] + t["out"] + t["cw"] + t["cr"]
        print(f"{ref:5}{model:22}{eng:10}{tot/1e6:9.1f}M{t['out']/1e3:9.0f}k"
              f"{tot/max(t['out'],1):6.0f}:1{t['msgs']:7}{t['sessions']:6}  "
              + (f"${c:,.0f}" if c else "local (immobilisation)"))
