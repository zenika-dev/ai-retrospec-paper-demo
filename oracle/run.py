#!/usr/bin/env python3
"""Oracle de verite terrain : decide les controles depuis le SOURCE, sans juge.

Pourquoi. La menace la plus serieuse de l'etude est que les cinq controles ont
ete SELECTIONNES parmi les defauts qu'un modele frontiere trouvait. Un jeu
construit autour de l'avantage d'un concurrent ne mesure pas une capacite. Si la
verite terrain est DERIVEE du code par un programme qui n'a lu aucun rapport,
la circularite disparait.

Ce que l'oracle est, et n'est pas. Il extrait des premisses par lecture
deterministe du source, puis en derive un verdict -- en dechargeant l'obligation
au solveur SMT quand elle a un contenu logique, et en le disant quand elle n'en
a pas. Il n'est pas un verificateur COBOL general : il decide QUATRE proprietes
nommees, et rend INDECIDABLE des qu'une premisse lui echappe.

    python3 tools/oracle/run.py                  # verdicts
    python3 tools/oracle/run.py --premisses      # avec le detail
    python3 tools/oracle/run.py --mutants        # controle de falsifiabilite
    python3 tools/oracle/run.py --smt            # montre les obligations
    python3 tools/oracle/run.py --balayage       # cherche la propriete dans TOUT le corpus
"""
from __future__ import annotations
import pathlib, re, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cobol import Source
import checks

# Copies, identiques au bit pres, de corpus/app/cbl/CBACT04C.cbl,
# corpus/app/cbl/COSGN00C.cbl et corpus/app/cpy/CSUSR01Y.cpy : l'oracle les lit
# a plat, copybook a cote du programme.
SRC = pathlib.Path(__file__).resolve().parent / "source"
CIBLE = {"S1": "COSGN00C.cbl", "D6": "CBACT04C.cbl",
         "D3": "CBACT04C.cbl", "D2": "CBACT04C.cbl"}

def charger(fichier, dossier=SRC):
    s = Source(pathlib.Path(dossier) / fichier)
    s.charger_copies(dossier)
    return s

def tous(dossier=SRC):
    out = []
    for f in checks.ORACLES:
        r0 = f(charger(CIBLE[f.__name__.split("_")[0].upper()
                       if f.__name__[:2].upper() in CIBLE else "D6"], dossier)) \
             if False else None
        out.append(r0)
    return out

def executer(dossier=SRC):
    res = []
    for f in checks.ORACLES:
        # le controle est le premier champ du Resultat : on charge le bon fichier
        sonde = f(charger("CBACT04C.cbl", dossier)) if f is not checks.s1_mdp_en_clair \
                else f(charger("COSGN00C.cbl", dossier))
        res.append(sonde)
    return res

# --- mutants : l'oracle sait-il dire NON ? --------------------------------
MUTANTS = [
 ("D6", "CBACT04C.cbl", "une 3e valeur pour le drapeau de fin de fichier",
  lambda t: t.replace("MOVE 'Y' TO END-OF-FILE",
                      "MOVE 'Y' TO END-OF-FILE\n                   MOVE 'X' TO END-OF-FILE", 1)),
 ("D3", "CBACT04C.cbl", "le stub recoit un corps reel",
  lambda t: t.replace("      * To be implemented                                                       \n           EXIT.",
                      "           COMPUTE WS-TOTAL-INT = WS-TOTAL-INT + 1                               \n           EXIT.", 1)),
 ("D2", "CBACT04C.cbl", "le compteur est restaure depuis un fichier",
  lambda t: t.replace("           ADD 1 TO WS-TRANID-SUFFIX",
                      "           MOVE FD-ACCT-ID TO WS-TRANID-SUFFIX\n           ADD 1 TO WS-TRANID-SUFFIX", 1)),
 ("D7a", "CBACT04C.cbl", "le cas taux=0 emet une trace",
  lambda t: t.replace("                     IF DIS-INT-RATE NOT = 0",
                      "                     IF DIS-INT-RATE NOT = 0\n                       DISPLAY 'TAUX ZERO'", 1)),
 ("S1", "COSGN00C.cbl", "le programme calcule une empreinte",
  lambda t: t.replace("           IF SEC-USR-PWD = WS-USER-PWD",
                      "           CALL 'SHA256' USING WS-USER-PWD\n           IF SEC-USR-PWD = WS-USER-PWD", 1)),
]
PAR_CTRL = {"S1": checks.s1_mdp_en_clair, "D6": checks.d6_branche_morte,
            "D3": checks.d3_stub, "D2": checks.d2_compteur_volatil,
            "D7a": checks.d7a_taux_zero_silencieux}

