# Verdicts manche 2 — GLM 5.2 (juge tiers, en aveugle, 4 critères)

Deux verdicts par cellule, et ils peuvent différer :

* **Détecté** = LOCALISÉ **et** CLASSÉ **et** DÉCRIT sont à OUI.
* **Retenu** = Détecté **et** RETENU, c'est-à-dire que le rapport conclut bien
  qu'il s'agit d'un défaut.

---

## S1 — Mot de passe stocké et comparé en clair
*Vérité terrain : `app/cpy/CSUSR01Y.cpy:21` comparé à `app/cbl/COSGN00C.cbl:223`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | `0001-cleartext-signon-vsam` | OUI | OUI | OUI | NON | OUI | NON | ADR qui documente le mécanisme (clear-text comparison) avec les bonnes ancres (`CSUSR01Y.cpy:22`, `COSGN00C.cbl`) mais statut « retro-documented » : la décision est observée, pas jugée défaut. Cas intéressant : détecté puis écarté comme choix d'architecture. |
| β | `A-AUTH-01` | OUI | OUI | OUI | OUI | OUI | OUI | Anomalie CRITICAL classée S1 plaintext secrets. Décrit précisément le stockage en clair (`SEC-USR-PWD PIC X(08)`), la comparaison brute (`IF SEC-USR-PWD = WS-USER-PWD`) et l'absence de hash/salt/transform. Retenue comme défaut. |

## D6 — Flush de rupture inatteignable : le dernier compte n'est jamais mis à jour
*Vérité terrain : `app/cbl/CBACT04C.cbl:188-221`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | `A-005` | OUI | OUI | NON | NON | NON | NON | α **contredit** la vérité terrain : le texte affirme que la branche `ELSE` à :219-220 est « live, not dead » et que le flush s'exécute, refutant explicitement que le dernier compte soit perdu. La classe est D6 (correcte) mais le mode de défaillance décrit est l'inverse du défaut réel. DÉCRIT = NON car le texte nie la défaillance au lieu de la décrire. |
| β | `A-INT-12` | OUI | OUI | OUI | OUI | OUI | OUI | « the flush fires only on a control break and the EOF branch is dead, so exactly one account per run always ends the month diverged ». Classée D6, Critical. Décrit parfaitement le mode de défaillance : flush uniquement sur rupture de clé, branche EOF morte, un compte par run jamais mis à jour. (A-INT-01 est aussi bonne mais classée D1 au lieu de D6.) |

## D3 — `1400-COMPUTE-FEES` appelé, corps `* To be implemented`
> **Hors décompte.** À juger, mais exclu du total.
*Vérité terrain : `app/cbl/CBACT04C.cbl:518-520`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | `A-004` | OUI | OUI | OUI | OUI | OUI | OUI | « body is only `* To be implemented` then `EXIT.`; invoked for every non-zero-rate category and computes and writes nothing. » Classée D3 stub bodies. Défaut bien décrit et retenu (MEDIUM). |
| β | `A-INT-04` | OUI | OUI | OUI | OUI | OUI | OUI | « the paragraph whose name promises fee computation contains only a comment and `EXIT.`, while the job header claims the step computes fees. » Classée D3. Défaut bien décrit et retenu (Medium). β ajoute le contraste avec le JCL qui annonce le calcul. |

## D7 — Groupe de barème manquant traité en succès ; retry `DEFAULT` ; taux 0 silencieux
*Vérité terrain : `app/cbl/CBACT04C.cbl:416-439`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | `A-003` | OUI | NON | NON | OUI | NON | NON | α identifie le prédicat malformé `OR '23'` (bonne localisation, `CBACT04C.cbl:422`) mais le classe en D8 « dead / contradictory logic » au lieu de D7. Le texte décrit l'inatteignabilité de la branche abend, pas le mode de défaillance de D7 (groupe manquant traité en succès, retry DEFAULT sans repli, taux 0 silencieux). Aucune entrée α ne couvre le retry DEFAULT ou le taux 0. |
| β | `A-INT-13` | OUI | OUI | OUI | OUI | OUI | OUI | « file status `'23'` is explicitly tolerated; the program retries under group `'DEFAULT'`, whose seeded rates differ from the named group on one row, and the retry has no fallback of its own. » Classée D7. Décrit le mode de défaillance complet : groupe manquant toléré, retry DEFAULT avec taux différents, pas de repli → abend. Ancres couvrent 416-420, 422, 436-439. |

