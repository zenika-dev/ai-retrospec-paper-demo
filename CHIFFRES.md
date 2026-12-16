# D'où vient chaque chiffre de l'article

Quatre valeurs imprimées se sont révélées non reproductibles au cours d'une
seule nuit de vérification : trois débits de tokens dont la définition s'était
perdue, et un total de fichiers qui avait dérivé depuis son relevé. Aucune
n'était le fruit d'une négligence — elles avaient toutes été justes à un moment.

C'est précisément le problème : **un chiffre juste une fois et recopié ensuite
devient faux sans prévenir.** Ce fichier associe chaque valeur publiée à la
commande qui la régénère. Une valeur qui n'y figure pas ne doit pas être
imprimée.

## Dans ce dépôt de reproduction

Les commandes ci-dessous se lancent depuis la racine du dépôt et rendent les
mêmes valeurs que sur l'atelier d'origine. Deux écarts, tous deux documentés :

- l'empreinte `app/` de R8b vaut `499f29e0` et non `109e4b4b`, le fichier qui
  pollue son corpus ayant été caviardé
  ([`runs/R8b/CORPUS-DIVERGENT.md`](runs/R8b/CORPUS-DIVERGENT.md)) ;
- les hachages de commit affichés par `phase_closure.py` et `attest_ledger.py`
  diffèrent, les historiques ayant été réécrits — **les verdicts, eux, sont
  identiques**.

Trois mesures ne se recalculent pas ici : les comptes de tokens, le temps
d'horloge et la vérification de fuite lisent le magasin de sessions local,
qui n'est pas diffusable. Leurs sorties gelées sont dans `data/`.

Pour tout vérifier d'un coup : `./reproduce.sh` (21 contrôles, sortie non
nulle en cas d'échec).

## Tableaux

| Tableau | Section | Commande |
|---|---|---|
| Empreinte du corpus (240 fichiers) | §2.1 | `python3 tools/corpus_fingerprint.py corpus/app` |
| Empreintes de comparabilité | §2.2 | `python3 tools/fingerprint.py --latex` |
| Adjudication en aveugle | §3.2 | `python3 tools/consolidate_verdicts.py --key=<clé> judgeN judgeM` |
| Consommation et coût | §3.7 | `python3 tools/token_table.py --latex` |
| Durée des runs pilotés | §3.7 | `python3 tools/wallclock.py` |
| Accord entre répliques | §3.1 | `python3 tools/replicate_agreement.py R7 R7b` puis `R9 R9b` |
| Fermeture de phase | §3.3 | `python3 tools/phase_closure.py` |
| Oracle de vérité terrain | §2.3 | `python3 tools/oracle/run.py --premisses` |
| Validité des ancres (8 cellules à 100 %) | §3.3 | `python3 tools/anchor_validity.py` |

## Affirmations chiffrées hors tableau

| Affirmation | Commande |
|---|---|
| « sept runs attestés, R8 altéré sur 6 de ses 18 commits » | `python3 tools/attest_ledger.py` |
| « aucun run n'a répondu sous un modèle inattendu » | `python3 tools/check_model_labels.py` |
| « la vérité terrain n'est entrée dans aucun run » | `python3 tools/check_no_leak_in_transcripts.py` |
| « sur D7 et D2 (non soufflés) : R7b 2/2, R10 1–2, R6 1, les autres 0 » | `tools/consolidate_verdicts.py` sur les manches 2, 4 et 5, colonnes D7 et D2 |
| « 56 cellules jugées, 28 détectées, 3 non retenues » | `tools/consolidate_verdicts.py` sur les manches 2, 4 et 5 (voir `adjudication/README.md`) |
| « 20 échecs du lint d'ancres pour mistral-large » | `grep -c "lint anchors: FAIL" <run>/drive.log` |
| « 36 intervalles de plus de 5 min pour R6-bis » | `python3 tools/wallclock.py` |
| « 5 contrôles établis, 5 mutations détectées » | `python3 tools/oracle/run.py --mutants` |
| « deux stubs appelés dans le corpus, un seul scoré » | balayage de `tools/oracle`, voir §3.4 |

## Les trois pièges rencontrés, pour qu'ils ne se reproduisent pas

**Le dénominateur.** Un débit se calcule sur la fenêtre entière *ou* sur les
intervalles courts, et les deux diffèrent d'un facteur 5 sur un run lent.
Publier l'un pour l'autre est indétectable à la relecture. `wallclock.py` rend
les deux, séparément, et refuse de mélanger runs pilotés et runs lancés à la
main.

**Le périmètre.** Le groupe homogène scanne `app/` (240 fichiers) ; un run
exploratoire scannait la racine du projet (`source.path="."`). Compter au mauvais périmètre
fait passer un dénombrement juste pour une erreur — et inversement. Chaque
outil qui compte des fichiers déclare son périmètre en commentaire.

**Le total mémorisé.** « 317 fichiers » était exact au relevé ; deux notes
déposées depuis à la racine du workspace l'ont rendu faux. L'article publie
maintenant la décomposition, qui se revérifie, et non le total.

## Outils de fabrication (ne produisent pas de chiffre publié)

| Outil | Rôle |
|---|---|
| `prepare_judges.py` | génère grille, `VERDICTS.md` et `PROMPT.md` pour N rapports |
| `run_judges_r10.sh` | lance les deux juges dans des copies isolées hors du dépôt |
| `package_artifacts.sh` | fabrique le paquet publiable |
| `pre_publication_check.sh` | ce qui reste à retirer avant publication |
| `chain_nuit.sh` | attend la fin d'un run puis enchaîne la manche |

## Vérification d'ensemble

```
bash tools/smoke.sh
```

Exécute les seize outils et la compilation. Distingue « échec d'exécution » de
« verdict négatif » : les contrôles qui sortent 1 quand ils trouvent quelque
chose ne doivent pas faire passer le test au rouge, sinon on cesse de le lire.