def mutants():
    print("Controle de falsifiabilite — chaque mutation doit faire TOMBER le verdict.\n")
    ok = 0
    for ctrl, fichier, desc, muter in MUTANTS:
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            for f in SRC.glob("*"): (d / f.name).write_text(f.read_text(errors="ignore"))
            cible = d / fichier
            avant = cible.read_text()
            cible.write_text(muter(avant))
            change = cible.read_text() != avant
            r = PAR_CTRL[ctrl](charger(fichier, d))
            tombe = r.verdict != "ETABLI"
            ok += tombe and change
            etat = "OK  " if (tombe and change) else "!! "
            print(f"  {etat} {ctrl} — {desc}")
            print(f"       mutation appliquee : {change} | verdict : {r.verdict}")
            if not tombe:
                print(f"       >> L'ORACLE N'A PAS BRONCHE. Il ne discrimine pas.")
            else:
                for e, o, p in r.premisses:
                    if not o: print(f"       premisse tombee : {e}")
    print(f"\n  {ok}/{len(MUTANTS)} mutations correctement detectees.")
    return ok == len(MUTANTS)

def balayage():
    """L'oracle cherche-t-il la propriete PARTOUT, ou seulement la ou on l'attend ?

    Une verite terrain doit etre exhaustive sur les classes qu'elle score, pas
    illustrative. Un oracle qui decide une propriete peut la chercher dans tout
    le corpus -- c'est ce qui separe un jeu de controles d'un echantillon
    d'anecdotes. Applique a D3 (paragraphe au corps vide et pourtant appele),
    ce balayage a exhibe un defaut que notre verite terrain ne scorait pas.
    """
    import re as _re
    app = pathlib.Path(__file__).resolve().parents[1] / "corpus" / "app"
    if not app.is_dir():
        print("corpus introuvable :", app); return 1
    # Insensible a la casse : le corpus porte 39 `.cbl` et 5 `.CBL`. Un
    # balayage qui en rate cinq sur quarante-quatre est un comble pour un outil
    # dont l'argument est l'exhaustivite.
    programmes = sorted(f for f in app.rglob("*") if f.suffix.lower() == ".cbl")
    trouves = []
    for f in programmes:
        try: s = Source(f)
        except Exception: continue
        for para in s.paragraphes():
            instr = [l.code.rstrip(".").strip().upper() for l in para.instructions]
            if instr and not all(i in ("EXIT", "CONTINUE", "") for i in instr): continue
            appels = s.occurrences(rf"\bPERFORM\s+{_re.escape(para.nom)}\b")
            if appels:
                trouves.append((f.name, para.nom, para.debut, len(appels)))
    SCORE = {"1400-COMPUTE-FEES"}
    print(f"Balayage du corpus pour la propriete de D3 "
          f"(corps vide ET appele) sur {len(programmes)} programmes.\n")
    for n, p_, l, a in trouves:
        marque = "  scoré" if p_ in SCORE else "  ** NON SCORE **"
        print(f"  {n:16} {p_:26} ligne {l:4}  {a} appel(s){marque}")
    manquants = [t for t in trouves if t[1] not in SCORE]
    print(f"\n  {len(trouves)} instance(s) dans le corpus, "
          f"{len(trouves)-len(manquants)} scoree(s) par la verite terrain.")
    if manquants:
        print("  La verite terrain est INCOMPLETE sur sa propre classe de propriete.")
    return 0

def main():
    if "--balayage" in sys.argv:
        sys.exit(balayage())
    if "--mutants" in sys.argv:
        sys.exit(0 if mutants() else 1)
    res = executer()
    detail = "--premisses" in sys.argv
    smt = "--smt" in sys.argv
    print(f"{'ctrl':5}{'verdict':13}enonce")
    print("-" * 78)
    for r in res:
        print(f"{r.controle:5}{r.verdict:13}{r.enonce}")
        if detail:
            for e, ok, p in r.premisses:
                print(f"       [{'ok' if ok else 'KO'}] {e}")
                print(f"            {p}")
            print(f"       -> {r.motif}")
        if smt and r.obligation:
            print("       obligation SMT :")
            for l in r.obligation.splitlines(): print(f"         {l}")
    etablis = sum(1 for r in res if r.verdict == "ETABLI")
    print(f"\n  {etablis}/{len(res)} controles etablis depuis le source, sans juge.")

if __name__ == "__main__":
    main()
