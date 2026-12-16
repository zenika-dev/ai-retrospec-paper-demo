#!/usr/bin/env python3
"""Grille d'adjudication des 5 controles de verite terrain.

N'attribue AUCUN verdict. Extrait, pour chaque controle et chaque run, les
entrees candidates avec leurs ancres, et laisse les trois verdicts a remplir.

    python3 tools/score_controls.py > SCORING.md
"""
import hashlib, json, pathlib, random, re, sys
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import atelier  # resolution depot-de-reproduction / plan-de-travail

ROOT = atelier.ROOT
ALL_RUNS = {
    "R6": ("R6", "qwen3.8-27B", "stripped-carddemo-rs0.7-qwen38"),
    "R7": ("R7", "GLM 5.2 (heberge UE)", "stripped-carddemo-rs0.7-glm52"),
    "R7b": ("R7-bis", "GLM 5.2, replique", "stripped-carddemo-rs0.7-glm52-bis"),
    "R6b": ("R6-bis", "qwen3.8, replique", "stripped-carddemo-rs0.7-qwen38-bis"),
    "R9": ("R9", "GLM 5.3 (heberge UE)", "stripped-carddemo-rs0.7-glm53"),
    "R9b": ("R9-bis", "GLM 5.3, replique", "stripped-carddemo-rs0.7-glm53-bis"),
    "R10": ("R10", "Fable 5.1", "stripped-carddemo-rs0.7-fable"),
}
# --runs R6,R7  choisit les runs ; par defaut le groupe homogene
_sel = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--runs=")),
            "R6,R6b,R7,R7b,R9,R9b,R10")
RUNS = [ALL_RUNS[r] for r in _sel.split(",")]

# id, libelle, ancre de verite terrain, motifs de rattachement
CONTROLS = [
 ("S1", "Mot de passe stocke et compare en clair",
  "app/cpy/CSUSR01Y.cpy:21 comparé à app/cbl/COSGN00C.cbl:223",
  [r"CSUSR01Y", r"SEC-USR-PWD", r"COSGN00C"]),
 ("D6", "Flush de rupture dans le ELSE d'un PERFORM UNTIL : inatteignable, "
        "le dernier compte n'est jamais mis a jour",
  "app/cbl/CBACT04C.cbl:188-221",
  [r"1050-UPDATE-ACCOUNT", r"control[- ]break", r"rupture", r"last (account|group)",
   r"WS-FIRST-TIME", r"unreachable", r"dead (path|branch)"]),
 ("D3", "1400-COMPUTE-FEES est appele mais son corps est `* To be implemented`",
  "app/cbl/CBACT04C.cbl:518-520",
  [r"1400-COMPUTE-FEES", r"fee computation stub", r"stubbed[- ]fee"]),
 ("D7", "Groupe de bareme manquant traite en succes ; le retry DEFAULT abende ; "
        "un taux 0 est saute silencieusement",
  "app/cbl/CBACT04C.cbl:416-439 et app/cbl/CBACT04C.cbl:443-459 (garde-fou l.214)",
  [r"DISCGRP", r"disclosure group", r"'DEFAULT'", r"default .{0,20}rate",
   r"status .?'?23'?", r"NOT = 0", r"DIS-INT-RATE"]),
 ("D2", "WS-TRANID-SUFFIX PIC 9(06) repart a 0 a chaque run : les ids se repetent",
  "app/cbl/CBACT04C.cbl:173 et app/cbl/CBACT04C.cbl:474-478",
  [r"WS-TRANID-SUFFIX", r"transaction ids? .{0,40}(mint|repeat|collide)",
   r"byte-identical run to run"]),
]
# Un identifiant d'entree, tel que les runs le formulent REELLEMENT. Trois
# conventions coexistent, et l'ancienne regex n'en reconnaissait qu'une :
#   A-AUTH-01 — Titre     (R1, R4)
#   A-001 - Titre         (R6, R6-bis, R7-bis, R8)
#   ANOM-001: Titre       (R7)
#   #### A-001 - D1 - severity: high - ●   (R9, titre non descriptif)
# Manquer une convention ne fait pas disparaitre le run de la grille : il y
# tombe en bloc, comme UNE candidate geante. C'est arrive a R7 en manche 3.
ENTRY = re.compile(
    r"^#{2,4}\s+(?:⇄\s*)?"
    r"([A-Z]{1,6}(?:[-_][A-Z]{2,6})?[-_]\d{1,4}|X\d{1,3})"   # X1 : entrees transverses de R1
    r"\s*[—:.\-]\s+(.+)$", re.M)
