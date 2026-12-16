#!/usr/bin/env python3
"""Empreinte du corpus -- et la dependance de plateforme qu'elle cache.

L'empreinte publiee du corpus est `b42b7264`. Elle vaut cela sur macOS et
`ab30e9de` sur Linux, POUR LE MEME CORPUS, octet pour octet.

La cause est dans une ligne qui n'a pas l'air d'en avoir :

    for f in sorted(x for x in p.rglob('*') if x.is_file()):

`sorted()` s'applique ici a des objets `pathlib.Path`, et la comparaison de
deux `Path` passe par `_str_normcase`, qui est **replie en minuscules sur les
systemes de fichiers insensibles a la casse** -- macOS et Windows. Sur Linux,
la comparaison est sensible a la casse. Le corpus CardDemo melange `.cpy` et
`.CPY`, `.jcl` et `.JCL` : les deux ordres different des le onzieme fichier,
donc les octets n'entrent pas dans le meme ordre dans le SHA-256.

    rang 11 : app-authorization-ims-db2-mq/cpy/CCPAUERY.cpy     (macOS)
              app-authorization-ims-db2-mq/cpy-bms/COPAU00.cpy  (Linux)

Ce n'est pas anecdotique pour qui reproduit : la commande documentee, lancee
sur Linux sur le corpus intact, rend une valeur qui ne correspond pas a celle
qui est publiee, et la conclusion naturelle -- << le corpus a ete modifie >>
-- est fausse.

Nous ne changeons pas la valeur publiee : `b42b7264` est celle sous laquelle
toute la campagne a ete attestee, et la reecrire apres coup reviendrait a
maquiller la mesure. Nous publions les deux, et l'outil dit laquelle est
laquelle.

    python3 tools/corpus_fingerprint.py corpus/app
"""
import argparse, hashlib, pathlib, sys

CANON = {"heritee": "b42b7264", "portable": "ab30e9de"}


def empreinte(racine, portable):
    fichiers = [x for x in racine.rglob("*") if x.is_file()]
    if portable:
        # tri sur la chaine du chemin relatif : le meme partout.
        paires = sorted(((str(f.relative_to(racine)), f) for f in fichiers),
                        key=lambda t: t[0])
    else:
        # tri sur l'objet Path : replie en minuscules sur macOS et Windows.
        paires = [(str(f.relative_to(racine)), f) for f in sorted(fichiers)]
    d = hashlib.sha256()
    for rel, f in paires:
        d.update(rel.encode()); d.update(f.read_bytes())
    return d.hexdigest()[:8], len(fichiers)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("racine", nargs="?", default="corpus/app")
    a = ap.parse_args()
    r = pathlib.Path(a.racine)
    if not r.is_dir():
        print(f"repertoire introuvable : {r}", file=sys.stderr); return 2

    her, n = empreinte(r, portable=False)
    por, _ = empreinte(r, portable=True)
    print(f"  {n} fichiers sous {r}\n")
    print(f"  heritee  (tri sorted(Path), depend de la plateforme)  {her}   attendu {CANON['heritee']}"
          f"   {'OK' if her == CANON['heritee'] else '!! DIVERGENT'}")
    print(f"  portable (tri sur la chaine, identique partout)       {por}   attendu {CANON['portable']}"
          f"   {'OK' if por == CANON['portable'] else '!! DIVERGENT'}")
    print(f"\n  plateforme : {sys.platform}")
    if her != CANON["heritee"] and por == CANON["portable"]:
        print("\n  Sur cette plateforme, l'empreinte heritee ne peut pas se reproduire :\n"
              "  le tri y est sensible a la casse. Le corpus est intact -- c'est\n"
              "  l'empreinte portable qui fait foi ici.")
        return 0
    if por != CANON["portable"]:
        print("\n  L'empreinte PORTABLE diverge : le corpus n'est pas celui de l'etude.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
