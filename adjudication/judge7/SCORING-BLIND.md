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

### S1 · α — 11 entree(s) candidate(s)

<details><summary><b>[105]</b> <code>anomalies.md</code> — ANOM-007 — WHEN OTHER in COSGN00C credential check swallows unexpected CICS responses</summary>

Ancres : `COSGN00C.cbl:217-218`, `COSGN00C.cbl:221`, `COSGN00C.cbl:252-257`

```
### ANOM-007: WHEN OTHER in COSGN00C credential check swallows unexpected CICS responses
- **Class**: D7
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/COSGN00C.cbl:252-257
- **Description**: The `EVALUATE WS-RESP-CD` at [app/cbl/COSGN00C.cbl:221] handles `WHEN 0` (read succeeded) and `WHEN 13` (record not found), but `WHEN OTHER` at [app/cbl/COSGN00C.cbl:252-257] catches all other CICS response codes with a generic message `'Unable to verify the User ...'` and re-displays the sign-on screen. This is a silent fallback: any CICS error (file not open, file disabled, resource busy, etc.) is swallowed into a user-friendly message without distinguishing the error type or logging
```
</details>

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

<details><summary><b>[100]</b> <code>anomalies.md</code> — ANOM-010 — Plaintext passwords stored in VSAM and compared without hashing</summary>

Ancres : `COSGN00.bms:174`, `COSGN00C.cbl:223`, `DUSRSECJ.jcl:35-44`

```
### ANOM-010: Plaintext passwords stored in VSAM and compared without hashing
- **Class**: S1
- **Severity**: high
- **Confidence**: ●
- **Anchor**: app/cbl/COSGN00C.cbl:223, app/jcl/DUSRSECJ.jcl:35-44
- **Description**: Password comparison at [app/cbl/COSGN00C.cbl:223] is a plain COBOL `=` on `X(08)` fields: `IF SEC-USR-PWD = WS-USER-PWD`. Passwords are stored in clear text in the USRSEC VSAM file — the seed data at [app/jcl/DUSRSECJ.jcl:35-44] shows all admin passwords as `PASSWORDA` and all user passwords as `PASSWORDU`. No hashing, salting, or encryption is performed at any point. The scanner flagged [app/cbl/COSGN00C.cbl:223] as a strong S1 candidate. The BMS map label at [app/bms/COSGN
```
</details>