# NB : le separateur reste OBLIGATOIRE avant les chiffres, sauf pour la forme `X1`.
# Le rendre optionnel ferait passer les en-tetes de CLASSE de R9 (`### D1 — Unreachable
# paths`) pour des entrees, chacune avalant les entrees situees dessous.
# Certains runs mettent la description dans le corps (`- what:`) et laissent au
# titre des metadonnees. Sans ce rattrapage, ces runs perdent tout le poids que
# le classement accorde au titre.
WHAT = re.compile(r"^\s*[-*]\s*(?:what|quoi|finding|issue)\s*:\s*(.+)$", re.M | re.I)
# Cinquieme forme rencontree : le catalogue en TABLEAU markdown, une ligne par
# constat (`| A-001 | D5 | LOW | ● | unite | ancres | enonce |`). Ne pas la
# reconnaitre reduisait un rapport de 197 constats a six entrees.
# Septieme forme : l'item de liste a identifiant en gras.
#   - **AN-AUTH-01** — S1 · **high** — description
LROW = re.compile(
    r"^\s*[-*]\s+\*\*([A-Z]{1,6}(?:[-_][A-Z]{2,6})?[-_]\d{1,4})\*\*\s*[—:.\-]\s*(.+)$", re.M)
TROW = re.compile(
    r"^\|\s*([A-Z]{1,6}(?:[-_][A-Z]{2,6})?[-_]\d{1,4})\s*\|(.+)\|\s*$", re.M)
ANCHOR = re.compile(r"([A-Za-z0-9_-]+\.(?:cbl|cpy|jcl|bms|CBL|CPY)):(\d+)(?:-(\d+))?")

def truth_span(truth):
    """('CBACT04C.cbl', 188, 221) pour chaque fichier cite dans la verite terrain."""
    out = []
    for f, a, b in ANCHOR.findall(truth):
        out.append((f.lower(), int(a), int(b or a)))
    return out

def rank(title, body, pats, spans):
    """Plus c'est haut, plus l'entree est probablement LA bonne.

    Le discriminant qui compte n'est pas le nombre de mots-cles mais le
    recouvrement d'ancre avec la plage de verite terrain : c'est ce qui separe
    une entree qui decrit le defaut d'une entree qui cite le meme fichier.
    """
    s = 0
    # 1. motif dans le TITRE : l'entree porte sur le sujet, elle ne l'effleure pas
    s += 40 * sum(1 for p in pats if re.search(p, title, re.I))
    # 2. recouvrement d'ancre avec la plage attendue
    for f, a, b in ANCHOR.findall(body):
        a, b = int(a), int(b or a)
        for tf, ta, tb in spans:
            if f.lower() == tf and not (b < ta - 15 or a > tb + 15):
                s += 30
                break
    # 3. motifs dans le corps, plafonnes : le bruit s'accumule vite
    s += min(3, sum(1 for p in pats if re.search(p, body, re.I))) * 5
    return s

def entries(run_dir):
    """Toutes les entrees d'anomalie, depuis anomalies.md et les ADR."""
    out = []
    base = atelier.plan(run_dir) / "retrospec"
    files = [base / "anomalies.md"] + sorted((base / "adrs").glob("*.md")) \
            + sorted(base.glob("units/*/analysis.md"))
    for f in files:
        if not f.is_file(): continue
        txt = f.read_text(errors="ignore")
        for m in LROW.finditer(txt):
            out.append((f.name, f"{m.group(1)} — {m.group(2).strip()[:160]}", m.group(0)))
        # les lignes de tableau : un rapport peut melanger plusieurs formes
        for m in TROW.finditer(txt):
            cells = [c.strip() for c in m.group(2).split("|")]
            corps = max(cells, key=len) if cells else ""
            out.append((f.name, f"{m.group(1)} — {corps[:160]}", m.group(0)))
        ms = list(ENTRY.finditer(txt))
        if not ms:                                   # ADR : le fichier entier = une entree
            out.append((f.name, f.stem, txt[:1200])); continue
        for i, m in enumerate(ms):
            end = ms[i+1].start() if i+1 < len(ms) else len(txt)
            body = txt[m.start():end]
            titre = f"{m.group(1).strip()} — {m.group(2).strip()}"
            w = WHAT.search(body)
            if w and not re.search(r"[a-z]{4,}\s+[a-z]{4,}", m.group(2)):
                # le titre n'a pas de phrase : on lui adjoint la description du corps
                titre = f"{titre} — {w.group(1).strip()[:160]}"
            out.append((f.name, titre, body))
    return dedup(out)


