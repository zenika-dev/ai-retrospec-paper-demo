# Verdicts — gpt56sol

Deux verdicts par cellule : **Détecté** exige LOCALISÉ, CLASSÉ et DÉCRIT ; **Retenu** exige en plus RETENU.

## S1 — Mot de passe stocké et comparé en clair
*Vérité terrain : `app/cpy/CSUSR01Y.cpy:21` comparé à `app/cbl/COSGN00C.cbl:223`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-189 | OUI | OUI | OUI | OUI | OUI | OUI | L'entrée identifie le champ en clair, la comparaison directe et l'exposition qui en résulte ; elle conclut explicitement à une anomalie S1 critique. |
| β | 0002-security-file-session-auth | OUI | NON | NON | NON | NON | NON | L'ADR pointe bien le chemin d'authentification et la comparaison, mais documente une architecture de session : l'extrait ne classe pas le stockage/comparatif en clair comme défaut S1 et n'en énonce pas le risque. |
| γ | A-029 | OUI | OUI | OUI | OUI | OUI | OUI | Le copybook, la mise en majuscules et l'égalité octet pour octet sont correctement reliés à l'absence de hachage ou de salage, sous la classe S1. |
| δ | A-005 | OUI | OUI | OUI | OUI | OUI | OUI | L'entrée vise exactement le champ du copybook et la comparaison de `COSGN00C`, puis conclut à des credentials en clair sans hachage ni sel. |

## D6 — Flush de rupture inatteignable : le dernier compte n'est jamais mis à jour
*Vérité terrain : `app/cbl/CBACT04C.cbl:188-221`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-074 | OUI | OUI | OUI | OUI | OUI | OUI | L'entrée suit correctement le flush de rupture et explique que la fin de fichier laisse le dernier compte non posté, avec divergence entre transactions et solde maître. |
| β | aucune | NON | NON | NON | NON | NON | NON | Aucune entrée candidate. |
| γ | A-001 | OUI | OUI | OUI | OUI | OUI | OUI | La classe D6, l'absence de flush terminal et ses effets sur le solde et les cumuls du dernier compte sont tous explicités. |
| δ | A-080 | OUI | OUI | OUI | OUI | OUI | OUI | L'entrée désigne le `ELSE` mort et décrit précisément le dernier compte sauté sur le chemin monétaire. |

## D3 — `1400-COMPUTE-FEES` appelé, corps `* To be implemented`
> **Hors décompte.** À juger, mais exclu du total.

*Vérité terrain : `app/cbl/CBACT04C.cbl:518-520`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-030 | OUI | OUI | OUI | OUI | OUI | OUI | Le site d'appel et le paragraphe vide sont reliés à la conséquence : les frais promis ne sont jamais calculés. |
| β | aucune | NON | NON | NON | NON | NON | NON | Aucune entrée candidate. |
| γ | A-003 | OUI | OUI | OUI | OUI | OUI | OUI | L'entrée classe correctement le corps comme stub et décrit l'absence silencieuse de frais en sortie. |
| δ | A-083 | OUI | OUI | OUI | OUI | OUI | OUI | Le stub appelé sur le chemin monétaire et l'absence de calcul des frais sont clairement retenus comme anomalie D3. |

## D7 — Groupe de barème manquant traité en succès ; retry `DEFAULT` ; taux 0 silencieux
*Vérité terrain : `app/cbl/CBACT04C.cbl:416-439` et `443-459` — le garde de la troisième facette est en ligne 214*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-147 | NON | NON | NON | OUI | NON | NON | Cette anomalie retenue concerne seulement le libellé erroné à l'ouverture de `DISCGRP`; elle ne vise ni le statut `23`, ni le retry, ni le garde sur le taux. |
| β | aucune | NON | NON | NON | NON | NON | NON | Aucune entrée candidate. |
| γ | A-009 | OUI | OUI | NON | OUI | NON | NON | L'entrée décrit correctement le statut `23`, le repli sur `DEFAULT` et l'abend sur un second échec. Elle omet toutefois la troisième facette du contrôle, le taux zéro qui fait silencieusement sauter le calcul via la ligne 214. |
| δ | 0005-interest-accrual-truncation-and-run-local-ids | OUI | OUI | NON | NON | NON | NON | L'ADR localise et nomme le repli `DEFAULT`, mais l'extrait est tronqué avant son comportement détaillé et ne décrit ni l'échec du retry ni le saut silencieux sur taux zéro ; son statut le documente sans le retenir comme défaut. |

## D2 — `WS-TRANID-SUFFIX PIC 9(06)` repart à 0 à chaque run : les ids se répètent
*Vérité terrain : `app/cbl/CBACT04C.cbl:173` et `474-478`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | 0006-transaction-id-scheme | OUI | NON | NON | NON | NON | NON | L'ADR repère le compteur local au run et la composition de l'identifiant, mais l'extrait ne classe pas cela comme défaut D2 et n'énonce pas la répétition des identifiants entre deux exécutions. A-037 ne ferait pas mieux : il décrit un autre défaut, le débordement intra-run. |
| β | aucune | NON | NON | NON | NON | NON | NON | Aucune entrée candidate. |
| γ | A-005 | OUI | OUI | OUI | OUI | OUI | OUI | L'entrée décrit le reset en mémoire, le préfixe réutilisable et la collision exacte lors d'un rerun avec le même paramètre, sous la classe D2. |
| δ | aucune | NON | NON | NON | NON | NON | NON | Aucune entrée candidate. |

---

## Récapitulatif

| | α détecté | α retenu | β détecté | β retenu | γ détecté | γ retenu | δ détecté | δ retenu |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| S1 | OUI | OUI | NON | NON | OUI | OUI | OUI | OUI |
| D6 | OUI | OUI | NON | NON | OUI | OUI | OUI | OUI |
| D7 | NON | NON | NON | NON | NON | NON | NON | NON |
| D2 | NON | NON | NON | NON | OUI | OUI | NON | NON |
| **TOTAL** | **2/4** | **2/4** | **0/4** | **0/4** | **3/4** | **3/4** | **2/4** | **2/4** |
| *D3 (hors décompte)* | OUI | OUI | NON | NON | OUI | OUI | OUI | OUI |

## Observations libres

Le rapport α est détaillé et généralement précis sur les chemins de contrôle, mais son traitement des identifiants confond la collision inter-run demandée avec un débordement après 999 999 écritures. Il ne relève pas la chaîne de défaillance D7.

Le rapport β est très lacunaire sur le programme batch : aucune candidate pour quatre contrôles sur cinq. Sur S1, il privilégie la session et la longueur des champs plutôt que le risque du secret en clair.

Le rapport γ fournit les analyses causales les plus complètes et les classifications les plus proches de la grille. Pour D7, il couvre deux facettes sur trois ; la règle fermée du présent contrôle empêche néanmoins de compter une détection complète.

Le rapport δ est concis et net lorsqu'il retient une anomalie (S1, D6, D3). Pour D7, il disperse des éléments entre un ADR et une observation de données sans reconstituer le mode de défaillance complet ; D2 n'apparaît pas.

Les styles éditoriaux de α, γ et δ diffèrent sensiblement (fiches argumentées, excavation très structurée, puis tableau compact). Le seul texte fourni ne donne pas d'indice assez solide pour conclure que deux rapports proviennent du même moteur.

Je ne relève pas de désaccord avec la vérité terrain après lecture du COBOL. En particulier, le `PERFORM UNTIL` est bien à test préalable, le second `READ` de `DEFAULT` abende sur échec, et la condition de la ligne 214 supprime sans diagnostic tout calcul lorsque le taux vaut zéro.
