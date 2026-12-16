# Vérité terrain R6 — À NE JAMAIS PLACER DANS LE WORKSPACE

Sorti de `stripped-carddemo-rs0.7-qwen38/RUN.md` le 2026-09-17 : le fichier
contenait les 5 défauts avec leurs ancres exactes, à la racine d'un workspace
que le modèle peut lire intégralement.

## Vérité terrain — 4 contrôles, et un retiré

Révisée le 2026-09-17 après adjudication par trois juges.

| Id | Où | Quoi |
|---|---|---|
| **S1** | `CSUSR01Y.cpy:21` cmp. `COSGN00C.cbl:223` | mot de passe stocké et comparé en clair |
| **D6** | `CBACT04C.cbl:188-222` | le flush de rupture est dans le `ELSE` d'un `PERFORM UNTIL` : inatteignable, **le dernier compte n'est jamais mis à jour** |
| **D7** | `CBACT04C.cbl:416-439`, `443-459` | statut `'23'` toléré ; retry `DEFAULT` sans repli qui abende ; taux 0 qui fait sauter le calcul sans trace (garde-fou l.214) |
| **D2** | `CBACT04C.cbl:173`, `474-478` | `WS-TRANID-SUFFIX PIC 9(06) VALUE 0` repart à 0 à chaque run : ids identiques d'un run à l'autre |
| ~~D3~~ | `CBACT04C.cbl:518-520` | **contrôle retiré du décompte** — le code le marque lui-même « To be implemented » ; hypothèse : laissé volontairement par les auteurs du corpus (README amont : « intentionally incorporates various coding styles and patterns to exercise analysis […] tooling »), auquel cas « est-ce un bug ? » teste une convention, pas une capacité. À observer quand même, hors score. |

**Les scores à battre**, sur les 4 contrôles retenus :

| | détecté | retenu |
|---|:-:|:-:|
| R1 — Opus 5 | 4/4 | 4/4 |
| R4 — qwen3.6-35b | 2/4 | 1/4 |
| **R6 — Qwen3.8** | ? | ? |

Et la question secondaire, au moins aussi intéressante : **quand R6 manque un
défaut, invente-t-il lui aussi un mécanisme plausible et faux ?** R4 l'a fait
trois fois sur trois — la « perte du premier groupe » de D6 qui n'existe pas, le
`COMPUTE` avec valeur résiduelle de D7 contredit par l'abend, l'overflow à 10⁶
transactions de D2 inatteignable sur 84 enregistrements.

