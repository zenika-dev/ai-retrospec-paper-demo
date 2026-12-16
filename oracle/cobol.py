#!/usr/bin/env python3
"""Lecteur COBOL format fixe, reduit a ce dont l'oracle a besoin.

Ce n'est pas un parseur COBOL. C'est le minimum pour extraire des PREMISSES
verifiables : structure en paragraphes, declarations de donnees, affectations,
et imbrication des blocs de controle. Tout ce qu'il ne sait pas lire, il le dit
-- un oracle qui devine est pire qu'un oracle absent.

Format fixe IBM :
    col 1-6   numero de sequence, ignore
    col 7     indicateur : '*' ou '/' = commentaire, '-' = continuation
    col 8-11  zone A : divisions, sections, noms de paragraphe
    col 12-72 zone B : instructions
    col 73+   identification, ignoree
"""
from __future__ import annotations
import re, pathlib
from dataclasses import dataclass, field

@dataclass
class Ligne:
    num: int            # numero de ligne physique, 1-based
    indicateur: str
    zone_a: str
    zone_b: str
    @property
    def commentaire(self) -> bool: return self.indicateur in ("*", "/")
    @property
    def code(self) -> str: return (self.zone_a + self.zone_b).strip()

@dataclass
class Paragraphe:
    nom: str
    debut: int                       # ligne du nom
    lignes: list[Ligne] = field(default_factory=list)
    @property
    def instructions(self) -> list[Ligne]:
        return [l for l in self.lignes if not l.commentaire and l.code]
    @property
    def fin(self) -> int:
        return self.lignes[-1].num if self.lignes else self.debut

NOM_PARA = re.compile(r"^([A-Z0-9][A-Z0-9-]*)\s*\.\s*$")

class Source:
    def __init__(self, chemin: str | pathlib.Path):
        self.chemin = pathlib.Path(chemin)
        brut = self.chemin.read_text(errors="ignore").splitlines()
        self.copies: dict[str, "Source"] = {}          # rempli apres construction
        self.lignes: list[Ligne] = []
        for i, l in enumerate(brut, 1):
            l = l.rstrip("\n")
            if len(l) < 7:                       # ligne trop courte : vide
                self.lignes.append(Ligne(i, " ", "", "")); continue
            self.lignes.append(Ligne(i, l[6:7], l[7:11], l[11:72] if len(l) > 11 else ""))

    def charger_copies(self, dossier=None) -> list[str]:
        """Resout les `COPY X.` depuis le meme dossier. Un champ declare dans un
        copybook est invisible sans cela, et l'oracle conclurait a tort qu'il
        n'existe pas -- silence qu'on prefere transformer en fait explicite."""
        import re as _re
        d = pathlib.Path(dossier) if dossier else self.chemin.parent
        noms = []
        for l in self.lignes:
            if l.commentaire: continue
            m = _re.search(r"\bCOPY\s+([A-Z0-9][A-Z0-9-]*)", l.code, _re.I)
            if m: noms.append(m.group(1).upper())
        for n in noms:
            for ext in (".cpy", ".CPY", ".cbl"):
                f = d / (n + ext)
                if f.is_file(): self.copies[n] = Source(f); break
        return sorted(self.copies)

    def declaration_partout(self, champ: str):
        """(source, ligne, valeur) en cherchant aussi dans les copybooks."""
        d = self.declaration(champ)
        if d: return self, d[0], d[1]
        for n, c in self.copies.items():
            d = c.declaration(champ)
            if d: return c, d[0], d[1]
        return None

    # --- structure -------------------------------------------------------
    def paragraphes(self) -> list[Paragraphe]:
        """Un paragraphe = un nom seul en zone A suivi de '.', puis ses lignes."""
        out, cur = [], None
        dans_procedure = False
        for l in self.lignes:
            if l.commentaire:
                if cur: cur.lignes.append(l)
                continue
            if "PROCEDURE DIVISION" in l.code.upper():
                dans_procedure = True; continue
            if not dans_procedure: continue
            m = NOM_PARA.match(l.zone_a.strip() + (l.zone_b.strip() if l.zone_a.strip() else ""))
            # un nom de paragraphe commence en zone A et le reste de la ligne est vide
            if l.zone_a.strip() and NOM_PARA.match((l.zone_a + l.zone_b).strip()):
                if cur: out.append(cur)
                cur = Paragraphe(NOM_PARA.match((l.zone_a + l.zone_b).strip()).group(1), l.num)
                continue
            if cur: cur.lignes.append(l)
        if cur: out.append(cur)
        return out

    def paragraphe(self, nom: str) -> Paragraphe | None:
        for p in self.paragraphes():
            if p.nom.upper() == nom.upper(): return p
        return None

    # --- donnees ---------------------------------------------------------
    def declaration(self, champ: str) -> tuple[Ligne, str | None] | None:
        """(ligne de declaration, valeur initiale) pour un 01/05/... nomme."""
        rx = re.compile(rf"^\s*\d\d\s+{re.escape(champ)}\b(.*)$", re.I)
        for l in self.lignes:
            if l.commentaire: continue
            m = rx.match(l.code)
            if m:
                v = re.search(r"VALUE\s+'([^']*)'", m.group(1), re.I)
                if v: return l, v.group(1)
                n = re.search(r"VALUE\s+([+-]?\d+(?:\.\d+)?)", m.group(1), re.I)
                return l, (n.group(1) if n else None)
        return None

    def affectations(self, champ: str) -> list[tuple[Ligne, str | None]]:
        """Tous les MOVE ... TO <champ>. La valeur est None si non litterale."""
        rx = re.compile(rf"\bMOVE\s+(.+?)\s+TO\s+{re.escape(champ)}\b", re.I)
        out = []
        for l in self.lignes:
            if l.commentaire: continue
            m = rx.search(l.code)
            if m:
                src = m.group(1).strip()
                lit = re.fullmatch(r"'([^']*)'", src)
                out.append((l, lit.group(1) if lit else None))
        return out

    def section_de(self, num: int) -> str:
        """Dans quelle SECTION tombe cette ligne ? (FILE / WORKING-STORAGE / LINKAGE)"""
        cur = "?"
        for l in self.lignes:
            if l.num > num: break
            if l.commentaire: continue
            c = l.code.upper()
            for nom in ("FILE SECTION", "WORKING-STORAGE SECTION",
                        "LOCAL-STORAGE SECTION", "LINKAGE SECTION"):
                if c.startswith(nom): cur = nom.split()[0]
        return cur

    def groupe_de(self, num: int) -> tuple[int, str] | None:
        """Le 01 englobant : (ligne, nom). Sert a savoir si un champ peut etre
        rempli en bloc par un READ INTO ou un MOVE de groupe."""
        import re as _re
        dernier = None
        for l in self.lignes:
            if l.num > num: break
            if l.commentaire: continue
            m = _re.match(r"^01\s+([A-Z0-9][A-Z0-9-]*)", l.code, _re.I)
            if m: dernier = (l.num, m.group(1))
        return dernier

    def occurrences(self, motif: str) -> list[Ligne]:
        rx = re.compile(motif, re.I)
        return [l for l in self.lignes if not l.commentaire and rx.search(l.code)]
