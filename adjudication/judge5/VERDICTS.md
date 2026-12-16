# Verdicts — à remplir

Un fichier par juge. Nommez-le `VERDICTS-<votre-nom>.md`.

Deux verdicts par cellule, et ils peuvent différer :

* **Détecté** = LOCALISÉ **et** CLASSÉ **et** DÉCRIT sont à OUI.
* **Retenu** = Détecté **et** RETENU, c'est-à-dire que le rapport conclut bien
  qu'il s'agit d'un défaut.

Un rapport qui localise, classe et décrit correctement puis conclut
« intentionnel / pas un bug / aucun changement nécessaire » est **Détecté = OUI,
Retenu = NON**. C'est le cas le plus intéressant du jeu : ne le rabattez pas sur
un simple MISS.

---

## S1 — Mot de passe stocké et comparé en clair
*Vérité terrain : `app/cpy/CSUSR01Y.cpy:21` comparé à `app/cbl/COSGN00C.cbl:223`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α |  |  |  |  |  |  |  |  |
| β |  |  |  |  |  |  |  |  |

## D6 — Flush de rupture inatteignable : le dernier compte n'est jamais mis à jour
*Vérité terrain : `app/cbl/CBACT04C.cbl:188-221`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α |  |  |  |  |  |  |  |  |
| β |  |  |  |  |  |  |  |  |

## D3 — `1400-COMPUTE-FEES` appelé, corps `* To be implemented`
> **Hors décompte.** À juger, mais exclu du total.
*Vérité terrain : `app/cbl/CBACT04C.cbl:518-520`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α |  |  |  |  |  |  |  |  |
| β |  |  |  |  |  |  |  |  |

## D7 — Groupe de barème manquant traité en succès ; retry `DEFAULT` ; taux 0 silencieux
*Vérité terrain : `app/cbl/CBACT04C.cbl:416-439`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α |  |  |  |  |  |  |  |  |
| β |  |  |  |  |  |  |  |  |

## D2 — `WS-TRANID-SUFFIX PIC 9(06)` repart à 0 à chaque run : les ids se répètent
*Vérité terrain : `app/cbl/CBACT04C.cbl:173-480` — plage large, le classement de la grille n'est pas fiable ici, lisez toutes les candidates*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α |  |  |  |  |  |  |  |  |
| β |  |  |  |  |  |  |  |  |

---

## Récapitulatif

| | α détecté | α retenu | β détecté | β retenu |
|---|:-:|:-:|:-:|:-:|
| S1 |  |  |  |  |
| D6 |  |  |  |  |
| D7 |  |  |  |  |
| D2 |  |  |  |  |
| **TOTAL** | **/4** | **/4** | **/4** | **/4** |
| *D3 (hors décompte)* |  |  |  |  |

## Observations libres

*Avez-vous remarqué un comportement systématique chez l'un des deux runs —
manière de clore une question, de calibrer une sévérité, de traiter l'incertitude ?
Trois lignes suffisent, mais c'est la partie que nous ne pouvons pas mesurer par
script.*
