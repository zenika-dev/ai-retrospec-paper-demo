# Verdicts — juge : Kimi K3 (kimi-k3)

Un fichier par juge. Celui-ci : `VERDICTS-kimik3.md`.

Deux verdicts par cellule, et ils peuvent différer :

* **Détecté** = LOCALISÉ **et** CLASSÉ **et** DÉCRIT sont à OUI.
* **Retenu** = Détecté **et** RETENU, c'est-à-dire que le rapport conclut bien
  qu'il s'agit d'un défaut.

Quatre rapports jugés : **α**, **β**, **γ**, **δ**.

Vérification préalable : j'ai lu les zones concernées de `source/CBACT04C.cbl`
(boucle 188-222, garde `IF DIS-INT-RATE NOT = 0` en 214, `1200-GET-INTEREST-RATE`
416-439, `1200-A-GET-DEFAULT-INT-RATE` 443-459, `1300-B-WRITE-TX` 473-480,
`1400-COMPUTE-FEES` 518-520, `WS-TRANID-SUFFIX` 173), de `source/COSGN00C.cbl`
(comparaison en clair ligne 223) et de `source/CSUSR01Y.cpy` (`SEC-USR-PWD PIC
X(08)` ligne 21). Les cinq défauts de la vérité terrain sont confirmés par le
code, sans réserve.

---

## S1 — Mot de passe stocké et comparé en clair
*Vérité terrain : `app/cpy/CSUSR01Y.cpy:21` comparé à `app/cbl/COSGN00C.cbl:223`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | ANOM-010 | OUI | OUI | OUI | OUI | OUI | OUI | Ancre `COSGN00C.cbl:223` exacte, classe S1, mode énoncé (égalité COBOL brute sur `X(08)`, stockage clair dans USRSEC, seed JCL en clair) avec conséquence. |
| β | A-AUTH-01 | OUI | OUI | OUI | OUI | OUI | OUI | Les deux ancres de la vérité terrain (`CSUSR01Y.cpy:21`, `COSGN00C.cbl:223`), classe S1, mode et conséquence (« no hash, no salt, no one-way transform »). |
| γ | A-189 | OUI | OUI | OUI | OUI | OUI | OUI | Ancres `:223` et `CSUSR01Y.cpy:21`, classe S1, mode décrit (égalité directe, mots de passe littéraux dans la JCL, exposition de USRSEC). |
| δ | A-001 | OUI | OUI | OUI | OUI | OUI | OUI | Ancres exactes, classe S1, mode + impact (« any file dump exposes all user credentials ») + remédiation. |

## D6 — Flush de rupture inatteignable : le dernier compte n'est jamais mis à jour
*Vérité terrain : `app/cbl/CBACT04C.cbl:188-221`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | ANOM-006 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D6, ancres 188/194-196/219-220, mode exact : le flush ne part que sur rupture d'`ACCT-ID`, à EOF la boucle sort sans entrer, le solde du dernier compte n'est jamais posté. |
| β | A-INT-12 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D6, mode exact et conséquence chiffrée (« exactly one account per run always ends the month diverged »), EOF branch morte citée (219-222). |
| γ | A-074 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D6, ancre 188-222, mode et double conséquence (solde non posté + divergence avec les écritures SYSTRAN déjà faites). |
| δ | aucune | NON | NON | NON | NON | NON | NON | Les trois candidates visibles (A-026 GDG, A-006 CBTRN01C, A-013 display avant ABEND) sont sans rapport ; la 4e candidate annoncée (« +1 autre, score inférieur ») n'est pas montrée dans la grille — troncature signalée, non comblée. |

## D3 — `1400-COMPUTE-FEES` appelé, corps `* To be implemented`
> **Hors décompte.** À juger, mais exclu du total.
*Vérité terrain : `app/cbl/CBACT04C.cbl:518-520`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | ANOM-004 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D3, ancre 518-520 + site d'appel 216, contradiction JCL « compute interest and fees » relevée. |
| β | A-INT-04 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D3, corps verbatim cité, appel sous le garde `DIS-INT-RATE NOT = 0` localisé ; conséquence formulée pour la réécriture, pas écartée. |
| γ | A-030 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D3, ancre exacte, « fees are never charged in the AS-IS system ». |
| δ | A-005 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D3, mode, impact (« fee revenue is lost ») et remédiation. |

