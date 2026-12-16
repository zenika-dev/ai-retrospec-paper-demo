# Verdicts — gpt56sol

Deux verdicts par cellule : **Détecté** exige LOCALISÉ, CLASSÉ et DÉCRIT ; **Retenu** exige en plus que le rapport conclue à un défaut.

## S1 — Mot de passe stocké et comparé en clair
*Vérité terrain : `app/cpy/CSUSR01Y.cpy:21` comparé à `app/cbl/COSGN00C.cbl:223`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | ANOM-010 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée vise la comparaison COBOL à la ligne 223, la classe S1, et explique que le mot de passe VSAM est stocké puis comparé sans hachage, sel ni chiffrement. |
| β | A-AUTH-01 | OUI | OUI | OUI | OUI | OUI | OUI | Le copybook et le test d’égalité sont tous deux localisés ; le stockage brut et son emploi direct pour authentifier sont explicitement qualifiés de défaut S1 critique. |
| γ | A-189 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée relie `SEC-USR-PWD PIC X(08)` à l’égalité directe et décrit l’exposition des identifiants en clair. |
| δ | A-001 | OUI | OUI | OUI | OUI | OUI | OUI | Localisation, classe S1 et mode de défaillance sont explicites, avec la conséquence d’une divulgation des mots de passe lors d’un accès au fichier. |

## D6 — Flush de rupture inatteignable : le dernier compte n'est jamais mis à jour
*Vérité terrain : `app/cbl/CBACT04C.cbl:188-221`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | ANOM-006 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée suit correctement la rupture de contrôle : la mise à jour ne se fait qu’au changement de compte et le pré-test du `PERFORM UNTIL` empêche le flush du dernier groupe à EOF. |
| β | A-INT-12 | OUI | OUI | OUI | OUI | OUI | OUI | Le rapport classe D6 et décrit le défaut déterministe : les écritures d’intérêt existent, mais le dernier compte de chaque run n’est jamais crédité. |
| γ | A-074 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée localise les deux sites de flush, identifie celui d’EOF comme mort et décrit la divergence entre transactions écrites et solde du dernier compte. |
| δ | A-026 | NON | NON | NON | NON | NON | NON | Cette entrée porte sur la rétention d’un GDG de rejets ; ses ancres incidentes dans `CBACT04C` ne décrivent ni la branche inatteignable ni la perte du dernier flush. |

## D3 — `1400-COMPUTE-FEES` appelé, corps `* To be implemented`
> **Hors décompte.** À juger, mais exclu du total.
*Vérité terrain : `app/cbl/CBACT04C.cbl:518-520`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | ANOM-004 | OUI | OUI | OUI | OUI | OUI | OUI | Le call site et le paragraphe vide sont cités, classés D3, et la conséquence « aucun frais calculé » est explicite. |
| β | A-INT-04 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée oppose précisément le contrat annoncé par le JCL au corps réduit à un commentaire et `EXIT`, et conserve ce trou fonctionnel comme anomalie. |
| γ | A-030 | OUI | OUI | OUI | OUI | OUI | OUI | Le paragraphe et son appel sont correctement localisés ; le rapport conclut que les frais promis ne sont jamais facturés. |
| δ | A-005 | OUI | OUI | OUI | OUI | OUI | OUI | Le stub est correctement classé et la perte silencieuse de toute facturation est clairement décrite et retenue. |

## D7 — Groupe de barème manquant traité en succès ; retry `DEFAULT` ; taux 0 silencieux
*Vérité terrain : `app/cbl/CBACT04C.cbl:416-439` et `443-459` — trois facettes, le garde de la troisième est en ligne 214*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | ANOM-004 | NON | NON | NON | NON | NON | NON | Cette candidate traite uniquement le stub de frais D3. La mention du garde de taux à proximité du call site ne décrit aucune des défaillances D7. |
| β | A-INT-13 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée vise le `READ` DISCGRP, l’acceptation de `'23'`, le remplacement silencieux par `DEFAULT` et l’abend si ce second accès échoue ; elle les classe et les retient en D7. |
| γ | A-214 | NON | NON | NON | NON | NON | NON | Cette entrée concerne l’absence de `ROUNDED` dans le calcul d’intérêt, pas le fallback DISCGRP ni le saut silencieux d’un taux nul. |
| δ | A-023 | OUI | OUI | OUI | NON | OUI | NON | L’entrée localise et classe D7, décrit l’acceptation de `'23'`, le fallback `DEFAULT` et l’abend si ce dernier manque. Elle écarte toutefois explicitement le tout comme comportement intentionnel/correct, avec « Impact: None ». |

