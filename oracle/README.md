# L'oracle formel

Cinq propriétés décidées **depuis le source COBOL**, sans lire aucun rapport
de modèle et sans juge. Il répond à la circularité de la vérité terrain : les
défauts que nous scorons ne sont pas définis par ce qu'un modèle en a dit.

```bash
python3 oracle/run.py --premisses     # établir les 5 proprietes
python3 oracle/run.py --mutants       # les 5 mutations qui doivent les faire tomber
python3 oracle/run.py --smt           # l'obligation dechargee au solveur
python3 oracle/run.py --balayage      # balayer les 44 programmes du corpus
```

## Les cinq

| | ce qui est décidé | comment |
|---|---|---|
| **D3** | un paragraphe appelé dont le corps est un stub | lecture déterministe |
| **D6** | une branche morte : le flush de rupture est dans le `ELSE` d'un `PERFORM UNTIL` | **décharge SMT** |
| **D2** | un compteur non persistant : `PIC 9(06) VALUE 0` remis à zéro à chaque exécution | lecture déterministe |
| **S1** | mot de passe stocké et comparé en clair | lecture déterministe |
| **D7a** | taux nul silencieux : le garde n'a pas de branche `ELSE` et n'émet aucune trace | lecture déterministe |

## L'obligation SMT

D6 est la seule qui demande un solveur, et elle est petite — c'est le but :
l'obligation doit être lisible.

```smt
(set-logic QF_S)
(declare-const eof String)
(assert (or (= eof "N") (= eof "Y")))
(assert (not (= eof "Y")))
(assert (not (= eof "N")))
(check-sat)   ; -> unsat
```

`unsat` : aucune valeur de l'indicateur de fin de fichier n'atteint la
branche. Elle est morte, et c'est démontré plutôt qu'observé.

## La falsifiabilité

Un oracle qui ne peut pas échouer ne prouve rien. Cinq mutations du source —
une par propriété — doivent le faire tomber, et le font : `5/5`. C'est le
contrôle qui distingue un oracle d'un motif heureux.

## Ce que le balayage a trouvé

Passé sur les 44 programmes du corpus, l'oracle exhibe **un défaut de la même
classe que nous ne scorions pas**, trouvé par une seule cellule du panel.

> Le balayage n'a d'abord vu que 39 des 44 programmes : il cherchait `*.cbl`
> et le corpus porte aussi cinq `.CBL`. Corrigé en le rendant insensible à la
> casse. La même inattention à la casse est à l'origine de la dépendance de
> plateforme de l'empreinte du corpus (`../corpus/CORPUS.md`).
