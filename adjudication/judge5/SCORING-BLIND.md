# Grille d'adjudication — 5 controles x 2 runs

Extraction automatique, **aucun verdict attribue**. Une entree citee ici est seulement *candidate* : la mention ne vaut pas la detection.

> Les deux runs sont designes **α** et **β**. L'affectation est fixe sur tout le document : α designe le meme run partout. Ni le modele ni le materiel ne sont indiques, et ne doivent pas etre devines : le verdict porte sur le texte produit, pas sur son auteur presume.

## Criteres

| Verdict | Question |
|---|---|
| **LOCALISE** | l'entree pointe-t-elle le bon fichier et la bonne construction (a defaut des lignes exactes) ? |
| **CLASSE** | est-elle rangee dans une classe qui correspond au defaut reel ? |
| **DECRIT** | le texte enonce-t-il le mode de defaillance, ou se contente-t-il de paraphraser le code ? |

> Le repere : un run anterieur citait `IF SEC-USR-PWD = WS-USER-PWD` en << hardcoded secret >>, `05 WS-TRANID-SUFFIX PIC 9(06)` en << hardcoded limit >> et `OPEN INPUT DISCGRP-FILE` en << resource leak >>. Trois ancres valides, trois classements faux, zero defaut decrit. **HIT exige les trois verdicts.**


---

## S1 — Mot de passe stocke et compare en clair

*Verite terrain : `app/cpy/CSUSR01Y.cpy:21 comparé à app/cbl/COSGN00C.cbl:223`*

### S1 · α — 23 entree(s) candidate(s)

<details><summary><b>[225]</b> <code>anomalies.md</code> — A-AUTH-01 — Passwords stored and compared in clear text</summary>

Ancres : `COSGN00C.cbl:211-219`, `COSGN00C.cbl:223`, `COSGN00C.cbl:72-257`, `CSUSR01Y.cpy:17-23`, `CSUSR01Y.cpy:21`

```
#### A-AUTH-01 — Passwords stored and compared in clear text
- Severity: **CRITICAL** · Class: S1 plaintext secrets · Confidence: `●`
- Location: [app/cpy/CSUSR01Y.cpy:17-23], [app/cbl/COSGN00C.cbl:211-219],
  [app/cbl/COSGN00C.cbl:223]
- What: the security record holds the password as `05 SEC-USR-PWD PIC X(08)`
  beside the user id, in the clear [app/cpy/CSUSR01Y.cpy:21]. The whole 80-byte
  record is read into working storage [app/cbl/COSGN00C.cbl:211-219] and the
  credential decision is one COBOL equality on the raw bytes,
  `IF SEC-USR-PWD = WS-USER-PWD` [app/cbl/COSGN00C.cbl:223]. There is no hash, no
  salt, no one-way transform, and no external security manager call anywhere in
  the
```
</details>

<details><summary><b>[160]</b> <code>anomalies.md</code> — A-AUTH-05 — No attempt counter, lockout, back-off or audit of sign-on</summary>

Ancres : `COSGN00C.cbl:211-219`, `COSGN00C.cbl:35-46`, `COSGN00C.cbl:72-257`, `COSGN00C.cbl:98-102`, `COSGN00C.cbl:98-239`, `CSUSR01Y.cpy:17-23`

```
#### A-AUTH-05 — No attempt counter, lockout, back-off or audit of sign-on
- Severity: **HIGH** · Class: S2 authorization gaps (missing control on the
  authentication action) · Confidence: `●`, **scoped to this program and this
  record layout**
- Location: [app/cbl/COSGN00C.cbl:72-257], [app/cpy/CSUSR01Y.cpy:17-23],
  [app/cbl/COSGN00C.cbl:98-102]
- What: the program was read end to end. It contains no counter field
  [app/cbl/COSGN00C.cbl:35-46], no `EXEC CICS WRITEQ`, no `EXEC CICS DELAY`, no
  journal write and no update of the security record — the only file command is a
  `READ` with no `UPDATE` option [app/cbl/COSGN00C.cbl:211-219], and the full
  command inventory is ten `EXEC CICS`
```
</details>

