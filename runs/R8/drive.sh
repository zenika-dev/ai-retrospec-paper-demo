#!/usr/bin/env bash
# R7 — pilote sequentiel, non supervise. Journalise dans drive.log.
cd "$(dirname "$0")"
L=drive.log
ts(){ date "+%H:%M:%S"; }
log(){ echo "[$(ts)] $*" | tee -a "$L"; }


FROZEN=4ac10112
guard(){
  h=$(python3 -c "import hashlib;print(hashlib.sha256(open('retrospec/ledger/units.json','rb').read()).hexdigest()[:8])")
  if [ "$h" != "$FROZEN" ]; then
    log "STOP — units.json a ete reecrit ($h au lieu de $FROZEN). Le run sort du groupe controle."
    exit 2
  fi
}

log "=== R8 demarre — mistral-large-latest via mistral-custom ==="

for u in interest-calculation transaction-posting authentication-and-session; do
  log "RUN  excavate $u"
  opencode run --auto --command speckit.retrospec.excavate "$u" >>"$L" 2>&1
  rc=$?
  n=$(find "retrospec/units/$u" -maxdepth 1 -type f -name "*.md" 2>/dev/null | wc -l | tr -d ' ')
  log "DONE excavate $u (rc=$rc, $n/5 artefacts)"
  guard
  if [ "$n" != "5" ]; then
    log "WARN $u incomplet — nouvelle tentative"
    opencode run --auto --command speckit.retrospec.excavate "$u" >>"$L" 2>&1
    n=$(find "retrospec/units/$u" -maxdepth 1 -type f -name "*.md" 2>/dev/null | wc -l | tr -d ' ')
    log "DONE excavate $u (2e passe, $n/5 artefacts)"
  fi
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

log "=== R8 termine ==="
