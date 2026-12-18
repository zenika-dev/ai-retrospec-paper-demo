#!/usr/bin/env python3
"""Barriere de diffusion : ce depot peut-il etre publie tel quel ?

Treize controles, dont trois sur les attestations (historique, liens symboliques, configuration). Sortie 0 si le depot est diffusable, 1 sinon, avec la liste
de ce qui reste a traiter. A relancer avant toute publication : un fichier
ajoute a la main peut reintroduire ce que la fabrication avait retire.

    python3 tools/check_publishable.py [racine]
"""
import argparse, pathlib, re, subprocess, sys

SECRET = re.compile(
    rb"(sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}"
    rb"|xox[baprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY)")
CHEMIN = re.compile(rb"/Users/|/home/[a-z]|C:\\\\Users\\\\")
# Les noms d'infrastructure privee ne figurent pas dans ce fichier publie : ils
# sont lus dans `tools/.private-patterns` (une expression par ligne, hors
# depot) ou dans la variable RETROSPEC_PRIVATE_PATTERNS (separees par `|`).
# Sans eux, le controle 5 ne cherche que les motifs generiques ci-dessous.
_extra = [l.strip() for l in
          (pathlib.Path(__file__).with_name(".private-patterns").read_text().splitlines()
           if pathlib.Path(__file__).with_name(".private-patterns").is_file() else [])
          if l.strip() and not l.startswith("#")]
import os
_extra += [x for x in os.environ.get("RETROSPEC_PRIVATE_PATTERNS", "").split("|") if x]
PRIVE_TXT = "|".join([r"\.internal\b", r"\.lan\b", r"\.ts\.net\b", *_extra])
PRIVE = re.compile(PRIVE_TXT.encode(), re.I)
MAIL = re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
# Les seules adresses attendues : l'auteur, et celle du code de conduite du
# corpus amont, qui fait partie du fichier sous Apache 2.0.
MAIL_OK = {b"olivier.coupelon@zenika.com", b"opensource-codeofconduct@amazon.com"}
# Le PDF de l'article porte l'adresse universitaire de l'auteur, voulue ; elle
# n'est admise que dans ce fichier.
MAIL_PDF = MAIL_OK | {b"olivier.coupelon@ext.uca.fr"}
GELE = {"parse.py", "parse.sh", "code_pass.py", "dialects.py", "workpackets.py",
        "detect.py", "pack.py", "cliworker.py", "retrospec_parse"}
CLEFS = ("*.key", "*.pem", ".env", ".env.*", "credentials*", "*.p12")

BINAIRE = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".onnx", ".drawio",
           ".pack", ".idx", ".woff", ".woff2", ".ico"}


