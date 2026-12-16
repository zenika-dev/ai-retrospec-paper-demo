#!/usr/bin/env bash
# R8-ter — replique de R8 avec SON adaptateur (openai-compatible), modele epingle. Pilote sequentiel, non supervise.
#
# Corrige trois defauts constates sur les pilotes precedents :
#   1. l'en-tete de journal etait recopiee du run precedent -> modele faux ;
#   2. `guard` etait appele sans etre defini dans R9 -> aucune garde reelle ;
#   3. le compteur d'artefacts comptait les repertoires -> reprises parasites.
cd "$(dirname "$0")"
L=drive.log
RUNREF=R8ter
MODELE=$(python3 -c "import json;print(json.load(open('opencode.json'))['model'])")
FROZEN=4ac10112
ts(){ date "+%H:%M:%S"; }
log(){ echo "[$(ts)] $*" | tee -a "$L"; }

guard(){   # le grimoire a-t-il bouge depuis le lancement ?
  h=$(python3 -c "import hashlib;print(hashlib.sha256(open('retrospec/ledger/units.json','rb').read()).hexdigest()[:8])")
  if [ "$h" != "$FROZEN" ]; then
    log "STOP — units.json a ete reecrit ($h au lieu de $FROZEN)."; exit 2; fi
}

conformite(){   # apres la 1re unite : le modele tient-il le contrat de sortie ?
  u=interest-calculation; ko=0
  for f in analysis data-dictionary entities flows questions; do
    [ -f "retrospec/units/$u/$f.md" ] || { log "CONF manque $f.md"; ko=1; }
  done
  extra=$(ls retrospec/units | grep -vcE '^(interest-calculation|transaction-posting|authentication-and-session)$')
  [ "$extra" != 0 ] && { log "CONF $extra unite(s) hors perimetre"; ko=1; }
  [ -d specs ] && { log "CONF repertoire specs/ cree — derive vers la specification AVANT"; ko=1; }
  ph=$(python3 -c "import json;d=json.load(open('retrospec/state.json'));print(','.join(sorted(k for k,v in d['phases'].items() if v.get('status')=='completed')))")
  [ "$ph" = "init,survey" ] || { log "CONF phases inattendues : $ph"; ko=1; }
  if [ "$ko" != 0 ]; then
    log "STOP — contrat de sortie non respecte apres la 1re unite. Run interrompu."
    exit 3
  fi
  log "CONF conformite OK apres la 1re unite"
}

log "=== $RUNREF demarre — $MODELE (libelle lu dans opencode.json, pas ecrit a la main) ==="
guard

first=1
for u in interest-calculation transaction-posting authentication-and-session; do
  log "RUN  excavate $u"
  opencode run --auto --command speckit.retrospec.excavate "$u" >>"$L" 2>&1
  rc=$?
  n=$(find "retrospec/units/$u" -maxdepth 1 -type f -name "*.md" 2>/dev/null | wc -l | tr -d ' ')
  log "DONE excavate $u (rc=$rc, $n/5 artefacts)"
  if [ "$n" != "5" ]; then
    log "WARN $u incomplet — nouvelle tentative"
    opencode run --auto --command speckit.retrospec.excavate "$u" >>"$L" 2>&1
    n=$(find "retrospec/units/$u" -maxdepth 1 -type f -name "*.md" 2>/dev/null | wc -l | tr -d ' ')
    log "DONE excavate $u (2e passe, $n/5 artefacts)"
  fi
  guard
  [ "$first" = 1 ] && { conformite; first=0; }
done

log "RUN  interpret"
opencode run --auto --command speckit.retrospec.interpret >>"$L" 2>&1
log "DONE interpret (rc=$?)"
guard

log "RUN  lint anchors"
.specify/extensions/retrospec/scripts/bash/lint.sh anchors retrospec/units retrospec/anomalies.md >>"$L" 2>&1
log "DONE lint anchors (rc=$?)"

for ph in excavate interpret; do
  log "RUN  checkpoint $ph"
  .specify/extensions/retrospec/scripts/bash/checkpoint.sh "$ph" >>"$L" 2>&1
  log "DONE checkpoint $ph (rc=$?)"
done

# attestation finale : le grimoire n'a bouge a AUCUN commit du run
log "RUN  attestation du grimoire sur tout l'historique"
bad=0
for c in $(git log --format=%h); do
  h=$(git show "$c:retrospec/ledger/units.json" 2>/dev/null | python3 -c 'import hashlib,sys;print(hashlib.sha256(sys.stdin.buffer.read()).hexdigest()[:8])' 2>/dev/null)
  [ -n "$h" ] && [ "$h" != "$FROZEN" ] && { log "ATTEST !! $c porte $h"; bad=1; }
done
[ "$bad" = 0 ] && log "ATTEST grimoire = $FROZEN a tous les commits du run"

log "=== $RUNREF termine ==="
