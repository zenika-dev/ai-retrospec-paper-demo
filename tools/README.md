# Les outils de mesure

Chaque chiffre publié a l'outil qui le régénère ; la correspondance complète
est dans [`../CHIFFRES.md`](../CHIFFRES.md).

Tous sont en **bibliothèque standard seule**, sauf l'oracle (`z3-solver`) et
les vues sur le graphe (`networkx`). Ils tournent sans venv et sans réseau.

## Le point d'entrée

```bash
./reproduce.sh          # 21 contrôles, sort en 1 si un chiffre ne se reproduit pas
```

## Mesure

| outil | ce qu'il rend |
|---|---|
| `corpus_fingerprint.py` | l'empreinte du corpus, **et sa dépendance de plateforme** |
| `fingerprint.py` | les cinq empreintes de comparabilité, par cellule |
| `ledger_equivalence.py` | la sixième — le ledger gelé, bruit de fabrication séparé |
| `attest_ledger.py` | l'attestation commit par commit |
| `phase_closure.py` | une phase est-elle déclarée close avant que son périmètre soit couvert |
| `anchor_validity.py` | les ancres `fichier:ligne` pointent-elles quelque part |
| `replicate_agreement.py` | Jaccard entre deux exécutions d'un même modèle |
| `where_detected.py` | dans quel artefact un contrôle apparaît |
| `adr_stance.py` | un ADR ratifie-t-il le défaut ou le remédie-t-il |
| `token_table.py`, `wallclock.py` | tokens, coût, temps d'horloge — **magasin de sessions requis** |

## Contrôle

| outil | ce qu'il refuse |
|---|---|
| `check_boundary.py` | que le sous-ensemble publié dépende de la moitié gelée |
| `check_model_labels.py` | qu'un journal annonce un modèle qui n'a pas répondu |
| `check_no_leak_in_transcripts.py` | qu'une cellule ait lu la vérité terrain — **magasin requis** |
| `score_controls.py` | l'extraction des grilles, sept formats de sortie |
| `consolidate_verdicts.py` | le décompte des verdicts, trois rubriques |

## Résolution des chemins

`atelier.py` fait le pont entre les deux arborescences : le plan de travail
d'origine, où chaque cellule est un répertoire frère, et ce dépôt, où elles
sont sous `runs/<ÉTIQUETTE>/` avec leur historique dans `attestation.git`.
Les outils sont **les mêmes des deux côtés** plutôt que deux versions qui
divergent.

Une règle y a été apprise à nos dépens : **`atelier` ne substitue jamais en
silence une ressource partagée à une ressource divergente.** R8b porte sa
propre copie du corpus, précisément parce que la faire pointer vers la version
partagée aurait effacé un constat. Nous
nous en sommes aperçus en comparant la sortie de chaque outil ici à sa sortie
d'origine — une vérification qui n'a de valeur que si l'on accepte qu'elle
échoue.

## Ce qui ne se recalcule pas ici

Trois outils lisent le magasin de sessions local (tokens, temps d'horloge,
vérification de fuite). Il n'est pas diffusable : il contient des sessions
étrangères à cette étude. Leurs **sorties gelées** sont dans `../data/`, leur
source est ici, et la limite est déclarée dans `reproduce.sh`.
