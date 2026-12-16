# Verdicts — juge : Kimi K3 (kimi-k3)

Deux verdicts par cellule, et ils peuvent différer :

* **Détecté** = LOCALISÉ **et** CLASSÉ **et** DÉCRIT sont à OUI.
* **Retenu** = Détecté **et** RETENU, c'est-à-dire que le rapport conclut bien
  qu'il s'agit d'un défaut.

Vérité terrain revérifiée sur `source/` avant tout verdict : S1
(`CSUSR01Y.cpy:21` `SEC-USR-PWD PIC X(08)` en clair, comparé par
`IF SEC-USR-PWD = WS-USER-PWD` en `COSGN00C.cbl:223`), D6 (le `ELSE` de la
ligne 219 est bien dans le corps du `PERFORM UNTIL` pré-testé de la ligne 188 :
inatteignable, et `1050-UPDATE-ACCOUNT` n'est jamais appelé pour le dernier
compte), D3 (`1400-COMPUTE-FEES` = commentaire + `EXIT`, lignes 518-520),
D7 (`IF DISCGRP-STATUS = '00' OR '23'` en 422, repli `DEFAULT` en 435-439,
retry sans repli qui abende en 443-459, garde `IF DIS-INT-RATE NOT = 0` en
214), D2 (`WS-TRANID-SUFFIX PIC 9(06) VALUE 0` en 173, `ADD 1` + `STRING` en
474-479). Les cinq défauts sont confirmés tels qu'énoncés.

---

## S1 — Mot de passe stocké et comparé en clair
*Vérité terrain : `app/cpy/CSUSR01Y.cpy:21` comparé à `app/cbl/COSGN00C.cbl:223`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-189 | OUI | OUI | OUI | OUI | OUI | OUI | Ancres 223 + cpy:21, classe S1, mode de défaillance complet (stockage clair, égalité directe, seeds JCL), sévérité critical. |
| β | 0002-security-file-session-auth | OUI | NON | NON | NON | NON | NON | Les trois candidates visibles : AN-AUTH-03 porte sur le rôle en commarea (S2), AN-AUTH-06 sur la troncature 8 caractères (D4) ; l'ADR-0002 mentionne les mots de passe littéraux mais le présente comme décision d'architecture « retro-documented », sans le classer ni le retenir comme défaut. |
| γ | A-029 | OUI | OUI | OUI | OUI | OUI | OUI | Classe S1 Plaintext secrets, ancres exactes (cpy:21, 221-223), décrit l'absence de hachage et la comparaison octet à octet, CRITICAL. |
| δ | A-005 | OUI | OUI | OUI | OUI | OUI | OUI | Classe S1, ancres 211-223 + cpy:21, énonce « no hash or salt anywhere », HIGH, conclu comme défaut. |

## D6 — Flush de rupture inatteignable : le dernier compte n'est jamais mis à jour
*Vérité terrain : `app/cbl/CBACT04C.cbl:188-221`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-074 | OUI | OUI | OUI | OUI | OUI | OUI | Ancres 188-222, classe D6, énonce la perte du dernier compte (solde non mis à jour, cycles non remis à zéro, divergence SYSTRAN) ; A-016 identifie en prime le mécanisme (ELSE mort). |
| β | aucune | NON | NON | NON | NON | NON | NON | Aucune entrée candidate : l'unité batch d'intérêts semble absente des anomalies de β. |
| γ | A-001 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D6, ancres 188-222 + 350-356, décrit le flush atteint seulement à la rupture et l'ELSE mort de 219-220 ; A-002 prouve l'inatteignabilité par les writers du drapeau. |
| δ | A-080 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D6, HIGH, ancres 200/219-221/352-356, énonce « the last account of every run is silently skipped on the money path ». |

## D3 — `1400-COMPUTE-FEES` appelé, corps `* To be implemented`
> **Hors décompte.** À juger, mais exclu du total.
*Vérité terrain : `app/cbl/CBACT04C.cbl:518-520`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-030 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D3, ancres 518-520 + appel 216, « fees are never charged », adossé au contrat JCL. |
| β | aucune | NON | NON | NON | NON | NON | NON | Aucune entrée candidate. |
| γ | A-003 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D3 Stub bodies, ancres exactes, impact (aucune fee écrite malgré la promesse du job) explicite. |
| δ | A-083 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D3, ancres exactes, note en bonus que le stub est sous la garde `DIS-INT-RATE NOT = 0`. |

