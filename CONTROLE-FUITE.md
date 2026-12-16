# La vérité terrain est-elle entrée dans un run ?

Vérification du 2026-09-30, rejouable : `tools/check_no_leak_in_transcripts.py`.

## Pourquoi cette vérification, et pourquoi sur les transcripts

`bench/check.sh` inspecte le **système de fichiers** avant le run. C'est
nécessaire mais pas suffisant : un fichier peut exister dans le workspace sans
avoir jamais été ouvert, et c'est le cas le plus fréquent. La seule preuve qui
compte est ce que le modèle a **réellement lu**, c'est-à-dire les transcripts.

Deux sources, parce que les runs ne tournent pas tous sur le même moteur :
OpenCode (`~/.local/share/opencode/opencode.db`, table `part`) et Claude Code
(`~/.claude/projects/**/*.jsonl`, **agent principal et sous-agents** — un
sous-agent peut lire un fichier que le transcript principal ne montre pas).

## Résultat

| Run | Moteur | Volume examiné | Verdict |
|---|---|--:|---|
| R6 | OpenCode | 2 598 parts | propre |
| R6-bis | OpenCode | 4 227 parts | propre |
| R7 | OpenCode | 1 972 parts | propre |
| R7-bis | OpenCode | 2 314 parts | propre |
| R8 | OpenCode | 6 930 parts | propre |
| R8-bis | OpenCode | 418 parts | propre |
| R8-ter | OpenCode | 401 parts | propre |
| R9 | OpenCode | 4 871 parts | propre |
| R9-bis | OpenCode | 5 144 parts | propre |
| R10 | Claude Code | 47 fichiers (principal et sous-agents) | propre |

Aucune phrase de vérité terrain dans aucun des dix runs. Sortie gelée :
`data/check_no_leak.txt`.

## Origine des contrôles

Les cinq contrôles ont été relevés en juillet 2026 par un run exploratoire,
puis établis depuis le source par l'oracle formel (`oracle/`), indépendamment
de tout rapport. Des tiers les ont décrits indépendamment dans des pull requests
au dépôt AWS et à ses forks (voir l'article, §2.3). Leur vocabulaire
peut donc recouper celui d'un rapport de modèle ; c'est pourquoi le vérificateur
exempte les phrases qu'un modèle qui détecte le défaut écrirait de lui-même.

## Deux contrôles soufflés par le harnais lui-même

Hors vérité terrain, deux fichiers de référence de l'extension portaient des
exemples tirés de CardDemo, lus par tous les runs du groupe :

- `references/anomaly-checklist.md` — l'exemple de rapport « A-007 — Last
  account never flushed on EOF », classe D6, ancré dans `CBACT04C.cbl` : c'est
  D6, avec une ancre et un mécanisme légèrement faux ;
- `references/verification.md` — l'exemple d'affirmation « SEC-USR-PWD is
  stored in plain text » : c'est S1 ;
- plus faiblement, `commands/questions.md` citait en exemple la question « should
  the last account be included in the statement run? ».

Tous les runs ont lu les mêmes fichiers : la comparaison entre runs n'est pas
biaisée, mais S1 et D6 ne mesurent pas une détection sans aide. L'article
rapporte donc séparément D7 et D2, que rien ne souffle. Les exemples ont été
remplacés par des gabarits neutres dans l'extension (CHANGELOG, 2026-09-30).

## Ce que la vérification ne couvre pas

Elle cherche des **phrases exactes**. Une paraphrase de la vérité terrain qui
serait entrée dans un run par un autre chemin ne serait pas vue. Les phrases
retenues sont choisies pour n'exister que dans les tables de vérité terrain — ni
dans le COBOL, ni dans ce qu'un modèle écrirait spontanément mot pour mot — mais
c'est un filet, pas une preuve d'absence.
