#!/usr/bin/env python3
"""Resolution des chemins : depot de reproduction ou plan de travail d'origine.

Les outils de mesure ont ete ecrits contre l'arborescence de travail, ou
chaque cellule est un repertoire frere nomme `stripped-carddemo-...`. Dans ce
depot, les cellules sont sous `runs/<ETIQUETTE>/` et leur historique git est
un depot nu `attestation.git`. Ce module fait le pont, pour que les outils
soient les memes des deux cotes plutot que deux versions qui divergent.

    import atelier
    w = atelier.plan("stripped-carddemo-rs0.7-glm53")   # -> runs/R9
    d = atelier.depot("stripped-carddemo-rs0.7-glm53")  # -> runs/R9/attestation.git
"""
import pathlib

_ICI = pathlib.Path(__file__).resolve().parent
_REPRO = _ICI.parent
_RUNS = _REPRO / "runs"
_ROSTER = _RUNS / "roster.tsv"

#: vrai quand on tourne dans le depot de reproduction
DEPOT = _ROSTER.is_file()

#: racine sous laquelle chercher les plans de travail
ROOT = _REPRO if DEPOT else _ICI.parents[1]


def _table():
    m = {}
    if DEPOT:
        for l in _ROSTER.read_text(encoding="utf-8").splitlines():
            p = l.split("\t")
            if len(p) >= 3:
                m[p[2]] = _RUNS / p[0]          # nom d'origine -> runs/<etiquette>
                m[p[0]] = _RUNS / p[0]          # etiquette -> runs/<etiquette>
    return m


_MAP = _table()


def plan(ws):
    """Le repertoire de la cellule, quel que soit le cote ou l'on est."""
    return _MAP.get(str(ws), ROOT / ws)


def depot(ws):
    """Le repertoire git de la cellule : `attestation.git` ici, le plan de
    travail lui-meme dans l'arborescence d'origine."""
    p = plan(ws)
    nu = p / "attestation.git"
    return nu if nu.is_dir() else p


def a_un_historique(ws):
    p = plan(ws)
    return (p / "attestation.git").is_dir() or (p / ".git").exists()


def etiquette(ws):
    """L'etiquette publiee (R9, R10, ...) d'un nom de plan de travail."""
    if DEPOT:
        for l in _ROSTER.read_text(encoding="utf-8").splitlines():
            p = l.split("\t")
            if len(p) >= 3 and p[2] == str(ws):
                return p[0]
    return str(ws)


def app(ws):
    """Le corpus de la cellule. Dans ce depot il est partage : les cellules
    lisaient toutes le meme `app/` (empreinte b42b7264), le publier quinze
    fois n'ajouterait rien."""
    p = plan(ws) / "app"
    return p if p.is_dir() else (ROOT / "corpus" / "app" if DEPOT else p)


def ledger(ws):
    """Le substrat gele de la cellule. Partage lui aussi, sauf le plan de
    paquets de R10 qui diverge (voir ledger/LEDGER.md)."""
    p = plan(ws) / "retrospec" / "ledger"
    if p.is_dir():
        return p
    return ROOT / "ledger" if DEPOT else p