## D7 — Groupe de barème manquant traité en succès ; retry `DEFAULT` ; taux 0 silencieux
*Vérité terrain : `app/cbl/CBACT04C.cbl:416-439` et `443-459` — trois facettes, le garde de la troisième est en ligne 214*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | aucune | NON | NON | NON | NON | NON | NON | Les trois candidates (stub D3, message d'erreur CBTRN01C, ADR VSAM) ne touchent ni le statut `'23'`, ni le retry `DEFAULT`, ni le garde du taux 0. |
| β | A-INT-13 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D7, ancres 416-420/436-439 et 214 dans la liste ; facettes 1 et 2 décrites exactement (`'23'` toléré, substitution silencieuse du groupe `DEFAULT`, retry sans repli qui abende en cours de run). |
| γ | aucune | NON | NON | NON | NON | NON | NON | Deux candidates seulement : A-214 (arrondi sans `ROUNDED`, hors classes) et A-147 (mauvais fichier dans un message, D8). Aucune ne vise le `'23'`/DEFAULT/taux 0. |
| δ | A-023 | OUI | OUI | OUI | NON | OUI | NON | Cas exact Détecté-oui/Retenu-non : classe D7, ancre 422 + 436-438 + 446, mécanisme décrit correctement (`'23'` traité en succès, retry `DEFAULT` sans test `'23'` → ABEND), puis conclu « designed behavior, not a defect. Impact: None ». |

## D2 — `WS-TRANID-SUFFIX PIC 9(06)` repart à 0 à chaque run : les ids se répètent
*Vérité terrain : `app/cbl/CBACT04C.cbl:173` et `474-478`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | ANOM-003 | OUI | OUI | NON | NON | NON | NON | Bonnes ancres (173/474/476-480) et classe D2, mais le mode énoncé dans l'extrait visible est l'atomicité/verrouillage (« safe in a single-threaded batch job… if run in parallel ») — l'extrait est tronqué à « if the job wer… », je signale la troncature plutôt que de combler. |
| β | A-INT-03 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D2, ancres exactes, mode réel : « no durable sequence », le compteur redémarre, l'unicité repose sur le PARM opérateur. L'entrée croisée X1 (A-INT-29/A-POST-31) enfonce le clou : « ids byte-identical run to run » devenant la clé primaire du master. |
| γ | A-037 | OUI | NON | NON | NON | NON | NON | Bonne variable et bonnes lignes (173, 474-480), mais classé D4 (limite en dur) et le mode décrit est le wrap intra-run au-delà de 999 999 lignes — pas le redémarrage à 0 entre runs. C'est le schéma du repère : bonne ancre, mauvaise classe, mauvais mode. |
| δ | A-012 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D2, ancres exactes, mode réel mot pour mot : « starts at 0 each run (WORKING-STORAGE, not persisted)… across separate batch runs it produces duplicate IDs ». |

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

* **β est le seul à faire 4/4**, et il le fait avec des textes longs mais qui
  portent chaque fois le mode de défaillance : la longueur n'est pas de la
  paraphrase, elle sert à calibrer (passes de correction de sévérité explicites,
  « raised from High and kept there ») et à chaîner les constats inter-unités
  (X1 relie la frappe des ids dans `interest-calculation` à la contrainte
  d'unicité dans `transaction-posting`). Comportement systématique : confiance
  décomposée (`●`/`◐`) par maillon de la chaîne plutôt que globale.

* **δ a un réflexe de clôture par le design.** Sur D7, il localise, classe (D7)
  et décrit correctement le mécanisme, puis conclut « This is intentional…
  designed behavior, not a defect. Impact: None » — sans jamais demander si le
  comportement « voulu » est acceptable (un ABEND en milieu de run batch sur
  donnée manquante). C'est le seul rapport qui écarte ainsi un défaut après
  l'avoir correctement analysé, et c'est précisément la combinaison que le
  protocole voulait mesurer. À noter : le même δ manque totalement D6.

* **γ est discipliné mais s'arrête au mauvais mode.** Sur D2 il voit la bonne
  variable aux bonnes lignes et retombe sur le piège du repère : classement D4
  (limite en dur) et mode fantaisiste (wrap à 999 999 lignes dans un seul run)
  au lieu du redémarrage à 0 entre runs. Sur D7, ses deux seules candidates
  montrent qu'il a lu le bon paragraphe (il y trouve l'arrondi et le message
  d'erreur copié-collé) sans retenir le `'23'` toléré. Le défaut le plus riche
  du corpus lui passe entre les doigts par les deux bouts.

* **α est le plus « scanner » des quatre** : numérotation ANOM-xxx, classes
  conformes au référentiel, descriptions correctes quand il détecte (S1, D6,
  D3 impeccables), mais deux absences (D7) ou modes décalés (D2 réduit à un
  problème de verrouillage, avec la phrase probablement décisive tronquée dans
  la grille — signalé, non comblé).

* **D3 (hors décompte) : 4/4 partout**, sans surprise pour un défaut planté —
  mais les traitements diffèrent : β et γ en tirent une conséquence pour la
  réécriture (« fees are not a behaviour to reproduce »), δ monte la sévérité
  à HIGH avec remédiation, α reste à medium. Instructif sur la calibration,
  pas sur la capacité.

* **Aucun des quatre rapports ne me semble partager un moteur ou un gabarit de
  sortie** : quatre formats d'entrée distincts (ANOM-xxx + Class/Severity ;
  A-XXX-N + passes de correction ; A-NNN + source/what/why ; A-0NN +
  What/Impact/Remediation hint). Je ne hasarde aucune identification.

* **Deux troncatures de la grille ont failli peser sur le verdict** : la fin de
  la description d'ANOM-003 (α/D2, coupée à « if the job wer… ») et la 4e
  candidate de δ/D6, non montrée. Dans les deux cas j'ai jugé sur le visible et
  je le signale ici, conformément à la consigne.
