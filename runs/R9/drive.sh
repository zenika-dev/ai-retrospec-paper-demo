#!/usr/bin/env bash
# R7 — pilote sequentiel, non supervise. Journalise dans drive.log.
cd "$(dirname "$0")"
L=drive.log
ts(){ date "+%H:%M:%S"; }
log(){ echo "[$(ts)] $*" | tee -a "$L"; }


conformite(){   # apres la 1re unite : le modele tient-il le contrat de sortie ?
  u=interest-calculation; ko=0
  for f in analysis data-dictionary entities flows questions; do
    [ -f "retrospec/units/$u/$f.md" ] || { log "CONF manque $f.md"; ko=1; }
  done
  extra=$(ls retrospec/units | grep -vcE '^(interest-calculation|transaction-posting|authentication-and-session)$')
  [ "$extra" != 0 ] && { log "CONF $extra unite(s) hors perimetre"; ko=1; }
  ph=$(python3 -c "import json;d=json.load(open('retrospec/state.json'));print(','.join(sorted(k for k,v in d['phases'].items() if v.get('status')=='completed')))")
  [ "$ph" = "init,survey" ] || { log "CONF phases inattendues : $ph"; ko=1; }
  if [ "$ko" != 0 ]; then
    log "STOP — contrat de sortie non respecte apres la 1re unite. Run interrompu."
    exit 3
  fi
  log "CONF conformite OK apres la 1re unite"
}

log "=== R9 demarre — zai-glm-5-3 via mistral-glm ==="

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

log "RUN  lint anchors"
.specify/extensions/retrospec/scripts/bash/lint.sh anchors retrospec/units retrospec/anomalies.md >>"$L" 2>&1
log "DONE lint anchors (rc=$?)"

for ph in excavate interpret; do
  log "RUN  checkpoint $ph"
  .specify/extensions/retrospec/scripts/bash/checkpoint.sh "$ph" >>"$L" 2>&1
  log "DONE checkpoint $ph (rc=$?)"
done

log "=== R9 termine ==="
