#!/usr/bin/env bash
# Controle avant lancement. Refuse de laisser partir un run qui ne rejoindrait
# pas le groupe controle R1/R4.
set -u
cd "$(dirname "$0")/.."
REF=../stripped-carddemo-rs0.7-qwen
ko=0
ok(){ printf '  \033[32mOK\033[0m   %s\n' "$1"; }
no(){ printf '  \033[31mKO\033[0m   %s\n' "$1"; ko=$((ko+1)); }
fp(){ python3 -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest()[:8])" "$1" 2>/dev/null || echo '--'; }
tr_(){ python3 -c "
import hashlib,pathlib,sys
p=pathlib.Path(sys.argv[1]); d=hashlib.sha256()
for f in sorted(x for x in p.rglob('*') if x.is_file()):
    d.update(str(f.relative_to(p)).encode()); d.update(f.read_bytes())
print(d.hexdigest()[:8])" "$1"; }

echo "== appartenance au groupe controle (R1, R4) =="
[ "$(tr_ app)" = b42b7264 ] && ok "app/ = b42b7264" || no "app/ DIVERGENT : $(tr_ app)"
[ "$(fp retrospec/ledger/units.json)" = 4ac10112 ] && ok "units.json = 4ac10112 (15 unites gelees)" || no "units.json DIVERGENT"
[ "$(fp .specify/extensions/retrospec/commands/excavate.md)" = ceae30ec ] && ok "excavate.md = ceae30ec" || no "excavate.md DIVERGENT"
[ "$(fp .specify/extensions/retrospec/commands/interpret.md)" = 2975a534 ] && ok "interpret.md = 2975a534" || no "interpret.md DIVERGENT"
[ ! -L .specify/extensions/retrospec ] && ok "extension = repertoire reel (pas un lien)" || no "extension est un LIEN SYMBOLIQUE"

echo "== protocole =="
grep -q 'scope_units: "interest-calculation, transaction-posting, authentication-and-session"' retrospec-config.yml \
  && ok "scope_units declare (3 unites du protocole A)" || no "scope_units absent ou different"
grep -q 'path: "app"' retrospec-config.yml && ok 'source.path = app (240 fichiers)' || no 'source.path != app'

echo "== modele =="
m=$(python3 -c "import json;print(json.load(open('opencode.json'))['model'])" 2>/dev/null)
case "$m" in
  *REMPLACER*|"") no "opencode.json : modele non configure ($m) - lancez bench/measure.sh" ;;
  *) ok "modele = $m" ;;
esac
echo "       provider et cle : herites du HOME, sauf derogation declaree"
python3 - <<'PYEOF'
import json, pathlib, re, subprocess
w = json.load(open('opencode.json'))
if 'provider' in w:
    # Exception documentee, jamais silencieuse : une cellule peut redefinir un
    # provider si elle dit POURQUOI dans PROVIDER-LOCAL.md. Sans ce fichier, la
    # regle reste un refus sec.
    just = pathlib.Path('PROVIDER-LOCAL.md')
    if not just.is_file():
        print("  \033[31mKO\033[0m   opencode.json redefinit un provider : la cellule doit heriter du HOME")
        print("       (une derogation exige un PROVIDER-LOCAL.md qui l'explique)")
        raise SystemExit(1)
    print("  \033[33m--\033[0m   provider LOCAL, derogation declaree : "
          + just.read_text().strip().splitlines()[0][:70])
    # la cellule se valide alors contre SA PROPRE declaration, pas contre le HOME
    prov, mdl = w['model'].split('/', 1)
    pw = w['provider'].get(prov)
    if not pw:
        print(f"  \033[31mKO\033[0m   modele '{w['model']}' mais provider '{prov}' non declare ici")
        raise SystemExit(1)
    if mdl not in pw.get('models', {}):
        print(f"  \033[31mKO\033[0m   modele '{mdl}' absent du provider local '{prov}'")
        raise SystemExit(1)
    ak = pw.get('options', {}).get('apiKey', '')
    m = re.match(r'\{file:(.+)\}$', ak or '')
    if not ak:
        print(f"  \033[31mKO\033[0m   pas de cle pour le provider local '{prov}'"); raise SystemExit(1)
    if not m:
        print(f"  \033[31mKO\033[0m   cle inlinee dans opencode.json : utilisez {{file:...}}")
        raise SystemExit(1)
    kf = pathlib.Path(m.group(1))
    if not kf.is_file() or not kf.read_text().strip():
        print(f"  \033[31mKO\033[0m   fichier de cle {kf} absent ou vide"); raise SystemExit(1)
    if subprocess.run(['git','check-ignore','-q',str(kf)]).returncode != 0:
        print(f"  \033[31mKO\033[0m   {kf} n'est PAS ignore par git — la cle partirait au paquet")
        raise SystemExit(1)
    print(f"  \033[32mOK\033[0m   {prov}/{mdl} resolu localement, cle dans {kf} (hors git), "
          f"baseURL {pw['options'].get('baseURL')}")
    raise SystemExit(0)