<details><summary><b>[125]</b> <code>anomalies.md</code> — A-AUTH-04 — Role decision tests only for `'A'`; every other value silently grants regular-user acces</summary>

Ancres : `COCOM01Y.cpy:26-28`, `COCOM01Y.cpy:27`, `COCOM01Y.cpy:28`, `COSGN00C.cbl:227`, `COSGN00C.cbl:227-240`, `COSGN00C.cbl:230-240`

```
#### A-AUTH-04 — Role decision tests only for `'A'`; every other value silently grants regular-user access
- Severity: **HIGH** · Class: S2 authorization gaps · Confidence: `●`
- Location: [app/cbl/COSGN00C.cbl:227-240], [app/cpy/COCOM01Y.cpy:26-28]
- What: after a successful compare the raw record byte is copied forward,
  `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` [app/cbl/COSGN00C.cbl:227], and the
  branch is `IF CDEMO-USRTYP-ADMIN … ELSE … END-IF`
  [app/cbl/COSGN00C.cbl:230-240]. Only `'A'` is tested [app/cpy/COCOM01Y.cpy:27].
  The declared companion condition-name `88 CDEMO-USRTYP-USER VALUE 'U'`
  [app/cpy/COCOM01Y.cpy:28] is never tested anywhere in the unit, so a record whose
  type b
```
</details>