def texte(p):
    if p.suffix.lower() in BINAIRE: return None
    try: b = p.read_bytes()
    except Exception: return None
    return None if b"\0" in b[:2048] else b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("racine", nargs="?", default=".")
    a = ap.parse_args()
    R = pathlib.Path(a.racine).resolve()
    att = sorted(R.glob("runs/*/attestation.git"))
    # Le controleur porte forcement les motifs qu'il cherche : il s'exclut,
    # sinon il ne pourrait jamais passer.
    # Le .git du depot lui-meme n'est pas publie comme fichier ; seuls les
    # historiques d'attestation le sont, et ils ont leurs propres controles.
    fichiers = [p for p in R.rglob("*")
                if p.is_file() and "attestation.git" not in p.parts
                and p.relative_to(R).parts[0] != ".git"
                and "__pycache__" not in p.parts
                and p.name not in ("check_publishable.py", ".private-patterns")]
    viol = []

    def ctrl(n, libelle, mauvais):
        etat = "aucun" if not mauvais else f"\033[31m{len(mauvais)} A TRAITER\033[0m"
        print(f"  {n:>2}. {libelle:<46} {etat}")
        for m in mauvais[:4]:
            print(f"        - {m}")
        viol.extend(mauvais)

    def balaye(rx, libelle, n, filtre=None):
        out = []
        for p in fichiers:
            b = texte(p)
            if b is None: continue
            for m in rx.findall(b):
                if filtre and filtre(m): continue
                out.append(f"{p.relative_to(R)} : {m[:60]!r}")
                break
        ctrl(n, libelle, out)

    balaye(SECRET, "cles et secrets", 1)
    ctrl(2, "fichiers de cle presents",
         [str(p.relative_to(R)) for m in CLEFS for p in R.rglob(m) if p.is_file()])
    balaye(CHEMIN, "chemins absolus (fichiers)", 3)

    mauvais = []
    for d in att:
        revs = subprocess.run(["git", "-C", str(d), "rev-list", "--all"],
                              capture_output=True, text=True).stdout.split()
        if not revs: continue
        r = subprocess.run(["git", "-C", str(d), "grep", "-IlE",
                            r"/Users/|olivier@|" + PRIVE_TXT, *revs],
                           capture_output=True, text=True)
        if r.stdout.strip():
            mauvais.append(f"{d.relative_to(R)} : {r.stdout.splitlines()[0][:70]}")
    ctrl(4, "chemins et identifiants (attestations)", mauvais)

    balaye(PRIVE, "endpoints et noms d'infrastructure prives", 5)
    balaye(MAIL, "emails hors perimetre", 6, filtre=lambda m: m in MAIL_OK)

    ids = set()
    for d in att:
        ids |= set(subprocess.run(["git", "-C", str(d), "log", "--all", "--format=%ae"],
                                  capture_output=True, text=True).stdout.split())
    ctrl(7, "identite d'auteur dans les attestations",
         [i for i in sorted(ids) if i.encode() not in MAIL_OK])

    ctrl(8, "code de la moitie gelee du parseur",
         [str(p.relative_to(R)) for p in fichiers if p.name in GELE])
    ctrl(9, "depots git imbriques", [str(p.relative_to(R)) for p in R.rglob(".git")
                                     if p != R / ".git"])

    # Le controle 8 ne voit que les fichiers ; l'historique d'une attestation
    # peut porter ce que la copie de travail a retire. On relit donc chaque
    # chemin de chaque commit.
    RETIRES = ("NOTES.md", "RUN.md", "JOURNAL.md")
    mauvais = []
    for d in att:
        noms = subprocess.run(["git", "--git-dir", str(d), "log", "--all",
                               "--name-only", "--format="],
                              capture_output=True, text=True).stdout.split()
        for n in sorted(set(noms)):
            parts = n.split("/")
            if (parts[-1] in GELE or "retrospec_parse" in parts
                    or n in RETIRES or parts[0] == ".opencode"
                    or (parts[0] == ".claude" and n != ".claude/settings.json")):
                mauvais.append(f"{d.relative_to(R)} : {n}")
    ctrl(10, "code gele ou notes dans l'historique", mauvais)

    # Ce que git grep ne lit pas : la cible d'un lien symbolique n'est pas
    # un contenu de fichier, et les fichiers de configuration du depot nu
    # (config, description, hooks) ne sont ni dans la copie de travail ni
    # dans l'historique. Ce sont deux trous qu'un audit externe a trouves.
    mauvais = []
    for d in att:
        revs = subprocess.run(["git", "--git-dir", str(d), "rev-list", "--all"],
                              capture_output=True, text=True).stdout.split()
        vus = set()
        for c in revs:
            for ligne in subprocess.run(["git", "--git-dir", str(d), "ls-tree", "-r", c],
                                        capture_output=True, text=True).stdout.splitlines():
                m, _, h, _ = ligne.replace("\t", " ").split(" ", 3)
                if m == "120000" and h not in vus:
                    vus.add(h)
                    cible = subprocess.run(["git", "--git-dir", str(d), "cat-file", "-p", h],
                                           capture_output=True).stdout
                    if CHEMIN.search(cible) or PRIVE.search(cible) or cible.startswith(b"/"):
                        mauvais.append(f"{d.relative_to(R)} : lien -> {cible[:60]!r}")
    ctrl(11, "cibles de liens symboliques (attestations)", mauvais)

    mauvais = []
    for d in att:
        for f in d.rglob("*"):
            if not f.is_file() or "objects" in f.relative_to(d).parts or f.suffix == ".sample":
                continue
            b = texte(f)
            if b is None: continue
            if CHEMIN.search(b) or PRIVE.search(b) or b"/var/folders" in b or b"/tmp/" in b \
                    or any(m not in MAIL_OK for m in MAIL.findall(b)):
                mauvais.append(str(f.relative_to(R)))
    ctrl(12, "configuration des depots nus (attestations)", mauvais)

    # Un PDF est binaire pour les autres controles : on lit son texte et ses
    # metadonnees avec poppler, et on y applique les memes motifs.
    mauvais = []
    for p in (q for q in fichiers if q.suffix.lower() == ".pdf"):
        try:
            txt = subprocess.run(["pdftotext", str(p), "-"], capture_output=True, check=True).stdout
            meta = subprocess.run(["pdfinfo", str(p)], capture_output=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            mauvais.append(f"{p.relative_to(R)} : illisible (poppler requis)")
            continue
        b = txt + b"\n" + meta + b"\n" + p.read_bytes()
        if SECRET.search(b) or CHEMIN.search(b) or PRIVE.search(b) or b"/var/folders" in b \
                or any(m.lower() not in MAIL_PDF for m in MAIL.findall(txt + meta)):
            mauvais.append(f"{p.relative_to(R)} : motif interdit")
    ctrl(13, "contenu et metadonnees des PDF", mauvais)

    print()
    if viol:
        print(f"\033[31m==> NON DIFFUSABLE : {len(viol)} point(s) a traiter.\033[0m")
        return 1
    n = len(fichiers)
    print(f"\033[32m==> DIFFUSABLE : {n} fichiers et {len(att)} attestations verifies, "
          f"aucun point a traiter.\033[0m")
    return 0


if __name__ == "__main__":
    sys.exit(main())
