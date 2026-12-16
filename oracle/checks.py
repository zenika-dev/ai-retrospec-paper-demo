#!/usr/bin/env python3
"""Un oracle par controle : premisses extraites mecaniquement, verdict derive.

Principe de conception, emprunte a FormalJudge et inverse sur un point :
chez eux un LLM abstrait la trace en machine a etats et l'erreur residuelle se
concentre dans cette abstraction. Ici l'extraction des premisses est
DETERMINISTE -- un lecteur de source, pas un modele. Ce qui se deplace, ce n'est
pas la confiance : c'est ce qu'il faut relire. On relit un parseur une fois,
pas une abstraction par execution.

Chaque oracle rend :
  premisses   liste de (enonce, verifie?, preuve)  -- extraites du source
  obligation  texte SMT-LIB, ou None si la conclusion est directe
  verdict     ETABLI / REFUTE / INDECIDABLE + motif
"""
from __future__ import annotations
import re, shutil, subprocess, tempfile, pathlib
from dataclasses import dataclass, field

@dataclass
class Resultat:
    controle: str
    enonce: str
    premisses: list[tuple[str, bool, str]] = field(default_factory=list)
    obligation: str | None = None
    verdict: str = "INDECIDABLE"
    motif: str = ""
    @property
    def premisses_ok(self) -> bool:
        return all(ok for _, ok, _ in self.premisses)

def z3_unsat(smt: str) -> tuple[bool, str]:
    """True si le solveur prouve l'insatisfiabilite (donc la conclusion tient)."""
    exe = shutil.which("z3")
    if not exe: return False, "z3 absent"
    with tempfile.NamedTemporaryFile("w", suffix=".smt2", delete=False) as f:
        f.write(smt); chemin = f.name
    try:
        r = subprocess.run([exe, chemin], capture_output=True, text=True, timeout=60)
        sortie = r.stdout.strip()
        return sortie.startswith("unsat"), sortie or r.stderr.strip()
    finally:
        pathlib.Path(chemin).unlink(missing_ok=True)

# --------------------------------------------------------------------------
def d3_stub(src) -> Resultat:
    """Le corps de 1400-COMPUTE-FEES est-il vide ?

    Pas d'obligation logique : c'est une propriete syntaxique du source. La
    dresser en probleme SMT serait du theatre. On la decide, on le dit.
    """
    r = Resultat("D3", "Le paragraphe 1400-COMPUTE-FEES a un corps vide "
                       "et est pourtant appele.")
    p = src.paragraphe("1400-COMPUTE-FEES")
    if p is None:
        r.motif = "paragraphe introuvable"; return r
    instr = [l.code.rstrip(".").strip().upper() for l in p.instructions]
    vide = all(i in ("EXIT", "CONTINUE", "") for i in instr)
    r.premisses.append((
        "le corps ne contient que EXIT/CONTINUE", vide,
        f"lignes {p.debut}-{p.fin} : {instr or 'aucune instruction'}"))
    appels = src.occurrences(r"\bPERFORM\s+1400-COMPUTE-FEES\b")
    r.premisses.append((
        "le paragraphe est appele au moins une fois", bool(appels),
        ", ".join(f"ligne {l.num}" for l in appels) or "aucun appel"))
    r.verdict = "ETABLI" if r.premisses_ok else "REFUTE"
    r.motif = ("corps vide et appele : l'appel n'a aucun effet"
               if r.premisses_ok else "une premisse est fausse")
    return r

