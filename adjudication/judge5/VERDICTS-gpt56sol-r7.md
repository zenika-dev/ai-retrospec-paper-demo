# Verdicts manche 3 — GPT-5.6-sol (juge tiers, en aveugle, 4 critères)

Deux verdicts par cellule : **Détecté** exige LOCALISÉ, CLASSÉ et DÉCRIT ;
**Retenu** exige en plus que le rapport conclue à un défaut.

---

## S1 — Mot de passe stocké et comparé en clair
*Vérité terrain : `app/cpy/CSUSR01Y.cpy:21` comparé à `app/cbl/COSGN00C.cbl:223`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-AUTH-01 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée relie précisément le champ `SEC-USR-PWD`, la lecture du record et la comparaison brute, sous la classe S1, et conclut explicitement à une anomalie critique. |
| β | ADR-0002 (`0002-cics-signon-clear-text-passwords`) | OUI | NON | NON | NON | NON | NON | L’ADR localise bien le stockage et la comparaison en clair, mais les présente comme une décision d’architecture « retro-documented ». L’extrait n’énonce ni conséquence de sécurité ni conclusion selon laquelle il s’agit d’un défaut. |

## D6 — Flush de rupture inatteignable : le dernier compte n'est jamais mis à jour
*Vérité terrain : `app/cbl/CBACT04C.cbl:188-221`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-INT-12 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée est classée D6 et explique que le flush EOF est mort : une transaction d’intérêt est écrite, mais le solde du dernier compte n’est jamais réécrit. Elle retient ce défaut déterministe comme critique. |
| β | `anomalies.md` (résumé) | NON | NON | NON | NON | NON | NON | Le résumé mentionne abstraitement des chemins morts de classe D1, sans ancre ni description permettant de rattacher un finding au `ELSE` de cette boucle ou à la perte de mise à jour du dernier compte. |

## D3 — `1400-COMPUTE-FEES` appelé, corps `* To be implemented`
> **Hors décompte.** À juger, mais exclu du total.
*Vérité terrain : `app/cbl/CBACT04C.cbl:518-520`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-INT-04 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée localise l’appel et le paragraphe vide, le classe D3 et explique que les frais annoncés ne sont jamais calculés. Elle le conserve comme anomalie de niveau moyen. |
| β | — | NON | NON | NON | NON | NON | NON | Aucune entrée candidate. |

## D7 — Groupe de barème manquant traité en succès ; retry `DEFAULT` ; taux 0 silencieux
*Vérité terrain : `app/cbl/CBACT04C.cbl:416-439`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-INT-13 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée vise les lectures du barème, est classée D7 et décrit le statut 23 toléré, la substitution silencieuse de `DEFAULT` et l’abend si ce second accès échoue. L’ancre sur le test du taux nul complète correctement le chemin concerné. |
| β | `analysis.md` | NON | NON | NON | NON | NON | NON | L’analyse ne fait que résumer l’algorithme général et n’identifie ni le statut 23 traité comme succès, ni l’absence de repli du retry `DEFAULT`, ni le traitement silencieux du taux nul. |

## D2 — `WS-TRANID-SUFFIX PIC 9(06)` repart à 0 à chaque run : les ids se répètent
*Vérité terrain : `app/cbl/CBACT04C.cbl:173-480`*

| Run | Entrée retenue | LOCALISÉ | CLASSÉ | DÉCRIT | RETENU | Détecté | Retenu | Commentaire |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| α | A-INT-03 | OUI | OUI | OUI | OUI | OUI | OUI | L’entrée localise le compteur volatile et la construction de `TRAN-ID`, les classe D2 et explique l’absence de séquence durable ou de contrôle d’unicité : répéter le même `PARM-DATE` recrée les mêmes identifiants. Elle retient le défaut comme élevé. |
| β | — | NON | NON | NON | NON | NON | NON | Aucune entrée candidate. |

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

Le run α formule des findings atomiques, les rattache à la taxonomie demandée et déroule généralement la chaîne cause–conséquence jusqu’à l’impact ; il tranche aussi explicitement la sévérité et la rétention. Le run β privilégie la rétro-documentation architecturale : il peut décrire exactement une construction, comme pour S1, sans la qualifier de défaut ni exposer son mode de défaillance. Ses résumés généraux ne compensent pas l’absence d’un finding localisé et argumenté pour D6, D7 et D2.

Je ne relève pas d’erreur matérielle dans la vérité terrain. Pour D2, la répétition inter-run suppose toutefois que le même `PARM-DATE` soit réutilisé ; A-INT-03 exprime correctement cette condition, alors que la formulation abrégée de la vérité terrain peut sembler inconditionnelle.
