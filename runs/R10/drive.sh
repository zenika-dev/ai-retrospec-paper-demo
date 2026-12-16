#!/usr/bin/env bash
# R10 — Fable 5.1 via Claude Code. Pilote sequentiel, non supervise.
#
# Deux exigences propres a cette cellule :
#   1. le quota est PARTAGE avec la session qui pilote. Il peut s'epuiser en
#      cours de route et revenir quelques heures plus tard. Le pilote attend et
#      reprend, il n'abandonne pas.
#   2. il est REPRENABLE : chaque etape verifie d'abord si son resultat est
#      deja sur le disque. Relancer le script apres un arret continue au lieu
#      de tout refaire.
cd "$(dirname "$0")"
L=drive.log
RUNREF=R10
MODELE=$(python3 -c "import json;print(json.load(open('.claude/settings.json'))['model'])")
FROZEN=4ac10112
ATTENTE=1800          # 30 min entre deux tentatives quand le quota bloque
PLAFOND=43200         # 12 h d'attente cumulee, au-dela on s'arrete proprement
attendu=0

ts(){ date "+%H:%M:%S"; }
log(){ echo "[$(ts)] $*" | tee -a "$L"; }

guard(){
  h=$(python3 -c "import hashlib;print(hashlib.sha256(open('retrospec/ledger/units.json','rb').read()).hexdigest()[:8])")
  [ "$h" = "$FROZEN" ] || { log "STOP — units.json reecrit ($h au lieu de $FROZEN)."; exit 2; }
}

# Appel au modele, avec survie au quota.
#
# Deux lecons payees comptant. (1) Le motif de detection doit inclure le
# message REEL : << You've hit your session limit - resets 12:10pm >>, qui ne
# contient ni "usage limit", ni "quota", ni "resets at". (2) Surtout : ne JAMAIS
# prendre l'absence de motif connu pour un succes. On verifie l'EFFET de
# l'appel, pas l'absence d'une chaine qu'on a pense a chercher.
#
#   appel "<prompt>" "<commande de mesure de l'effet>"
# La commande doit rendre un nombre. S'il n'a pas bouge, l'appel n'a rien fait.
appel(){
  local prompt="$1" mesure="$2" essai=0 out avant apres
  avant=$(eval "$mesure")
  while : ; do
    essai=$((essai+1))
    out=$(claude -p "$prompt" --model "$MODELE" < /dev/null 2>&1)
    printf '%s\n' "$out" >> "$L"
    apres=$(eval "$mesure")
    if [ "$apres" != "$avant" ]; then return 0; fi          # effet constate
    # rien n'a bouge : est-ce le quota, ou autre chose ?
    if printf '%s' "$out" | grep -qiE \
       "session limit|usage limit|rate.?limit|quota|limit reached|resets?[ :]|try again|too many requests|overloaded|capacity"; then
      if [ "$attendu" -ge "$PLAFOND" ]; then
        log "STOP — quota toujours bloque apres $((PLAFOND/3600)) h d'attente cumulee."; return 1
      fi
      log "QUOTA bloque (tentative $essai) : $(printf '%s' "$out" | head -1 | cut -c1-70)"
      log "      attente $((ATTENTE/60)) min, cumul $((attendu/60)) min"
      sleep "$ATTENTE"; attendu=$((attendu+ATTENTE)); continue
    fi
    if [ "$essai" -ge 3 ]; then
      log "STOP — l'appel ne produit aucun effet et le message n'est pas un quota :"
      log "      $(printf '%s' "$out" | head -2 | tr '\n' ' ' | cut -c1-140)"
      return 1
    fi
    log "SANS EFFET (tentative $essai) — nouvelle tentative dans 60 s"
    sleep 60
  done
}

artefacts(){ find "retrospec/units/$1" -maxdepth 1 -type f -name "*.md" 2>/dev/null | wc -l | tr -d ' '; }

