> 📄 **Paper (preprint, December 2026):** [Agentic Retro-Specification on a Controlled Inference Chain: A Multi-Model Study of Defect Detection and of What Deterministic Gates Contribute — An Industrial Experience Report](Coupelon-2026-agentic-retro-specification.pdf) — Olivier Coupelon, Zenika. Not peer-reviewed; an arXiv submission is planned. This repository is the reproduction package for the paper's measurements.

[![First page of the paper](docs/paper-first-page.png)](Coupelon-2026-agentic-retro-specification.pdf)

# Rétro-spécification agentique sur chaîne d'inférence maîtrisée — matériel de reproduction

Ce dépôt accompagne l'article *Agentic Retro-Specification on a Controlled
Inference Chain: A Multi-Model Study of Defect Detection and of What Deterministic Gates Contribute* (Olivier Coupelon, Zenika). Il contient de quoi **refaire les mesures**, pas
un produit de rétro-spécification.

---

## Ce que vous pouvez refaire, et ce qu'il faut pour cela

| | ce que vous refaites | il vous faut | couvre |
|---|---|---|---|
| **N0** | **recalculer tous les chiffres publiés** | Python 3.11, `z3-solver` | **100 % des affirmations de l'article** |
| **N1** | rejuger les rapports avec vos propres juges | + un accès modèle | la section adjudication |
| **N2** | passer un nouveau modèle dans le même instrument | + `networkx`, un accès modèle | une cellule neuve |
| *N3* | *porter la méthode sur un autre corpus* | *le parseur — **non publié*** | *hors périmètre, déclaré* |

**N0 est le niveau qui compte, et il est complet.** Aucune affirmation de
l'article n'exige l'instrument pour être vérifiée : tout se recalcule depuis
les artefacts publiés. C'est délibéré.

**N3 est hors périmètre et nous le disons ici plutôt que de vous le laisser
découvrir.** La moitié *construction* du pipeline de substrat n'est pas
publiée — mais sa sortie l'est, gelée, dans [`ledger/`](ledger/LEDGER.md).
Le critère de la coupe et trois façons de vérifier qu'elle est à l'endroit
annoncé : [`instrument/BOUNDARY.md`](instrument/BOUNDARY.md).

---

## Démarrer

```bash
python3 -m pip install -r requirements.txt
./reproduce.sh                          # N0 : tout recalculer
python3 tools/check_publishable.py      # la barrière de diffusion
```

`reproduce.sh` ne prend pas d'accès modèle, pas de réseau, et rend un code de
sortie non nul si un chiffre ne se reproduit pas. Il enchaîne 21 contrôles,
dont le dernier est la barrière de diffusion.

Les deux barrières sont vérifiées **contre elles-mêmes** : chacune a été
soumise à des violations injectées et les a rendues. Un contrôle qui ne peut
pas échouer ne contrôle rien, et ce dépôt en contient assez pour que la
distinction compte.

---

## Le dépôt

| | |
|---|---|
| [`corpus/`](corpus/CORPUS.md) | AWS CardDemo, 240 fichiers, **identiques au bit près à l'amont** — Apache 2.0 |
| [`ledger/`](ledger/LEDGER.md) | le substrat gelé, partagé par toutes les cellules |
| [`instrument/`](instrument/BOUNDARY.md) | le sous-ensemble du harnais qui a servi d'appareil de mesure |
| [`runs/`](runs/README.md) | les 11 runs rapportés par l'article : rapports, sorties par unité, configurations, pilotes |
| [`adjudication/`](adjudication/README.md) | les manches de jugement en aveugle, grilles, verdicts, clés |
| [`oracle/`](oracle/README.md) | l'oracle formel — vérité terrain décidée depuis le source |
| [`tools/`](tools/) | les outils de mesure : chaque chiffre publié a le sien |
| [`groundtruth/`](groundtruth/README.md) | **la vérité terrain — à tenir hors de tout plan de travail** |
| `data/` | les sorties gelées des trois mesures qui exigent le magasin de sessions local |
| [`PROVENANCE.md`](PROVENANCE.md) | d'où vient chaque morceau, sous quelle licence |
| [`CHIFFRES.md`](CHIFFRES.md) | chaque chiffre de l'article → la commande qui le régénère |

---

## Trois choses à savoir avant de lire les résultats

**1. Les cinq contrôles sont un point de départ, pas un référentiel.** Ils ont
été choisis parce qu'ils nous paraissaient utiles à nos questions : un stub
appelé, une branche morte prouvable, un compteur non persistant, un mot de
passe en clair, un taux nul silencieux. Ils ne prétendent pas couvrir les
défauts de l'application. L'un d'eux, D3, a été **retiré du décompte**
en cours d'étude : le code marque lui-même le stub « To be implemented », et notre
hypothèse est qu'il a été laissé volontairement par les auteurs du corpus ; auquel cas « est-ce un bug ? » y teste une convention.

**2. Les scores sont des mesures de *run*, pas de modèle.** À configuration
strictement constante, un modèle ne se recoupe lui-même qu'à hauteur d'un
tiers de ses ancres au mieux (Jaccard 0,19 à 0,34 sur deux paires de
répliques). Lire un score de cellule comme un score de modèle est l'erreur que
ce dépôt permet de ne pas commettre.

**3. Le paquet se limite aux runs que l'article rapporte.** Les sept runs du
groupe homogène (R6, R6b, R7, R7b, R9, R9b, R10), qui partagent les cinq
empreintes, les trois runs de mistral-large (R8, R8b, R8t), utilisés
seulement pour les mesures de conformité, et R1, rapporté comme run informé
hors comparaison (`runs/R1/RUN-INFORME.md`). Les runs exploratoires de la phase de
construction n'y figurent pas. Les manches d'adjudication sont en revanche
publiées telles que les juges les ont vues : certaines grilles contiennent,
comme contrôle embarqué, le rapport d'un run exploratoire.

---

## Licences

Corpus sous **Apache 2.0** (Copyright Amazon.com, Inc.). Outils et instrument
sous **MIT** (Copyright 2026 Zenika — Olivier Coupelon). Données de mesure
sous **CC BY 4.0**. L'article (PDF) est aussi sous **CC BY 4.0**. Le détail, chemin par chemin, est dans
[`PROVENANCE.md`](PROVENANCE.md).

## Citer

Voir [`CITATION.cff`](CITATION.cff).