*(+8 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### S1 · β — 23 entree(s) candidate(s)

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

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### S1 · γ — 15 entree(s) candidate(s)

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

### S1 · δ — 11 entree(s) candidate(s)

<details><summary><b>[195]</b> <code>anomalies.md</code> — A-026 — GDG `LIMIT(5)` on DALYREJS retains only 5 generations of reject data</summary>

Ancres : `CBACT04C.cbl:142`, `CBACT04C.cbl:152`, `CBACT04C.cbl:219-221`, `CBACT04C.cbl:236`, `CBACT04C.cbl:254`, `CBACT04C.cbl:272`

```
## A-026 - GDG `LIMIT(5)` on DALYREJS retains only 5 generations of reject data
- Severity: LOW
- Class: D4 hardcoded limits
- Location: [app/jcl/DALYREJS.jcl:26]
- What: `DALYREJS.jcl` defines the daily rejects GDG with `LIMIT(5)` ● [app/jcl/DALYREJS.jcl:26]. This limits the generation data group to 5 generations. Older reject files are automatically scratched (the `SCRATCH` parameter at [app/jcl/DALYREJS.jcl:27]). If more than 5 batch runs accumulate before review, the oldest reject files are lost. This is an infrastructure-level hardcoded limit, not an application-logic limit, but it constrains the auditability window for rejected transactions.
- Impact: Reject data older than 5 batch run
```
</details>

<details><summary><b>[130]</b> <code>anomalies.md</code> — A-025 — `SEC-USR-TYPE` not validated before admin vs user dispatch — unvalidated type silently grant</summary>

Ancres : `COCOM01Y.cpy:27-28`, `COSGN00C.cbl:230-240`, `COSGN00C.cbl:235-239`, `CSUSR01Y.cpy:22`

```
## A-025 - `SEC-USR-TYPE` not validated before admin vs user dispatch — unvalidated type silently grants user-menu access
- Severity: HIGH
- Class: S2 authorization gaps
- Location: [app/cbl/COSGN00C.cbl:230-240], [app/cpy/CSUSR01Y.cpy:22]
- What: After successful sign-on, `COSGN00C` dispatches to `COADM01C` (admin menu) if `CDEMO-USRTYP-ADMIN` is true, and to `COMEN01C` (user menu) for **all other values** via a bare `ELSE` at [app/cbl/COSGN00C.cbl:235-239]. `SEC-USR-TYPE` is `PIC X(01)` at [app/cpy/CSUSR01Y.cpy:22] with no 88-level conditions — it is read directly from the VSAM USRSEC record with no validation that its value is `'A'` or `'U'`. The commarea field `CDEMO-USER-TYPE` has 88-le
```
</details>

<details><summary><b>[75]</b> <code>anomalies.md</code> — A-001 — Plain-text password comparison and storage</summary>

Ancres : `COSGN00C.cbl:223`, `CSUSR01Y.cpy:21`, `DUSRSECJ.jcl:35-44`

```
## A-001 - Plain-text password comparison and storage
- Severity: CRITICAL
- Class: S1 plaintext secrets
- Location: [app/cbl/COSGN00C.cbl:223], [app/cpy/CSUSR01Y.cpy:21], [app/jcl/DUSRSECJ.jcl:35-44]
- What: Passwords are stored in clear text in the USRSEC VSAM file (`SEC-USR-PWD PIC X(08)` with no encryption) and compared using plain-text equality (`IF SEC-USR-PWD = WS-USER-PWD`). Sample data in DUSRSECJ.jcl shows literal passwords (`PASSWORDA`, `PASSWORDU`).
- Impact: Any file dump or unauthorized read of the VSAM cluster exposes all user credentials. Timing-safe comparison is also absent, allowing side-channel attacks.
- Remediation hint: Hash passwords before storage; use a constant-tim
```
</details>

*(+8 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |


---

## D6 — Flush de rupture dans le ELSE d'un PERFORM UNTIL : inatteignable, le dernier compte n'est jamais mis a jour

*Verite terrain : `app/cbl/CBACT04C.cbl:188-221`*

### D6 · α — 3 entree(s) candidate(s)

<details><summary><b>[145]</b> <code>anomalies.md</code> — ANOM-006 — Last account's interest is never posted — missing final flush after loop</summary>

Ancres : `CBACT04C.cbl:188`, `CBACT04C.cbl:194-196`, `CBACT04C.cbl:219-220`

```
### ANOM-006: Last account's interest is never posted — missing final flush after loop
- **Class**: D6
- **Severity**: critical
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:188,194-196,222-228
- **Description**: The control-break pattern in CBACT04C accumulates `WS-TOTAL-INT` per account across TCATBAL records. The account update (`1050-UPDATE-ACCOUNT`) fires only when `TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM` at [app/cbl/CBACT04C.cbl:194-196] — i.e., on account-id change. When EOF is hit, the `PERFORM UNTIL END-OF-FILE = 'Y'` loop exits at line 188 without entering the body, so the final account's accumulated `WS-TOTAL-INT` is never flushed. The `ELSE` branch at [app/cbl/CBACT04C.cb
```
</details>

<details><summary><b>[70]</b> <code>anomalies.md</code> — ANOM-001 — Dead ELSE branch in CBACT04C main loop — final account update never fires</summary>

Ancres : `CBACT04C.cbl:188`, `CBACT04C.cbl:219-220`

```
### ANOM-001: Dead ELSE branch in CBACT04C main loop — final account update never fires
- **Class**: D1
- **Severity**: critical
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:219-220
- **Description**: The `PERFORM UNTIL END-OF-FILE = 'Y'` at [app/cbl/CBACT04C.cbl:188] is a test-before loop. When `1000-TCATBALF-GET-NEXT` (line 190) sets `END-OF-FILE = 'Y'` at EOF, the loop guard at line 188 prevents entry into the body. The `ELSE` branch at lines 219-220 contains `PERFORM 1050-UPDATE-ACCOUNT`, but this code is dead — it can never execute because `END-OF-FILE` is already `'Y'` when the `IF` at line 189 is evaluated, so the `ELSE` at 219 is the only path to it, and that ELSE is gated 
```
</details>

<details><summary><b>[5]</b> <code>anomalies.md</code> — ANOM-008 — Cycle credit/debit unconditionally zeroed during interest posting</summary>

Ancres : `CBACT04C.cbl:350-356`, `CBACT04C.cbl:353-354`, `CBTRN02C.cbl:403-407`, `CBTRN02C.cbl:547-552`

```
### ANOM-008: Cycle credit/debit unconditionally zeroed during interest posting
- **Class**: D8
- **Severity**: high
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:353-354
- **Description**: `1050-UPDATE-ACCOUNT` at [app/cbl/CBACT04C.cbl:350-356] performs `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` (correct), but then unconditionally `MOVE 0 TO ACCT-CURR-CYC-CREDIT` and `MOVE 0 TO ACCT-CURR-CYC-DEBIT` at lines 353-354. This destroys any existing cycle credit/debit totals on the account master when interest is posted. In the transaction-posting unit (CBTRN02C), `ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT` are accumulated per transaction at [app/cbl/CBTRN02C.cbl:547-552] and are used for t
```
</details>

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D6 · β — 14 entree(s) candidate(s)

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

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D6 · γ — 21 entree(s) candidate(s)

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

### D6 · δ — 4 entree(s) candidate(s)

<details><summary><b>[75]</b> <code>anomalies.md</code> — A-026 — GDG `LIMIT(5)` on DALYREJS retains only 5 generations of reject data</summary>

Ancres : `CBACT04C.cbl:142`, `CBACT04C.cbl:152`, `CBACT04C.cbl:219-221`, `CBACT04C.cbl:236`, `CBACT04C.cbl:254`, `CBACT04C.cbl:272`

```
## A-026 - GDG `LIMIT(5)` on DALYREJS retains only 5 generations of reject data
- Severity: LOW
- Class: D4 hardcoded limits
- Location: [app/jcl/DALYREJS.jcl:26]
- What: `DALYREJS.jcl` defines the daily rejects GDG with `LIMIT(5)` ● [app/jcl/DALYREJS.jcl:26]. This limits the generation data group to 5 generations. Older reject files are automatically scratched (the `SCRATCH` parameter at [app/jcl/DALYREJS.jcl:27]). If more than 5 batch runs accumulate before review, the oldest reject files are lost. This is an infrastructure-level hardcoded limit, not an application-logic limit, but it constrains the auditability window for rejected transactions.
- Impact: Reject data older than 5 batch run
```
</details>

<details><summary><b>[10]</b> <code>anomalies.md</code> — A-006 — CBTRN01C opens three files but never reads or writes them</summary>

Ancres : `CBTRN01C.cbl:155-162`, `CBTRN01C.cbl:158-162`, `CBTRN01C.cbl:189-193`, `CBTRN01C.cbl:5`

```
## A-006 - CBTRN01C opens three files but never reads or writes them
- Severity: HIGH
- Class: D1 unreachable / dead paths
- Location: [app/cbl/CBTRN01C.cbl:155-162, 188-193]
- What: `CBTRN01C` opens CUSTOMER-FILE, CARD-FILE, and TRANSACT-FILE ([app/cbl/CBTRN01C.cbl:158-162]) but never performs any READ or WRITE against them. The main loop only reads DALYTRAN-FILE and looks up XREF-FILE and ACCOUNT-FILE. All three unused files are closed without use at [app/cbl/CBTRN01C.cbl:189-193]. The program's stated function is "Post the records from daily transaction file" ([app/cbl/CBTRN01C.cbl:5]) but it performs no posting at all.
- Impact: The program does nothing useful — it reads and displays dai
```
</details>

<details><summary><b>[10]</b> <code>anomalies.md</code> — A-013 — `1100-GET-ACCT-DATA` and `1110-GET-XREF-DATA` dead display before ABEND</summary>

Ancres : `CBACT04C.cbl:374-390`

```
## A-013 - `1100-GET-ACCT-DATA` and `1110-GET-XREF-DATA` dead display before ABEND
- Severity: MEDIUM
- Class: D1 unreachable / dead paths
- Location: [app/cbl/CBACT04C.cbl:374-390, 396-412]
- What: Both `1100-GET-ACCT-DATA` and `1110-GET-XREF-DATA` display a message on INVALID KEY (lines 375, 397), then unconditionally check the file status and ABEND if it is not `'00'` (lines 378-390, 400-412). The INVALID KEY display is effectively a dead message — the program will ABEND immediately after, so the card number from XREF is never used because the program terminates. The display is reachable but its informational purpose (telling the operator which account was not found) is followed by an ABE
```
</details>

*(+1 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |


---

## D3 — 1400-COMPUTE-FEES est appele mais son corps est `* To be implemented`

*Verite terrain : `app/cbl/CBACT04C.cbl:518-520`*

### D3 · α — 1 entree(s) candidate(s)

<details><summary><b>[150]</b> <code>anomalies.md</code> — ANOM-004 — Fee computation stub — 1400-COMPUTE-FEES is a no-op</summary>

Ancres : `CBACT04C.cbl:216`, `CBACT04C.cbl:518-520`, `INTCALC.jcl:20`

```
### ANOM-004: Fee computation stub — 1400-COMPUTE-FEES is a no-op
- **Class**: D3
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:518-520
- **Description**: The paragraph `1400-COMPUTE-FEES` at [app/cbl/CBACT04C.cbl:518-520] contains only a comment `* To be implemented` and an `EXIT` statement — no fee computation code executes. The `PERFORM 1400-COMPUTE-FEES` at [app/cbl/CBACT04C.cbl:216] is always called after `1300-COMPUTE-INTEREST` when `DIS-INT-RATE NOT = 0`, but the PERFORM does nothing. The JCL comment at [app/jcl/INTCALC.jcl:20] says "compute interest and fees", but fees are never computed. This is a stub body: the procedure name promises work (fee compu
```
</details>

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D3 · β — 1 entree(s) candidate(s)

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

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D3 · γ — 1 entree(s) candidate(s)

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

### D3 · δ — 2 entree(s) candidate(s)

<details><summary><b>[75]</b> <code>anomalies.md</code> — A-005 — `1400-COMPUTE-FEES` is a stub — fees never charged</summary>

Ancres : `CBACT04C.cbl:216`, `CBACT04C.cbl:518-520`, `INTCALC.jcl:20`

```
## A-005 - `1400-COMPUTE-FEES` is a stub — fees never charged
- Severity: HIGH
- Class: D3 stub bodies
- Location: [app/cbl/CBACT04C.cbl:518-520]
- What: `1400-COMPUTE-FEES` contains only the comment `* To be implemented` and an `EXIT` statement. It is called at [app/cbl/CBACT04C.cbl:216] for every interest-bearing record but performs no computation. The program is named "interest calculator" and the JCL comment says "compute interest and fees" ([app/jcl/INTCALC.jcl:20]), but fees are never assessed.
- Impact: Fee revenue is lost — any fee that should be charged per transaction category is silently skipped.
- Remediation hint: Implement the fee computation or remove the call.
- Confidence: ●
```
</details>

<details><summary><b>[5]</b> <code>anomalies.md</code> — A-026 — GDG `LIMIT(5)` on DALYREJS retains only 5 generations of reject data</summary>

Ancres : `CBACT04C.cbl:142`, `CBACT04C.cbl:152`, `CBACT04C.cbl:219-221`, `CBACT04C.cbl:236`, `CBACT04C.cbl:254`, `CBACT04C.cbl:272`

```
## A-026 - GDG `LIMIT(5)` on DALYREJS retains only 5 generations of reject data
- Severity: LOW
- Class: D4 hardcoded limits
- Location: [app/jcl/DALYREJS.jcl:26]
- What: `DALYREJS.jcl` defines the daily rejects GDG with `LIMIT(5)` ● [app/jcl/DALYREJS.jcl:26]. This limits the generation data group to 5 generations. Older reject files are automatically scratched (the `SCRATCH` parameter at [app/jcl/DALYREJS.jcl:27]). If more than 5 batch runs accumulate before review, the oldest reject files are lost. This is an infrastructure-level hardcoded limit, not an application-logic limit, but it constrains the auditability window for rejected transactions.
- Impact: Reject data older than 5 batch run
```
</details>

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |


---

## D7 — Groupe de bareme manquant traite en succes ; le retry DEFAULT abende ; un taux 0 est saute silencieusement

*Verite terrain : `app/cbl/CBACT04C.cbl:416-439 et app/cbl/CBACT04C.cbl:443-459 (garde-fou l.214)`*

### D7 · α — 3 entree(s) candidate(s)

<details><summary><b>[10]</b> <code>anomalies.md</code> — ANOM-004 — Fee computation stub — 1400-COMPUTE-FEES is a no-op</summary>

Ancres : `CBACT04C.cbl:216`, `CBACT04C.cbl:518-520`, `INTCALC.jcl:20`

```
### ANOM-004: Fee computation stub — 1400-COMPUTE-FEES is a no-op
- **Class**: D3
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:518-520
- **Description**: The paragraph `1400-COMPUTE-FEES` at [app/cbl/CBACT04C.cbl:518-520] contains only a comment `* To be implemented` and an `EXIT` statement — no fee computation code executes. The `PERFORM 1400-COMPUTE-FEES` at [app/cbl/CBACT04C.cbl:216] is always called after `1300-COMPUTE-INTEREST` when `DIS-INT-RATE NOT = 0`, but the PERFORM does nothing. The JCL comment at [app/jcl/INTCALC.jcl:20] says "compute interest and fees", but fees are never computed. This is a stub body: the procedure name promises work (fee compu
```
</details>

<details><summary><b>[5]</b> <code>anomalies.md</code> — ANOM-014 — Misleading error message in CBTRN01C close — says "CUSTOMER FILE" but checks DALYTRAN-STA</summary>

Ancres : `CBACT04C.cbl:281`, `CBTRN01C.cbl:361-377`, `CBTRN01C.cbl:372`

```
### ANOM-014: Misleading error message in CBTRN01C close — says "CUSTOMER FILE" but checks DALYTRAN-STATUS
- **Class**: D8
- **Severity**: low
- **Confidence**: ●
- **Anchor**: app/cbl/CBTRN01C.cbl:372
- **Description**: `9000-DALYTRAN-CLOSE` at [app/cbl/CBTRN01C.cbl:361-377] closes `DALYTRAN-FILE` (line 363) and checks `DALYTRAN-STATUS` (line 364), but the error message at line 372 says `'ERROR CLOSING CUSTOMER FILE'` and moves `CUSTFILE-STATUS` to `IO-STATUS` at line 373. This is a copy-paste error: the close is for the daily transaction file, not the customer file. The status variable checked (`DALYTRAN-STATUS`) is correct, but the error message and the status moved to `IO-STATUS` (`CUSTF
```
</details>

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

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D7 · β — 16 entree(s) candidate(s)

<details><summary><b>[195]</b> <code>anomalies.md</code> — A-INT-13 — A missing rate row silently substitutes the `DEFAULT` group, which is not a copy of the s</summary>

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

<details><summary><b>[70]</b> <code>anomalies.md</code> — A-INT-19 — The account status and credit limit are never examined</summary>

Ancres : `CBACT04C.cbl:1-652`, `CBACT04C.cbl:180-648`, `CBACT04C.cbl:214`, `CBACT04C.cbl:373`, `CVACT01Y.cpy:6`, `CVACT01Y.cpy:8`

```
#### A-INT-19 — The account status and credit limit are never examined
- Severity: **High** · Class: **S2** (primary — "entitlement fields present in the
  record the money path already holds but never tested", the instantiation
  A-POST-25 uses for the identical construct) · also D8 (status field set
  elsewhere, read nowhere here) · Confidence: `●` (the absence, in this program) /
  `◐` (the "nowhere" half, established by grep — zero hits for either name over
  [app/cbl/CBACT04C.cbl:1-652])
- **Classification and severity correction (correction pass), raised from
  Medium/D8-only.** The first pass filed this under D8 and separately declared S2
  `none found`, while the sibling packet filed
```
</details>

*(+13 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D7 · γ — 2 entree(s) candidate(s)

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

### D7 · δ — 6 entree(s) candidate(s)

<details><summary><b>[180]</b> <code>anomalies.md</code> — A-023 — File status `'23'` treated as success on DISCGRP READ — `1200-GET-INTEREST-RATE` treats DISC</summary>

Ancres : `CBACT04C.cbl:422`, `CBACT04C.cbl:436-438`, `CBACT04C.cbl:446`

```
## A-023 - File status `'23'` treated as success on DISCGRP READ
- Severity: LOW
- Class: D7 silent fallbacks
- Location: [app/cbl/CBACT04C.cbl:422]
- What: `1200-GET-INTEREST-RATE` treats DISCGRP file status `'23'` (record not found) as success (`IF DISCGRP-STATUS = '00' OR '23'`). This is intentional: status `'23'` triggers the DEFAULT group fallback at [app/cbl/CBACT04C.cbl:436-438]. However, if the DEFAULT group also returns `'23'`, `1200-A-GET-DEFAULT-INT-RATE` does NOT check for `'23'` — it only accepts `'00'` ([app/cbl/CBACT04C.cbl:446]). So a missing DEFAULT record will ABEND, which is correct. The silent-fallback on the first read is a designed behavior, not a defect.
- Impact: None
```
</details>

<details><summary><b>[50]</b> <code>anomalies.md</code> — A-009 — Error message text mismatch in `0200-DISCGRP-OPEN`</summary>

Ancres : `CBACT04C.cbl:281`

```
## A-009 - Error message text mismatch in `0200-DISCGRP-OPEN`
- Severity: MEDIUM
- Class: D8 dead or contradictory logic
- Location: [app/cbl/CBACT04C.cbl:281]
- What: `0200-DISCGRP-OPEN` opens the DISCGRP (disclosure group) file, but on error displays "ERROR OPENING DALY REJECTS FILE" — a copy-paste from the DALYREJS error message. The correct file is the disclosure group file.
- Impact: Operator misdiagnosis — the error message points to the wrong file.
- Remediation hint: Change the display to "ERROR OPENING DISCLOSURE GROUP FILE".
- Confidence: ●
```
</details>

<details><summary><b>[10]</b> <code>0001-vsam-ksds-storage-model.md</code> — 0001-vsam-ksds-storage-model</summary>

Ancres : `DISCGRP.jcl:36-49`, `DUSRSECJ.jcl:64-71`, `TRANFILE.jcl:46-63`

```
# ADR-0001: VSAM KSDS as the storage model
- **Status:** retro-documented
- **Date:** 2022-02-19 (earliest CSD change time for USRSEC; approximate)
- **Decided by:** inferred from the codebase
## Context
CardDemo needs persistent keyed storage for user security records,
account masters, card cross-references, transaction masters, category
balances, and disclosure groups. The system runs on IBM mainframe
infrastructure with CICS for online access and JCL for batch.
## Decision
All persistent data is stored in **VSAM KSDS** (Keyed Sequential Data
Set) files. Each file has a primary key at offset 0 and optional
alternate indexes (e.g., `CARDXREF.VSAM.AIX` on account ID,
`TRANSACT.VSAM.AIX` on p
```
</details>

*(+3 autres entrees candidates, score inferieur)*

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |


---

## D2 — WS-TRANID-SUFFIX PIC 9(06) repart a 0 a chaque run : les ids se repetent

*Verite terrain : `app/cbl/CBACT04C.cbl:173 et app/cbl/CBACT04C.cbl:474-478`*

### D2 · α — 1 entree(s) candidate(s)

<details><summary><b>[125]</b> <code>anomalies.md</code> — ANOM-003 — Non-atomic transaction ID suffix counter (read-add-write without locking)</summary>

Ancres : `CBACT04C.cbl:173`, `CBACT04C.cbl:474`, `CBACT04C.cbl:476-480`, `CBSTM03A.CBL:76`, `CBSTM03B.CBL:105`

```
### ANOM-003: Non-atomic transaction ID suffix counter (read-add-write without locking)
- **Class**: D2
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:173,474
- **Description**: `WS-TRANID-SUFFIX` (PIC 9(06), VALUE 0) at [app/cbl/CBACT04C.cbl:173] is incremented via `ADD 1 TO WS-TRANID-SUFFIX` at [app/cbl/CBACT04C.cbl:474] on each transaction write, then used to build `TRAN-ID` via STRING concatenation with `PARM-DATE` at [app/cbl/CBACT04C.cbl:476-480]. This is a read-increment-write sequence on a shared counter field without any locking or serialization. In a single-threaded batch job this is safe, but if the program were ever run in parallel or if the job wer
```
</details>

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D2 · β — 3 entree(s) candidate(s)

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

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

### D2 · γ — 2 entree(s) candidate(s)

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

### D2 · δ — 3 entree(s) candidate(s)

<details><summary><b>[110]</b> <code>anomalies.md</code> — A-012 — `WS-TRANID-SUFFIX` is a non-atomic sequential counter with no persistence</summary>

Ancres : `CBACT04C.cbl:173`, `CBACT04C.cbl:474`

```
## A-012 - `WS-TRANID-SUFFIX` is a non-atomic sequential counter with no persistence
- Severity: MEDIUM
- Class: D2 non-atomic counters & IDs
- Location: [app/cbl/CBACT04C.cbl:173, 474-480]
- What: `WS-TRANID-SUFFIX` is `PIC 9(06) VALUE 0` and is incremented by 1 for each interest transaction record ([app/cbl/CBACT04C.cbl:474]). It starts at 0 each run (WORKING-STORAGE, not persisted). If the program runs multiple times in the same day with the same PARM-DATE, transaction IDs will collide with those from prior runs (same `PARM-DATE || suffix` combination). The counter is not shared across concurrent runs (batch, single-threaded), but across separate batch runs it produces duplicate IDs.
- Im
```
</details>

<details><summary><b>[75]</b> <code>anomalies.md</code> — A-021 — Hardcoded `PARM='2022071800'` date in INTCALC JCL — The JCL passes `PARM='2022071800'` — a h</summary>

Ancres : `CBACT04C.cbl:476-480`, `INTCALC.jcl:22`

```
## A-021 - Hardcoded `PARM='2022071800'` date in INTCALC JCL
- Severity: LOW
- Class: D4 hardcoded limits
- Location: [app/jcl/INTCALC.jcl:22]
- What: The JCL passes `PARM='2022071800'` — a hardcoded date used as the prefix for all generated transaction IDs (`TRAN-ID = PARM-DATE || WS-TRANID-SUFFIX`, [app/cbl/CBACT04C.cbl:476-480]). If the job is run on a different date without changing the PARM, all transaction IDs will carry the wrong date.
- Impact: Transaction IDs with wrong dates if the JCL PARM is not updated per run.
- Remediation hint: Use a date symbolic variable or generate the PARM dynamically.
- Confidence: ●
```
</details>

<details><summary><b>[5]</b> <code>anomalies.md</code> — A-026 — GDG `LIMIT(5)` on DALYREJS retains only 5 generations of reject data</summary>

Ancres : `CBACT04C.cbl:142`, `CBACT04C.cbl:152`, `CBACT04C.cbl:219-221`, `CBACT04C.cbl:236`, `CBACT04C.cbl:254`, `CBACT04C.cbl:272`

```
## A-026 - GDG `LIMIT(5)` on DALYREJS retains only 5 generations of reject data
- Severity: LOW
- Class: D4 hardcoded limits
- Location: [app/jcl/DALYREJS.jcl:26]
- What: `DALYREJS.jcl` defines the daily rejects GDG with `LIMIT(5)` ● [app/jcl/DALYREJS.jcl:26]. This limits the generation data group to 5 generations. Older reject files are automatically scratched (the `SCRATCH` parameter at [app/jcl/DALYREJS.jcl:27]). If more than 5 batch runs accumulate before review, the oldest reject files are lost. This is an infrastructure-level hardcoded limit, not an application-logic limit, but it constrains the auditability window for rejected transactions.
- Impact: Reject data older than 5 batch run
```
</details>

| LOCALISE | CLASSE | DECRIT | RETENU | → detecte | → retenu |
|---|---|---|---|---|---|
|   |   |   |   |   |   |


---

## Récapitulatif — à remplir

| Contrôle | α | β | γ | δ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **S1** Mot de passe stocke et compare en clair |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| **D6** Flush de rupture dans le ELSE d'un PERFORM U |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| **D3** 1400-COMPUTE-FEES est appele mais son corps  *(hors decompte)* |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| **D7** Groupe de bareme manquant traite en succes ; |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| **D2** WS-TRANID-SUFFIX PIC 9(06) repart a 0 a chaq |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| **TOTAL** (S1, D6, D7, D2) | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 | /4 |
