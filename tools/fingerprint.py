#!/usr/bin/env python3
"""Empreintes des workspaces du benchmark.

Produit le tableau qui dit ce qui est reellement comparable a quoi. Les libelles
de version ne suffisent pas : R2 et R4 portent tous deux << 0.7.0 >> et le meme
manifest_hash, avec des commandes excavate et interpret differentes.

    python3 tools/fingerprint.py [racine]        # tableau
    python3 tools/fingerprint.py --json > data/fingerprints.json
"""
import hashlib, json, pathlib, sys, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import atelier  # resolution depot-de-reproduction / plan-de-travail

HARNESS = [("R6", "stripped-carddemo-rs0.7-qwen38"),
           ("R7", "stripped-carddemo-rs0.7-glm52"),
           ("R6b", "stripped-carddemo-rs0.7-qwen38-bis"),
           ("R7b", "stripped-carddemo-rs0.7-glm52-bis"),
           ("R8", "stripped-carddemo-rs0.7-mistrallarge3"),
           ("R9", "stripped-carddemo-rs0.7-glm53"),
           ("R9b", "stripped-carddemo-rs0.7-glm53-bis"),
           ("R8b", "stripped-carddemo-rs0.7-mistrallarge3-bis"),
           ("R8t", "stripped-carddemo-rs0.7-mistrallarge3-ter"),
           ("R10", "stripped-carddemo-rs0.7-fable")]

def fh(p, n=8):
    p = pathlib.Path(p)
    return hashlib.sha256(p.read_bytes()).hexdigest()[:n] if p.is_file() else "--"

def th(p, n=8):
    p = pathlib.Path(p)
    if not p.is_dir(): return "--"
    d = hashlib.sha256()
    for f in sorted(x for x in p.rglob("*") if x.is_file()):
        d.update(str(f.relative_to(p)).encode()); d.update(f.read_bytes())
    return d.hexdigest()[:n]

def collect(root):
    root = pathlib.Path(root)
    out = {"harness": {}}
    for ref, w in HARNESS:
        b = atelier.plan(w)
        if not b.is_dir(): continue
        cmd = b / ".specify/extensions/retrospec/commands"
        out["harness"][ref] = {
            "workspace": w,
            "app": th(atelier.app(w)),
            "units": fh(atelier.ledger(w) / "units.json"),
            "excavate": fh(cmd / "excavate.md"),
            "interpret": fh(cmd / "interpret.md"),
            "symlink": (b / ".specify/extensions/retrospec").is_symlink(),
        }
    return out

# Cinquieme empreinte, ajoutee apres coup et pour une raison qui merite d'etre
# lue : les quatre premieres (corpus, decoupage, deux fichiers de commande)
# etaient IDENTIQUES sur cinq cellules dont l'une differait sur trois axes --
# elle scannait un autre `source.path`, tournait sans `scope_units` declare, et
# portait dans son workspace le rapport d'un run anterieur, qu'elle a lu.
# Aucune des quatre ne pouvait le voir. La configuration entre dans le run :
# elle doit entrer dans l'empreinte.
def config_fp(root):
    f = pathlib.Path(root) / "retrospec-config.yml"
    if not f.is_file(): return "--"
    return hashlib.sha256(f.read_bytes()).hexdigest()[:8]

def config_cle(root):
    """Les deux champs qui changent ce que le run voit, extraits en clair."""
    f = pathlib.Path(root) / "retrospec-config.yml"
    if not f.is_file(): return ("?", "?")
    t = f.read_text(errors="ignore")
    p = re.search(r'^\s+path:\s*"([^"]*)"', t, re.M)
    s = re.search(r'^\s*scope_units:\s*"([^"]*)"', t, re.M)
    return (p.group(1) if p else "?", "declare" if s else "ABSENT")

def orphelins(root, git_dir=None):
    """Sorties d'un run anterieur presentes AU LANCEMENT.

    A mesurer au premier commit du depot de run, pas dans l'etat actuel : un run
    termine porte evidemment ses propres sorties, et les compter ferait passer
    tout le monde pour contamine. C'est l'etat de depart qui importe.
    """
    import subprocess
    r = pathlib.Path(root)
    r = pathlib.Path(git_dir) if git_dir is not None else r
    if not (r / ".git").exists() and not (r / "HEAD").is_file(): return None
    # Le premier commit du DEPOT n'est pas l'etat de lancement du RUN : une
    # cellule clonee herite de tout l'historique de sa source. On cherche le
    # DERNIER commit ou `retrospec/units` est vide -- c'est de la que le run est
    # parti. Sans cela, un clone se voit reprocher les orphelins de son ancetre.
    c = subprocess.run(["git", "-C", str(r), "log", "--format=%h"],
                       capture_output=True, text=True).stdout.split()
    if not c: return None
    lancement = c[-1]
    for h in c:                                   # du plus recent au plus ancien
        u = subprocess.run(["git", "-C", str(r), "ls-tree", "-r", "--name-only", h,
                            "--", "retrospec/units"], capture_output=True, text=True).stdout
        if not u.strip(): lancement = h; break
    f = subprocess.run(["git", "-C", str(r), "ls-tree", "-r", "--name-only", lancement,
                        "--", "retrospec"], capture_output=True, text=True).stdout.split()
    return sorted(x.split("/")[-1] for x in f
                  if x.endswith(".md") and "/units/" not in x)

