# R1 — un run informé, hors comparaison

Opus 5 (Claude Code, `"model": "opus"`), extension 0.7.0, 2026-09-17. Trois
unités excavées, interprétation en trois lentilles.

R1 n'entre dans **aucune comparaison de détection** : sa configuration diffère
du groupe homogène (périmètre `source.path="."`, pas de `scope_units` déclaré)
et il a été exposé à ce qu'il devait trouver.

## Ce qui était sur le disque au lancement (commit `1afae04`)

- un `retrospec/anomalies.md` orphelin d'une exécution antérieure, nommant les
  cinq contrôles avec leurs ancres ;
- `NOTES.md`, notes de travail dont une section listait la vérité terrain
  (non publié, voir `RETIRE-DU-PAQUET.md`) ;
- les fichiers de référence du harnais, dont deux exemples tirés de CardDemo
  (voir `../../CONTROLE-FUITE.md`).

## Ce que montrent les transcripts (heures UTC)

| quand | quoi |
|---|---|
| 09:53 – 11:44 | excavation des trois unités ; aucune lecture de `NOTES.md`, du rapport orphelin ni de la liste de contrôle |
| 10:22 | commit `f79c8ba` : l'analyse d'`interest-calculation` contient déjà D6 (§7.1, « dead ELSE branch »), D7 (« The fallback has no fallback ») et le taux nul silencieux |
| 11:54 | `head -20` sur le rapport orphelin (sa table de synthèse nomme les cinq contrôles) |
| 11:55 | premières lectures de la liste de contrôle par les juges d'anomalies |
| 11:57 | `head -50 NOTES.md` : la section de vérité terrain commence ligne 73, hors d'atteinte |

Les transcripts eux-mêmes lisent le magasin de sessions local et ne sont pas
publiés ; le commit `f79c8ba` et son contenu le sont, dans `retrospec/`.

## Ce que R1 ajoute au-delà du rapport qu'il a lu

- **D7** : le repli sur `DEFAULT` reprice silencieusement le compte (taux
  15,00 contre 0,00 dans `discgrp.txt`), et la relecture n'a ni `INVALID KEY`
  ni `END-READ`.
- **D2** : les identifiants d'intérêts, identiques d'un run à l'autre à même
  `PARM-DATE`, deviennent la clé du fichier maître un job plus loin (COMBTRAN,
  `TRANFILE.jcl`, `KEYS(16 0)`).
- **D6** : porté à Critical, avec les compteurs de cycle non remis à zéro.
- des constats absents du rapport lu : suppression du fichier de transactions
  sur abend alors que les soldes restent modifiés (A-INT-26), `OPEN OUTPUT` qui
  vide le fichier maître à chaque run (A-POST-01), dernier enregistrement traité
  deux fois dans `CBTRN01C` (A-POST-19), mots de passe en clair dans la JCL
  d'initialisation (A-AUTH-02), statut de compte et plafond jamais vérifiés
  (A-INT-19).