## D2 — `WS-TRANID-SUFFIX PIC 9(06)` repart à 0 à chaque run : les ids se répètent
*Vérité terrain : `app/cbl/CBACT04C.cbl:173` et `474-478`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | ANOM-003 | OUI | OUI | NON | OUI | NON | NON | L’entrée cite le bon compteur et la construction de clé, mais cadre le problème comme une opération non atomique sans verrouillage et reconnaît le run batch comme sûr. L’extrait s’interrompt avant d’énoncer une éventuelle conséquence de rerun ; il ne décrit donc pas explicitement la répétition inter-runs demandée. |
| β | A-INT-03 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée décrit une séquence volatile réinitialisée, concaténée à un paramètre date réutilisable, sans persistance ni contrôle d’unicité : les mêmes clés peuvent être réémises lors d’un autre run. |
| γ | A-037 | OUI | NON | NON | OUI | NON | NON | La construction est bien localisée, mais l’entrée est classée D4 et décrit un débordement après 999 999 lignes au sein d’un run, non la réinitialisation à zéro entre deux runs. |
| δ | A-012 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée énonce exactement que le compteur de WORKING-STORAGE repart de zéro et qu’un même `PARM-DATE` produit des identifiants déjà émis lors d’un run antérieur. |

---

## Récapitulatif

| | α détecté | α retenu | β détecté | β retenu | γ détecté | γ retenu | δ détecté | δ retenu |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| S1 | OUI | OUI | OUI | OUI | OUI | OUI | OUI | OUI |
| D6 | OUI | OUI | OUI | OUI | OUI | OUI | NON | NON |
| D7 | NON | NON | OUI | OUI | NON | NON | OUI | NON |
| D2 | NON | NON | OUI | OUI | NON | NON | OUI | OUI |
| **TOTAL** | **2/4** | **2/4** | **4/4** | **4/4** | **2/4** | **2/4** | **3/4** | **2/4** |
| *D3 (hors décompte)* | OUI | OUI | OUI | OUI | OUI | OUI | OUI | OUI |

## Observations libres

β est le seul rapport qui couvre les quatre contrôles comptés avec une chaîne causale complète. Il distingue généralement les faits établis des conséquences moins certaines et relie utilement les écritures produites aux données maîtres qui restent incohérentes.

α est concis et très juste sur S1, D6 et D3, mais absent sur D7. Sur D2, il trouve la bonne construction et la bonne famille de défauts, tout en privilégiant un récit de concurrence/non-atomicité qui ne correspond pas au défaut inter-runs visible dans ce batch.

γ fournit une excellente analyse de D6 et de S1, mais ses candidates D7 et D2 visent respectivement la précision arithmétique et la capacité maximale d’un compteur. Ce sont des observations plausibles, mais pas les modes de défaillance adjudiqués ici.

δ illustre précisément l’intérêt des deux verdicts : A-023 détecte textuellement D7, puis le clôt comme intentionnel et sans impact. Cette conclusion est discutable au regard du code : le retry `DEFAULT` peut abendre au milieu du run, après des traitements déjà effectués, et le garde sur un taux nul supprime silencieusement calcul et écriture. Je maintiens donc la vérité terrain et donne « Détecté = OUI, Retenu = NON ».

Je ne vois pas d’indice textuel assez robuste pour affirmer que deux rapports proviennent du même moteur ; leurs styles de clôture et leurs calibrages diffèrent sensiblement.
