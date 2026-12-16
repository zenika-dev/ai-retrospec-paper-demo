#!/usr/bin/env bash
# N0 -- recalculer les chiffres publies depuis les artefacts.
#
# Aucun acces modele, aucun reseau. Sort en 0 si tout se reproduit, en 1 sinon.
# Chaque controle nomme la valeur attendue : un controle qui ne peut pas
# echouer ne controle rien.
set -u
cd "$(dirname "$0")"
ko=0; n=0
ok(){ n=$((n+1)); printf '  \033[32mOK\033[0m   %s\n' "$1"; }
no(){ n=$((n+1)); ko=$((ko+1)); printf '  \033[31mKO\033[0m   %s\n' "$1"; }
titre(){ printf '\n\033[36m== %s\033[0m\n' "$1"; }

# attend <libelle> <attendu> <obtenu>
attend(){ [ "$2" = "$3" ] && ok "$1 = $2" || no "$1 : attendu $2, obtenu $3"; }

titre "1. Corpus"
python3 tools/corpus_fingerprint.py corpus/app >/tmp/_cf.$$ 2>&1
if grep -q 'portable.*ab30e9de.*OK' /tmp/_cf.$$; then
  ok "empreinte portable = ab30e9de (240 fichiers)"
  # L'empreinte heritee depend du tri du systeme de fichiers. Ne l'excuser
  # QUE si la portable est bonne : sinon le corpus a bouge, et une excuse
  # de plateforme masquerait une alteration.
  grep -q 'heritee.*b42b7264.*OK' /tmp/_cf.$$ \
    && ok "empreinte heritee = b42b7264 (cette plateforme trie comme l'originale)" \
    || ok "empreinte heritee non reproductible ici — attendu hors macOS/Windows (corpus/CORPUS.md)"
else
  no "empreinte portable divergente — le corpus n'est pas celui de l'etude"
  grep -q 'heritee.*b42b7264.*OK' /tmp/_cf.$$ || no "empreinte heritee divergente aussi"
fi
rm -f /tmp/_cf.$$

titre "2. Frontiere de l'instrument"
python3 tools/check_boundary.py instrument >/dev/null 2>&1 \
  && ok "le sous-ensemble publie ne depend pas de la moitie gelee" \
  || no "FRONTIERE VIOLEE — python3 tools/check_boundary.py instrument"

titre "3. Les cinq empreintes de comparabilite"
g=$(python3 tools/fingerprint.py 2>/dev/null | grep -c 'cfg=43787b44')
attend "groupes portant cfg=43787b44" "2" "$g"
python3 tools/fingerprint.py 2>/dev/null | grep -q 'R6, R7, R6b, R7b, R8\*, R9, R9b, R8t, R10 .*cfg=43787b44' \
  && ok "groupe elargi : R6 R7 R6b R7b R8* R9 R9b R8t R10" \
  || no "composition du groupe elargi divergente"
python3 tools/fingerprint.py 2>/dev/null | grep -qE "R8b +app=(499f29e0|109e4b4b)" \
  && ok "R8b isole par son corpus pollue (241e fichier)" \
  || no "R8b n'est plus isole — la divergence de corpus a ete perdue"

titre "4. Equivalence des ledgers geles"
for c in R6 R7 R7b R9b R8b; do
  python3 tools/ledger_equivalence.py runs/R9 runs/$c >/dev/null 2>&1 \
    && ok "$c equivalent a R9 sur le perimetre execute" \
    || no "$c : divergence materielle de ledger"
done
python3 tools/ledger_equivalence.py runs/R9 runs/R10 2>/dev/null | grep -q '^VERDICT : equivalent' \
  && ok "R10 equivalent a R9 malgre 8 hachages divergents (capacite de paquet)" \
  || no "R10 : divergence materielle de ledger"

titre "5. Fermeture de phase"
c=$(python3 tools/phase_closure.py 2>/dev/null | grep -c '15/15')
attend "cellules fermant excavate avec 15/15 artefacts" "7" "$c"
c=$(python3 tools/phase_closure.py 2>/dev/null | grep -c 'PREMATUREE')
attend "cellules fermant prematurement" "3" "$c"

titre "6. Validite des ancres"
c=$(python3 tools/anchor_validity.py 2>/dev/null | grep -c '100%')
attend "cellules a 100 % d'ancres resolues" "8" "$c"

titre "7. Attestation du ledger, commit par commit"
python3 tools/attest_ledger.py 2>/dev/null | grep -q 'mistrallarge3 *ALTERE' \
  && ok "R8 detecte ALTERE (units.json reecrit par le run)" \
  || no "R8 n'est plus detecte comme altere"
python3 tools/attest_ledger.py 2>/dev/null | grep -q 'mistrallarge3-bis.*CORPUS MODIFIE' \
  && ok "R8b detecte CORPUS MODIFIE" \
  || no "R8b n'est plus detecte — voir runs/R8b/CORPUS-DIVERGENT.md"

titre "8. Oracle formel"
python3 oracle/run.py --premisses 2>/dev/null | grep -q '5/5 controles etablis' \
  && ok "5/5 proprietes etablies depuis le source, sans juge" \
  || no "l'oracle n'etablit plus 5/5"
python3 oracle/run.py --mutants 2>/dev/null | grep -qE '5/5 mutation' \
  && ok "5/5 mutations du source font tomber l'oracle" \
  || no "l'oracle n'est plus falsifiable sur 5/5"
python3 oracle/run.py --smt >/dev/null 2>&1 \
  && ok "obligation SMT dechargee (z3)" \
  || no "z3 absent ou obligation non dechargee — pip install z3-solver"

titre "9. Barriere de diffusion"
python3 tools/check_publishable.py >/dev/null 2>&1 \
  && ok "aucune cle, aucun chemin absolu, aucun endpoint prive, aucun code retenu" \
  || no "depot NON diffusable — python3 tools/check_publishable.py"

titre "10. Ce qui ne se recalcule PAS ici"
printf '  \033[33m--\033[0m   comptes de tokens, temps d'"'"'horloge, verification de fuite :\n'
printf '       ils lisent le magasin de sessions local, qui n'"'"'est pas diffusable.\n'
printf '       Leurs sorties gelees sont dans data/, leur source dans tools/.\n'

printf '\n'
if [ "$ko" = 0 ]; then
  printf '\033[32m==> %s/%s controles passent. Tous les chiffres verifiables se reproduisent.\033[0m\n' "$n" "$n"
else
  printf '\033[31m==> %s controle(s) en echec sur %s.\033[0m\n' "$ko" "$n"
fi
exit $ko
