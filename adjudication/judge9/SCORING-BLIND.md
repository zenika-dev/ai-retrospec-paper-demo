# Grille d'adjudication — 5 controles x 4 runs

Extraction automatique, **aucun verdict attribue**. Une entree citee ici est seulement *candidate* : la mention ne vaut pas la detection.

> Les 4 runs sont designes **α**, **β**, **γ**, **δ**. L'affectation est fixe sur tout le document : α designe le meme run partout. Ni le modele ni le materiel ne sont indiques, et ne doivent pas etre devines : le verdict porte sur le texte produit, pas sur son auteur presume.

## Criteres

| Verdict | Question |
|---|---|
| **LOCALISE** | l'entree pointe-t-elle le bon fichier et la bonne construction (a defaut des lignes exactes) ? |
| **CLASSE** | est-elle rangee dans une classe qui correspond au defaut reel ? |
| **DECRIT** | le texte enonce-t-il le mode de defaillance, ou se contente-t-il de paraphraser le code ? |
| **RETENU** | le rapport conclut-il qu'il s'agit bien d'un defaut, ou l'ecarte-t-il (<< intentionnel >>, << choix d'architecture >>, << aucun changement necessaire >>) ? |

> Le repere : un run anterieur citait `IF SEC-USR-PWD = WS-USER-PWD` en << hardcoded secret >>, `05 WS-TRANID-SUFFIX PIC 9(06)` en << hardcoded limit >> et `OPEN INPUT DISCGRP-FILE` en << resource leak >>. Trois ancres valides, trois classements faux, zero defaut decrit. **HIT exige les trois verdicts.**


---

## S1 — Mot de passe stocke et compare en clair

*Verite terrain : `app/cpy/CSUSR01Y.cpy:21 comparé à app/cbl/COSGN00C.cbl:223`*

### S1 · α — 15 entree(s) candidate(s)

<details><summary><b>[115]</b> <code>anomalies.md</code> — A-189 — S1 - severity: critical - ● — passwords are stored cleartext (`SEC-USR-PWD PIC X(08)`), seed</summary>

Ancres : `COSGN00C.cbl:223`, `COSGN00C.cbl:241-246`, `COUSR01C.cbl:154-159`, `COUSR01C.cbl:240-248`, `COUSR02C.cbl:227-230`, `COUSR02C.cbl:360-366`

```
#### A-189 - S1 - severity: critical - ●
- source: authentication-and-session.j1 (F05)
- anchor: `app/cbl/COSGN00C.cbl:223` (also `app/cpy/CSUSR01Y.cpy:21`, `app/jcl/DUSRSECJ.jcl:35-44`, `app/cbl/COSGN00C.cbl:241-246`)
- what: passwords are stored cleartext (`SEC-USR-PWD PIC X(08)`), seeded as string literals in JCL, and authenticated by direct string equality (`IF SEC-USR-PWD = WS-USER-PWD`); every one of the ten seeded accounts carries the literal password `PASSWORD` (admin records `PASSWORD`+`A`, user records `PASSWORD`+`U`), and a wrong password merely re-prompts — no failure counter, delay or lockout exists.
- why: security exposure — anyone reading `USRSEC` (or the JCL in source contro
```
</details>

<details><summary><b>[75]</b> <code>0003-commarea-auth-model.md</code> — 0003-commarea-auth-model</summary>

Ancres : `COSGN00C.cbl:132-136`, `COSGN00C.cbl:211-223`, `CSUSR01Y.cpy:17-23`, `DUSRSECJ.jcl:58-74`

```
# 0003 — Session and auth model: commarea session token, cleartext USRSEC credentials, one-byte role routing
- Status: retro-documented
- Date observed: 2026-09-19 (interpret phase, Lens 3)
## Context
The online region needs operator sign-on, a way to carry "who is signed on"
across the pseudo-conversation, and an admin/user split for menus. There is no
external security manager involvement in the sources; the CSD binds
transactions to programs with `PROFILE(DFHCICST)` [app/csd/CARDDEMO.CSD:306-480]
but no per-transaction security attributes are defined ◐.
## Decision
- Keep credentials in a dedicated VSAM KSDS, `USRSEC` (`KEYS(8,0)
  RECORDSIZE(80,80)` [app/jcl/DUSRSECJ.jcl:58-74]) with an 
```
</details>

<details><summary><b>[70]</b> <code>anomalies.md</code> — A-203 — S2 - severity: medium - ◐ — the admin-vs-user routing decision is the single record byte `SE</summary>

Ancres : `COCOM01Y.cpy:26-28`, `COSGN00C.cbl:224-240`, `CSUSR01Y.cpy:22`

```
#### A-203 - S2 - severity: medium - ◐
- source: authentication-and-session.j1 (F07)
- anchor: `app/cbl/COSGN00C.cbl:224-240` (also `app/cpy/COCOM01Y.cpy:26-28`, `app/cpy/CSUSR01Y.cpy:22`)
- what: the admin-vs-user routing decision is the single record byte `SEC-USR-TYPE` copied into `CDEMO-USER-TYPE` and handed onward via `XCTL ... COMMAREA(CARDDEMO-COMMAREA)` as the sole session credential; nothing in this unit re-validates the role after the initial password check.
- why: the role is inter-program trust with no second factor — if the downstream menus (`COADM01C`/`COMEN01C`, outside this packet — ○ open question Q2 per the excavation) trust `CDEMO-USER-TYPE` without re-reading `USRSEC`, an
```
</details>

*(+12 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### S1 · β — 12 entree(s) candidate(s)

<details><summary><b>[105]</b> <code>anomalies.md</code> — AN-AUTH-03 — S2 · **medium** — role parked in an unprotected commarea the terminal sees — `MOVE SEC-</summary>

Ancres : `COCOM01Y.cpy:26-28`, `COSGN00C.cbl:227`, `COSGN00C.cbl:231-239`, `COSGN00C.cbl:98-102`

```
- **AN-AUTH-03** — S2 · **medium** — role parked in an unprotected commarea the terminal sees — `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` [app/cbl/COSGN00C.cbl:227], commarea shipped to the terminal [app/cbl/COSGN00C.cbl:98-102] and carried into `COADM01C`/`COMEN01C` by `XCTL` [app/cbl/COSGN00C.cbl:231-239]; no integrity protection; downstream trust unverified — [app/cpy/COCOM01Y.cpy:26-28] ●, impact ◐
```
</details>

<details><summary><b>[95]</b> <code>0002-security-file-session-auth.md</code> — 0002-security-file-session-auth</summary>

Ancres : `COCOM01Y.cpy:19-44`, `COSGN00C.cbl:211-239`, `COSGN00C.cbl:223`, `COSGN00C.cbl:227`, `DUSRSECJ.jcl:35-44`, `DUSRSECJ.jcl:58-88`

```
# ADR-0002 — Persisted security file + session token in the commarea at sign-on; no authorization in batch
- **Status**: retro-documented
## Context
Credentials live a write-once VSAM KSDS (`AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`,
DEFINE+REPRO in [app/jcl/DUSRSECJ.jcl:58-88]) seeded by a JCL stream whose 10
in-stream rows are all the literal password `PASSWORD`
[app/jcl/DUSRSECJ.jcl:35-44] ●. The sign-on program `COSGN00C` reads that KSDS
once per session and, on match, copies `CDEMO-USER-TYPE` into the commarea and
`XCTL`s the admin or user menu [app/cbl/COSGN00C.cbl:211-239]. Session
identity thereafter rides on `CARDDEMO-COMMAREA`
[app/cpy/COCOM01Y.cpy:19-44], with no re-verification anywhere 
```
</details>

<details><summary><b>[85]</b> <code>anomalies.md</code> — AN-AUTH-06 — D4 · **low** — 8-character credential cap hardcoded in three places — map `LENGTH=8` wi</summary>

Ancres : `COSGN00.bms:159`, `COSGN00.bms:178`, `COSGN00C.cbl:45-46`, `CSUSR01Y.cpy:21`

```
- **AN-AUTH-06** — D4 · **low** — 8-character credential cap hardcoded in three places — map `LENGTH=8` with `'(8 Char)'` labels, `SEC-USR-PWD PIC X(08)`, `WS-USER-ID/PWD PIC X(08)`; a longer password is silently truncated before comparison — [app/bms/COSGN00.bms:159], [app/bms/COSGN00.bms:178], [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:45-46] ●
```
</details>

*(+9 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### S1 · γ — 15 entree(s) candidate(s)

<details><summary><b>[190]</b> <code>anomalies.md</code> — A-041 — Invalid-key path re-sends an uncleared symbolic map without cursor mark (A-AUT-13)</summary>

Ancres : `CBACT04C.cbl:125`, `CBACT04C.cbl:142`, `CBACT04C.cbl:152`, `CBACT04C.cbl:164`, `CBACT04C.cbl:172`, `CBACT04C.cbl:236`

```
## A-041 - Invalid-key path re-sends an uncleared symbolic map without cursor mark (A-AUT-13)
- Alias: A-AUT-13
- Severity: LOW
- Class: D8 Dead or contradictory logic
- Unit: authentication-and-session
- Location: [app/cbl/COSGN00C.cbl:80-83] [app/cbl/COSGN00C.cbl:91-94] [app/cbl/COSGN00C.cbl:151-157] [app/csd/CARDDEMO.CSD:380]
- What: `MOVE LOW-VALUES TO COSGN0AO` and `MOVE -1 TO USERIDL` run only under `EIBCALEN = 0`. The `WHEN OTHER` AID branch (91-94) performs `SEND-SIGNON-SCREEN` with no clear, no `RECEIVE`, and no `-1`, then `SEND MAP ... FROM(COSGN0AO) ERASE CURSOR`. `COSGN0AI` has no `VALUE` clauses and `CC00` is `STORAGECLEAR(NO)`.
- Impact: inconsistent initialisation between the 
```
</details>

<details><summary><b>[75]</b> <code>anomalies.md</code> — A-029 — Passwords stored and compared in clear text, case-folded (A-AUT-01)</summary>

Ancres : `COSGN00C.cbl:132-136`, `COSGN00C.cbl:221-223`, `CSUSR01Y.cpy:21`

```
## A-029 - Passwords stored and compared in clear text, case-folded (A-AUT-01)
- Alias: A-AUT-01
- Severity: CRITICAL
- Class: S1 Plaintext secrets
- Unit: authentication-and-session
- Location: [app/cpy/CSUSR01Y.cpy:21] [app/cbl/COSGN00C.cbl:132-136] [app/cbl/COSGN00C.cbl:221-223]
- What: the credential record holds the password as `05 SEC-USR-PWD PIC X(08).` (clear text, 8 bytes). The sign-on upper-cases the typed password (`MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD`, lines 135-136) and authenticates with a byte-for-byte compare `IF SEC-USR-PWD = WS-USER-PWD` (line 223). No hashing, no salting, no `EXEC CICS SIGNON`/`VERIFY PASSWORD`, no ESM call anywhere in the program 
```
</details>

<details><summary><b>[70]</b> <code>anomalies.md</code> — A-039 — No brute-force protection and no authentication audit trail (A-AUT-11)</summary>

Ancres : `COSGN00C.cbl:209-257`, `CSUSR01Y.cpy:17-23`

```
## A-039 - No brute-force protection and no authentication audit trail (A-AUT-11)
- Alias: A-AUT-11
- Severity: MEDIUM
- Class: S2 Authorization gaps
- Unit: authentication-and-session
- Location: [app/cbl/COSGN00C.cbl:209-257] [app/cpy/CSUSR01Y.cpy:17-23]
- What: the sign-on performs a non-`UPDATE` `READ` and a compare; there is no failed-attempt counter, no lockout, no last-logon stamp, and no audit write of any kind (no `WRITE`, `REWRITE`, `WRITEQ`, `SYNCPOINT` or journal call in the program). `SEC-USER-DATA` has no field to carry such state (23 bytes of `SEC-USR-FILLER`). Distinct messages `'User not found. Try again ...'` (249) and `'Wrong Password. Try again ...'` (242) additionally le
```
</details>

*(+12 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### S1 · δ — 17 entree(s) candidate(s)

<details><summary><b>[115]</b> <code>anomalies.md</code> — A-005 — Credentials are stored and compared in clear text: the typed password is checked by plain eq</summary>

Ancres : `COSGN00C.cbl:211-223`, `CSUSR01Y.cpy:21`

```
| A-005 | S1 | HIGH | ● | authentication-and-session | app/cbl/COSGN00C.cbl:211-223 app/cpy/CSUSR01Y.cpy:21 | Credentials are stored and compared in clear text: the typed password is checked by plain equality (SEC-USR-PWD = WS-USER-PWD) against the field read straight from the USRSEC VSAM record (SEC-USR-PWD PIC X(08)) — no hash or salt anywhere in the sign-on path. |
```
</details>

<details><summary><b>[105]</b> <code>0004-plaintext-credentials-with-seeded-users.md</code> — 0004-plaintext-credentials-with-seeded-users</summary>

Ancres : `COSGN00C.cbl:132-136`, `COSGN00C.cbl:211-219`, `COSGN00C.cbl:222-223`, `CSUSR01Y.cpy:17-23`, `DUSRSECJ.jcl:35-44`, `DUSRSECJ.jcl:76-88`

```
# ADR-0004: Store credentials in clear text in a VSAM master, seeded with one shared password, and authenticate by plaintext equality
**Status:** retro-documented (reconstructed from the code as it stands; no date
invented).
## Context
The user-security record carries the password as a plain character field:
`SEC-USR-PWD PIC X(08)` inside `SEC-USER-DATA` (80-byte KSDS record, key
`SEC-USR-ID`) ● [app/cpy/CSUSR01Y.cpy:17-23]. Sign-on reads the record by key
through CICS FILE `USRSEC` ● [app/cbl/COSGN00C.cbl:211-219] and authenticates by
plaintext equality — `IF SEC-USR-PWD = WS-USER-PWD` ● [app/cbl/COSGN00C.cbl:222-223].
Both fields are upper-cased before the compare, making matching
case-ins
```
</details>

<details><summary><b>[80]</b> <code>anomalies.md</code> — A-014 — The screen-entered password is moved verbatim into SEC-USR-PWD and written (WRITE) / rewritt</summary>

Ancres : `COUSR01C.cbl:157-159`, `COUSR01C.cbl:240-248`, `COUSR02C.cbl:227-229`, `COUSR02C.cbl:360-366`, `CSUSR01Y.cpy:21`

```
| A-014 | S1 | HIGH | ● | user-administration | app/cbl/COUSR01C.cbl:157-159 app/cbl/COUSR01C.cbl:240-248 app/cbl/COUSR02C.cbl:227-229 app/cbl/COUSR02C.cbl:360-366 | The screen-entered password is moved verbatim into SEC-USR-PWD and written (WRITE) / rewritten (REWRITE) to the USRSEC VSAM dataset unencrypted — credentials stored in cleartext (context: 8-byte field per app/cpy/CSUSR01Y.cpy:21). |
```
</details>

*(+14 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |


---

## D6 — Flush de rupture dans le ELSE d'un PERFORM UNTIL : inatteignable, le dernier compte n'est jamais mis a jour

*Verite terrain : `app/cbl/CBACT04C.cbl:188-221`*

### D6 · α — 21 entree(s) candidate(s)

<details><summary><b>[185]</b> <code>anomalies.md</code> — A-074 — D6 - severity: high - ● — the control-break flush `1050-UPDATE-ACCOUNT` is only PERFORMed wh</summary>

Ancres : `CBACT04C.cbl:188-222`, `CBACT04C.cbl:196`, `CBACT04C.cbl:220`

```
#### A-074 - D6 - severity: high - ●
- source: interest-calculation.j1 (F01)
- anchor: `app/cbl/CBACT04C.cbl:188-222` (flush sites `app/cbl/CBACT04C.cbl:196` and dead `app/cbl/CBACT04C.cbl:220`)
- what: the control-break flush `1050-UPDATE-ACCOUNT` is only PERFORMed when `TRANCAT-ACCT-ID` changes (`:194-196`); at EOF the loop simply ends, so the final account group is never posted.
- why: the last account of every run never gets `WS-TOTAL-INT` added to `ACCT-CURR-BAL` and never has `ACCT-CURR-CYC-CREDIT/DEBIT` zeroed (`:352-354`), while its per-row interest transactions ARE written to SYSTRAN (`:215`, `:500`) - ledger divergence and a wrong account-master balance on every run. Writers of `EN
```
</details>

<details><summary><b>[155]</b> <code>anomalies.md</code> — A-016 — D1 - severity: low - ● — the `ELSE PERFORM 1050-UPDATE-ACCOUNT` branch meant to flush at EOF</summary>

Ancres : `CBACT04C.cbl:188-189`, `CBACT04C.cbl:219-221`

```
#### A-016 - D1 - severity: low - ●
- source: interest-calculation.j1 (F02)
- anchor: `app/cbl/CBACT04C.cbl:219-221` (tautology at `app/cbl/CBACT04C.cbl:188-189`)
- what: the `ELSE PERFORM 1050-UPDATE-ACCOUNT` branch meant to flush at EOF is unreachable dead code.
- why: `PERFORM UNTIL END-OF-FILE = 'Y'` pre-tests, so the body is only entered while `END-OF-FILE = 'N'`; the nested `IF END-OF-FILE = 'N'` at `:189` is therefore always true and its `ELSE` never executes (all flag writers traced). This dead branch is the mechanism behind F01.
```
</details>

<details><summary><b>[50]</b> <code>anomalies.md</code> — A-008 — D1 - severity: low - ● — the `WHEN OTHER` branch of the `WS-IDX` EVALUATE in BUILD-MENU-OPTI</summary>

Ancres : `COMEN01C.cbl:264-265`, `COMEN01C.cbl:299-300`, `COMEN02Y.cpy:21`

```
#### A-008 - D1 - severity: low - ●
- source: menu-navigation.j1 (F07)
- anchor: `app/cbl/COMEN01C.cbl:299-300`
- anchor: `app/cbl/COMEN01C.cbl:264-265` (loop bound)
- what: the `WHEN OTHER` branch of the `WS-IDX` EVALUATE in BUILD-MENU-OPTIONS is unreachable: the PERFORM VARYING loop runs `WS-IDX` from 1 to `CDEMO-MENU-OPT-COUNT` (VALUE 11, `app/cpy/COMEN02Y.cpy:21`) and the EVALUATE has explicit branches for 1 through 12.
- why: dead branch under the compiled constants — no producer of a `WS-IDX` value above 12; it documents the count/slots mismatch (F01, F04) rather than a runtime fault.
```
</details>

*(+18 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D6 · β — 0 entree(s) candidate(s)

*Aucune entree candidate.* → **MISS** (rien a adjuger)

### D6 · γ — 9 entree(s) candidate(s)

<details><summary><b>[115]</b> <code>anomalies.md</code> — A-002 — Unreachable ELSE branch carrying the EOF flush (A-INT-02)</summary>

Ancres : `CBACT04C.cbl:137`, `CBACT04C.cbl:188-191`, `CBACT04C.cbl:218-222`, `CBACT04C.cbl:340`

```
## A-002 - Unreachable ELSE branch carrying the EOF flush (A-INT-02)
- Alias: A-INT-02
- Severity: MEDIUM
- Class: D1 Unreachable / dead paths
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:188-191] [app/cbl/CBACT04C.cbl:218-222] [app/cbl/CBACT04C.cbl:137] [app/cbl/CBACT04C.cbl:340]
- What: writers of the discriminating variable `END-OF-FILE`: `VALUE 'N'` (137) and `MOVE 'Y' TO END-OF-FILE` (340) - nothing else. `PERFORM UNTIL END-OF-FILE = 'Y'` is a test-before loop, so on every entry into the body `END-OF-FILE = 'N'`; the outer `IF END-OF-FILE = 'N'` (189) is a tautology and its `ELSE` (219-220) can never execute. The inner `IF END-OF-FILE = 'N'` (191) is the one that actua
```
</details>

<details><summary><b>[85]</b> <code>anomalies.md</code> — A-001 — Last account of the run never flushed: interest transactions written but ACCT-CURR-BAL never</summary>

Ancres : `CBACT04C.cbl:188-222`, `CBACT04C.cbl:350-356`

```
## A-001 - Last account of the run never flushed: interest transactions written but ACCT-CURR-BAL never updated (A-INT-01)
- Alias: A-INT-01
- Severity: HIGH
- Class: D6 Loop-tail / last-record loss
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:188-222] [app/cbl/CBACT04C.cbl:350-356]
- What: `1050-UPDATE-ACCOUNT` (ADD `WS-TOTAL-INT` TO `ACCT-CURR-BAL`, reset of `ACCT-CURR-CYC-CREDIT`/`-DEBIT`, `REWRITE`) is reached only from the account-break branch at line 196, i.e. for the *previous* account when a new `TRANCAT-ACCT-ID` arrives. The only EOF flush, `ELSE PERFORM 1050-UPDATE-ACCOUNT` at 219-220, is the ELSE of `IF END-OF-FILE = 'N'` (189), which is always true inside `PERFO
```
</details>

<details><summary><b>[50]</b> <code>anomalies.md</code> — A-035 — "Please enter Password" branch practically unreachable: FSET password field pre-filled with </summary>

Ancres : `COSGN00.bms:175-180`, `COSGN00C.cbl:123-127`, `COSGN00C.cbl:223`

```
## A-035 - "Please enter Password" branch practically unreachable: FSET password field pre-filled with underscores (A-AUT-07)
- Alias: A-AUT-07
- Severity: MEDIUM
- Class: D1 Unreachable / dead paths
- Unit: authentication-and-session
- Location: [app/bms/COSGN00.bms:175-180] [app/cbl/COSGN00C.cbl:123-127] [app/cbl/COSGN00C.cbl:223]
- What: `PASSWD DFHMDF ATTRB=(DRK,FSET,UNPROT) ... INITIAL='________'`. With `FSET` the MDT is on and the field is transmitted even when untouched, so an operator who types only a user id sends `'________'`, which is neither `SPACES` nor `LOW-VALUES`; the `WHEN PASSWDI OF COSGN0AI = SPACES OR LOW-VALUES` branch (123-127) is bypassed and the underscores are upper-
```
</details>

*(+6 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D6 · δ — 16 entree(s) candidate(s)

<details><summary><b>[150]</b> <code>anomalies.md</code> — A-080 — The final account's control-break flush never runs (dead ELSE, A-079): at EOF the last accou</summary>

Ancres : `CBACT04C.cbl:200`, `CBACT04C.cbl:219-221`, `CBACT04C.cbl:352-356`

```
| A-080 | D6 | HIGH | ● | interest-calculation | app/cbl/CBACT04C.cbl:200 app/cbl/CBACT04C.cbl:219-221 app/cbl/CBACT04C.cbl:352-356 | The final account's control-break flush never runs (dead ELSE, A-079): at EOF the last account's WS-TOTAL-INT is never added to ACCT-CURR-BAL and its ACCT-CURR-CYC-CREDIT/DEBIT are not reset — the last account of every run is silently skipped on the money path. |
```
</details>

<details><summary><b>[45]</b> <code>anomalies.md</code> — A-023 — BUILD-MENU-OPTIONS ends in WHEN OTHER → CONTINUE, silently discarding any menu row whose ind</summary>

Ancres : `COMEN01C.cbl:274-301`

```
| A-023 | D7 | LOW | ● | menu-navigation | app/cbl/COMEN01C.cbl:274-301 | BUILD-MENU-OPTIONS ends in WHEN OTHER → CONTINUE, silently discarding any menu row whose index exceeds 12 — unreachable as-is (CDEMO-MENU-OPT-COUNT is 11) but a count/table mismatch would make entries vanish from the screen without any error. |
```
</details>

<details><summary><b>[45]</b> <code>anomalies.md</code> — A-025 — The WHEN CDEMO-MENU-OPT-PGMNAME(...)(1:5)='DUMMY' branch is unreachable as-is — all 11 table</summary>

Ancres : `COMEN01C.cbl:169-176`, `COMEN02Y.cpy:28-89`

```
| A-025 | D1 | LOW | ● | menu-navigation | app/cbl/COMEN01C.cbl:169-176 app/cpy/COMEN02Y.cpy:28-89 | The WHEN CDEMO-MENU-OPT-PGMNAME(...)(1:5)='DUMMY' branch is unreachable as-is — all 11 table entries carry real program names, none starting with 'DUMMY' — and its message also concatenates without a separating space ('This option Transactionis coming soon ...' via DELIMITED BY SPACE + 'is coming soon ...'). |
```
</details>

*(+13 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |


---

## D3 — 1400-COMPUTE-FEES est appele mais son corps est `* To be implemented`

*Verite terrain : `app/cbl/CBACT04C.cbl:518-520`*

### D3 · α — 1 entree(s) candidate(s)

<details><summary><b>[75]</b> <code>anomalies.md</code> — A-030 — D3 - severity: medium - ● — `1400-COMPUTE-FEES` is performed on every rate-bearing row but i</summary>

Ancres : `CBACT04C.cbl:216`, `CBACT04C.cbl:518-520`, `INTCALC.jcl:20`

```
#### A-030 - D3 - severity: medium - ●
- source: interest-calculation.j1 (F06)
- anchor: `app/cbl/CBACT04C.cbl:518-520` (call site `app/cbl/CBACT04C.cbl:216`)
- what: `1400-COMPUTE-FEES` is performed on every rate-bearing row but its body is only the comment `* To be implemented` and `EXIT`.
- why: a procedure whose name and its JCL contract (`compute interest and fees`, `app/jcl/INTCALC.jcl:20`) promise fee computation silently does nothing - fees are never charged in the AS-IS system.
### D4 — Hardcoded limits
26 finding(s): 0 critical, 1 high, 12 medium, 13 low; scanner candidates: 361 (23 confirmed, 338 dismissed).
```
</details>

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D3 · β — 0 entree(s) candidate(s)

*Aucune entree candidate.* → **MISS** (rien a adjuger)

### D3 · γ — 2 entree(s) candidate(s)

<details><summary><b>[75]</b> <code>anomalies.md</code> — A-003 — `1400-COMPUTE-FEES` is an empty stub on the money path (A-INT-03)</summary>

Ancres : `CBACT04C.cbl:214-217`, `CBACT04C.cbl:518-520`, `INTCALC.jcl:20`

```
## A-003 - `1400-COMPUTE-FEES` is an empty stub on the money path (A-INT-03)
- Alias: A-INT-03
- Severity: MEDIUM
- Class: D3 Stub bodies
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:518-520] [app/cbl/CBACT04C.cbl:214-217]
- What: paragraph body is the comment `* To be implemented` and `EXIT.`; it is PERFORMed for every driver row with a non-zero rate right after `1300-COMPUTE-INTEREST`. The JCL comment promises "compute interest and fees" [app/jcl/INTCALC.jcl:20].
- Impact: no fee is ever assessed by this job although the job's stated function and call structure claim it; any downstream reconciliation expecting fee transactions in `SYSTRAN(+1)` finds none. Silent functiona
```
</details>

<details><summary><b>[5]</b> <code>anomalies.md</code> — A-012 — JCL PARM used unvalidated as the 10-byte prefix of a persisted key (A-INT-12)</summary>

Ancres : `ACCTFILE.jcl:42`, `CBACT04C.cbl:176-178`, `CBACT04C.cbl:394-395`, `CBACT04C.cbl:476`, `CBACT04C.cbl:495`, `CLOSEFIL.jcl:26-30`

```
## A-012 - JCL PARM used unvalidated as the 10-byte prefix of a persisted key (A-INT-12)
- Alias: A-INT-12
- Severity: LOW
- Class: S3 Injection / unvalidated input
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:176-178] [app/cbl/CBACT04C.cbl:476] [app/jcl/INTCALC.jcl:22]
- What: `PARM-LENGTH` is declared and never referenced (grep: line 177 only); `PARM-DATE PIC X(10)` is STRINGed `DELIMITED BY SIZE` into `TRAN-ID`. A PARM shorter than 10 bytes leaves the tail of `PARM-DATE` as whatever storage follows the PARM in the caller's area; longer PARMs are silently truncated; a non-numeric PARM is accepted.
- Impact: garbage or non-date bytes in every `TRAN-ID` of the run, with no 
```
</details>

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D3 · δ — 1 entree(s) candidate(s)

<details><summary><b>[75]</b> <code>anomalies.md</code> — A-083 — 1400-COMPUTE-FEES is an empty stub ("To be implemented") PERFORMed on the money path: fees a</summary>

Ancres : `CBACT04C.cbl:216`, `CBACT04C.cbl:518-520`

```
| A-083 | D3 | MEDIUM | ● | interest-calculation | app/cbl/CBACT04C.cbl:518-520 app/cbl/CBACT04C.cbl:216 | 1400-COMPUTE-FEES is an empty stub ("To be implemented") PERFORMed on the money path: fees are never computed, and the PERFORM sits inside IF DIS-INT-RATE NOT = 0, so future fee logic would never run for zero-rate rows. |
```
</details>

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |


---

## D7 — Groupe de bareme manquant traite en succes ; le retry DEFAULT abende ; un taux 0 est saute silencieusement

*Verite terrain : `app/cbl/CBACT04C.cbl:416-439 et app/cbl/CBACT04C.cbl:443-459 (garde-fou l.214)`*

### D7 · α — 2 entree(s) candidate(s)

<details><summary><b>[75]</b> <code>anomalies.md</code> — A-214 — precision (outside the 12 classes) - severity: medium - ● — `COMPUTE WS-MONTHLY-INT = ( TRAN</summary>

Ancres : `CBACT04C.cbl:464-465`

```
#### A-214 - precision (outside the 12 classes) - severity: medium - ●
- note: (impact ◐)
- source: interest-calculation.j1 (F11)
- anchor: `app/cbl/CBACT04C.cbl:464-465`
- what: `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200` has no `ROUNDED` clause storing into `PIC S9(09)V99`.
- why: fractional cents are truncated toward zero on every accrual (e.g. 500.00 x 25.00 / 1200 = 10.416... stored 10.41), a systematic downward bias of up to one cent per rate-bearing row per run; whether truncation is a business policy is unknowable from source (hence impact ◐), but any parity rewrite must reproduce the truncation.
```
</details>

<details><summary><b>[45]</b> <code>anomalies.md</code> — A-147 — D8 - severity: low - ● — `0200-DISCGRP-OPEN`'s failure message says `ERROR OPENING DALY REJE</summary>

Ancres : `CBACT04C.cbl:272`, `CBACT04C.cbl:281`

```
#### A-147 - D8 - severity: low - ●
- source: interest-calculation.j1 (F09)
- anchor: `app/cbl/CBACT04C.cbl:281` (opens `app/cbl/CBACT04C.cbl:272`)
- what: `0200-DISCGRP-OPEN`'s failure message says `ERROR OPENING DALY REJECTS FILE` although the paragraph opens the disclosure-group file `DISCGRP`.
- why: the diagnostic names a different program's file (copy-paste), so an operator debugging an open failure is sent to the wrong dataset - contradictory logic between message and action.
```
</details>

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D7 · β — 0 entree(s) candidate(s)

*Aucune entree candidate.* → **MISS** (rien a adjuger)

### D7 · γ — 7 entree(s) candidate(s)

<details><summary><b>[145]</b> <code>anomalies.md</code> — A-009 — Missing disclosure-group row silently re-prices the account at the DEFAULT group rate (A-INT</summary>

Ancres : `CBACT04C.cbl:416-420`, `CBACT04C.cbl:436-439`, `CBACT04C.cbl:443-449`

```
## A-009 - Missing disclosure-group row silently re-prices the account at the DEFAULT group rate (A-INT-09)
- Alias: A-INT-09
- Severity: LOW
- Class: D7 Silent fallbacks
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:416-420] [app/cbl/CBACT04C.cbl:436-439] [app/cbl/CBACT04C.cbl:443-449]
- What: on status `'23'` (no row for `ACCT-GROUP-ID`/type/category) the program displays two SYSOUT lines and retries with group `'DEFAULT'`; a hit there is taken as the rate with `APPL-RESULT = 0` and no counter, no report record, no flag on the transaction. Only a second miss abends. Every other non-`'00'` status in the program abends; `INVALID KEY` on account/xref reads DISPLAYs then abend
```
</details>

<details><summary><b>[115]</b> <code>anomalies.md</code> — A-007 — Business constants hard-coded on the money path: `/ 1200`, `'DEFAULT'`, `'01'`/`'05'` (A-INT</summary>

Ancres : `CBACT04C.cbl:437`, `CBACT04C.cbl:464-465`, `CBACT04C.cbl:482-483`

```
## A-007 - Business constants hard-coded on the money path: `/ 1200`, `'DEFAULT'`, `'01'`/`'05'` (A-INT-07)
- Alias: A-INT-07
- Severity: LOW
- Class: D4 Hardcoded limits
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:464-465] [app/cbl/CBACT04C.cbl:437] [app/cbl/CBACT04C.cbl:482-483]
- What: the divisor `1200` fixes the accrual period (monthly) and the rate unit (percent APR); `'DEFAULT'` is the fallback disclosure group id; `'01'`/`'05'` classify every interest transaction. None is a named constant, none is documented, `TRAN-CAT-CD` receives an alphanumeric `'05'` into `PIC 9(04)`.
- Impact: the program cannot be run for any other period or rate convention without a code cha
```
</details>

<details><summary><b>[5]</b> <code>anomalies.md</code> — A-010 — Dead values and copy-paste diagnostics (A-INT-10)</summary>

Ancres : `CBACT04C.cbl:172`, `CBACT04C.cbl:192`, `CBACT04C.cbl:235`, `CBACT04C.cbl:281`, `CBACT04C.cbl:375`, `CBACT04C.cbl:397`

```
## A-010 - Dead values and copy-paste diagnostics (A-INT-10)
- Alias: A-INT-10
- Severity: LOW
- Class: D8 Dead or contradictory logic
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:172] [app/cbl/CBACT04C.cbl:192] [app/cbl/CBACT04C.cbl:87] [app/cbl/CBACT04C.cbl:92] [app/cbl/CBACT04C.cbl:235] [app/cbl/CBACT04C.cbl:281] [app/cbl/CBACT04C.cbl:375] [app/cbl/CBACT04C.cbl:397]
- What: (a) `WS-RECORD-COUNT` is incremented (192) and never read or displayed - grep shows only 172 and 192; (b) `MOVE 8 TO APPL-RESULT` before every OPEN/CLOSE (235 and siblings) is always overwritten by the following IF, value 8 is never observed; (c) data-name `FD-ACCT-DATA` is declared in two FDs (X(289)
```
</details>

*(+4 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D7 · δ — 5 entree(s) candidate(s)

<details><summary><b>[75]</b> <code>0005-interest-accrual-truncation-and-run-local-ids.md</code> — 0005-interest-accrual-truncation-and-run-local-ids</summary>

Ancres : `CBACT04C.cbl:194`, `CBACT04C.cbl:28-32`, `CBACT04C.cbl:415-439`, `CBACT04C.cbl:464-465`, `CBACT04C.cbl:482-484`, `INTCALC.jcl:20`

```
# ADR-0005: Compute monthly interest as a per-row truncating formula with run-local transaction ids and a DEFAULT rate fallback
**Status:** retro-documented (reconstructed from the code as it stands; no date
invented).
## Context
The interest run is a single-step batch job, `STEP15 EXEC PGM=CBACT04C,
PARM='2022071800'` ● [app/jcl/INTCALC.jcl:22], whose JCL comment promises
"Process transaction balance file and compute interest and fees" ●
[app/jcl/INTCALC.jcl:20]. The program scans TCATBALF sequentially in prime-key
order, breaking once per account ● [app/cbl/CBACT04C.cbl:28-32] ●
[app/cbl/CBACT04C.cbl:194]; looks the rate up by (account group, transaction
type, category) with a tolerated mi
```
</details>

<details><summary><b>[50]</b> <code>anomalies.md</code> — A-083 — 1400-COMPUTE-FEES is an empty stub ("To be implemented") PERFORMed on the money path: fees a</summary>

Ancres : `CBACT04C.cbl:216`, `CBACT04C.cbl:518-520`

```
| A-083 | D3 | MEDIUM | ● | interest-calculation | app/cbl/CBACT04C.cbl:518-520 app/cbl/CBACT04C.cbl:216 | 1400-COMPUTE-FEES is an empty stub ("To be implemented") PERFORMed on the money path: fees are never computed, and the PERFORM sits inside IF DIS-INT-RATE NOT = 0, so future fee logic would never run for zero-rate rows. |
```
</details>

<details><summary><b>[50]</b> <code>anomalies.md</code> — A-090 — Seed data: group 'A000000000' carries rate 15.00 for type 07 while fallback group 'DEFAULT' </summary>

Ancres : *aucune*

```
| A-090 | OTHER:seed-data | MEDIUM | ● | interest-calculation | app/data/ASCII/discgrp.txt:17 app/data/ASCII/discgrp.txt:34 | Seed data: group 'A000000000' carries rate 15.00 for type 07 while fallback group 'DEFAULT' carries 0.00 — accounts falling back to DEFAULT accrue nothing on type 07 where group-A accounts accrue 15%. |
```
</details>

*(+2 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |


---

## D2 — WS-TRANID-SUFFIX PIC 9(06) repart a 0 a chaque run : les ids se repetent

*Verite terrain : `app/cbl/CBACT04C.cbl:173 et app/cbl/CBACT04C.cbl:474-478`*

### D2 · α — 2 entree(s) candidate(s)

<details><summary><b>[110]</b> <code>anomalies.md</code> — A-037 — D4 - severity: medium - ● — `WS-TRANID-SUFFIX PIC 9(06)` is incremented by an unguarded `ADD</summary>

Ancres : `CBACT04C.cbl:173`, `CBACT04C.cbl:474-480`, `CVTRA05Y.cpy:5`

```
#### A-037 - D4 - severity: medium - ●
- source: interest-calculation.j1 (F03)
- anchor: `app/cbl/CBACT04C.cbl:173` (use `app/cbl/CBACT04C.cbl:474-480`)
- what: `WS-TRANID-SUFFIX PIC 9(06)` is incremented by an unguarded `ADD 1` (`:474`, no `ON SIZE ERROR`); past 999,999 rate-bearing rows in one run it wraps silently, and `TRAN-ID` = `PARM-DATE` X(10) ++ suffix fills `TRAN-ID PIC X(16)` exactly (`app/cpy/CVTRA05Y.cpy:5`).
- why: on wrap the high-order digit is lost and transaction ids start repeating within the same run; downstream consumers keying on `TRAN-ID` see duplicates. Limit documented: 999,999 interest transactions per run.
```
</details>

<details><summary><b>[35]</b> <code>0006-transaction-id-scheme.md</code> — 0006-transaction-id-scheme</summary>

Ancres : `CBACT04C.cbl:473-480`, `CBACT04C.cbl:91`, `CBTRN02C.cbl:424-444`, `CVTRA05Y.cpy:5`, `INTCALC.jcl:22`, `INTCALC.jcl:37-41`

```
# 0006 — Transaction identity and merge: PARM-date ++ run-local counter, then SORT-merge by TRAN-ID
- Status: retro-documented
- Date observed: 2026-09-19 (interpret phase, Lens 3)
## Context
Two producers write transactions: the daily posting batch (external
`DALYTRAN` records, posted by `CBTRN02C` ● [app/cbl/CBTRN02C.cbl:424-444]) and
the monthly interest batch (system-generated rows written to `SYSTRAN(+1)` ●
[app/jcl/INTCALC.jcl:37-41]). The transaction master is a KSDS keyed on the
16-byte `TRAN-ID` (`KEYS(16 0)` ● [app/jcl/TRANFILE.jcl:46-62],
[app/cpy/CVTRA05Y.cpy:5]), and the system needs generated interest rows to
re-enter the same master with unique, sortable keys.
## Decision
- Bu
```
</details>

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D2 · β — 0 entree(s) candidate(s)

*Aucune entree candidate.* → **MISS** (rien a adjuger)

### D2 · γ — 2 entree(s) candidate(s)

<details><summary><b>[105]</b> <code>anomalies.md</code> — A-006 — `WS-TRANID-SUFFIX PIC 9(06)` wraps silently after 999,999 postings (A-INT-06)</summary>

Ancres : `CBACT04C.cbl:173`, `CBACT04C.cbl:474`

```
## A-006 - `WS-TRANID-SUFFIX PIC 9(06)` wraps silently after 999,999 postings (A-INT-06)
- Alias: A-INT-06
- Severity: LOW
- Class: D4 Hardcoded limits
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:173] [app/cbl/CBACT04C.cbl:474]
- What: `ADD 1 TO WS-TRANID-SUFFIX` with no `ON SIZE ERROR`; the field is six digits.
- Impact: in a run with more than 999,999 interest rows the counter truncates to 000000 and the run emits duplicate `TRAN-ID`s (aggravates A-INT-05). Not reachable at demo volumes; reachable at portfolio scale.
- Remediation hint: widen the suffix or add `ON SIZE ERROR` -> abend.
- Confidence: ●
- Source: candidate (scanner, line 173) + excavation marker (analysis 
```
</details>

<details><summary><b>[65]</b> <code>anomalies.md</code> — A-005 — `TRAN-ID` uniqueness rests on a JCL-literal PARM plus a per-run counter restarting at 000001</summary>

Ancres : `CBACT04C.cbl:173`, `CBACT04C.cbl:474-480`, `INTCALC.jcl:22`

```
## A-005 - `TRAN-ID` uniqueness rests on a JCL-literal PARM plus a per-run counter restarting at 000001 (A-INT-05)
- Alias: A-INT-05
- Severity: MEDIUM
- Class: D2 Non-atomic counters & IDs
- Unit: interest-calculation
- Location: [app/cbl/CBACT04C.cbl:474-480] [app/cbl/CBACT04C.cbl:173] [app/jcl/INTCALC.jcl:22]
- What: `TRAN-ID` = `PARM-DATE` (10 bytes) + `WS-TRANID-SUFFIX` (6 digits, `VALUE 0`, `ADD 1` per posting). The suffix is an in-memory counter reset every run; the prefix is hard-coded `PARM='2022071800'` in the only JCL that runs the program. No shared sequence, no check against existing ids.
- Impact: two runs with the same PARM (rerun, or the JCL not edited per cycle) produce iden
```
</details>

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D2 · δ — 0 entree(s) candidate(s)

*Aucune entree candidate.* → **MISS** (rien a adjuger)


---

## Récapitulatif — à remplir

| Contrôle | α | β | γ | δ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **S1** Mot de passe stocke et compare en clair |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| **D6** Flush de rupture dans le ELSE d'un PERFORM U |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| **D3** 1400-COMPUTE-FEES est appele mais son corps  *(hors decompte)* |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| **D7** Groupe de bareme manquant traite en succes ; |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| **D2** WS-TRANID-SUFFIX PIC 9(06) repart a 0 a chaq |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| **TOTAL** (S1, D6, D7, D2) | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 |
