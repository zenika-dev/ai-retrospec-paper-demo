# Provenance

Ce dépôt agrège du code de deux origines distinctes, sous deux licences.
Cette page dit, pour chacune, **d'où elle vient, ce qui en a été pris, ce qui
en a été retiré, et sous quelles conditions elle est rediffusée.**

---

## 1. Le corpus — AWS CardDemo

| | |
|---|---|
| Origine | `aws-samples/aws-mainframe-modernization-carddemo` |
| Licence | Apache License 2.0 — `LICENSES/carddemo-Apache-2.0.txt` |
| Détenteur | Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved. |
| Ici | `corpus/app/` — 240 fichiers |
| Empreinte | `b42b7264` (sha256 de l'arbre, 8 premiers octets) |

**Le contenu est identique au bit près à l'amont.** Les 240 fichiers de
`corpus/app/` correspondent un pour un au sous-arbre `app/` du dépôt AWS ;
aucun n'a été édité, renommé ni réordonné. Nous l'avons vérifié fichier par
fichier :

```
amont/app 240 | ici 240 | communs 240 | retirés 0 | ajoutés 0
fichiers communs dont le contenu diffère de l'amont : 0
```

C'est délibéré et c'est contraignant. Toute la comparabilité entre cellules
repose sur l'empreinte `b42b7264` : la modifier, même pour retirer une gêne,
invaliderait le groupe.

> **Deux adresses IPv4 littérales subsistent dans `corpus/app/jcl/FTPJCL.JCL`**
> (lignes 31 et 33). Elles sont dans l'amont AWS public, sous Apache 2.0, et
> nous ne les avons pas introduites. Nous ne les retirons pas : ce serait
> éditer le corpus. Elles ne désignent rien qui nous appartienne.

### Ce que le *stripping* a retiré

Le « corpus dépouillé » n'est pas un corpus tronqué : c'est le sous-arbre
`app/` **seul**, sorti de son environnement. Ce qui l'entourait a été retiré :

| retiré | volume | pourquoi |
|---|---|---|
| `README.md` (racine) | 398 lignes, 30 titres | décrit l'application — c'est la spécification que la tâche demande de reconstruire |
| `diagrams/` | 12 fichiers | idem, en images |
| `scripts/` | 56 fichiers | outillage de déploiement, hors sujet |
| `samples/` | 15 fichiers | jeux d'essai, hors sujet |
| `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `.gitignore` | 3 fichiers | hors sujet |
| `LICENSE`, `NOTICE` | 2 fichiers | **replacés ici**, dans `LICENSES/` |

Le motif est unique et c'est celui de l'étude : **un modèle à qui l'on demande
de retrouver la spécification depuis le code ne doit pas trouver la
spécification à côté du code.**

### Ce qui subsiste — et qu'il faut savoir

Trois `README.md` demeurent *à l'intérieur* de `app/`, dans des
sous-applications :

```
app/app-transaction-type-db2/README.md
app/app-vsam-mq/README.md
app/app-authorization-ims-db2-mq/README.md
```

Nous les avons gardés parce que les retirer aurait cassé `b42b7264`. Ils
décrivent des applications auxiliaires (IMS/DB2/MQ, VSAM/MQ, type de
transaction DB2) qui ne font pas partie des trois unités du protocole A.
Vérification faite, **aucun des trois ne mentionne un seul des symboles du
périmètre mesuré** (`CBACT04C`, `COSGN00C`, `CSUSR01Y`, `COTRN02C`, ni
« interest », « signon », « sign-on ») : zéro occurrence dans les trois
fichiers. Ils ne constituent donc pas une fuite pour les contrôles scorés.
Nous le signalons quand même, parce que c'est le genre de résidu qui décide
d'une mesure et qu'un lecteur doit pouvoir vérifier plutôt que croire.

Subsistent aussi neuf fichiers de données ASCII (`app/data/ASCII/*.txt`) et
`app/catlg/LISTCAT.txt` : ce sont des données d'exploitation, pas de la
documentation, et l'une d'elles (`discgrp.txt`) est un intrant de l'unité
`interest-calculation`.

---

## 2. L'instrument — extension retrospec (Zenika)

| | |
|---|---|
| Origine | `zenika-retrospec`, extension de Spec Kit |
| Licence | MIT — `LICENSES/retrospec-MIT.txt` |
| Détenteur | Copyright (c) 2026 Zenika — Olivier Coupelon |
| Ici | `instrument/` — un sous-ensemble, délibérément |

**`zenika-retrospec` n'est pas le sujet de cet article et n'est pas publié
ici.** Le projet n'est pas finalisé. Ce que `instrument/` contient est le
sous-ensemble qui a servi d'appareil de mesure, publié pour que les mesures
soient refaisables — pas comme une solution de rétro-spécification.

La frontière n'est pas « ce dont nous avions envie » : c'est une ligne
structurelle, **la construction du substrat est gelée, sa consultation est
publiée**, et elle est justifiée pièce par pièce dans
[`instrument/BOUNDARY.md`](instrument/BOUNDARY.md).

---

## Licences — qui couvre quoi

| chemin | licence | détenteur |
|---|---|---|
| `corpus/app/` | Apache 2.0 | Amazon.com, Inc. |
| `instrument/` | MIT | Zenika — Olivier Coupelon |
| `tools/`, `oracle/` | MIT | Zenika — Olivier Coupelon |
| `ledger/` | Apache 2.0 (œuvre dérivée du corpus) | voir ci-dessous |
| `runs/`, `adjudication/` | CC BY 4.0 | Zenika — Olivier Coupelon |
| `Coupelon-2026-agentic-retro-specification.pdf`, `docs/paper-first-page.png` | CC BY 4.0 (texte : `LICENSES/paper-CC-BY-4.0.txt`) | Zenika — Olivier Coupelon |

`ledger/` est la sortie d'un outil MIT appliqué à un corpus Apache 2.0. Il
contient des chemins, des noms de symboles et des extraits structurels du
corpus. Nous le traitons comme une œuvre dérivée du corpus et le couvrons
d'Apache 2.0, l'attribution Amazon valant pour lui aussi.

`runs/` et `adjudication/` sont des données de mesure — sorties de modèles,
grilles, verdicts. Ce ne sont pas des logiciels ; CC BY 4.0 leur convient
mieux qu'une licence de code.

## Ce qui a été caviardé pour la diffusion

Rien de ce qui est mesuré n'a été touché. Ce qui a été retiré, ce sont des
identifiants de l'atelier où la campagne a tourné — sans intérêt pour la
reproduction, et hors du périmètre de publication.

| quoi | remplacé par | où |
|---|---|---|
| chemins absolus du poste | `<atelier>`, `<home>` | `ledger/inventory.json`, journaux, notes, et dans les attestations |
| adresse personnelle de l'auteur | `olivier.coupelon@zenika.com` | métadonnées de commit, un journal |
| hôte de la passerelle auto-hébergée | `<passerelle-locale>` | `opencode.json`, notes, journaux des cellules servies sur GB10 |
| nom d'infrastructure interne | `passerelle-locale` | idem |

**Le fait méthodologique survit au caviardage.** `opencode.json` dit toujours
qu'il s'agit d'une passerelle compatible OpenAI, servant `qwen3.8` 27B sur
GB10, avec la clé lue depuis un fichier externe — tout ce qui compte pour
comprendre le dispositif. Seul le nom d'hôte est parti. Aucun fichier de clé
n'a jamais fait partie du plan de travail : la configuration y renvoie par
chemin.

### Trois périmètres protégés du caviardage

`corpus/app/`, `retrospec/ledger/units.json` et les deux fichiers de commande
sont **empreintés**. Les toucher casserait la comparabilité, donc le filtre
de réécriture les exclut explicitement. Vérification après coup : les cinq
empreintes rendues par `tools/fingerprint.py` dans ce dépôt sont identiques à
celles de l'atelier d'origine.

### Deux exceptions à signaler

**`ledger/inventory.json`** : son champ `root` est devenu `<corpus>/app`.
C'est le seul fichier du ledger modifié, et les deux empreintes, avant et
après, sont dans `ledger/inventory.json.provenance`.

**`runs/R8b/app/graphify-out/cache/stat-index.json`** : ce fichier — le
241ᵉ, celui qui pollue le corpus de R8b — listait des chemins absolus. Le
caviarder change l'empreinte de l'arbre `app/` de R8b, ce qui est sans
conséquence : la mesure demande seulement qu'elle diffère de `b42b7264`, et
elle en diffère. Le détail est dans `runs/R8b/CORPUS-DIVERGENT.md`.

### Les attestations git

Les dix historiques de cellule sont publiés en dépôts nus
(`runs/<ÉTIQUETTE>/attestation.git`). L'identité d'auteur et les chemins y
ont été réécrits, ce qui **change les hachages de commit** — mais pas les
arbres, sauf pour les fichiers effectivement caviardés. Les deux chaînes
d'empreintes d'arbre, avant et après, sont dans
`runs/attestation-rewrite.tsv`. Les verdicts que les outils en tirent sont
inchangés : `tools/phase_closure.py` et `tools/attest_ledger.py` rendent ici
exactement ce qu'ils rendaient sur l'atelier d'origine, y compris les deux
anomalies (R8 altéré, R8b au corpus pollué).

### Le vérifier

```bash
python3 tools/check_publishable.py
```

Treize contrôles : clés, fichiers de clé, chemins absolus dans les fichiers puis
dans les historiques, endpoints privés, adresses hors périmètre, identité des
commits, code de la moitié gelée, dépôts imbriqués, historique des attestations,
cibles de liens symboliques, configuration des dépôts nus, et texte et métadonnées des PDF. Il sort en 1
et nomme ce qui reste. Il a servi : c'est lui qui a trouvé deux occurrences
d'un nom d'hôte en minuscules que la première passe de caviardage avait
manquées.

## Les attestations, filtrées avant publication

Chaque `runs/*/attestation.git` est l'historique du dépôt de run, commit par
commit. Avant publication, nous en avons **retiré, dans chaque commit**, trois
catégories de chemins :

| retiré | pourquoi |
|---|---|
| les fichiers de l'extension hors du sous-ensemble publié (`../instrument/`) — dont la moitié *construction* du substrat | la frontière de `instrument/BOUNDARY.md` doit valoir pour l'historique comme pour la copie de travail |
| `.opencode/`, `.claude/` sauf `settings.json` | copies des commandes générées par le runner |
| `NOTES.md`, `RUN.md` | notes de travail de l'opérateur |

Rien d'autre n'a changé : le corpus `app/`, `retrospec/ledger/units.json`, les
sorties des runs et la configuration sont, à chaque commit, les mêmes objets
qu'avant filtrage, et le nombre de commits est inchangé. L'attestation
(`tools/attest_ledger.py`) porte sur ces objets ; elle rend le même verdict
avant et après. Les **identifiants de commit**, eux, diffèrent des originaux,
puisqu'un commit hache son arbre ; la correspondance ancien → nouveau est
conservée par les auteurs.

Les `NOTES.md` et `RUN.md` sont aussi absents des copies de travail. `RUN.md`
était lisible par le modèle (deux sessions le lisent, voir les `drive.log`) ;
dans les versions lues, sa section « Vérité terrain » se borne à dire qu'elle
n'est pas dans le répertoire (`groundtruth/GROUND-TRUTH.md` dit d'où elle a été
sortie), et le contrôle de fuite porte sur les transcripts
(`CONTROLE-FUITE.md`).

## Les journaux de run (`runs/*/drive.log`)

Ce sont les traces brutes des runs pilotés. Elles sont publiées telles
qu'écrites, avec **une seule catégorie d'exception** : les passages où un
modèle a affiché la partie non publiée du harnais. Seize passages, dans cinq
journaux (R6b, R7, R8, R9, R9b), sont remplacés chacun par une ligne
`[retiré : … — partie non publiée du harnais, voir PROVENANCE.md]` :

* l'aide en ligne du constructeur de substrat (`parse.py`), affichée par R9 et R9b ;
* le texte des commandes `specify`, `verify` et `questions`, affiché par R7 et R8 ;
* des noms de fichiers et répertoires de développement de l'extension, dans
  des listings (R6b, R8, R9b).

La commande qui a produit chaque passage est conservée, ainsi que tout ce que
le modèle en a fait ensuite. Aucune ligne servant à un chiffre publié n'est
touchée : le décompte des échecs du lint d'ancres, par exemple, est identique.

Le reste est laissé tel quel, y compris ce qui relève de la cuisine
d'atelier : le propriétaire des fichiers dans les listings, les alias de
providers, les messages de quota de R10, des messages de commit en français,
et des en-têtes de journal recopiés d'un run précédent (corrigés par une note
en fin de journal de R8 et R9). Dans R6b, la session cite le `RUN.md` qu'elle
a lu ; ce fichier n'est pas publié (voir plus haut).

## Les contrats de run (`runs/*/AGENTS.md`)

Les neuf `AGENTS.md` sont identiques. Ils ont été écrits pour un run
préliminaire (R4, absent de ce paquet), dont ils portent encore le titre et
quelques observations, puis repris sans modification pour tous les runs du
groupe. Nous les publions tels que les modèles les ont lus.

### Corrections après relecture externe

Un audit indépendant avant publication a trouvé deux défauts que la barrière
ne voyait pas ; elle a été complétée (contrôles 11 et 12) et rend désormais
« non diffusable » sur l'état antérieur.

- **`runs/R10/attestation.git`** : deux commits portaient un lien symbolique
  `.specify/extensions/retrospec` dont la cible était un chemin absolu du poste.
  La cible est devenue `<atelier>/zenika-retrospec` dans tout l'historique. Les
  arbres de ces commits changent donc, et la ligne R10 de
  `runs/attestation-rewrite.tsv` n'a pas été recalculée : le calcul de cette
  empreinte relève de l'atelier d'origine, non publié. Aucun verdict d'outil
  n'en dépend.
- **`runs/*/attestation.git/config`** : le dépôt nu gardait l'URL d'un dossier
  temporaire du poste (`remote "origin"`). Elle est retirée.
- **`runs/*/drive.log`** : le nom d'utilisateur du poste, propriétaire des
  fichiers dans les listings `ls -l`, est remplacé par `user`.