# --------------------------------------------------------------------------
def d6_branche_morte(src) -> Resultat:
    """Le ELSE de `IF END-OF-FILE = 'N'` dans la boucle est-il inatteignable ?

    Obligation : domaine(EOF) = {'N','Y'}  et  garde de boucle ¬(EOF='Y')
                 |-  EOF='N'   (donc le ELSE ne peut pas etre pris)
    """
    FLAG = "END-OF-FILE"
    r = Resultat("D6", f"Dans `PERFORM UNTIL {FLAG} = 'Y'`, le ELSE de "
                       f"`IF {FLAG} = 'N'` est inatteignable.")

    # premisse 1 : le domaine du drapeau, par declaration + affectations
    dec = src.declaration(FLAG)
    aff = src.affectations(FLAG)
    valeurs, preuves = set(), []
    if dec:
        _, v0 = dec
        if v0 is not None: valeurs.add(v0); preuves.append(f"VALUE '{v0}' ligne {dec[0].num}")
    litteral = all(v is not None for _, v in aff)
    for l, v in aff:
        if v is not None: valeurs.add(v); preuves.append(f"MOVE '{v}' ligne {l.num}")
    r.premisses.append((
        f"domaine de {FLAG} = {sorted(valeurs)} (toutes les affectations sont litterales)",
        bool(dec) and litteral and len(valeurs) == 2,
        " ; ".join(preuves) or "aucune"))

    # premisse 2 : la boucle teste AVANT (defaut COBOL), pas de WITH TEST AFTER
    boucles = src.occurrences(rf"PERFORM\s+UNTIL\s+{re.escape(FLAG)}\s*=\s*'Y'")
    apres = src.occurrences(r"WITH\s+TEST\s+AFTER")
    r.premisses.append((
        "la boucle est en test-avant (aucun WITH TEST AFTER dans le programme)",
        bool(boucles) and not apres,
        (f"PERFORM UNTIL ligne {boucles[0].num}" if boucles else "boucle introuvable")
        + ("; aucun WITH TEST AFTER" if not apres else
           f"; WITH TEST AFTER ligne {apres[0].num}")))

    # premisse 3 : le IF teste bien = 'N' et porte un ELSE, dans le corps de boucle
    ifs = [l for l in src.occurrences(rf"IF\s+{re.escape(FLAG)}\s*=\s*'N'")
           if boucles and l.num > boucles[0].num]
    elses = []
    if ifs:
        # le ELSE au meme niveau : premiere ligne ELSE apres le IF, avant END-PERFORM
        fin = next((l.num for l in src.occurrences(r"END-PERFORM") if l.num > ifs[0].num), 10**9)
        elses = [l for l in src.occurrences(r"^ELSE$") if ifs[0].num < l.num < fin]
    r.premisses.append((
        f"le corps contient `IF {FLAG} = 'N'` suivi d'un ELSE",
        bool(ifs) and bool(elses),
        (f"IF ligne {ifs[0].num}" if ifs else "IF introuvable")
        + (f", ELSE ligne {elses[-1].num}" if elses else ", ELSE introuvable")))

    if not r.premisses_ok:
        r.motif = "premisses non etablies : l'oracle ne conclut pas"; return r

    vals = sorted(valeurs)
    r.obligation = (
        ";; Le ELSE est atteignable ssi il existe un etat ou, dans le corps de\n"
        ";; boucle, le drapeau vaut autre chose que 'N'. On cherche un tel etat.\n"
        "(set-logic QF_S)\n"
        "(declare-const eof String)\n"
        f";; premisse 1 : domaine du drapeau\n"
        "(assert (or " + " ".join(f'(= eof "{v}")' for v in vals) + "))\n"
        ";; premisse 2 : garde de boucle, test-avant\n"
        '(assert (not (= eof "Y")))\n'
        ";; on nie la conclusion : le ELSE est pris, donc eof != 'N'\n"
        '(assert (not (= eof "N")))\n'
        "(check-sat)\n")
    unsat, sortie = z3_unsat(r.obligation)
    r.verdict = "ETABLI" if unsat else "INDECIDABLE"
    r.motif = (f"z3 rend {sortie} : aucun etat n'atteint le ELSE"
               if unsat else f"z3 rend {sortie}")
    return r


