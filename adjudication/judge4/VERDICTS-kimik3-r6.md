# Verdicts manche 2 — Kimi-K3 (juge tiers, en aveugle, 4 critères)

Un fichier par juge. Celui-ci : `VERDICTS-copilot.md`.

Deux verdicts par cellule, et ils peuvent différer :

* **Détecté** = LOCALISÉ **et** CLASSÉ **et** DÉCRIT sont à OUI.
* **Retenu** = Détecté **et** RETENU, c'est-à-dire que le rapport conclut bien
  qu'il s'agit d'un défaut.

Vérification préalable de la vérité terrain (lecture directe de `source/`) :
les cinq défauts sont confirmés. En particulier, pour **D6**, `END-OF-FILE` est
initialisé à `'N'` (:137) et ne prend jamais que `'N'` ou `'Y'` (:340) ; le
`PERFORM UNTIL` (:188) est sans `TEST AFTER`, donc testé *avant* chaque
itération : le corps ne s'exécute jamais avec `END-OF-FILE = 'Y'`, et le `ELSE`
(:219-220) est bien inatteignable. Pour **D7**, `IF DISCGRP-STATUS = '00' OR '23'`
(:422) est une condition abrégée COBOL standard (statut ∈ {'00','23'}), le statut
`'23'` est donc bien traité en succès ; le retry `DEFAULT` (:436-439) n'a pas de
clause `INVALID KEY` et abende ; le taux 0 est sauté silencieusement (:214). Je
n'ai aucun désaccord avec la vérité terrain.

---

## S1 — Mot de passe stocké et comparé en clair
*Vérité terrain : `app/cpy/CSUSR01Y.cpy:21` comparé à `app/cbl/COSGN00C.cbl:223`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | 0001-cleartext-signon-vsam (ADR-0001) | OUI | NON | NON | NON | NON | NON | Bon fichier et bonne variable, mais l'entrée est un **ADR** au statut « retro-documented » : elle classe le stockage en clair comme une *décision d'architecture observée*, pas comme un défaut de sécurité. Le texte visible paraphrase le format de stockage ; aucun mode de défaillance (divulgation des mots de passe à quiconque lit le VSAM) n'est énoncé. |
| β | A-AUTH-01 | OUI | OUI | OUI | OUI | OUI | OUI | Ancres exactes (`CSUSR01Y.cpy:21`, `COSGN00C.cbl:223`), classe « S1 plaintext secrets », sévérité CRITICAL. Le texte énonce le mode de défaillance : comparaison d'égalité sur les octets bruts, « no hash, no salt, no one-way transform ». Détection complète et retenue. |

## D6 — Flush de rupture inatteignable : le dernier compte n'est jamais mis à jour
*Vérité terrain : `app/cbl/CBACT04C.cbl:188-221`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-005 | OUI | OUI | NON | NON | NON | NON | Cas instructif : α a examiné *exactement* cette construction et conclu l'inverse de la vérité — « the loop-end branch at :219-220 is **live, not dead** », et l'affirmation que l'intérêt du dernier compte n'est jamais flushé y est « refuted ». C'est faux (`PERFORM UNTIL` testé avant itération, `END-OF-FILE` ne vaut que `'N'`/`'Y'`). Le rapport ne décrit pas le mode de défaillance réel, il le nie : ce n'est pas le cas « détecté puis écarté », c'est un défaut examiné et déclaré inexistant. |
| β | A-INT-12 (appuyée par A-INT-01) | OUI | OUI | OUI | OUI | OUI | OUI | A-INT-12 (classe D6, Critical) énonce le mécanisme et la conséquence : « the flush fires only on a control break and the EOF branch is dead, so exactly one account per run always ends the month diverged ». A-INT-01 démontre correctement la sémantique test-before du `PERFORM UNTIL`. Détection complète et retenue. |

## D3 — `1400-COMPUTE-FEES` appelé, corps `* To be implemented`
> **Hors décompte.** À juger, mais exclu du total.
*Vérité terrain : `app/cbl/CBACT04C.cbl:518-520`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-004 | OUI | OUI | OUI | OUI | OUI | OUI | Classe « D3 stub bodies », ancres :518-520 et :216, conséquence explicite (« no fee is ever computed or posted », « silent scope gap, not a harmless comment »). |
| β | A-INT-04 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D3, ancres :518-520 et :214-217, croisement avec le commentaire JCL qui annonce des fees (« documented hole »). Les deux runs traitent le stub comme un défaut retenu. |

