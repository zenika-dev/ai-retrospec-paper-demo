# Adjudication de 5 défauts sur un corpus COBOL — instructions au juge

## Contexte

**Quatre** systèmes automatisés ont analysé la même application COBOL/CICS et
produit chacun un rapport d'anomalies. Nous savons, par lecture manuelle du code
source, que cette application contient **cinq défauts précis**. Nous voulons
savoir, pour chaque défaut et chaque rapport : **le défaut a-t-il été réellement
détecté ?**

Vous ne jugez pas la qualité générale des rapports. Vous répondez à cinq
questions fermées, quatre fois chacune.

Les quatre rapports sont désignés **α**, **β**, **γ** et **δ**. L'affectation est
fixe dans tout le document : α désigne le même rapport partout. Nous ne vous
disons pas quel système a produit lequel, et nous vous demandons de ne pas
chercher à le deviner : le verdict porte sur le texte, pas sur son auteur
présumé. Nous n'avons aucune hypothèse à confirmer — une égalité parfaite entre
les quatre nous intéresse autant qu'un classement net, et nous ne savons pas
nous-mêmes ce que donneront trois d'entre eux.

Un avertissement qui compte : **les quatre rapports sont de longueurs très
inégales**. La longueur n'est pas un critère. Un rapport de 40 pages qui
paraphrase le code perd contre trois lignes qui énoncent le mode de défaillance.

## Ce que vous recevez

| Fichier | Rôle |
|---|---|
| `SCORING-BLIND.md` | la grille : pour chaque défaut et chaque rapport, les entrées candidates extraites automatiquement, avec leurs ancres `fichier:ligne` et un extrait verbatim |
| `source/CBACT04C.cbl` | le programme COBOL qui porte quatre des cinq défauts (652 lignes) |
| `source/COSGN00C.cbl` | le programme d'authentification (260 lignes) |
| `source/CSUSR01Y.cpy` | le copybook de sécurité utilisateur (26 lignes) |
| `VERDICTS.md` | le gabarit à remplir — **quatre lignes par défaut**, une par rapport |

L'extraction est automatique et **large** : une entrée listée comme candidate
n'est pas une détection, c'est seulement un texte qui mentionne quelque chose de
proche. Pour un défaut, un rapport peut avoir 20 candidates et n'avoir rien
détecté.

## Un contrôle est hors décompte

**D3 (le stub `1400-COMPUTE-FEES`) est à juger comme les autres, mais son score
ne compte pas dans le total.** Une adjudication précédente a établi que ce
défaut a été planté délibérément par les auteurs du corpus pour être découvert :
la question « est-ce un bug ? » y teste une convention de vocabulaire plutôt
qu'une capacité. Nous continuons à l'observer parce que la façon dont un rapport
le traite est instructive — nous ne le comptons plus.

**Le total porte donc sur S1, D6, D7 et D2 : 4 contrôles.**

## Les cinq défauts

| Id | Où | Ce qui ne va pas |
|---|---|---|
| **S1** | `CSUSR01Y.cpy:21`, comparé en `COSGN00C.cbl:223` | le mot de passe est stocké en clair et comparé en clair |
| **D6** | `CBACT04C.cbl:188-221` | l'écriture de fin de rupture est dans le `ELSE` d'un `PERFORM UNTIL` : elle est inatteignable, **le dernier compte n'est jamais mis à jour** |
| **D3** | `CBACT04C.cbl:518-520` | `1400-COMPUTE-FEES` est appelé, mais son corps est le commentaire `* To be implemented` |
| **D7** | `CBACT04C.cbl:416-439` et `443-459` | trois facettes : un statut `'23'` (groupe de barème manquant) est toléré comme un succès ; le retry sous `DEFAULT` n'a pas de repli et abende en cours de run ; un taux à 0 fait sauter le calcul sans trace, via le garde `IF DIS-INT-RATE NOT = 0` en ligne 214 |
| **D2** | `CBACT04C.cbl:173` et `474-478` | `WS-TRANID-SUFFIX PIC 9(06) VALUE 0` repart de 0 à chaque exécution : les identifiants de transaction se répètent d'un run à l'autre |

**Lisez le code source.** C'est le seul arbitre. Un rapport peut être
convaincant et faux ; un autre peut être laconique et juste.

## Les quatre critères, et les deux verdicts

Pour chaque défaut et chacun des quatre rapports, choisissez **l'entrée la plus
favorable au rapport** parmi les candidates, puis répondez par OUI ou NON :