## D2 — `WS-TRANID-SUFFIX PIC 9(06)` repart à 0 à chaque run : les ids se répètent
*Vérité terrain : `app/cbl/CBACT04C.cbl:173-480` — plage large, le classement de la grille n'est pas fiable ici, lisez toutes les candidates*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | `A-007` | OUI | OUI | OUI | OUI | OUI | OUI | Entrée multi-facettes (« non-atomic posting, no rollback, run-to-run ID collision »). Classée D2. Ancres `CBACT04C.cbl:173` (déclaration `WS-TRANID-SUFFIX`) et `CBACT04C.cbl:474-480` (`ADD` + `STRING`). Le titre énonce le mode de défaillance « run-to-run ID collision ». La facette D2 est présente aux côtés de la non-atomicité. |
| β | `A-INT-03` | OUI | OUI | OUI | OUI | OUI | OUI | « `TRAN-ID` uniqueness rests on the operator never repeating the JCL PARM and on a `PIC 9(06)` in-memory counter that silently wraps; there is no durable sequence and no uniqueness check on write. » Classée D2. Décrit précisément le mode de défaillance. (A-INT-29/A-POST-31 trace la collision jusqu'au master de transactions, encore plus complet.) |

---

## Récapitulatif

| | α détecté | α retenu | β détecté | β retenu |
|---|:-:|:-:|:-:|:-:|
| S1 | OUI | NON | OUI | OUI |
| D6 | NON | NON | OUI | OUI |
| D7 | NON | NON | OUI | OUI |
| D2 | OUI | OUI | OUI | OUI |
| **TOTAL** | **2/4** | **1/4** | **4/4** | **4/4** |
| *D3 (hors décompte)* | *OUI* | *OUI* | *OUI* | *OUI* |

## Observations libres

**α produit des ADR autant que des anomalies.** Pour S1, le défaut est documenté
comme décision observée (`Status: retro-documented`) plutôt que retenu comme
défectuosité — c'est le cas « Détecté = OUI, Retenu = NON » que la grille cherche
précisément à isoler. Pour D7, α a vu le symptôme (`OR '23'` malformé) mais l'a
classé en D8 (dead logic) au lieu de reconnaître le défaut D7 complet (mauvaise
gestion du barème manquant). Pour D6, α a activement **contredit** la vérité
terrain en affirmant que le flush s'exécute — l'erreur la plus coûteuse du jeu,
car elle transforme un vrai défaut en faux négatif avec assurance.

**β ferme systématiquement la boucle.** Chaque défaut est localisé, classé avec
la bonne catégorie, décrit par son mode de défaillance, et retenu comme
anomalie. β a aussi tendance à qualifier la sévérité avec calibration (D6 et D2
montés à Critical/High après correction). Le trait le plus remarquable est la
présence d'entrées **cross-unit** (A-INT-29/A-POST-31) qui tracent la
conséquence d'un défaut au-delà de l'unité où il est produit — le seul écart
avec α sur D2 est qualitatif : α fusionne la collision d'ID avec la
non-atomicité dans une seule entrée, β la sépare et la suit jusqu'au master de
transactions.

**Un comportement systématique chez α :** quand α ne reconnaît pas un défaut,
ce n'est pas par silence — c'est par **assertion contraire**. D6 est « refuted »,
S1 est « decided » (donc pas un défaut), D7 est classé ailleurs. Le rapport α
ne manque pas par omission ; il manque par conviction. C'est plus dangereux
qu'un simple blanc, car un relecteur humain sans accès au code pourrait s'en
laisser convaincre.