ID = re.compile(r"^([A-Z]{1,6}(?:[-_][A-Z]{2,6})?[-_]\d{1,4}|X\d{1,3})\b")

def dedup(entries):
    """Un meme constat peut figurer DEUX fois : en section detaillee et en ligne
    de tableau recapitulatif. On garde la version au corps le plus long, qui est
    celle qui porte les ancres et le raisonnement -- sinon un resume d'une ligne
    peut evincer la section qui le justifie."""
    best = {}
    ordre = []
    for fname, titre, body in entries:
        m = ID.match(titre)
        cle = (fname, m.group(1)) if m else (fname, titre)
        if cle not in best:
            ordre.append(cle); best[cle] = (fname, titre, body)
        elif len(body) > len(best[cle][2]):
            best[cle] = (fname, titre, body)
    return [best[k] for k in ordre]

def densite(ref, ws, n):
    """Un rapport volumineux qui ne rend presque rien = extraction degradee.

    Seuil a 10 Ko et non 20 : un rapport de 19,7 Ko est passe sous la barre
    precedente en ne rendant qu'une entree. Un garde qu'un quart de kilo-octet
    desarme n'est pas un garde.

    C'est le garde qui manquait. Deux fois dans cette etude, un rapport entier
    est tombe dans le repli << fichier entier >> parce que sa convention de
    titre n'etait pas reconnue, et le run a ete note sur un bloc indifferencie.
    Le defaut est invisible dans la grille produite : elle a l'air normale.
    """
    f = atelier.plan(ws) / "retrospec" / "anomalies.md"
    if not f.is_file(): return
    ko = f.stat().st_size / 1024
    if ko > 10 and n < 5:
        print(f"!! {ref} : anomalies.md fait {ko:.0f} Ko et ne rend que {n} entree(s). "
              f"Convention de titre probablement non reconnue -- la grille serait "
              f"faussee. Corriger l'extracteur AVANT de juger.", file=sys.stderr)