def groups_cfg(h, racine):
    """Cle de comparabilite ELARGIE : les quatre empreintes + la configuration.

    Les quatre seules ne suffisent pas. Elles etaient identiques sur des
    cellules dont l'une scannait un autre `source.path`, tournait sans
    `scope_units` declare et avait lu le rapport d'un run anterieur. Ce qui
    entre dans le run doit entrer dans la cle.
    """
    g = {}
    for r, v in h.items():
        k = (v["app"], v["units"], v["excavate"], v["interpret"],
             config_fp(atelier.plan(v["workspace"])))
        g.setdefault(k, []).append(r)
    return g

def groups(h):
    """Regroupe par (app, units, excavate, interpret) : le seul critere valable."""
    g = {}
    for ref, v in h.items():
        g.setdefault((v["app"], v["units"], v["excavate"], v["interpret"]), []).append(ref)
    return g

# Empreinte retablie a posteriori : le hash actuel ne temoigne PAS de l'etat du
# fichier pendant le run. Reference -> ce qu'il faut savoir.
RESTAURES = {
    "R8": "units.json reecrit PAR le run (f4d13356), restaure a la main apres coup. "
          "L'empreinte ci-dessous est celle du fichier repare, pas celle sous "
          "laquelle le modele a travaille. Run exclu du groupe controle.",
}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = args[0] if args else pathlib.Path(__file__).resolve().parents[2]
    data = collect(root)
    if "--json" in sys.argv:
        print(json.dumps(data, indent=2)); sys.exit()
    if "--latex" in sys.argv:
        MODELS = {"R6":"qwen3.8-27B",
                  "R6b":"qwen3.8-27B (rep.)","R7":"GLM 5.2","R7b":"GLM 5.2 (rep.)",
                  "R8":"mistral-large-2512","R9":"GLM 5.3"}
        for r, v in data["harness"].items():
            star = "$^{*}$" if r in RESTAURES else ""
            print(f"{r}{star} & {MODELS.get(r, '?')} & "
                  + " & ".join(f"\\texttt{{{v[k]}}}" for k in ("app","units","excavate","interpret"))
                  + r" \\")
        sys.exit()
    racine = pathlib.Path(root)
    print("CONFIGURATION --- ce que le run voit reellement")
    print(f"  {'':4}{'workspace':44}{'config':>10}{'source.path':>14}{'scope_units':>13}{'orphelins au lancement':>26}")
    for r, v in data["harness"].items():
        root = atelier.plan(v["workspace"])
        pa, sc = config_cle(root)
        orf = orphelins(root, atelier.depot(v["workspace"]))
        print(f"  {r:4}{v['workspace']:44}{config_fp(root):>10}{pa:>14}{sc:>13}"
              f"{('?' if orf is None else (','.join(orf)[:24] if orf else '-')):>26}")
    print("\nEMPREINTES D'ENTREE --- harnais durci")
    print(f"  {'':4}{'workspace':44}{'app/':>10}{'units':>10}{'excavate':>10}{'interpret':>11}")
    for r, v in data["harness"].items():
        s = " (lien!)" if v["symlink"] else ""
        print(f"  {r:4}{v['workspace']:44}{v['app']:>10}{v['units']:>10}{v['excavate']:>10}{v['interpret']:>11}{s}")
    print("\nGROUPES COMPARABLES --- cle ELARGIE (4 empreintes + configuration)")
    for k, refs in sorted(groups_cfg(data["harness"], racine).items(),
                          key=lambda x: -len(x[1])):
        marked = [f"{r}*" if r in RESTAURES else r for r in refs]
        print(f"  {', '.join(marked):26} app={k[0]} units={k[1]} exc={k[2]} "
              f"int={k[3]} cfg={k[4]}")
    print("\nGROUPES SELON L'ANCIENNE CLE (4 empreintes seules) --- pour memoire")
    for k, refs in sorted(groups(data["harness"]).items(), key=lambda x: -len(x[1])):
        marked = [f"{r}*" if r in RESTAURES else r for r in refs]
        print(f"  {', '.join(marked):22} app={k[0]} units={k[1]} exc={k[2]} int={k[3]}")
    present = [r for r in RESTAURES if r in data["harness"]]
    if present:
        print("\n  * L'EMPREINTE NE VAUT PAS GARANTIE POUR CES RUNS :")
        for r in present:
            print(f"    {r} — {RESTAURES[r]}")
        print("    Une empreinte se calcule apres le run ; elle ne dit rien de ce que")
        print("    le modele a lu pendant. Seul un run qui n'a jamais touche au")
        print("    grimoire est atteste, et c'est ce que verifie le garde en cours de")
        print("    run (drive.sh, fonction guard) — pas ce script.")