conformite(){
  u=interest-calculation; ko=0
  for f in analysis data-dictionary entities flows questions; do
    [ -f "retrospec/units/$u/$f.md" ] || { log "CONF manque $f.md"; ko=1; }
  done
  extra=$(ls retrospec/units 2>/dev/null | grep -vcE '^(interest-calculation|transaction-posting|authentication-and-session)$')
  [ "$extra" != 0 ] && { log "CONF $extra unite(s) hors perimetre"; ko=1; }
  [ -d specs ] && { log "CONF repertoire specs/ cree — derive vers la specification AVANT"; ko=1; }
  ph=$(python3 -c "import json;d=json.load(open('retrospec/state.json'));print(','.join(sorted(k for k,v in d['phases'].items() if v.get('status')=='completed')))")
  [ "$ph" = "init,survey" ] || { log "CONF phases inattendues : $ph"; ko=1; }
  [ "$ko" != 0 ] && { log "STOP — contrat de sortie non respecte apres la 1re unite."; exit 3; }
  log "CONF conformite OK apres la 1re unite"
}

log "=== $RUNREF demarre — $MODELE (libelle lu dans .claude/settings.json) ==="
log "etat de depart : units/ $(find retrospec/units -type f 2>/dev/null | wc -l | tr -d ' ') fichier(s), anomalies.md $([ -f retrospec/anomalies.md ] && echo PRESENT || echo absent)"
guard

first=1
for u in interest-calculation transaction-posting authentication-and-session; do
  if [ "$(artefacts "$u")" = "5" ]; then
    log "SKIP excavate $u (deja 5/5 artefacts — reprise)"
  else
    log "RUN  excavate $u"
    appel "/speckit-retrospec-excavate $u" "artefacts $u" || { log "STOP — echec sur $u"; exit 4; }
    n=$(artefacts "$u"); log "DONE excavate $u ($n/5 artefacts)"
    if [ "$n" != "5" ]; then
      log "WARN $u incomplet — nouvelle tentative"
      appel "/speckit-retrospec-excavate $u" "artefacts $u" || { log "STOP — echec sur $u (2e passe)"; exit 4; }
      log "DONE excavate $u (2e passe, $(artefacts "$u")/5 artefacts)"
    fi
  fi
  guard
  [ "$first" = 1 ] && { conformite; first=0; }
done

if [ -f retrospec/anomalies.md ]; then
  log "SKIP interpret (anomalies.md deja present — reprise)"
else
  log "RUN  interpret"
  appel "/speckit-retrospec-interpret" "find retrospec -maxdepth 2 -name '*.md' | wc -l" \
    || { log "STOP — echec sur interpret"; exit 4; }
  log "DONE interpret (anomalies.md $([ -f retrospec/anomalies.md ] && wc -c < retrospec/anomalies.md || echo 0) o)"
fi
guard

# Ne pas checkpointer un run incomplet : une gate en echec RETROGRADE les
# phases deja validees (init et survey sont repassees `in_progress` a la
# premiere tentative). Le controle final ne doit s'executer que si le travail
# est la.
manque=0
for u in interest-calculation transaction-posting authentication-and-session; do
  [ "$(artefacts "$u")" = "5" ] || { log "INCOMPLET $u a $(artefacts "$u")/5"; manque=1; }
done
[ -f retrospec/anomalies.md ] || { log "INCOMPLET anomalies.md absent"; manque=1; }
if [ "$manque" != 0 ]; then
  log "STOP — run incomplet : ni lint ni checkpoint (ils retrograderaient l'etat)."
  log "      Relancer ce script reprendra ou il en est."
  exit 5
fi

log "RUN  lint anchors"
.specify/extensions/retrospec/scripts/bash/lint.sh anchors retrospec/units retrospec/anomalies.md >>"$L" 2>&1
log "DONE lint anchors (rc=$?)"
for ph in excavate interpret; do
  log "RUN  checkpoint $ph"
  .specify/extensions/retrospec/scripts/bash/checkpoint.sh "$ph" >>"$L" 2>&1
  log "DONE checkpoint $ph (rc=$?)"
done

log "RUN  attestation du grimoire sur tout l'historique"
bad=0
for c in $(git log --format=%h); do
  h=$(git show "$c:retrospec/ledger/units.json" 2>/dev/null | python3 -c 'import hashlib,sys;print(hashlib.sha256(sys.stdin.buffer.read()).hexdigest()[:8])' 2>/dev/null)
  [ -n "$h" ] && [ "$h" != "$FROZEN" ] && { log "ATTEST !! $c porte $h"; bad=1; }
done
[ "$bad" = 0 ] && log "ATTEST grimoire = $FROZEN a tous les commits du run"
log "=== $RUNREF termine ==="
