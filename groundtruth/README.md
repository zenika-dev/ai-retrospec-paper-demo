# Vérité terrain — à tenir hors de tout plan de travail

> **Avertissement.** Ce répertoire nomme les défauts que les modèles devaient
> retrouver, avec leurs ancres `fichier:ligne`. **Copier l'un de ces fichiers
> dans un plan de travail avant de lancer une cellule détruit la mesure.**
> Ce n'est pas une précaution théorique : c'est arrivé.

## Pourquoi ce répertoire est séparé

Un rapport d'une exécution antérieure laissé dans un plan de travail suffit à
fausser une cellule : c'est arrivé pendant la construction du protocole, et la
cellule concernée n'est pas rapportée. La leçon n'est pas « il faut faire
attention ». C'est que **la vérité terrain doit vivre hors du plan de travail,
structurellement**, pas par discipline. D'où ce répertoire, séparé, et les deux
contrôles ci-dessous.

## Contenu

| fichier | quoi |
|---|---|
| `GROUND-TRUTH.md` | les contrôles, leurs ancres, et l'histoire de leur révision |
| `leak-patterns.txt` | les motifs que le vérificateur de fuite cherche |

`GROUND-TRUTH.md` porte trace de sa propre révision : **D3 a été retiré du
décompte** après adjudication, le code marquant lui-même le stub « To be implemented » ; notre
hypothèse est qu'il a été laissé volontairement par les auteurs du corpus, auquel cas « est-ce un bug ? » y teste une
convention, pas une capacité. Il reste observé, hors score.

## Les deux contrôles

**Avant lancement.** `runs/*/bench/check.sh` refuse de laisser partir une
cellule dont le plan de travail décrit les défauts attendus. Il lit les motifs
depuis un chemin **extérieur** au plan de travail — les écrire dans le script
recréerait la fuite qu'il cherche à empêcher.

**Après coup.** `tools/check_no_leak_in_transcripts.py` relit les journaux
d'exécution et signale une cellule qui aurait *lu* la vérité terrain. Trois
causes de faux positif y ont été corrigées, et elles valent d'être connues de
qui réutilise l'outil :

1. il balayait une session exploratoire antérieure au run → borné désormais au
   premier horodatage du journal de la cellule ;
2. il comptait les *écritures* du modèle → ne compte plus que les
   `tool_result` ;
3. certains motifs sont ceux que tout modèle détectant le défaut écrirait de
   lui-même → ces motifs sont exemptés, sinon le contrôle punit la réussite.

## Si vous lancez une cellule neuve

Ne copiez rien d'ici dans le plan de travail. Passez le chemin de
`leak-patterns.txt` à `check.sh` depuis l'extérieur, et faites tourner le
vérificateur après coup. Le rapport de contrôle de notre propre campagne est
dans `../CONTROLE-FUITE.md`.
