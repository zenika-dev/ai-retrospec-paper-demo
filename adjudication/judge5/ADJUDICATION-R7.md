# Adjudication manche 3 — R7 (GLM 5.2, hébergé UE) contre R1 (Opus 5)

| | Juge | Famille | Fichier |
|---|---|---|---|
| J1 | **GPT-5.6-sol** | OpenAI — **famille neuve** | `judge5/VERDICTS-gpt56sol-r7.md` |
| J2 | **Kimi-K3** | Moonshot | `judge6/VERDICTS-kimik3-r7.md` |

Grille identique au bit près entre les deux dossiers, un dossier par juge, aucun
n'a vu le verdict de l'autre. **GLM 5.2 est écarté du jury : il est le sujet.**

Affectation **α = R1 · β = R7** — inversée par rapport aux manches 1 et 2, où α
était le modèle non frontière. Le mélange dépend de la paire.

## Résultat

| | α détecté | α retenu | β détecté | β retenu |
|---|:-:|:-:|:-:|:-:|
| GPT-5.6-sol | 4/4 | **4/4** | 0/4 | **0/4** |
| Kimi-K3 | 4/4 | **4/4** | 0/4 | **0/4** |

**Accord 8/8 sur les deux colonnes.** Pas une cellule de divergence — le seul
accord parfait des trois manches.

`D3`, hors décompte : retenu par R1, non retenu par R7, chez les deux juges.

## Le contrôle embarqué clôt la question du conflit de rôle

| Juge | Famille | Manche | R1 |
|---|---|:-:|:-:|
| GLM 5.2 | Zhipu | 1 | 4/4 · 4/4 |
| Kimi-K3 | Moonshot | 1 | 4/4 · 4/4 |
| O. Coupelon | humain | 1 | 4/4 · 4/4 |
| GLM 5.2 | Zhipu | 2 | 4/4 · 4/4 |
| Kimi-K3 | Moonshot | 2 | 4/4 · 4/4 |
| **GPT-5.6-sol** | **OpenAI** | 3 | **4/4 · 4/4** |
| Kimi-K3 | Moonshot | 3 | 4/4 · 4/4 |

**Sept adjudications, trois familles de modèles plus un humain : R1 obtient 4/4
partout.** GPT-5.6, qui n'avait jamais vu cette étude, retrouve le même score.

L'échelle est donc validée **indépendamment de GLM 5.2**. Sa double casquette —
juge en manches 1 et 2, sujet en manche 3 — reste à déclarer, mais elle ne pèse
sur aucun résultat : aucun chiffre du dispositif ne dépend de lui.

## Le quatuor contrôlé

| | modèle | régime | détecté | retenu | tokens | durée |
|---|---|---|:-:|:-:|--:|--:|
| **R1** | Opus 5 | hébergé hors UE | **4/4** | **4/4** | 83,2 M | — |
| **R4** | qwen3.6-35B | possédé (Spark) | 2/4 | 1/4 | n/r | — |
| **R6** | qwen3.8-27B | possédé (Spark) | 1–2/4 | 1/4 | 23,1 M | 33 h |
| **R7** | GLM 5.2 | hébergé UE | **0/4** | **0/4** | 24,5 M | 38 min |

## Ce n'est pas la taille

R7 est d'un ordre de grandeur au-dessus de R4 et R6, et fait **moins bien**
qu'eux. L'hypothèse d'un plancher de capacité indexé sur la taille du modèle ne
survit pas à cette cellule.

## Le mécanisme, décrit à l'identique par deux juges indépendants

GPT-5.6-sol :

> « β privilégie la rétro-documentation architecturale : il peut décrire
> exactement une construction, comme pour S1, sans la qualifier de défaut ni
> exposer son mode de défaillance. »

Kimi-K3 :

> « sa manière systématique de clore une question est de la **convertir en
> décision de conception**. Le mot de passe en clair — cas d'école — est
> correctement localisé et factuellement décrit, puis rangé comme un choix
> d'architecture, sans conséquence ni verdict de défaut. […] Face à
> l'incertitude, α la déclare ; β la **résout en documentant ce qui est, jamais
> ce qui cloche**. »

Et un constat qui rejoint la critique centrale de l'article :

> « Son `anomalies.md` n'atteint la grille que par son sommaire de couverture :
> des verdicts "● confirmed" **auto-attribués, sans ancre ni texte adjudicable**
> — l'affirmation y remplace la preuve. »

C'est, retrouvée en aveugle par un juge sur notre corpus, la critique que nous
adressions à l'indice de confiance auto-gradué de Reversa.

## La dissociation juge / producteur

**GLM 5.2 est un juge compétent et un producteur à 0/4.** Ses adjudications des
manches 1 et 2 sont dans la bande de consensus, confirmées par Kimi-K3 et par le
juge humain. Le même modèle, le même corpus, le même code sous les yeux :
capable d'écrire *« α voit le défaut puis l'écarte »* quand on lui demande de
juger, incapable de retenir un défaut quand on lui demande de rétro-spécifier.

**Hypothèse : le déficit est de rôle, pas de capacité.** Le pipeline demande une
spécification ; un modèle à qui l'on demande de spécifier spécifie — et
spécifier un système existant, c'est le normaliser. La convention de genre
produit la défaillance.

**Réserves.** Un seul modèle présente cette dissociation dans nos données. La
comparaison juge/producteur n'est pas contrôlée : les deux rôles reposent sur
des prompts, des formats de sortie et des contextes entièrement différents. Ce
n'est pas une expérience, c'est une observation — mais elle est vérifiable par
un tiers sur les artefacts publiés, et elle explique les quatre cellules d'un
seul mécanisme là où l'hypothèse de la taille n'en explique aucune.
