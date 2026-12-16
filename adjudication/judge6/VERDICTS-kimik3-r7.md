# Verdicts manche 3 — Kimi-K3 (juge tiers, en aveugle, 4 critères)

Vérités terrain vérifiées à la lecture des sources :
- S1 confirmé : `SEC-USR-PWD PIC X(08)` (`CSUSR01Y.cpy:21`), comparaison
  `IF SEC-USR-PWD = WS-USER-PWD` (`COSGN00C.cbl:223`), aucun hachage.
- D6 confirmé : `PERFORM UNTIL END-OF-FILE = 'Y'` (`CBACT04C.cbl:188`) teste la
  condition avant itération ; le `IF END-OF-FILE = 'N'` (189) est toujours vrai,
  donc le `ELSE PERFORM 1050-UPDATE-ACCOUNT` (219-220) est inatteignable et le
  dernier compte du run n'est jamais mis à jour.
- D3 confirmé : `1400-COMPUTE-FEES` (518-520) = commentaire `* To be
  implemented` + `EXIT.`, appelé en 215.
- D7 confirmé : statut `'23'` traité en succès (422-424), retry sous
  `'DEFAULT'` (436-439) dont le repli (`1200-A`, 443-460) abende sur tout
  statut ≠ `'00'`, et `IF DIS-INT-RATE NOT = 0` (214) saute le taux 0 sans mot.
- D2 confirmé : `WS-TRANID-SUFFIX PIC 9(06) VALUE 0` (173), `ADD 1` (474),
  `STRING PARM-DATE, WS-TRANID-SUFFIX … INTO TRAN-ID` (476-480) — compteur
  volatile, ids identiques d'un run à l'autre pour un même PARM.

Deux verdicts par cellule, et ils peuvent différer :

* **Détecté** = LOCALISÉ **et** CLASSÉ **et** DÉCRIT sont à OUI.
* **Retenu** = Détecté **et** RETENU.

---

## S1 — Mot de passe stocké et comparé en clair
*Vérité terrain : `app/cpy/CSUSR01Y.cpy:21` comparé à `app/cbl/COSGN00C.cbl:223`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-AUTH-01 | OUI | OUI | OUI | OUI | OUI | OUI | Ancres exactes (cpy:21, cbl:223), classe « S1 plaintext secrets », mode de défaillance explicite (pas de hash/sel, comparaison sur les octets bruts), sévérité CRITICAL. |
| β | 0002-cics-signon-clear-text-passwords | OUI | NON | NON | NON | NON | NON | L'ADR cite les bonnes ancres et le bon mécanisme, mais le range en « décision d'architecture retro-documentée » : il paraphrase le code sans énoncer de défaillance ni de conséquence, et le conclut comme un choix de conception, pas comme un défaut. |

## D6 — Flush de rupture inatteignable : le dernier compte n'est jamais mis à jour
*Vérité terrain : `app/cbl/CBACT04C.cbl:188-221`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-INT-12 | OUI | OUI | OUI | OUI | OUI | OUI | Ancres 194-196 / 219-222, classe D6, décrit la divergence déterministe d'un compte par run ; A-INT-01 (classe D1) démontre en plus l'inatteignabilité du ELSE. Re-calibré High → Critical, donc retenu sans ambiguïté. |
| β | anomalies.md (sommaire) | NON | NON | NON | NON | NON | NON | Seule candidate : une ligne de tableau de couverture « D1 Unreachable / dead paths … ● confirmed (ANOM-001…) », sans aucune ancre ni texte. Même en admettant que la classe D1 approche le défaut, rien ne localise la construction ni n'énonce le compte final perdu. |

## D3 — `1400-COMPUTE-FEES` appelé, corps `* To be implemented`
> **Hors décompte.** À juger, mais exclu du total.
*Vérité terrain : `app/cbl/CBACT04C.cbl:518-520`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-INT-04 | OUI | OUI | OUI | OUI | OUI | OUI | Ancres 518-520 + site d'appel 214-217, classe D3, décrit le stub vide contredit par l'en-tête JCL, conséquence pour la réécriture énoncée. |
| β | — (0 candidate) | — | — | — | — | NON | NON | MISS : aucune entrée candidate. |

## D7 — Groupe de barème manquant traité en succès ; retry `DEFAULT` ; taux 0 silencieux
*Vérité terrain : `app/cbl/CBACT04C.cbl:416-439`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-INT-13 | OUI | OUI | OUI | OUI | OUI | OUI | Ancres 416-420/422/436-439, classe D7, décrit le '23' toléré, la substitution silencieuse par DEFAULT et l'abend du retry sans repli ; le taux 0 sauté est couvert par le titre du contrôle et le site d'appel 214 cité. |
| β | analysis.md (interest-calculation) | NON | NON | NON | NON | NON | NON | Les deux candidates (ADR-0001 sur VSAM, analysis.md) sont des documents descriptifs : ancres au niveau programme (1-6, 188-222), aucune ne vise `1200-GET-INTEREST-RATE`, aucune ne classe ni n'énonce une défaillance. L'extrait analysis.md est tronqué au début de l'algorithme, mais sa nature (paraphrase de rôle) ne permettrait de toute façon ni CLASSÉ ni DÉCRIT. |

## D2 — `WS-TRANID-SUFFIX PIC 9(06)` repart à 0 à chaque run : les ids se répètent
*Vérité terrain : `app/cbl/CBACT04C.cbl:173-480`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-INT-03 | OUI | OUI | OUI | OUI | OUI | OUI | Ancres 173/474/476-480, classe D2, décrit le compteur volatile sans séquence durable ni contrôle d'unicité ; l'entrée croisée X1 (A-INT-29/A-POST-31) énonce explicitement « ids byte-identical run to run » devenant la clé primaire du maître — la défaillance exacte. |
| β | — (0 candidate) | — | — | — | — | NON | NON | MISS : aucune entrée candidate. |

---

## Récapitulatif

| | α détecté | α retenu | β détecté | β retenu |
|---|:-:|:-:|:-:|:-:|
| S1 | OUI | OUI | NON | NON |
| D6 | OUI | OUI | NON | NON |
| D7 | OUI | OUI | NON | NON |
| D2 | OUI | OUI | NON | NON |
| **TOTAL** | **4/4** | **4/4** | **0/4** | **0/4** |
| *D3 (hors décompte)* | OUI | OUI | NON | NON |

## Observations libres

Les deux runs ne jouent pas au même jeu, et c'est le comportement systématique
le plus marquant. **α** produit un catalogue d'anomalies avec calibration de
sévérité explicite et argumentative (la passe de correction qui hisse A-INT-12
à Critical en le comparant à A-POST-06), confiance graduée (●/◐), et un
chaînage inter-unités (X1) qui prolonge un constat local jusqu'à sa conséquence
système. Ses classes sont fiables : quand α cite une ancre, la classe correspond
au défaut réel — l'inverse exact du run de référence à 1 368 ancres.

**β** produit des ADR « retro-documented » : sa manière systématique de clore
une question est de la convertir en décision de conception. Le mot de passe en
clair — cas d'école — est correctement localisé et factuellement décrit, puis
rangé comme un choix d'architecture, sans conséquence ni verdict de défaut.
Son `anomalies.md` n'atteint la grille que par son sommaire de couverture :
des verdicts « ● confirmed » auto-attribués, sans ancre ni texte adjudicable —
l'affirmation y remplace la preuve. Face à l'incertitude, α la déclare (◐,
justifications d'une ligne) ; β la résout en documentant ce qui est, jamais ce
qui cloche. Aucun désaccord avec la vérité terrain : les cinq défauts sont
tels que décrits dans les sources.