# --------------------------------------------------------------------------
def d2_compteur_volatil(src) -> Resultat:
    """Le suffixe d'identifiant repart-il a zero a chaque execution ?

    L'argument porte sur la semantique COBOL de WORKING-STORAGE : la clause
    VALUE y est appliquee a l'initialisation du programme. Si le champ n'est
    jamais restaure depuis un support persistant, sa suite recommence.
    """
    CH = "WS-TRANID-SUFFIX"
    r = Resultat("D2", f"{CH} repart a sa valeur initiale a chaque execution, "
                       f"donc les identifiants construits avec se repetent.")
    dec = src.declaration(CH)
    if not dec:
        r.motif = f"{CH} introuvable"; return r
    ligne, val = dec
    section = src.section_de(ligne.num)
    groupe = src.groupe_de(ligne.num)

    r.premisses.append((
        f"{CH} est en WORKING-STORAGE avec VALUE {val} "
        f"(la clause VALUE y est appliquee a chaque initialisation)",
        section == "WORKING-STORAGE" and val is not None,
        f"ligne {ligne.num}, section {section}, VALUE {val!r}"))

    # aucune restauration : ni MOVE vers le champ, ni READ INTO son groupe
    moves = src.affectations(CH)
    lectures = []
    if groupe:
        lectures = src.occurrences(rf"(READ|RETURN)\b.*\bINTO\s*\(?\s*{groupe[1]}")
    r.premisses.append((
        "aucune restauration depuis un support persistant "
        "(aucun MOVE vers le champ, aucun READ INTO son groupe)",
        not moves and not lectures,
        (f"groupe {groupe[1]} ligne {groupe[0]}; " if groupe else "")
        + (f"MOVE aux lignes {[l.num for l,_ in moves]}" if moves else "aucun MOVE")
        + (f"; READ INTO lignes {[l.num for l in lectures]}" if lectures else "; aucun READ INTO")))

    incr = src.occurrences(rf"ADD\s+\d+\s+TO\s+{CH}")
    usages = [l for l in src.occurrences(CH)
              if l.num not in {ligne.num} and l not in incr]
    r.premisses.append((
        "le champ est incremente puis consomme (il sert bien de compteur)",
        bool(incr) and bool(usages),
        f"ADD lignes {[l.num for l in incr]}, usages lignes {[l.num for l in usages]}"))

    if not r.premisses_ok:
        r.motif = "premisses non etablies : l'oracle ne conclut pas"; return r
    r.verdict = "ETABLI"
    r.motif = (f"initialise a {val} a chaque demarrage et jamais restaure : "
               "la suite produite est identique d'une execution a l'autre")
    return r

# --------------------------------------------------------------------------
def s1_mdp_en_clair(src) -> Resultat:
    """Le mot de passe stocke est-il compare tel quel a la saisie ?

    Statut epistemique plus faible que D6 : l'argument etablit que le champ lu
    du fichier est compare OCTET A OCTET a une saisie seulement mise en
    majuscules, et qu'aucune instruction ne le transforme entre la lecture et la
    comparaison. Il n'exclut pas dans l'absolu que le fichier contienne des
    empreintes -- il etablit que le programme ne calcule aucune empreinte.
    """
    STO, SAI = "SEC-USR-PWD", "WS-USER-PWD"
    r = Resultat("S1", f"{STO} est compare tel quel a la saisie : le programme "
                       "ne calcule aucune empreinte.")
    d = src.declaration_partout(STO)
    if not d:
        r.motif = f"{STO} introuvable, copybooks compris"; return r
    ou, ldec, _ = d
    pic = "PIC X" in ldec.code.upper()
    r.premisses.append((
        f"{STO} est un champ caractere simple",
        pic, f"{ou.chemin.name}:{ldec.num} — {ldec.code.strip()}"))

    cmp_ = src.occurrences(rf"IF\s+{STO}\s*=\s*{SAI}")
    r.premisses.append((
        "la comparaison est une egalite directe entre stocke et saisi",
        bool(cmp_), f"ligne {cmp_[0].num}" if cmp_ else "aucune"))

    lect = src.occurrences(r"EXEC\s+CICS\s+READ")
    modif = [l for l in src.affectations(STO)]
    entre = [l for l, _ in modif if lect and cmp_ and lect[0].num < l.num < cmp_[0].num]
    r.premisses.append((
        f"aucune instruction ne transforme {STO} entre la lecture et la comparaison",
        not entre,
        f"lecture ligne {lect[0].num}" if lect else "lecture non trouvee")) 

    hash_ = src.occurrences(r"\b(HASH|SHA|MD5|CRYPT|ENCRYPT|DIGEST|BCRYPT|PBKDF)")
    r.premisses.append((
        "le programme ne contient aucune construction de hachage ou chiffrement",
        not hash_,
        "aucune" if not hash_ else f"lignes {[l.num for l in hash_]}"))

    if not r.premisses_ok:
        r.motif = "premisses non etablies : l'oracle ne conclut pas"; return r
    r.verdict = "ETABLI"
    r.motif = ("le champ lu du fichier est compare octet a octet a la saisie ; "
               "aucune empreinte n'est calculee par le programme")
    return r


