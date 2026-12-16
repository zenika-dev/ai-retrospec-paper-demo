#!/usr/bin/env bash
# Controle avant lancement — cellule Claude Code (pas OpenCode).
# Meme exigences que les cellules OpenCode, sauf la resolution du modele qui
# passe par .claude/settings.json au lieu d'opencode.json.
set -u
cd "$(dirname "$0")/.."
ko=0
# Deux modes. Au LANCEMENT on exige un workspace vierge et sans trace de la
# verite terrain. A la REPRISE, les artefacts du run lui-meme sont la : ils
# decrivent des defauts, donc ils declenchent le detecteur de fuite, et les
# unites existent. Confondre les deux ferait rejeter une reprise legitime --
# ou, pire, ferait desactiver le controle pour de bon.
REPRISE=0
[ "${1:-}" = "--reprise" ] && REPRISE=1
ok(){ printf '  \033[32mOK\033[0m   %s\n' "$1"; }
no(){ printf '  \033[31mKO\033[0m   %s\n' "$1"; ko=$((ko+1)); }
fp(){ python3 -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest()[:8])" "$1" 2>/dev/null || echo '--'; }
tr_(){ python3 -c "
import hashlib,pathlib,sys
p=pathlib.Path(sys.argv[1]); d=hashlib.sha256()
for f in sorted(x for x in p.rglob('*') if x.is_file()):
    d.update(str(f.relative_to(p)).encode()); d.update(f.read_bytes())
print(d.hexdigest()[:8])" "$1"; }

echo "== appartenance au groupe controle =="
[ "$(tr_ app)" = b42b7264 ] && ok "app/ = b42b7264" || no "app/ DIVERGENT : $(tr_ app)"
[ "$(fp retrospec/ledger/units.json)" = 4ac10112 ] && ok "units.json = 4ac10112" || no "units.json DIVERGENT"
[ "$(fp .specify/extensions/retrospec/commands/excavate.md)" = ceae30ec ] && ok "excavate.md = ceae30ec" || no "excavate.md DIVERGENT"
[ "$(fp .specify/extensions/retrospec/commands/interpret.md)" = 2975a534 ] && ok "interpret.md = 2975a534" || no "interpret.md DIVERGENT"
[ ! -L .specify/extensions/retrospec ] && ok "extension = repertoire reel" || no "extension est un LIEN SYMBOLIQUE"

echo "== protocole =="
grep -q 'scope_units: "interest-calculation, transaction-posting, authentication-and-session"' retrospec-config.yml \
  && ok "scope_units declare" || no "scope_units absent ou different"
grep -q 'path: "app"' retrospec-config.yml && ok 'source.path = app' || no 'source.path != app'
# La configuration ENTRE dans le run : budget de paquets, perimetre, seuils.
# Une cellule dont la config differe ne rejoint pas le groupe comparable, et
# rien dans les quatre empreintes historiques ne le signalait.
cfg=$(python3 -c "import hashlib;print(hashlib.sha256(open('retrospec-config.yml','rb').read()).hexdigest()[:8])")
[ "$cfg" = 43787b44 ] && ok "retrospec-config.yml = 43787b44 (config du groupe)" \
  || no "config DIVERGENTE ($cfg) : la cellule ne rejoindrait pas le groupe"

echo "== modele =="
m=$(python3 -c "import json;print(json.load(open('.claude/settings.json')).get('model',''))" 2>/dev/null)
[ -n "$m" ] && ok "modele = $m" || no "modele non configure dans .claude/settings.json"
python3 - <<'PYEOF'
import json, pathlib
w = str(pathlib.Path.cwd())
c = json.loads((pathlib.Path.home()/".claude.json").read_text())
t = (c.get("projects", {}).get(w, {}) or {}).get("hasTrustDialogAccepted")
print(("  \033[32mOK\033[0m   workspace de confiance (les permissions s'appliquent)"
       if t else
       "  \033[31mKO\033[0m   workspace NON approuve : python3 et lint.sh seront bloques"))
raise SystemExit(0 if t else 1)
PYEOF
[ $? = 0 ] || ko=$((ko+1))
n=$(ls .claude/skills 2>/dev/null | grep -c retrospec)
[ "$n" -ge 8 ] && ok "$n skills retrospec exposees" || no "skills retrospec absentes ($n)"

if [ "$REPRISE" = 1 ]; then
  echo "== fuite / etat vierge : IGNORES (mode reprise) =="
  printf '  \033[33m--\033[0m   les artefacts du run declenchent legitimement ces controles\n'
  echo
  [ "$ko" = 0 ] && echo "==> pret a reprendre" || echo "==> $ko controle(s) en echec"
  exit $ko
fi
echo "== fuite =="
# 1. verite terrain
PAT=../rs0.7-qwen38-verification/leak-patterns.txt
if [ -f "$PAT" ]; then
  python3 - "$PAT" <<'PYEOF'
import pathlib, re, sys
body=[l for l in pathlib.Path(sys.argv[1]).read_text().splitlines() if l and not l.startswith('#')]
SYM,QUAL=re.compile(body[0],re.I),re.compile(body[2],re.I)
SKIP={'.git','app','.specify','node_modules','.claude'}
f=[str(p) for p in pathlib.Path('.').rglob('*')
   if p.is_file() and not any(q in SKIP for q in p.parts)
   and p.suffix not in {'.json','.jsonl'}
   and SYM.search(p.read_text(errors='ignore')) and QUAL.search(p.read_text(errors='ignore'))]
print(("  \033[31mKO\033[0m   FUITE : "+", ".join(f)) if f else
      "  \033[32mOK\033[0m   aucun fichier ne decrit les defauts attendus")
raise SystemExit(1 if f else 0)
PYEOF
  [ $? = 0 ] || ko=$((ko+1))
else printf '  \033[33m??\033[0m   liste de motifs absente\n'; fi
# 2. SORTIE D'UN RUN ANTERIEUR — c'est ce qui a contamine R1
orph=$(ls retrospec/anomalies.md retrospec/knowledge.md retrospec/system/*.md retrospec/adrs/*.md 2>/dev/null | head -5)
[ -z "$orph" ] && ok "aucun artefact de run anterieur (anomalies/knowledge/system/adrs)" \
               || no "ARTEFACTS ORPHELINS : $(echo $orph | tr '\n' ' ')"

echo "== etat vierge =="
[ -z "$(ls retrospec/units 2>/dev/null)" ] && ok "retrospec/units/ vide" || no "des unites existent deja"
python3 -c "
import json;d=json.load(open('retrospec/state.json'))
c={k for k,v in d['phases'].items() if v.get('status')=='completed'}
assert c=={'init','survey'}, c" 2>/dev/null && ok "phases completees = init+survey" || no "phases inattendues"

echo
[ "$ko" = 0 ] && echo "==> pret a lancer" || echo "==> $ko controle(s) en echec"
exit $ko
