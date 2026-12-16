# La frontière : ce qui est publié, ce qui est gelé, et pourquoi

`zenika-retrospec` n'est pas publié en entier. Cette page dit exactement où
passe la ligne, sur quel critère, et comment un lecteur peut vérifier que la
ligne est à l'endroit annoncé plutôt que nous croire sur parole.

## Le critère

Ce n'est pas « le sous-ensemble utilisé ». Un critère d'usage est
discrétionnaire : personne ne peut le contrôler depuis l'extérieur.

Le critère est structurel :

> **La construction du substrat est gelée. Sa consultation est publiée.**

Le pipeline de substrat fait deux choses de nature différente. Il *construit*
une représentation du corpus — détection de type de fichier, extraction
d'AST, résolution des dialectes COBOL, édification du graphe, communautés
Leiden, plan de paquets de travail. Puis il *consulte* cette représentation
pour répondre à des questions.

La moitié construction est l'ingénierie non finalisée que nous ne publions
pas. **Mais nous publions sa sortie**, gelée, dans `../ledger/`. Un
réplicateur ne part donc pas d'un trou : il part de l'endroit exact où le
parseur a fini. La moitié construction devient *hors sujet* pour la
reproduction, au lieu d'être *manquante*.

La moitié consultation, elle, est ce que les exécutions mesurées ont
réellement exercé. Elle est publiée intégralement.

## Ce qui est publié

| chemin | quoi | pourquoi |
|---|---|---|
| `commands/excavate.md` | commande d'excavation | l'une des deux empreintes de comparabilité (`ceae30ec`) |
| `commands/interpret.md` | commande d'interprétation | l'autre (`2975a534`) |
| `references/` (9) | protocoles lus par le modèle | tracés dans les journaux d'exécution |
| `scripts/bash/`, `scripts/python/` | lint, checkpoint, anomaly-scan, packets, probe | les contrôles déterministes ; **stdlib seule, aucun venv** |
| `lens/lenses.py` | vues sur le graphe | **le fichier de l'extension, mot pour mot** |
| `lens/lens.py` | CLI équivalent à `parse.py lens` | écrit pour ce dépôt ; recharge `graph.json`, appelle `lenses.py` |
| `retrospec-config.yml` | configuration | la cinquième empreinte (`43787b44`) |

## Ce qui est gelé — et où en trouver la sortie

| module retenu | ce qu'il construit | sa sortie, publiée |
|---|---|---|
| `detect.py` | type de fichier par contenu | `ledger/substrate/files.json` |
| `code_pass.py`, `dialects.py`, `pack.py` | AST, dialectes COBOL | `ledger/substrate/pass1-code.json` |
| `graph.py` (moitié édification) | graphe, communautés Leiden | `ledger/graph.json`, `ledger/communities.json` |
| `workpackets.py` | plan de paquets de travail | `ledger/packets.json` |
| `model.py`, `config.py`, `cache.py`, `cliworker.py` | plomberie | — |

Une référence a été retirée pour la même raison : `references/substrate-pipeline.md`,
307 lignes décrivant la conception de la moitié gelée. Elle apparaît une fois
dans les journaux d'exécution et n'est nécessaire à aucun des trois niveaux de
reproduction — le substrat qu'elle décrit est publié construit. La publier
reviendrait à diffuser par la documentation ce que la décision est de ne pas
diffuser par le code.

## Ce qui est hors périmètre, et que nous n'entourloupons pas

Il y a **une** chose que ce dépôt ne permet pas de faire : **porter la méthode
sur un autre corpus.** Cela demanderait de reconstruire un substrat, donc la
moitié gelée. Nous l'écrivons ici plutôt que de laisser le lecteur le
découvrir.

Ce que le dépôt permet, en revanche : recalculer tous les chiffres publiés
(N0), rejuger les rapports (N1), et passer un nouveau modèle dans le même
instrument sur le même corpus (N2). N0 ne demande aucune partie de
l'instrument. Voir le `README.md` à la racine.

## Comment vérifier que la ligne est à l'endroit annoncé

Trois contrôles, tous exécutables depuis ce dépôt.

Les deux premiers sont outillés : `tools/check_boundary.py` les exécute de
façon exacte plutôt qu'approchée. Il analyse l'**AST** des modules Python — un
nom cité dans un commentaire ou une docstring ne compte pas, un import
conditionnel à l'intérieur d'une fonction compte — et il retire les
commentaires shell avant de chercher un appel.

```bash
python3 tools/check_boundary.py instrument
```

```
  1. imports  : 7 module(s) analyse(s) par AST
  2. appels   : 5 script(s) shell analyse(s)
  3. cloture  : 7 reference(s) citee(s), 11 document(s)

FRONTIERE TENUE : le sous-ensemble publie ne depend pas de la moitie gelee.
```

Le garde-fou a été vérifié contre lui-même : en y injectant un
`import magika` local à une fonction, un `bash ../parse.sh graph` dans
`lint.sh` et une référence pendante, il rend bien trois violations et sort
en 1. Un contrôle qui ne peut pas échouer ne contrôle rien.

La seule dépendance hors bibliothèque standard de tout le sous-ensemble est
`networkx`, une roue pure-Python, dans `lenses.py`. La moitié gelée, elle,
demande `tree-sitter`, `magika`, `python-igraph` et `leidenalg` — des roues
compilées. C'est aussi pour cela que la ligne passe là : d'un côté un
`pip install networkx`, de l'autre une chaîne de compilation.

**3. La consultation publiée reproduit la sortie de l'originale.**
`lenses.py` est le fichier de l'extension sans une modification ; il ne
dépend que de `networkx` ; et sur le graphe gelé il rend ce que rendait
`parse.py lens` :

```bash
python3 lens/lens.py --graph ../ledger/graph.json god-nodes --top 5
```

```
# God nodes (highest fan-in)

| Component | Type | Fan-in | Fan-out | Source |
|---|---|---:|---:|---|
| **IDCAMS** | Job | 61 | 3 | `app/jcl/INTRDRJ1.JCL:6` |
| **COTTL01Y.cpy** | Module | 20 | 4 | `app/cpy/COTTL01Y.cpy` |
| **CSDAT01Y.cpy** | Module | 20 | 30 | `app/cpy/CSDAT01Y.cpy` |
| **CSMSG01Y.cpy** | Module | 20 | 3 | `app/cpy/CSMSG01Y.cpy` |
| **DFHAID** | Module | 20 | 0 | `` |
```

Le graphe rechargé compte 11 275 nœuds et 11 623 arêtes, les mêmes que ceux
que `graph.json` déclare dans son champ `retrospec`.

## Pourquoi la consultation suffisait

Parce que c'est tout ce que les exécutions ont appelé. Les journaux
d'exécution portent `parse.sh` neuf fois, et le seul usage substantiel est un
recoupement de deux classes d'anomalies par `parse.sh lens` dans R9. Aucune
cellule n'a reconstruit de substrat : elles ont toutes reçu le même, gelé,
avant lancement — c'est précisément ce qui les rend comparables.