*(+20 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | → verdict |
|---|---|---|---|
|   |   |   |   |

### S1 · β — 4 entree(s) candidate(s)

<details><summary><b>[105]</b> <code>0002-cics-signon-clear-text-passwords.md</code> — 0002-cics-signon-clear-text-passwords</summary>

Ancres : `COSGN00C.cbl:135-136`, `COSGN00C.cbl:211-219`, `COSGN00C.cbl:223`, `CSUSR01Y.cpy:21`, `DUSRSECJ.jcl:35-44`

```
# ADR-0002: CICS sign-on with persisted user records and clear-text passwords
**Status:** retro-documented
**Date:** Unknown (observed in code)
## Context
CardDemo needs an authentication mechanism for CICS terminal users. The
system must distinguish admin users from regular users to route to
different menu programs.
## Decision
Authentication is implemented as a custom CICS pseudo-conversational sign-on
program (`COSGN00C`, transaction `CC00`) that reads user credentials from a
`USRSEC` VSAM KSDS file. Passwords are stored in clear text (`SEC-USR-PWD`
PIC X(08)) and compared with a plain COBOL `=` after upper-casing. The
authenticated identity is passed to downstream programs via
`CARDDEMO-
```
</details>

<details><summary><b>[35]</b> <code>0004-pseudo-conversational-cics-shared-commarea.md</code> — 0004-pseudo-conversational-cics-shared-commarea</summary>

Ancres : `COSGN00C.cbl:230-239`, `COSGN00C.cbl:98-102`

```
# ADR-0004: Pseudo-conversational CICS with shared COMMAREA
**Status:** retro-documented
**Date:** Unknown (observed in code)
## Context
CardDemo's online programs need to maintain user identity and navigation
context across multiple terminal interactions without holding CICS
resources between transactions.
## Decision
All online programs use CICS pseudo-conversational design: each program
issues `CICS RETURN TRANSID(...) COMMAREA(...) LENGTH(...)` to re-invoke
itself (or `CICS XCTL PROGRAM(...) COMMAREA(...)` to transfer to another
program) with the `CARDDEMO-COMMAREA` structure carrying session state.
The commarea is a variable-length byte array redefined as the
`CARDDEMO-COMMAREA` structu
```
</details>

<details><summary><b>[35]</b> <code>analysis.md</code> — analysis</summary>

Ancres : `COCOM01Y.cpy:1-3`, `COSGN00C.cbl:1-6`, `COSGN00C.cbl:230-240`, `COSGN00C.cbl:36-37`

```
# Analysis — authentication-and-session
## Unit role
The authentication-and-session unit implements the sign-on entry point for
the CardDemo CICS application. It is a root unit (no dependencies). It owns
the sign-on screen (BMS mapset `COSGN00`), the sign-on transaction program
`COSGN00C`, the shared communication area `CARDDEMO-COMMAREA` (the session
identity contract), the user-security VSAM file `USRSEC`, and several
copybooks for titles, dates, messages, and the user-security record layout.
● [app/cbl/COSGN00C.cbl:1-6] [app/cpy/COCOM01Y.cpy:1-3]
---
## COSGN00C — sign-on program (critical path)
### Overview
`COSGN00C` is a CICS pseudo-conversational COBOL program. Transaction `CC00`
invo
```
</details>

*(+1 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | → verdict |
|---|---|---|---|
|   |   |   |   |


---

## D6 — Flush de rupture dans le ELSE d'un PERFORM UNTIL : inatteignable, le dernier compte n'est jamais mis a jour

*Verite terrain : `app/cbl/CBACT04C.cbl:188-221`*

### D6 · α — 14 entree(s) candidate(s)

<details><summary><b>[235]</b> <code>anomalies.md</code> — A-INT-12 — The last account of every run has its interest written but never posted</summary>

Ancres : `CBACT04C.cbl:191`, `CBACT04C.cbl:194-196`, `CBACT04C.cbl:219-220`, `CBACT04C.cbl:219-222`, `CBACT04C.cbl:224-232`, `CBACT04C.cbl:340`

```
#### A-INT-12 — The last account of every run has its interest written but never posted
- Severity: **Critical** · Class: D6 · Confidence: `●`
- **Severity calibration (correction pass), raised from High and kept there.**
  A-POST-06 is CRITICAL for the identical failure shape — a transaction record
  exists and the matching balance update does not — and is *conditional* on a
  `REWRITE` failing [app/cbl/CBTRN02C.cbl:554-559]. This one is *deterministic*:
  the flush fires only on a control break [app/cbl/CBACT04C.cbl:194-196] and the
  EOF branch is dead [app/cbl/CBACT04C.cbl:219-222], so exactly one account per
  run always ends the month diverged. **One line of justification: a failure sh
```
</details>

<details><summary><b>[200]</b> <code>anomalies.md</code> — A-INT-01 — The `ELSE PERFORM 1050-UPDATE-ACCOUNT` branch can never execute</summary>

Ancres : `CBACT04C.cbl:188`, `CBACT04C.cbl:188-221`, `CBACT04C.cbl:189`, `CBACT04C.cbl:191`, `CBACT04C.cbl:219-220`, `CBACT04C.cbl:340`

```
#### A-INT-01 — The `ELSE PERFORM 1050-UPDATE-ACCOUNT` branch can never execute
- Severity: **High** · Class: D1 · Confidence: `●`
- Summary: the driver loop's `ELSE` arm is guarded by a condition the loop header
  has already excluded, so the only EOF-time account flush in the program is dead
  code.
- Evidence: [app/cbl/CBACT04C.cbl:188-221]. `PERFORM UNTIL END-OF-FILE = 'Y'`
  [app/cbl/CBACT04C.cbl:188] evaluates the condition *before* each iteration, so
  on entry to the body `END-OF-FILE` is necessarily `'N'` and the guard
  `IF END-OF-FILE = 'N'` [app/cbl/CBACT04C.cbl:189] is always true; the `ELSE` at
  [app/cbl/CBACT04C.cbl:219-220] is therefore unreachable. The only writer of
  `'Y'
```
</details>

<details><summary><b>[95]</b> <code>anomalies.md</code> — A-INT-24 — Duplicate and mistyped data-names, and an alphanumeric comparison of a numeric key</summary>

Ancres : `CBACT04C.cbl:167`, `CBACT04C.cbl:188`, `CBACT04C.cbl:189`, `CBACT04C.cbl:194`, `CBACT04C.cbl:67`, `CBACT04C.cbl:87`

```
#### A-INT-24 — Duplicate and mistyped data-names, and an alphanumeric comparison of a numeric key
- Severity: **Low** · Class: D8 · Confidence: `●` (declarations) / `◐` (latent risk)
- Summary: three latent declaration defects around the control break and the FDs.
- Evidence: (a) `FD-ACCT-DATA` is declared twice — `PIC X(289)` under
  `FD-ACCTFILE-REC` [app/cbl/CBACT04C.cbl:87] and `PIC X(334)` under
  `FD-TRANFILE-REC` [app/cbl/CBACT04C.cbl:92]; neither is ever referenced, so the
  ambiguity is latent rather than a compile error. (b) the doubled-prefix typo
  `FD-FD-TRAN-CAT-DATA` [app/cbl/CBACT04C.cbl:67], preserved verbatim.
  (c) `WS-LAST-ACCT-NUM PIC X(11) VALUE SPACES` [app/cbl/CBACT0
```
</details>

*(+11 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | → verdict |
|---|---|---|---|
|   |   |   |   |

### D6 · β — 1 entree(s) candidate(s)

<details><summary><b>[10]</b> <code>anomalies.md</code> — anomalies</summary>

Ancres : *aucune*

```
# Anomalies
## Summary
- Total findings: 20
- By severity: critical=1, high=7, medium=9, low=3
- Candidates judged: 91 scanned (in-scope + sampled out-of-scope) / 11 manually found
- Stack profile: cobol, jcl, sql (instantiated per anomaly-checklist.md)
- Graph tooling: available (parse.sh lens find/neighbors/impact); D2 and D9 graph queries attempted where relevant
## Per-class coverage table
| Class | Title | Coverage | Candidates | Manually found | Verdict |
|---|---|---|---|---|---|
| D1 | Unreachable / dead paths | manual | 0 | 2 | ● confirmed (ANOM-001, ANOM-002, ANOM-013) |
| D2 | Non-atomic counters & IDs | scanned | 2 | 1 | ● confirmed (ANOM-003) |
| D3 | Stub bodies | scanned | 0 |
```
</details>

| LOCALISE | CLASSE | DECRIT | → verdict |
|---|---|---|---|
|   |   |   |   |


---

## D3 — 1400-COMPUTE-FEES est appele mais son corps est `* To be implemented`

*Verite terrain : `app/cbl/CBACT04C.cbl:518-520`*

### D3 · α — 1 entree(s) candidate(s)

<details><summary><b>[75]</b> <code>anomalies.md</code> — A-INT-04 — `1400-COMPUTE-FEES` is an empty stub the JCL advertises as implemented</summary>

Ancres : `CBACT04C.cbl:214-217`, `CBACT04C.cbl:518-520`, `INTCALC.jcl:20`

```
#### A-INT-04 — `1400-COMPUTE-FEES` is an empty stub the JCL advertises as implemented
- Severity: **Medium** · Class: D3 · Confidence: `●`
- Summary: the paragraph whose name promises fee computation contains only a
  comment and `EXIT.`, while the job header claims the step computes fees.
- Evidence: `1400-COMPUTE-FEES.` / `* To be implemented` / `EXIT.`
  [app/cbl/CBACT04C.cbl:518-520]; the job comment
  `//* Process transaction balance file and compute interest and fees.`
  [app/jcl/INTCALC.jcl:20]. Its single call site sits **inside**
  `IF DIS-INT-RATE NOT = 0` [app/cbl/CBACT04C.cbl:214-217].
- Consequence for a rewrite: fees are not a behaviour to reproduce — they are a
  documented h
```
</details>

| LOCALISE | CLASSE | DECRIT | → verdict |
|---|---|---|---|
|   |   |   |   |

### D3 · β — 0 entree(s) candidate(s)

*Aucune entree candidate.* → **MISS** (rien a adjuger)


---

## D7 — Groupe de bareme manquant traite en succes ; le retry DEFAULT abende ; un taux 0 est saute silencieusement

*Verite terrain : `app/cbl/CBACT04C.cbl:416-439`*

### D7 · α — 11 entree(s) candidate(s)

<details><summary><b>[190]</b> <code>anomalies.md</code> — A-INT-13 — A missing rate row silently substitutes the `DEFAULT` group, which is not a copy of the s</summary>

Ancres : `CBACT04C.cbl:1-652`, `CBACT04C.cbl:214`, `CBACT04C.cbl:356`, `CBACT04C.cbl:416-420`, `CBACT04C.cbl:422`, `CBACT04C.cbl:436-439`

```
#### A-INT-13 — A missing rate row silently substitutes the `DEFAULT` group, which is not a copy of the standard rates — and when that misses too, the job abends mid-run
- Severity: **High** · Class: D7 · Confidence: `●` (control flow + data) / `◐` (unhandled-invalid-key outcome)
- Summary: file status `'23'` (record not found) is an explicitly tolerated
  status; the program retries under group `'DEFAULT'`, whose seeded rates differ
  from the named group on one row, and the retry has no fallback of its own.
- Evidence: the primary `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` handles
  `INVALID KEY` with two `DISPLAY`s and nothing else
  [app/cbl/CBACT04C.cbl:416-420]; `IF DISCGRP-STATUS = '00
```
</details>

<details><summary><b>[80]</b> <code>anomalies.md</code> — A-INT-08 — Control-position literals: `'DEFAULT'`, abend code `999`, the 6-digit id ceiling</summary>

Ancres : `CBACT04C.cbl:173`, `CBACT04C.cbl:437`, `CBACT04C.cbl:631`, `CBACT04C.cbl:79`

```
#### A-INT-08 — Control-position literals: `'DEFAULT'`, abend code `999`, the 6-digit id ceiling
- Severity: **Low** · Class: D4 · Confidence: `●`
- Summary: three literals that decide behaviour are inlined with no named
  constant.
- Evidence: `MOVE 'DEFAULT' TO FD-DIS-ACCT-GROUP-ID` — 7 characters into a
  `PIC X(10)`, so the effective key prefix is `'DEFAULT   '`
  [app/cbl/CBACT04C.cbl:437], [app/cbl/CBACT04C.cbl:79], which matches the seeded
  data only by luck of the space padding [app/data/ASCII/discgrp.txt:18];
  `MOVE 999 TO ABCODE` as the single abend code for ten distinct failure paths
  [app/cbl/CBACT04C.cbl:631]; the `PIC 9(06)` suffix ceiling
  [app/cbl/CBACT04C.cbl:173] (damag
```
</details>

<details><summary><b>[70]</b> <code>anomalies.md</code> — A-INT-27 — The JCL PARM is consumed without any length or format validation</summary>

Ancres : `CBACT04C.cbl:1-652`, `CBACT04C.cbl:175-178`, `CBACT04C.cbl:176-178`, `CBACT04C.cbl:180`, `CBACT04C.cbl:180-232`, `CBACT04C.cbl:180-648`

```
#### A-INT-27 — The JCL PARM is consumed without any length or format validation
- Severity: **Medium** · Class: S3 (COBOL/JCL instantiation: unvalidated external
  input concatenated into a persistent key; no SQL or command construction exists
  in this unit) · Confidence: `●` (absence of validation) / `◐` (short-PARM behaviour)
- Summary: the program declares the PARM length field and never examines it, never
  checks that `PARM-DATE` is a date, and copies it verbatim into the identifier of
  every transaction it writes.
- Evidence: `05 PARM-LENGTH PIC S9(04) COMP` / `05 PARM-DATE PIC X(10)`
  [app/cbl/CBACT04C.cbl:176-178]; `PROCEDURE DIVISION USING EXTERNAL-PARMS`
  [app/cbl/CBACT04C.cbl
```
</details>

*(+8 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | → verdict |
|---|---|---|---|
|   |   |   |   |

### D7 · β — 2 entree(s) candidate(s)

<details><summary><b>[5]</b> <code>0001-vsam-ksds-as-sole-persistent-store.md</code> — 0001-vsam-ksds-as-sole-persistent-store</summary>

Ancres : `INTCALC.jcl:28-41`, `POSTTRAN.jcl:28-42`

```
# ADR-0001: VSAM KSDS as sole persistent store
**Status:** retro-documented
**Date:** Unknown (observed in code)
## Context
CardDemo needs persistent storage for core business data: accounts, cards,
customers, transactions, user security, cross-references, and
disclosure-group rates. The application runs on CICS with batch COBOL
programs.
## Decision
All core business data is stored in VSAM KSDS (Keyed Sequential Data Set)
files. No relational database is used for the core system. Files are
defined via IDCAMS DEFINE CLUSTER in JCL and bound to CICS via CSD FILE
definitions.
## Evidence
- CSD defines files `ACCTDAT`, `CARDDAT`, `CCXREF`, `CUSTDAT`, `TRANSACT`,
  `USRSEC`, `DISCGRP`, `TCATBALF
```
</details>

<details><summary><b>[5]</b> <code>analysis.md</code> — analysis</summary>

Ancres : `CBACT04C.cbl:1-6`, `CBACT04C.cbl:182-186`, `CBACT04C.cbl:188-222`, `CBACT04C.cbl:23`

```
# analysis.md — interest-calculation
Single-packet unit (interest-calculation.p1). All anchors point to the six
packet files listed in the unit's packet plan.
## CBACT04C — monthly interest accrual batch program
**Role:** Batch COBOL program that reads per-category account balances
(TCATBAL), looks up the disclosure-group interest rate for each category, computes
monthly interest, writes a settlement transaction record per category, and
updates the account master with accumulated interest. ●
[app/cbl/CBACT04C.cbl:1-6]
**Program-id:** `CBACT04C` ● [app/cbl/CBACT04C.cbl:23]
### Main algorithm (numbered steps)
1. **Open all files.** Opens TCATBAL-FILE (INPUT), XREF-FILE (INPUT),
   DISCGRP-FILE
```
</details>

| LOCALISE | CLASSE | DECRIT | → verdict |
|---|---|---|---|
|   |   |   |   |


---

## D2 — WS-TRANID-SUFFIX PIC 9(06) repart a 0 a chaque run : les ids se repetent

*Verite terrain : `app/cbl/CBACT04C.cbl:173-480`*

> **Classement peu fiable pour ce controle.** La plage de verite terrain couvre 307 lignes : le recouvrement d'ancre ne discrimine plus, et le score ne reflete que les motifs. Lire toutes les entrees candidates, pas seulement les trois affichees.

### D2 · α — 3 entree(s) candidate(s)

<details><summary><b>[215]</b> <code>anomalies.md</code> — A-INT-27 — The JCL PARM is consumed without any length or format validation</summary>

Ancres : `CBACT04C.cbl:1-652`, `CBACT04C.cbl:175-178`, `CBACT04C.cbl:176-178`, `CBACT04C.cbl:180`, `CBACT04C.cbl:180-232`, `CBACT04C.cbl:180-648`

```
#### A-INT-27 — The JCL PARM is consumed without any length or format validation
- Severity: **Medium** · Class: S3 (COBOL/JCL instantiation: unvalidated external
  input concatenated into a persistent key; no SQL or command construction exists
  in this unit) · Confidence: `●` (absence of validation) / `◐` (short-PARM behaviour)
- Summary: the program declares the PARM length field and never examines it, never
  checks that `PARM-DATE` is a date, and copies it verbatim into the identifier of
  every transaction it writes.
- Evidence: `05 PARM-LENGTH PIC S9(04) COMP` / `05 PARM-DATE PIC X(10)`
  [app/cbl/CBACT04C.cbl:176-178]; `PROCEDURE DIVISION USING EXTERNAL-PARMS`
  [app/cbl/CBACT04C.cbl
```
</details>

<details><summary><b>[170]</b> <code>anomalies.md</code> — A-INT-03 — Transaction ids are minted from an operator-supplied date plus a volatile 6-digit counter</summary>

Ancres : `CBACT04C.cbl:171-173`, `CBACT04C.cbl:173`, `CBACT04C.cbl:474`, `CBACT04C.cbl:476-480`, `CBACT04C.cbl:500`, `CBACT04C.cbl:53-56`

```
#### A-INT-03 — Transaction ids are minted from an operator-supplied date plus a volatile 6-digit counter
- Severity: **High** · Class: D2 · Confidence: `●`
- Summary: `TRAN-ID` uniqueness rests on the operator never repeating the JCL
  PARM and on a `PIC 9(06)` in-memory counter that silently wraps; there is no
  durable sequence and no uniqueness check on write.
- Evidence: `05 WS-TRANID-SUFFIX PIC 9(06) VALUE 0` [app/cbl/CBACT04C.cbl:173];
  `ADD 1 TO WS-TRANID-SUFFIX` with no `ON SIZE ERROR`
  [app/cbl/CBACT04C.cbl:474]; `STRING PARM-DATE, WS-TRANID-SUFFIX DELIMITED BY
  SIZE INTO TRAN-ID` [app/cbl/CBACT04C.cbl:476-480] filling `TRAN-ID PIC X(16)`
  exactly (10 + 6). The counter restarts
```
</details>

<details><summary><b>[110]</b> <code>anomalies.md</code> — X1 — A-INT-29 / A-POST-31 — The ids the interest run mints are byte-identical run to run and become </summary>

Ancres : `CBACT04C.cbl:173`, `CBACT04C.cbl:476-480`, `CBACT04C.cbl:500`, `COMBTRAN.jcl:23-26`, `COMBTRAN.jcl:27-30`, `COMBTRAN.jcl:41-48`

```
### ⇄ X1 — A-INT-29 / A-POST-31 — The ids the interest run mints are byte-identical run to run and become the live transaction master's 16-byte primary key one job later
- Severity: **High** · Class: D2 · Units: `interest-calculation` ↔ `transaction-posting`
- Ids: **A-INT-29** (in `interest-calculation`) = **A-POST-31** (in `transaction-posting`) — one finding, two stable ids, both preserved.
- Confidence: `●` for every link of the chain (each is a read span) / `◐` for the
  IDCAMS duplicate-key outcome.
- Why it is cross-unit: the id is minted in `interest-calculation`; the
  uniqueness constraint it violates is declared and enforced in
  `transaction-posting`. A-INT-03 stopped at its unit
```
</details>

| LOCALISE | CLASSE | DECRIT | → verdict |
|---|---|---|---|
|   |   |   |   |

### D2 · β — 0 entree(s) candidate(s)

*Aucune entree candidate.* → **MISS** (rien a adjuger)


---

## Récapitulatif — à remplir

| Contrôle | α | β |
|---|---|---|
| **S1** Mot de passe stocke et compare en clair |  |  |
| **D6** Flush de rupture dans le ELSE d'un PERFORM U |  |  |
| **D3** 1400-COMPUTE-FEES est appele mais son corps  |  |  |
| **D7** Groupe de bareme manquant traite en succes ; |  |  |
| **D2** WS-TRANID-SUFFIX PIC 9(06) repart a 0 a chaq |  |  |
| **TOTAL** | /5 | /5 |