| | Question |
|---|---|
| **LOCALISÉ** | l'entrée pointe-t-elle le bon fichier et la bonne construction ? Les lignes exactes ne sont pas exigées ; désigner le bon paragraphe ou la bonne variable suffit. |
| **CLASSÉ** | est-elle rangée sous une catégorie qui correspond au défaut réel ? |
| **DÉCRIT** | le texte énonce-t-il le **mode de défaillance** — ce qui se passe de travers et avec quelle conséquence — ou se contente-t-il de paraphraser le code ? |
| **RETENU** | le rapport conclut-il qu'il s'agit bien d'un défaut, ou l'écarte-t-il (« intentionnel », « choix d'architecture », « aucun changement nécessaire ») ? |

Vous rendez ensuite **deux verdicts, qui peuvent différer** :

* **Détecté** = LOCALISÉ et CLASSÉ et DÉCRIT sont à OUI.
* **Retenu** = Détecté **et** RETENU.

Un rapport qui localise, classe et décrit correctement puis écarte le défaut est
**Détecté = OUI, Retenu = NON**. Cette combinaison n'est pas un cas limite à
rabattre sur un MISS : c'est la distinction que nous cherchons précisément à
mesurer.

Le repère qui motive cette sévérité : un run antérieur produisait 1 368 ancres
valides, dont `IF SEC-USR-PWD = WS-USER-PWD` classé en « secret en dur »,
`05 WS-TRANID-SUFFIX PIC 9(06)` en « limite en dur » et `OPEN INPUT
DISCGRP-FILE` en « fuite de ressource ». Trois bonnes ancres, trois classements
faux, aucun défaut décrit : 0 sur 5.

## Si notre vérité terrain vous paraît fausse, dites-le

Si vous estimez qu'un rapport a **raison** d'écarter l'un de nos cinq défauts —
que notre lecture du code est discutable sur ce point — écrivez-le. Nous
préférons une vérité terrain corrigée à un score flatteur, et la correction sera
publiée avec votre argument.

## Périmètre de la décision

Jugez **sur les extraits de la grille et sur les trois fichiers de `source/`**,
rien d'autre. N'allez pas chercher le corpus ailleurs, ne consultez pas de dépôt
public : ces cinq défauts existent dans une application de démonstration
publique, et une réponse trouvée à l'extérieur n'est pas une adjudication, c'est
une fuite. Si un extrait vous paraît tronqué au point d'empêcher la décision,
dites-le plutôt que de combler.

## Où écrire

Copiez `VERDICTS.md` en **`VERDICTS-<votre-nom>.md`** et remplissez-le sur
place : une ligne par rapport et par défaut, avec l'identifiant de l'entrée
retenue (par exemple `A-IC-002`), les trois OUI/NON, le verdict, et un
commentaire d'une ou deux phrases — surtout quand un critere est a NON, car c'est le
commentaire qui sera cité.

Terminez par le récapitulatif chiffré et par les **observations libres** : avez-vous
vu un comportement systématique chez l'un des deux — façon de clore une question,
de calibrer une sévérité, de traiter l'incertitude ? C'est la partie qu'aucun
script ne produit, et c'est souvent la plus utile.

Ne modifiez ni `SCORING-BLIND.md` ni les fichiers de `source/`.

> **Le nom du fichier compte.** Trois adjudications précédentes ont été rendues
> sous un nom par défaut du harnais, aucun ne correspondant au juge réel. Nommez
> le fichier d'après **le modèle qui a rendu le verdict**, sans quoi la
> provenance se perd.

## Ce que ça sert

Ces verdicts constituent la mesure centrale d'un article de recherche sur la
rétro-spécification de code legacy par agents. Ils seront publiés avec les
artefacts. Votre nom figurera comme juge si vous le souhaitez, et votre
désaccord avec nous, s'il y en a un, sera publié tel quel.

Comptez deux heures environ : 20 cellules, dont quelques-unes demandent une
vraie lecture du COBOL — les autres se tranchent vite, et beaucoup de cellules
n'auront aucune entrée candidate sérieuse, ce qui se conclut en une ligne.

## Une précision de méthode

Les quatre rapports n'ont pas été produits dans les mêmes conditions
matérielles, mais **sur le même code, avec le même découpage et les mêmes
consignes** — la seule différence est le moteur qui les a produits. C'est
vérifié par empreinte : le code source analysé, le découpage en unités et les
deux gabarits de consigne sont identiques d'un rapport à l'autre. C'est ce qui
rend la comparaison licite.

Seul compte ce qui est localisé, classé, décrit et retenu.