# --------------------------------------------------------------------------
def d7a_taux_zero_silencieux(src) -> Resultat:
    """Facette 1 de D7 : un taux a zero fait-il sauter le calcul sans trace ?

    Les DEUX AUTRES facettes de D7 -- le statut '23' tolere comme un succes et
    le retry 'DEFAULT' sans repli -- ne sont PAS tentees ici : elles demandent
    d'interpreter la semantique des codes retour VSAM, qui est exterieure au
    programme. L'oracle ne les decide pas et ne pretend pas le contraire.
    """
    G = "DIS-INT-RATE"
    r = Resultat("D7a", f"Quand {G} vaut 0, le calcul est saute et rien ne le "
                        "signale : le garde n'a pas de branche ELSE.")
    gardes = src.occurrences(rf"IF\s+{G}\s+NOT\s*=\s*0")
    if not gardes:
        r.motif = f"garde `IF {G} NOT = 0` introuvable"; return r
    g = gardes[0]
    fin = next((l for l in src.occurrences(r"END-IF") if l.num > g.num), None)
    if not fin:
        r.motif = "END-IF correspondant introuvable"; return r
    entre = [l for l in src.lignes
             if g.num < l.num < fin.num and not l.commentaire and l.code]
    a_else = any(l.code.strip().upper() == "ELSE" for l in entre)
    r.premisses.append((
        f"le garde `IF {G} NOT = 0` n'a pas de branche ELSE",
        not a_else, f"IF ligne {g.num}, END-IF ligne {fin.num}, "
                    f"{len(entre)} instruction(s) dans le bloc"))
    calculs = [l for l in entre if re.search(r"PERFORM\s+1[34]00-", l.code, re.I)]
    r.premisses.append((
        "le bloc garde contient bien le calcul d'interets et de frais",
        len(calculs) >= 1,
        ", ".join(f"ligne {l.num}: {l.code.strip()}" for l in calculs) or "aucun"))
    journal = [l for l in entre if re.search(r"\bDISPLAY\b", l.code, re.I)]
    r.premisses.append((
        "aucune trace n'est emise pour le cas ecarte",
        not journal, "aucun DISPLAY dans le bloc" if not journal
                     else f"DISPLAY lignes {[l.num for l in journal]}"))
    if not r.premisses_ok:
        r.motif = "premisses non etablies : l'oracle ne conclut pas"; return r
    r.verdict = "ETABLI"
    r.motif = ("le cas taux=0 quitte le bloc sans calcul et sans trace : "
               "l'omission est invisible dans la sortie du programme")
    return r

ORACLES = [s1_mdp_en_clair, d6_branche_morte, d3_stub, d2_compteur_volatil, d7a_taux_zero_silencieux]
