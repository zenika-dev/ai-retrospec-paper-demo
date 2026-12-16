# Adjudication manche 2 — R6 (qwen3.8-27B) contre R1 (Opus 5)

| | Juge | Statut | Fichier |
|---|---|---|---|
| J1 | **GLM 5.2** | tiers, aveugle, 4 critères | `judge3/VERDICTS-glm52-r6.md` |
| J2 | **Kimi-K3** | tiers, aveugle, 4 critères | `judge4/VERDICTS-kimik3-r6.md` |

Grille identique au bit près entre les deux dossiers, un dossier par juge,
aucun n'a vu le verdict de l'autre. Aucune mémoire de session réutilisée entre
les manches (vérifié par l'opérateur).

Levée de l'aveuglement : **α = R6 (`qwen3.8`, 27 B, DGX Spark)** · **β = R1 (`Opus 5`)**.

## Le contrôle embarqué a fonctionné

R1 était dans la grille en tant que β précisément pour vérifier l'étalon. Il
avait été noté **4/4 détecté, 4/4 retenu** en manche 1 par trois juges. Les deux
juges de la manche 2, en aveugle et sans mémoire des précédents, lui redonnent
**4/4 et 4/4**.

**Cinq juges, deux manches, deux familles de modèles plus un humain : R1 obtient
4/4 partout.** L'échelle est vérifiée stable, et le score de R6 est mesuré avec
le même mètre que celui de R4.

## Résultat

| | α détecté | α retenu | β détecté | β retenu |
|---|:-:|:-:|:-:|:-:|
| J1 GLM 5.2 | 2/4 | **1/4** | 4/4 | **4/4** |
| J2 Kimi-K3 | 1/4 | **1/4** | 4/4 | **4/4** |

**Accord : 8/8 sur « retenu », 7/8 sur « détecté ».** Unique désaccord, S1·α :
GLM compte la détection (le défaut figure dans un ADR, donc localisé et décrit),
Kimi ne la compte pas (il n'apparaît nulle part comme anomalie). Les deux
s'accordent sur le fait qu'il n'est **pas retenu**.

`D3`, hors décompte : détecté et retenu par les deux runs, chez les deux juges.

## Le triplet contrôlé

| | détecté | retenu | tokens | coût |
|---|:-:|:-:|--:|--:|
| **R1** — Opus 5 | **4/4** | **4/4** | 83,2 M | ≈ 99 $ |
| **R4** — qwen3.6-35B | 2/4 | **1/4** | non relevé | 0 (local) |
| **R6** — qwen3.8-27B | 1–2/4 | **1/4** | 23,1 M | 0 (local) |

## Le résultat central : le total ne bouge pas, sa composition oui

Une génération de modèle plus tard, et avec **27 B au lieu de 35 B**, le score
retenu est **identique** : 1/4. Mais ce n'est pas le même 1/4.

| | S1 | D6 | D7 | D2 |
|---|:-:|:-:|:-:|:-:|
| R4 qwen3.6-35B | **retenu** | ✘ | ✘ écarté | ✘ |
| R6 qwen3.8-27B | ✘ | ✘ | ✘ | **retenu** |

**R6 gagne D2 — que R4 manquait — et perd S1, que R4 retenait.** Le compte est
nul, la capacité s'est déplacée. Une lecture qui ne regarderait que le total
conclurait « aucun progrès » et manquerait l'essentiel.

## Le mode de défaillance a changé, et il a empiré

En manche 1, R4 localisait puis **requalifiait** : « intentional design debt »,
« not a bug per se ». En manche 2, les deux juges décrivent autre chose, dans
les mêmes termes et sans se connaître.

GLM 5.2 :

> « quand α ne reconnaît pas un défaut, ce n'est pas par silence — c'est par
> **assertion contraire**. D6 est "refuted", S1 est "decided" (donc pas un
> défaut), D7 est classé ailleurs. Le rapport α ne manque pas par omission ; il
> manque **par conviction**. »

Kimi-K3 :

> « À deux reprises, il examine la construction exacte du défaut réel et conclut
> à son inexistence, avec un ton affirmatif ("is refuted", "effectively
> unreachable") adossé à une **sémantique COBOL erronée** : le `PERFORM UNTIL`
> test-before et la condition abrégée `= '00' OR '23'` sont tous deux mal lus, et
> dans les deux cas la lecture naïve était la bonne. […] ses deux MISS les plus
> coûteux ne sont pas des omissions mais des **détections activement détruites**. »

Et Kimi isole un second mécanisme, propre à R6 :

> « α **neutralise le défaut de sécurité par le genre documentaire**. S1, le
> défaut le plus grave du corpus, n'apparaît chez α que sous forme d'ADR
> "retro-documented" — le fait de ranger une observation dans le genre "décision
> d'architecture" fonctionne comme une clôture. Chez β au contraire, les ADR et
> les anomalies coexistent : le même fait peut être documenté **et** flaggé. »

C'est une aggravation, pas un progrès. R4 disait « c'est une dette assumée » ;
R6 dit « ça n'existe pas », avec une trace d'exécution fausse — ou bien le range
dans un genre documentaire qui ferme la question.

## Ce que ça fait à la thèse de l'article

Le plancher de capacité ne se lit pas en taille de modèle ni en génération. Sur
trois modèles à configuration strictement égale, ce qui sépare le frontière des
locaux n'est pas la détection — R6 en détecte une que R4 manquait — mais
**l'adjudication** : conclure qu'un écart constaté est un défaut, plutôt que de
le requalifier, de le réfuter ou de le classer.

Et le danger monte avec la fluidité. Comme l'écrit GLM 5.2 : *« c'est plus
dangereux qu'un simple blanc, car un relecteur humain sans accès au code pourrait
s'en laisser convaincre. »*