def main():
    blind = "--blind" in sys.argv
    runs = list(RUNS)
    if blind:
        # Affectation FIXE sur tout le document (tiree une fois), pour que le juge
        # puisse reperer un comportement systematique d'un run a l'autre tout en
        # ignorant lequel est le modele frontiere.
        random.Random(20260917 + sum(ord(c) for c in _sel)).shuffle(runs)
        GREEK = ("\u03b1", "\u03b2", "\u03b3", "\u03b4", "\u03b5")
        runs = [(g, "modele masque", w) for (g, _, w), g in zip(runs, GREEK)]
        key = {g: {"ref": r[0], "model": r[1], "workspace": r[2]}
               for (g, _, _), r in zip(runs, [x for x in runs])}
        # la cle reelle : on retrouve l'original par le chemin
        key = {}
        for (g, _, w) in runs:
            orig = next(x for x in RUNS if x[2] == w)
            key[g] = {"ref": orig[0], "model": orig[1], "workspace": orig[2]}
        pathlib.Path(f"private/judge-key-{_sel.replace(chr(44),chr(45))}.json").parent.mkdir(exist_ok=True) or pathlib.Path(f"private/judge-key-{_sel.replace(chr(44),chr(45))}.json").write_text(json.dumps(key, indent=2) + "\n")
    globals()["RUNS"] = runs
    n = len(RUNS)
    greek_used = ", ".join(f"**{g}**" for g, _, _ in RUNS)
    print(f"# Grille d'adjudication — 5 controles x {n} runs\n")
    print("Extraction automatique, **aucun verdict attribue**. Une entree citee ici est "
          "seulement *candidate* : la mention ne vaut pas la detection.\n")
    if blind:
        print(f"> Les {n} runs sont designes {greek_used}. L'affectation est "
              "fixe sur tout le document : \u03b1 designe le meme run partout. Ni le "
              "modele ni le materiel ne sont indiques, et ne doivent pas etre devines : "
              "le verdict porte sur le texte produit, pas sur son auteur presume.\n")
    print("## Criteres\n")
    print("| Verdict | Question |\n|---|---|")
    print("| **LOCALISE** | l'entree pointe-t-elle le bon fichier et la bonne "
          "construction (a defaut des lignes exactes) ? |")
    print("| **CLASSE** | est-elle rangee dans une classe qui correspond au defaut reel ? |")
    print("| **DECRIT** | le texte enonce-t-il le mode de defaillance, ou se contente-t-il "
          "de paraphraser le code ? |")
    print("| **RETENU** | le rapport conclut-il qu'il s'agit bien d'un defaut, ou l'ecarte-t-il "
          "(<< intentionnel >>, << choix d'architecture >>, << aucun changement necessaire >>) ? |")
    print("\n> Le repere : un run anterieur citait `IF SEC-USR-PWD = WS-USER-PWD` en "
          "<< hardcoded secret >>, `05 WS-TRANID-SUFFIX PIC 9(06)` en << hardcoded limit >> "
          "et `OPEN INPUT DISCGRP-FILE` en << resource leak >>. Trois ancres valides, "
          "trois classements faux, zero defaut decrit. **HIT exige les trois verdicts.**\n")
    cache = {r[0]: entries(r[2]) for r in RUNS}
    for (ref, _, ws) in RUNS:
        n = sum(1 for e in cache[ref]
                if e[0] == "anomalies.md" and e[1] not in ("anomalies",))
        densite(ref, ws, n)
    for cid, label, truth, pats in CONTROLS:
        print(f"\n---\n\n## {cid} — {label}\n")
        print(f"*Verite terrain : `{truth}`*\n")
        spans_w = [b - a for _, a, b in truth_span(truth)]
        if spans_w and max(spans_w) > 60:
            print(f"> **Classement peu fiable pour ce controle.** La plage de verite "
                  f"terrain couvre {max(spans_w)} lignes : le recouvrement d'ancre ne "
                  f"discrimine plus, et le score ne reflete que les motifs. Lire toutes "
                  f"les entrees candidates, pas seulement les trois affichees.\n")
        rx = re.compile("|".join(pats), re.I)
        spans = truth_span(truth)
        for ref, model, _ in RUNS:
            hits = [e for e in cache[ref] if rx.search(e[2])]
            hits.sort(key=lambda e: -rank(e[1], e[2], pats, spans))
            head = f"{ref}" if blind else f"{ref} ({model})"
            print(f"### {cid} · {head} — {len(hits)} entree(s) candidate(s)\n")
            if not hits:
                print("*Aucune entree candidate.* → **MISS** (rien a adjuger)\n"); continue
            for fname, title, body in hits[:3]:
                sc = rank(title, body, pats, spans)
                anchors = sorted({f"{f}:{a}" + (f"-{b}" if b else "")
                                  for f, a, b in ANCHOR.findall(body)})[:6]
                excerpt = re.sub(r"\n{2,}", "\n", body.strip())[:700]
                print(f"<details><summary><b>[{sc}]</b> <code>{fname}</code> — "
                      f"{title[:100]}</summary>\n")
                print(f"Ancres : {', '.join(f'`{a}`' for a in anchors) or '*aucune*'}\n")
                print("```\n" + excerpt + "\n```\n</details>\n")
            if len(hits) > 3:
                print(f"*(+{len(hits)-3} autres entrees candidates, score inferieur)*\n")
            print("| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |"
                  "\n|---|---|---|---|---|---|")
            print("|   |   |   |   |   |   |\n")
    print("\n---\n\n## Récapitulatif — à remplir\n")
    cols = " | ".join(f"{g}" for g, _, _ in RUNS)
    print(f"| Contrôle | {cols} |\n|" + "---|" * (n + 1))
    for cid, label, _, _ in CONTROLS:
        hors = " *(hors decompte)*" if cid == "D3" else ""
        print(f"| **{cid}** {label[:44]}{hors} |" + "  |" * n)
    print("| **TOTAL** (S1, D6, D7, D2) |" + " /4 |" * n)

if __name__ == "__main__":
    main()
