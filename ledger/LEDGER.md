# Le substrat gelé

Ce répertoire est la sortie de la moitié **construction** du pipeline de
substrat — la moitié dont le code n'est pas publié
(voir [`../instrument/BOUNDARY.md`](../instrument/BOUNDARY.md)). Elle est
publiée ici construite, une fois, pour que la reproduction parte de l'endroit
exact où le parseur a fini.

| fichier | quoi | empreinte |
|---|---|---|
| `substrate/files.json` | classement des 240 fichiers par type | `57a3c168` |
| `substrate/pass1-code.json` | extraction d'AST | `d23c543b` |
| `substrate/parser-coverage.{json,md}` | couverture du parseur | `29cb57f0` |
| `substrate/substrate-report.json` | rapport de construction | `6f27b6cb` |
| `graph.json` | graphe de connaissance — **11 275 nœuds, 11 623 arêtes** | `ee902fd7` |
| `communities.json` | 54 communautés Leiden | `f653b9cd` |
| `inventory.json` | inventaire (champ `root` caviardé, voir `.provenance`) | `e8a9094d` avant caviardage |
| `units.json` | **15 unités gelées** — l'une des cinq empreintes | `4ac10112` |
| `packets.json` | plan de paquets de travail | `edc05160` |
| `canonical.md` | vue canonique | — |
| `anomaly-candidates.json` | catalogue de classes d'anomalies | — |

C'est **le même ledger pour toutes les cellules du groupe homogène** : il leur
a été donné identique avant lancement. C'est cela qui les rend comparables,
et c'est pourquoi il est publié une fois plutôt que dix fois.

## `units.json` : pourquoi il compte

Le découpage en 15 unités est **gelé avant les runs**, pas choisi par le
modèle. Sans cela, deux cellules ne retro-spécifient pas le même objet et
aucune comparaison ne tient. C'est la deuxième des cinq empreintes de
comparabilité.

Le protocole A n'en exécute que trois :

| unité | tokens estimés | fichiers |
|---|---:|---:|
| `authentication-and-session` | 11 241 | 9 |
| `interest-calculation` | 16 184 | 6 |
| `transaction-posting` | 25 749 | 9 |

## `variants/packets-R10.json` : une divergence, et pourquoi elle ne mord pas

**Les cinq empreintes de comparabilité ne couvrent pas ce répertoire.** C'est
une lacune de notre instrument, et R10 l'a révélée.

R10 a été cloné d'une autre lignée. Son ledger diverge du groupe sur huit
hachages. Décomposition :

| origine | matériel ? |
|---|---|
| `generated_at` / `updated_at`, sept fichiers | non — horodatage de construction |
| `inventory.root`, chemin absolu du poste | non — lignée de clonage |
| `packets.json` : budget 128 000 / surcoût 40 000 → **capacité 88 000** au lieu de 64 000 / 24 000 → **40 000** | à vérifier |

La capacité de paquet est le seul écart de fond, et c'est celui qui compte :
elle détermine ce que le modèle voit par unité de travail. Il se trouve
qu'elle ne mord pas sur le périmètre exécuté :

```
                              groupe            R10
authentication-and-session    c8f575c9    =     c8f575c9
interest-calculation          6e68c854    =     6e68c854
transaction-posting           682fe2a0    =     682fe2a0
```

Les trois unités du protocole A tiennent chacune dans un **paquet unique sous
les deux capacités** — la plus grosse fait 25 749 tokens, sous le plancher de
40 000. Les plans ne divergent que sur six unités **jamais exécutées**, où 26
paquets se regroupent en 18. Le graphe, lui, est substantiellement identique :
mêmes 11 275 nœuds, mêmes 11 623 arêtes, mêmes 54 communautés, mêmes
compteurs de résolution.

Deux remarques que nous tenons à laisser écrites :

1. **C'est une chance, pas une garantie.** Les cinq empreintes auraient laissé
   passer une cellule dont le plan de paquets scinde une unité en deux — ce
   qui aurait changé ce que le modèle lit, sans qu'aucun hachage bouge.
2. **La divergence allait dans le sens défavorable à notre conclusion.** Si
   elle avait mordu, R10 aurait disposé de paquets 2,2 fois plus gros, donc
   d'un avantage, et le résultat aurait été à écarter plutôt qu'à conserver.

### Le vérifier

```bash
python3 tools/ledger_equivalence.py <cellule-de-reference> <cellule>
```

L'outil sépare le **bruit de fabrication** (horodatages, chemin de
construction) de la **divergence réelle**, et ne déclare celle-ci matérielle
que si elle touche une unité effectivement exécutée. Sur nos sept cellules :
six sont bit-à-bit identiques, R10 diverge sur huit hachages et reste
équivalent sur le périmètre exécuté.