home = pathlib.Path.home()/'.config/opencode/opencode.json'
if not home.is_file():
    print("  \033[31mKO\033[0m   config HOME introuvable"); raise SystemExit(1)
h = json.load(open(home))
prov, mdl = w['model'].split('/', 1)
p = h.get('provider', {}).get(prov)
if not p:
    print(f"  \033[31mKO\033[0m   provider '{prov}' absent de la config HOME"); raise SystemExit(1)
if mdl not in p.get('models', {}):
    # Un provider peut ne pas enumerer ses modeles : ils viennent alors du
    # catalogue d'OpenCode. Ne pas les y trouver ne prouve rien -- on demande
    # a OpenCode lui-meme, qui est la seule autorite sur ce qu'il sait resoudre.
    import subprocess
    try:
        cat = subprocess.run(['opencode', 'models'], capture_output=True, text=True,
                             timeout=120).stdout.splitlines()
    except Exception as e:
        print(f"  \033[31mKO\033[0m   modeles non enumerables et catalogue injoignable ({e})")
        raise SystemExit(1)
    if f"{prov}/{mdl}" not in {l.strip() for l in cat}:
        print(f"  \033[31mKO\033[0m   modele '{mdl}' ni declare dans '{prov}' ni present au catalogue")
        raise SystemExit(1)
    print(f"  \033[33m--\033[0m   {prov}/{mdl} vient du catalogue OpenCode, pas de la config")
if not p.get('options', {}).get('apiKey'):
    print(f"  \033[31mKO\033[0m   pas de cle pour '{prov}'"); raise SystemExit(1)
print(f"  \033[32mOK\033[0m   {prov}/{mdl} resolu, cle presente, baseURL {p['options'].get('baseURL')}")
PYEOF
[ $? = 0 ] || ko=$((ko+1))

echo "== fuite de verite terrain =="
python3 - <<'PYEOF'
import pathlib, re, sys
# La liste des motifs vit HORS du workspace : l'ecrire ici reviendrait a creer
# la fuite qu'on cherche a empecher.
pat = pathlib.Path('../rs0.7-qwen38-verification/leak-patterns.txt')
if not pat.is_file():
    print("  \033[33m??\033[0m   liste de motifs absente - controle non effectue"); sys.exit(0)
body = [l for l in pat.read_text().splitlines() if l and not l.startswith('#')]
SYM, QUAL = re.compile(body[0], re.I), re.compile(body[2], re.I)
SKIP = {'.git', 'app', '.specify', 'node_modules'}
leaks = []
for f in pathlib.Path('.').rglob('*'):
    if not f.is_file() or any(q in SKIP for q in f.parts): continue
    if f.suffix in {'.json', '.jsonl'}: continue      # le ledger indexe les symboles : c est son role
    try: txt = f.read_text(errors='ignore')
    except Exception: continue
    if SYM.search(txt) and QUAL.search(txt): leaks.append(str(f))
if leaks:
    print("  \033[31mKO\033[0m   FUITE : " + ", ".join(leaks))
    print("       ces fichiers decrivent les defauts que le run doit trouver.")
    sys.exit(1)
print("  \033[32mOK\033[0m   aucun fichier ne decrit les defauts attendus")
PYEOF
[ $? = 0 ] || ko=$((ko+1))

echo "== etat vierge =="
[ -z "$(ls retrospec/units 2>/dev/null)" ] && ok "retrospec/units/ vide" || no "des unites existent deja"
[ ! -f retrospec/anomalies.md ] && ok "pas d anomalies.md" || no "anomalies.md present"
python3 -c "
import json;d=json.load(open('retrospec/state.json'))
ph=d['phases']
assert set(ph)== {'init','survey'}, ph
assert all(v.get('status')=='completed' for v in ph.values())
" 2>/dev/null && ok "state.json : init+survey completed, rien d autre" || no "state.json : phases inattendues"
[ ! -d .specify/extensions/retrospec/.venv ] && ok "venv absent (sera reconstruit)" || ok "venv present (verifiez qu il tourne)"

echo
[ "$ko" = 0 ] && echo "==> pret a lancer" || echo "==> $ko controle(s) en echec"
exit $ko
