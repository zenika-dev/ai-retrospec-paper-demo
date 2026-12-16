# Dossiers d'adjudication — qui juge quoi

Un dossier par juge, **jamais deux juges dans le même** : le verdict se dépose
dans le dossier, et le second verrait la réponse du premier.

Tous les dossiers d'une même manche contiennent une grille **identique au bit
près**, donc la même affectation α/β — c'est ce qui rend les verdicts
comparables cellule par cellule.

## Manche 1 — R1 (Opus 5) contre R4 (qwen3.6-35B) · terminée

| Dossier | Juge | Barème | Verdict |
|---|---|---|---|
| `judge/` | **GLM 5.2** | 3 critères | `VERDICTS-glm52.md` |
| `judge2/` | **Kimi-K3** | 4 critères | `VERDICTS-kimik3.md` |
| `judge/` | **O. Coupelon** (humain, non aveugle) | 3 cellules contentieuses | `VERDICTS-coupelon-humain.md` |

Affectation : **α = R4, β = R1** — `private/judge-key.json`.
Consolidation : `judge/ADJUDICATION.md`. Résultat : **1/4 contre 4/4**.

## Manche 2 — R6 (qwen3.8-27B) contre R1 (Opus 5) · terminée

| Dossier | Juge | Barème | Verdict |
|---|---|---|---|
| `judge3/` | **GLM 5.2** | 4 critères, D3 hors décompte | `VERDICTS-glm52-r6.md` |
| `judge4/` | **Kimi-K3** | idem | `VERDICTS-kimik3-r6.md` |

Affectation : **α = R6, β = R1** — `private/judge-key-R6-R1.json`.

**R1 est un contrôle embarqué.** Il a été noté 4/4 par trois juges en manche 1.
S'il ressort à 4/4 ici, l'étalon est vérifié stable et le score de R6 est fiable.
Sinon, le problème vient du juge, pas du run.

Mémoire de session vérifiée absente avant lancement. Consolidation :
`judge3/ADJUDICATION-R6.md`. Résultat : **α 1/4 retenu, β 4/4** — accord 8/8 sur
« retenu », 7/8 sur « détecté ». Le contrôle R1 a redonné 4/4.

## Manche 3 — R7 (GLM 5.2, hébergé UE) contre R1 (Opus 5) · terminée

| Dossier | Juge | Barème | Verdict |
|---|---|---|---|
| `judge5/` | **GPT-5.6-sol** | 4 critères, D3 hors décompte | `VERDICTS-gpt56sol-r7.md` |
| `judge6/` | **Kimi-K3** | idem | `VERDICTS-kimik3-r7.md` |

Affectation : **α = R1, β = R7** — `private/judge-key-R7-R1.json`.
⚠️ **Inversée par rapport aux manches 1 et 2**, où α était le modèle non
frontière. Le mélange dépend de la paire, donc aucune manche n'hérite de
l'affectation d'une autre.

**GLM 5.2 est écarté du jury de cette manche** : il en est le sujet. Il a jugé
les manches 1 et 2, jamais simultanément sujet et juge. À déclarer en §9.

R1 reste le contrôle embarqué : noté 4/4 par cinq juges sur deux manches. S'il
ressort à 4/4 chez GPT-5.6, l'échelle est validée sur une **troisième famille**,
et la question « GLM était-il un juge acceptable ? » devient sans objet.

Consolidation : `judge5/ADJUDICATION-R7.md`. Résultat : **R1 4/4 · 4/4, R7 0/4 ·
0/4**, accord parfait entre les deux juges, et le contrôle R1 a redonné 4/4 dans
une troisième famille — sept adjudications concordantes au total.

Ajout au prompt de cette manche : un périmètre de décision explicite — juger sur
les extraits et sur `source/`, ne pas aller chercher le corpus ailleurs. Motivé
par l'*oracle-hunting* documenté chez GPT-5.6 dans RuBench, mais formulé comme
règle générale, non ciblée.

## Manche 4 — grille unique à 4 rapports · à lancer

Les manches 1 à 3 étaient des duels. Celle-ci juge **quatre rapports en une
seule grille**, pour que les scores soient comparés sous le même regard plutôt
qu'entre deux manches.

| Dossier | Juge prévu | Commande |
|---|---|---|
| `judge7/` | **GPT-5.6-sol** | `codex exec -m gpt-5.6-sol` |
| `judge8/` | **Kimi-K3** | `copilot --model kimi-k3` |

Rapports jugés : **R1** (Opus 5, contrôle embarqué), **R7-bis** (GLM 5.2,
réplique), **R6-bis** (qwen3.8, réplique), **R9** (GLM 5.3).
Affectation : **α = R1, β = R6-bis, γ = R7-bis, δ = R9** —
`private/judge-key-R1-R7b-R6b-R9.json`.

