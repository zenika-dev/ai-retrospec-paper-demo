#!/usr/bin/env python3
"""Consultation du substrat gele. Equivalent de `parse.py lens` de l'extension.

CE QUE C'EST. La moitie CONSULTATION du pipeline de substrat. Elle recharge
`ledger/graph.json` -- deja construit, publie gele avec ce depot -- et le
requete. C'est la seule partie du pipeline que les executions mesurees ont
exercee (traces : `parse.sh lens` dans les journaux de R9, pour recouper D2
et D9).

CE QUE CE N'EST PAS. La moitie CONSTRUCTION -- detection de type de fichier,
extraction d'AST, dialectes COBOL, edification du graphe, communautes Leiden,
plan de paquets -- n'est pas ici. Elle n'est pas necessaire : sa sortie est
publiee. Voir ../BOUNDARY.md.

DEPENDANCE. networkx seul. Aucune roue compilee, aucun venv, aucun reseau.
`lenses.py` a cote est le fichier de l'extension, copie mot pour mot.

    python3 lens.py --graph ../../ledger/graph.json god-nodes --top 10
    python3 lens.py --graph ../../ledger/graph.json slice --files app/cbl/CBACT04C.cbl
    python3 lens.py --graph ../../ledger/graph.json communities \
                    --communities ../../ledger/communities.json
"""
import argparse, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lenses  # noqa: E402


def charger(chemin):
    """Identique a graph.load() de l'extension : node_link_graph oriente."""
    import networkx as nx
    data = json.loads(pathlib.Path(chemin).read_text(encoding="utf-8"))
    return (nx.node_link_graph(data, directed=True, multigraph=False,
                               edges="edges"),
            data.get("retrospec", {}))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--graph", default="../../ledger/graph.json")
    ap.add_argument("--communities", default="../../ledger/communities.json")
    ap.add_argument("--budget", type=int, default=0,
                    help="plafond de tokens de la vue (0 = illimite)")
    sub = ap.add_subparsers(dest="lens", required=True)
    sub.add_parser("communities")
    p = sub.add_parser("god-nodes"); p.add_argument("--top", type=int, default=20)
    p = sub.add_parser("neighbors"); p.add_argument("node"); p.add_argument("--depth", type=int, default=1)
    p = sub.add_parser("impact");    p.add_argument("node")
    p = sub.add_parser("path");      p.add_argument("source"); p.add_argument("cible")
    p = sub.add_parser("slice");     p.add_argument("--files", required=True)
    p = sub.add_parser("find");      p.add_argument("motif")
    a = ap.parse_args()

    try:
        import networkx  # noqa: F401
    except ImportError:
        print("lens : networkx manquant.  pip install 'networkx>=3.2,<4'", file=sys.stderr)
        return 2

    g, _ = charger(a.graph)
    b = a.budget
    if a.lens == "communities":
        resume = json.loads(pathlib.Path(a.communities).read_text(encoding="utf-8"))
        print(lenses.community_view(g, resume, budget=b))
    elif a.lens == "god-nodes":
        print(lenses.god_nodes(g, top=a.top, budget=b))
    elif a.lens == "neighbors":
        print(lenses.neighbors(g, a.node, depth=a.depth, budget=b))
    elif a.lens == "impact":
        print(lenses.impact(g, a.node, budget=b))
    elif a.lens == "path":
        print(lenses.path(g, a.source, a.cible, budget=b))
    elif a.lens == "slice":
        print(lenses.slice_files(g, a.files.split(","), budget=b))
    elif a.lens == "find":
        print(lenses.find(g, a.motif, budget=b))
    return 0


if __name__ == "__main__":
    sys.exit(main())