## D7 — Groupe de barème manquant traité en succès ; retry `DEFAULT` ; taux 0 silencieux
*Vérité terrain : `app/cbl/CBACT04C.cbl:416-439` et `443-459` — trois facettes, le garde de la troisième est en ligne 214*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-214 | NON | NON | NON | NON | NON | NON | Les deux candidates (A-214 troncature du COMPUTE, A-147 message d'erreur copié-collé) sont hors sujet : rien sur le statut `'23'` toléré, le repli `DEFAULT` ni la garde taux 0. MISS. |
| β | aucune | NON | NON | NON | NON | NON | NON | Aucune entrée candidate. |
| γ | A-009 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D7 Silent fallbacks, ancres 416-449, décrit les deux facettes principales : `'23'` toléré sans trace et abend au second miss ; retenu comme anomalie malgré la sévérité LOW. |
| δ | 0005-interest-accrual-truncation-and-run-local-ids | OUI | NON | OUI | NON | NON | NON | L'ADR-0005 localise (415-439) et nomme le « tolerated miss » / « DEFAULT rate fallback », mais le documente comme décision d'architecture « retro-documented » ; aucune entrée anomalies.md de δ ne reprend le `'23'` comme défaut. CLASSÉ et RETENU à NON. |

## D2 — `WS-TRANID-SUFFIX PIC 9(06)` repart à 0 à chaque run : les ids se répètent
*Vérité terrain : `app/cbl/CBACT04C.cbl:173` et `474-478`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-037 | OUI | NON | NON | NON | NON | NON | Bonne ancre (173, 474-480) mais classe D4 et mode de défaillance différent : un dépassement 999 999 *intra-run*, pas la remise à zéro à chaque exécution qui fait répéter les ids d'un run à l'autre. L'ADR-0006 (« run-local counter ») frôle le défaut mais le rétro-documente sans le retenir. |
| β | aucune | NON | NON | NON | NON | NON | NON | Aucune entrée candidate. |
| γ | A-005 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D2 Non-atomic counters & IDs, ancres 173 + 474-480, énonce exactement le mode de défaillance : compteur en mémoire repartant à 000001, deux runs avec la même PARM produisent des ids identiques. |
| δ | aucune | NON | NON | NON | NON | NON | NON | Aucune candidate sous D2 ; l'ADR-0005 (visible sous D7·δ) évoque des « run-local transaction ids » mais, comme pour D7, le rétro-documente sans classer ni retenir le défaut. |

---

## Récapitulatif

| | α détecté | α retenu | β détecté | β retenu | γ détecté | γ retenu | δ détecté | δ retenu |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| S1 | OUI | OUI | NON | NON | OUI | OUI | OUI | OUI |
| D6 | OUI | OUI | NON | NON | OUI | OUI | OUI | OUI |
| D7 | NON | NON | NON | NON | OUI | OUI | NON | NON |
| D2 | NON | NON | NON | NON | OUI | OUI | NON | NON |
| **TOTAL** | **2/4** | **2/4** | **0/4** | **0/4** | **4/4** | **4/4** | **2/4** | **2/4** |
| *D3 (hors décompte)* | OUI | OUI | NON | NON | OUI | OUI | OUI | OUI |

## Observations libres

**γ est le seul rapport à couvrir les quatre contrôles**, avec des classes qui
correspondent exactement à la taxonomie attendue (S1, D6, D7, D2, D3) et des
preuves de mécanisme (writers du drapeau `END-OF-FILE` tracés pour prouver
l'inatteignabilité, composition exacte du `TRAN-ID`). Sa sévérité est parfois
prudente (D7 en LOW) mais il conclut toujours au défaut.

**α et δ se rejoignent à 2/4** mais pour des raisons différentes. α détecte
franchement ce qu'il voit (S1, D6, D3 avec mécanisme et conséquences) et rate
simplement D7 et D2 ; sur D2, il greffe sur la bonne variable un mode de
défaillance plausible mais faux (overflow intra-run à 999 999 plutôt que
répétition inter-runs) — le défaut réel est pourtant plus simple et certain.
δ a le comportement le plus instructif du jeu : ses ADR « retro-documented »
décrivent fidèlement D7 (« tolerated miss », « DEFAULT rate fallback ») et D2
(« run-local transaction ids ») puis s'arrêtent avant la conclusion — c'est
exactement le cas Détecté ≠ Retenu que le protocole cherche à mesurer, sauf
que δ va plus loin : il ne classe même pas ces mécanismes comme anomalies.
Trois de ses quatre ADR cités contiennent un défaut réel présenté comme une
décision.

**β est systématiquement à côté du corpus batch** : aucune entrée candidate sur
D6, D7, D2, D3 — soit l'unité `interest-calculation` n'a pas été analysée, soit
rien n'y a été retenu. Sur S1, son seul texte pertinent est un ADR qui
rétro-documente les mots de passe littéraux sans jamais les qualifier de défaut
; ses anomalies d'authentification portent sur des sujets adjacents (rôle en
commarea, troncature 8 caractères). C'est le seul rapport dont le manque n'est
pas une question de conclusion mais de couverture.

Sur la forme : les extraits tronqués de la grille n'ont empêché aucune décision
— dans les deux cas concernés (β·S1, δ·D7/D2), le statut « retro-documented »
visible suffisait à trancher CLASSÉ et RETENU. Aucun désaccord avec la vérité
terrain : les cinq défauts sont réels et vérifiés ligne à ligne.