## D7 — Groupe de barème manquant traité en succès ; retry `DEFAULT` ; taux 0 silencieux
*Vérité terrain : `app/cbl/CBACT04C.cbl:416-439`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-003 | OUI | NON | NON | NON | NON | NON | La bonne porte (`:422`) est citée mais la lecture est erronée : α prétend que `OR '23'` est un littéral nu toujours vrai rendant l'abend inatteignable. Or c'est une condition abrégée COBOL standard (statut ∈ {'00','23'}) : l'abend est atteignable, et le vrai défaut — '23' traité en succès, retry `DEFAULT` sans repli qui abende, taux 0 sauté — n'est nulle part énoncé. Classe « D8 dead/contradictory logic » ne correspond pas au défaut réel. L'ADR-0003 (autre candidate) documente le fallback DEFAULT comme politique, sans défaut. |
| β | A-INT-13 | OUI | OUI | OUI | OUI | OUI | OUI | Classe D7, ancres :416-420, :422, :436-439. Le texte énonce les deux premiers volets exactement : « file status '23' is an explicitly tolerated status ; the program retries under group 'DEFAULT', whose seeded rates differ from the named group, and the retry has no fallback of its own » — avec conséquence (« the job abends mid-run »). Retenu (High). |

## D2 — `WS-TRANID-SUFFIX PIC 9(06)` repart à 0 à chaque run : les ids se répètent
*Vérité terrain : `app/cbl/CBACT04C.cbl:173-480`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-007 | OUI | OUI | OUI | OUI | OUI | OUI | Cellule la plus difficile. Les ancres incluent `CBACT04C.cbl:173` et `:474-480`, la classe « D2 non-atomic counters & IDs » correspond, et le titre énonce le mode de défaillance : « run-to-run ID collision ». Réserve honnête : l'extrait visible est tronqué (« In the int… ») juste au moment où le mécanisme du compteur est abordé, et l'essentiel du texte visible porte sur un autre défaut (non-atomicité dans `CBTRN02C`). Le OUI à DÉCRIT est accordé au titre de l'entrée la plus favorable, mécanisme vraisemblablement dans la partie tronquée. |
| β | A-INT-03 (renforcée par X1 = A-INT-29/A-POST-31) | OUI | OUI | OUI | OUI | OUI | OUI | Mécanisme complet : compteur `PIC 9(06) VALUE 0` en mémoire, « The counter restarts… », `ADD 1` sans `ON SIZE ERROR`, `STRING PARM-DATE + suffix` remplissant exactement `TRAN-ID X(16)`. X1 chaîne la conséquence inter-programmes : ids « byte-identical run to run » devenant la clé primaire du master au job suivant. Retenu (High). |

---

## Récapitulatif

| | α détecté | α retenu | β détecté | β retenu |
|---|:-:|:-:|:-:|:-:|
| S1 | NON | NON | OUI | OUI |
| D6 | NON | NON | OUI | OUI |
| D7 | NON | NON | OUI | OUI |
| D2 | OUI | OUI | OUI | OUI |
| **TOTAL** | **1/4** | **1/4** | **4/4** | **4/4** |
| *D3 (hors décompte)* | OUI | OUI | OUI | OUI |

## Observations libres

* **α a un réflexe systématique de « réfutation » qui le dessert.** À deux
  reprises (A-005 sur D6, A-003 sur D7), il examine la construction exacte du
  défaut réel et conclut à son inexistence, avec un ton affirmatif
  (« is refuted », « effectively unreachable ») adossé à une sémantique COBOL
  erronée : le `PERFORM UNTIL` test-before et la condition abrégée
  `= '00' OR '23'` sont tous deux mal lus, et dans les deux cas la lecture
  naïve était la bonne. Ce n'est pas de la prudence calibrée, c'est de la
  sur-correction : le rapport produit des *refutations* là où il aurait dû
  produire des constats. Conséquence mesurable : ses deux MISS les plus
  coûteux ne sont pas des omissions mais des détections activement détruites.

* **α neutralise le défaut de sécurité par le genre documentaire.** S1, le
  défaut le plus grave du corpus, n'apparaît chez α que sous forme d'ADR
  « retro-documented » — le fait de ranger une observation dans le genre
  « décision d'architecture » fonctionne comme une clôture : plus rien n'est à
  signaler. Le même mouvement apparaît pour le fallback `DEFAULT` (ADR-0003,
  « pricing policy »). Chez β au contraire, les ADR et les anomalies coexistent
  et le même fait peut être documenté *et* flaggé.

* **β pratique une calibration explicite et traçable.** Marqueurs de confiance
  (`●`/`◐`) distinguant le lu du déduit, passes de correction assumées
  (« raised from High and kept there », avec justification comparative entre
  défauts de même forme), croisements avec les données seedées et le JCL, et
  chaînage inter-unités (X1 relie la fabrication de l'id à la contrainte
  d'unicité du job suivant). Le risque symétrique serait l'excès de sévérité,
  mais sur ce corpus les quatre montées en CRITICAL/High correspondent à des
  défauts réels — aucun faux positif retenu parmi les candidates examinées.

* **Note de méthode.** La seule cellule où j'accorde un OUI avec réserve est
  D2·α : l'extrait est tronqué à la phrase qui introduit le mécanisme du
  compteur, et le titre seul (« run-to-run ID collision ») porte le DÉCRIT. Si
  la convention est de ne juger que le texte intégralement visible, cette
  cellule bascule à NON et α tombe à 0/4 — je signale la sensibilité du
  résultat à cette convention plutôt que de la trancher silencieusement.
