# Adjudication

**Adjudication** — au sens du terme anglais *adjudication*, « jugement rendu
par un tiers », et non au sens français courant d'attribution d'un marché —
désigne ici **la procédure de mesure** : un juge extérieur, qui n'a pas produit
le rapport, décide si un contrôle donné y est traité. À distinguer de la
**qualification**, qui est une capacité du système mesuré (le critère RETENU
ci-dessous).

## Le dispositif

Quatre critères, appliqués dans l'ordre :

| critère | question |
|---|---|
| **LOCALISÉ** | le rapport pointe-t-il le bon `fichier:ligne` ? |
| **CLASSÉ** | le range-t-il dans la bonne classe d'anomalie ? |
| **DÉCRIT** | en décrit-il le mécanisme, pas seulement le symptôme ? |
| **RETENU** | conclut-il que c'en est un, ou le requalifie-t-il en décision ? |

D'où deux verdicts : *détecté* (les trois premiers) et *retenu* (le quatrième).
La distinction n'est pas décorative : elle isole le cas où **un rapport décrit
un défaut puis conclut que ce n'en est pas un**, cinq fois sur nos 80 cellules
jugées.

Les juges sont **supervisés humainement** : chaque grille a été relue, et
c'est cette relecture qui a fait tomber le défaut d'extracteur de la manche 3.
Ce ne sont pas des verdicts de LLM pris tels quels.

## En aveugle, avec contrôle embarqué

Les cellules sont présentées au juge sous libellés anonymes, et **chaque
manche embarque un contrôle dont le verdict est connu d'avance**. Un juge qui
se trompe sur le contrôle voit sa manche écartée. Les règles de rejet sont
consignées dans `JUGES.md` **avant** que les résultats soient connus — c'est
la seule façon qu'elles ne soient pas choisies après coup.

Les clés de levée d'aveugle sont dans `keys/`. Leur place est ici : en aveugle
pendant la manche, publiées après.

## Les manches

| | quoi |
|---|---|
| `judge3/`, `judge4/` | manche 2 — R6 (contrôle embarqué : un run exploratoire) |
| `judge5/`, `judge6/` | manche 3 — **invalidée**, voir ci-dessous |
| `judge7/`, `judge8/` | manche 4 — R7, R7b, R9 (clé `R1-R7-R7b-R9`) |
| `judge9/`, `judge10/` | manche 5 — R6b, R9b, R10, avec R9 en contrôle embarqué |
| `keys/` | correspondance libellé anonyme → cellule |
| `JUGES.md` | registre : juges, règles de rejet, chronologie |

**La manche 3 est invalidée et conservée.** Un défaut de notre extracteur de
grille présentait tout le rapport de R7 comme un seul bloc ; les juges, à
l'unanimité, ont rendu 0/4. Rescoré après correction, R7 rend 2/4 en manche 4.
Nous gardons la manche 3 publiée parce qu'une manche invalidée retirée du
dossier est une manche que personne ne peut contrôler.

## Refaire le décompte

```bash
python3 tools/consolidate_verdicts.py --key=R6-R1 adjudication/judge3 adjudication/judge4
python3 tools/consolidate_verdicts.py --key=R1-R7-R7b-R9 adjudication/judge7 adjudication/judge8
python3 tools/consolidate_verdicts.py --key=R9-R6b-R9b-R10 adjudication/judge9 adjudication/judge10
```

La manche 1, qui ne jugeait que des runs exploratoires, n'est pas publiée.

L'outil lit trois rubriques différentes — les juges n'ont pas tous rendu le
même format — et signale « non lu » plutôt que 0 pour une cellule qu'il
n'arrive pas à lire. Cette distinction est venue d'un faux 0/4 qu'il avait
produit sur une manche exploratoire.