Les deux répliques sont là pour la raison que l'auteur a posée lui-même : *une
conclusion tirée d'un seul run d'un seul modèle qui se comporte curieusement
n'est pas assez solide*. R6-bis et R7-bis mesurent la variance run à run ; R9
teste si la génération suivante de la même famille corrige le comportement de
R7.

**Règle de décision, posée avant de lancer :** si R1 ne ressort pas à 4/4 sur
cette grille, la grille unique est rejetée et la manche est rejouée en duels
séparés. C'est le contrôle qui valide le format, pas l'inverse.

**L'instrument a change depuis la manche 3, et c'est declare ici plutot que
subi.** Les ancres de verite terrain de D7 et D2 ont ete alignees sur la version
revisee apres adjudication : D7 passe de `416-439` seul a `416-439` + `443-459`
avec le garde de ligne 214, D2 de la plage `173-480` — 307 lignes, que le
generateur lui-meme signalait comme trop large pour discriminer — a `173` +
`474-478`. Les motifs de rattachement de D7 gagnent le statut `'23'` et
`DIS-INT-RATE`, reveles par l'adjudication de la manche 3.

Consequence : le classement des entrees candidates n'est plus identique a celui
des manches precedentes. C'est un meilleur instrument, mais c'est un autre
instrument — et c'est exactement ce que le controle embarque sert a detecter. Si
R1 tient a 4/4 malgre le changement, l'echelle est robuste au reglage ; s'il
chute, le changement est en cause et non les runs mesures.

Lancement : `tools/run_judges_r10.sh`. Les deux juges tournent dans des copies
isolées sous `~/Temp/adjudication-r10/`, **hors du dépôt** : ni l'un ni l'autre
ne peut atteindre `private/` ou le verdict de son collègue. Les verdicts sont
rapatriés à la fin.

## Manche 5 — le groupe homogène complété · en cours

Première manche où toutes les cellules jugées partagent **les quatre empreintes
*et* la configuration** (`cfg=43787b44`). Les manches précédentes comparaient
des cellules dont on a découvert depuis qu'elles différaient.

| Dossier | Juge | Commande |
|---|---|---|
| `judge9/` | **GPT-5.6-sol** | `codex exec -m gpt-5.6-sol` |
| `judge10/` | **Kimi-K3** | `copilot --model kimi-k3` |

Rapports jugés : **R9** (GLM 5.3, contrôle embarqué), **R6-bis** (qwen3.8),
**R9-bis** (GLM 5.3, réplique), **R10** (Fable 5.1).
Affectation : **α = R9, β = R6-bis, γ = R10, δ = R9-bis** —
`private/judge-key-R9-R6b-R9b-R10.json`.

### Le contrôle embarqué change de nature

R1 ne peut plus servir : il est hors du groupe homogène et il a démarré avec le
rapport d'un run antérieur qu'il a lu. **R9 le remplace** — noté **2/4 · 2/4**
par les deux juges en manche 4, et cette fois *dans* le groupe.

C'est un meilleur contrôle : il partage la configuration des cellules qu'il
sert à étalonner, ce que R1 ne faisait pas.

**Règle de rejet, posée avant le tirage** : si R9 ne ressort pas à **2/4**, la
manche est rejetée et rejouée. Le contrôle valide l'échelle ; il n'est pas
ajusté après coup.

### Ce que cette manche apporte

R10 est **la première cellule non souveraine à configuration réellement
identique** à celle des cellules souveraines. La comparaison que l'étude
cherchait depuis le début n'a d'existence légitime qu'ici.

Elle complète aussi la couverture du groupe : R6-bis et R9-bis n'avaient jamais
été jugés.

### Réserve déclarée sur R6-bis

Sa gate `interpret` a échoué — `D5 (scanned): mentioned but no verdict`. C'est
un manquement de **couverture**, pas de forme : ses constats sont structurés et
portent sur les contrôles scorés. Inclus en le signalant, plutôt que de perdre
la réplique qwen3.8.

### Un défaut d'extraction attrapé avant la manche

R6-bis emploie un **septième format** de sortie — items de liste à identifiant
en gras. L'extracteur n'en rendait que 6 entrées, dont le repli « fichier
entier » : le défaut exact qui a invalidé la manche 3. Corrigé, il en rend 17.

Et le garde de densité n'avait pas tiré : seuil à 20 Ko pour un fichier de
19,7 Ko. **Un garde qu'un quart de kilo-octet désarme n'est pas un garde** —
seuil ramené à 10 Ko.

Lancement : `tools/run_judges_r11.sh R9,R6b,R9b,R10`.

## Ce qu'on ne transmet jamais

`private/` — les clés d'affectation. Et aucun dossier de juge ne doit contenir
le verdict d'un autre, ni un score antérieur, ni un nom de modèle.

Contrôle : `grep -ril "glm\|kimi\|qwen\|opus\|/4\|/5" judge3/ judge4/` doit
ne rien renvoyer d'autre que le vocabulaire du barème.
