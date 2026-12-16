# Le corpus

`app/` — 240 fichiers, **identiques au bit près** au sous-arbre `app/` du
dépôt AWS CardDemo. Copyright Amazon.com, Inc., Apache License 2.0
(`../LICENSES/carddemo-Apache-2.0.txt`). Origine, périmètre exact du
dépouillement et résidus connus : [`../PROVENANCE.md`](../PROVENANCE.md).

## L'empreinte — et sa dépendance de plateforme

```bash
python3 tools/corpus_fingerprint.py corpus/app
```

```
  240 fichiers sous corpus/app

  heritee  (tri sorted(Path), depend de la plateforme)  b42b7264   attendu b42b7264   OK
  portable (tri sur la chaine, identique partout)       ab30e9de   attendu ab30e9de   OK
```

C'est la première des cinq empreintes de comparabilité : deux cellules qui ne
la partagent pas n'ont pas lu le même code et ne se comparent pas.

**Elle a deux valeurs, et il faut le savoir avant de crier à la
falsification.** L'empreinte publiée, `b42b7264`, dépend du système de
fichiers. La ligne en cause n'a pas l'air d'en avoir :

```python
for f in sorted(x for x in p.rglob('*') if x.is_file()):
```

`sorted()` s'applique à des objets `pathlib.Path`, dont la comparaison passe
par `_str_normcase` — **replié en minuscules sur les systèmes insensibles à la
casse**, macOS et Windows, sensible à la casse sur Linux. Le corpus mêle
`.cpy` et `.CPY`, `.jcl` et `.JCL` : les deux ordres divergent dès le onzième
fichier, donc les octets n'entrent pas dans le même ordre dans le SHA-256.

```
rang 11 : app-authorization-ims-db2-mq/cpy/CCPAUERY.cpy     (macOS)
          app-authorization-ims-db2-mq/cpy-bms/COPAU00.cpy  (Linux)
```

Conséquence pour qui reproduit : **sur Linux, le corpus intact rend
`ab30e9de`**, et la conclusion naturelle — « le corpus a été modifié » — est
fausse.

Nous ne réécrivons pas la valeur publiée. `b42b7264` est celle sous laquelle
toute la campagne a été attestée, commit par commit ; la remplacer après coup
maquillerait la mesure. Nous publions les deux, et l'outil dit laquelle est
laquelle. C'est le septième défaut d'instrument de cette étude, et il a été
trouvé en fabriquant ce dépôt — en recalculant l'empreinte depuis l'historique
git, dont le `ls-tree` trie, lui, sensiblement à la casse.

## Composition

| | n | | n | | n |
|---|--:|---|--:|---|--:|
| `.cpy` | 41 | `.bms` | 21 | `.ddl` | 6 |
| `.cbl` | 39 | `.PS` | 12 | `.CBL` | 5 |
| `.jcl` | 38 | `.txt` | 10 | autres | 31 |
| `.CPY` | 21 | `.ctl` / `.JCL` | 8 / 8 | | |

**44 programmes COBOL** (39 `.cbl` + 5 `.CBL`), **62 copybooks**
(41 `.cpy` + 21 `.CPY`), **46 JCL** (38 + 8), **21 cartes BMS**. La casse des
extensions n'est pas cosmétique : un balayage écrit en `*.cbl` n'en voit que
39 sur 44. Nous nous y sommes fait prendre.

## Périmètre mesuré

Le protocole A n'exerce que **3 des 15 unités** : `interest-calculation`,
`transaction-posting`, `authentication-and-session` — 24 fichiers sur 240.
Le reste du corpus n'est pas inerte pour autant : il est dans le graphe, et
les vues (`instrument/lens/`) y donnent accès. Composition exacte des trois
unités : [`../ledger/LEDGER.md`](../ledger/LEDGER.md).
