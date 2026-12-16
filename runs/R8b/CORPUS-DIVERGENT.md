# R8b : pourquoi cette cellule porte sa propre copie du corpus

Toutes les autres cellules lisaient le corpus partagé (`../../corpus/app`,
empreinte `b42b7264`). R8b non : son `app/` en diverge.

Ce n'est pas une modification du code. Les 240 fichiers du corpus y sont
**identiques au bit près**. Un 241ᵉ fichier s'y est ajouté :

```
app/graphify-out/cache/stat-index.json
```

Un sous-produit d'outillage déposé à l'intérieur du répertoire analysé — un
index de cache, non suivi par git, qu'un passage de `graphify` a laissé là.
Le corpus n'a pas été altéré, il a été **pollué**, ce qui pour une empreinte
d'arbre revient au même. C'est précisément ce qu'une empreinte d'arbre est
faite pour voir.

La copie est publiée ici pour que le constat se reproduise depuis les
fichiers plutôt que d'être affirmé :

```
$ python3 tools/attest_ledger.py
stripped-carddemo-rs0.7-mistrallarge3-bis  ATTESTE 7 commit(s)
                                           — mais CORPUS MODIFIE
```

Faire résoudre R8b vers le corpus partagé aurait effacé ce constat. Nous nous
en sommes aperçus en comparant la sortie de l'outil dans ce dépôt à sa sortie
d'origine — le genre de vérification qui n'a de valeur que si l'on accepte
qu'elle échoue.

## Une valeur d'empreinte qui a changé, et pourquoi

Le fichier polluant listait des chemins absolus du poste de travail. Ils ont
été caviardés comme partout ailleurs dans ce dépôt, ce qui change l'empreinte
de l'arbre `app/` de R8b :

| | avant caviardage | ici |
|---|---|---|
| héritée (tri macOS) | `109e4b4b` | `499f29e0` |
| portable (tri par chaîne) | — | `5f7cc63c` |

Aucune des deux n'est `b42b7264`, et c'est tout ce que la mesure demande :
R8b n'a pas lu le corpus de contrôle. La valeur exacte n'est citée nulle part
dans l'article ; elle est donnée ici pour que le chiffre affiché par l'outil
soit explicable plutôt que surprenant.
