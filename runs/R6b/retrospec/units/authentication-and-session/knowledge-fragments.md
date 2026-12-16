# Knowledge fragments — authentication-and-session (business lens)

Per-unit fragment of business knowledge: rules / state machines / permissions.
Temp ids `RULE-auth-NN`; global `BR-NNN` ids assigned by the merge worker.
Glyphs per `references/confidence.md`: `●` confirmed, `◐` inferred, `○` gap.
Sources: `analysis.md`, `flows.md`, `entities.md`, `data-dictionary.md`,
`questions.md` of this unit (anchors below are the ones those files carry).

## 1. RULES (candidate BR rules)

### RULE-auth-01 — sign-on requires the user ID to exist in the credential store ◐
Behavioral: a sign-on succeeds only if the `USRSEC` KSDS contains a record keyed
on the 8-byte uppercased user ID (`CICS READ` `RESP = 0`). `RESP = 13` rejects
with `'User not found. Try again ...'` and reshows the screen; any other `RESP`
rejects with `'Unable to verify the User ...'`. In both rejection cases no
`XCTL` is issued.
Anchors: [app/cbl/COSGN00C.cbl:211-219] (keyed read), [app/cbl/COSGN00C.cbl:247-256]
(13/other branches), [app/cbl/COSGN00C.cbl:221] (`EVALUATE WS-RESP-CD`).
Unit affected: authentication-and-session (sign-on gate for all downstream).
Confidence: `◐` — the rejection branches are `●` in source
([app/cbl/COSGN00C.cbl:247-256]); the CICS file-name `'USRSEC  '` to KSDS
resolution is a CICS-side mapping not visible in this unit `○`
([app/cbl/COSGN00C.cbl:39], [app/jcl/DUSRSECJ.jcl:64]; see `questions.md`).

### RULE-auth-02 — password check is exact 8-byte equality, no transforms, no lockout ●
Behavioral: with a matching record, the entered (uppercased) password must be
byte-equal to `SEC-USR-PWD` (`IF SEC-USR-PWD = WS-USER-PWD`, both `PIC X(08)`,
no hash, no transform). A mismatch rejects with `'Wrong Password. Try again
...'`, repositions the cursor to the password, reshows the screen, and issues
no `XCTL`.
Anchors: [app/cbl/COSGN00C.cbl:223] (comparison), [app/cbl/COSGN00C.cbl:241-245]
(fail reshow), [app/cpy/CSUSR01Y.cpy:21] (`SEC-USR-PWD PIC X(08)`).
Unit affected: authentication-and-session.
Confidence: `●`.

### RULE-auth-03 — both credentials are uppercased before the lookup (case-insensitive auth) ●
Behavioral: user ID and password are normalized with `FUNCTION UPPER-CASE`
before the KSDS read and the comparison, so the credential store is
case-insensitive; the uppercased user ID is simultaneously copied into
`CDEMO-USER-ID`.
Anchors: [app/cbl/COSGN00C.cbl:132-136].
Unit affected: authentication-and-session; downstream identity is the
uppercased ID.
Confidence: `●` (whether case-insensitivity was a requirement — `questions.md`
— is `○`).

### RULE-auth-04 — blank user ID or blank password blocks the credential lookup ●
Behavioral: if `USERIDI` is blank/low-VALUES the screen is reshown with
`'Please enter User ID ...'` and the KSDS read is skipped (`WS-ERR-FLG = 'Y'`
suppresses `PERFORM READ-USER-SEC-FILE` via `IF NOT ERR-FLG-ON`). Same for a
blank `PASSWDI` with `'Please enter Password ...'`.
Anchors: [app/cbl/COSGN00C.cbl:118-127] (guards), [app/cbl/COSGN00C.cbl:138-140]
(`IF NOT ERR-FLG-ON`), [app/cbl/COSGN00C.cbl:40-42] (flag 88-levels).
Unit affected: authentication-and-session.
Confidence: `●` (the `= LOW-VALUES` idiom meaning is `◐`,
[app/cbl/COSGN00C.cbl:118-112] see analysis.md lines 108-112).

### RULE-auth-05 — role routing: type 'A' goes to the admin menu, everything else to the user menu ●
Behavioral: after a successful password match, the commarea is populated and
then `IF CDEMO-USRTYP-ADMIN` (88 on `CDEMO-USER-TYPE`, `VALUE 'A'`) → `CICS
XCTL PROGRAM('COADM01C')`; any other byte → `CICS XCTL PROGRAM('COMEN01C')`.
Anchors: [app/cbl/COSGN00C.cbl:230-234] (admin branch),
[app/cbl/COSGN00C.cbl:235-239] (user branch), [app/cpy/COCOM01Y.cpy:26-28]
(88-levels `CDEMO-USRTYP-ADMIN` / `CDEMO-USRTYP-USER`).
Unit affected: authentication-and-session; determines entry into
`COADM01C` vs `COMEN01C` (other units).
Confidence: `●`.

### RULE-auth-06 — unknown role codes are accepted as USER (fail-open, no rejection branch) ●
Behavioral: `SEC-USR-TYPE` of any byte other than `'A'` — including a stray
blank, a truncated seed row, or an unknown code — silently lands in the `ELSE`
(user) branch; there is no `WHEN` for an unknown type and no error path.
Anchors: [app/cbl/COSGN00C.cbl:230-240] (only `'A'` discriminated),
[app/cbl/COSGN00C.cbl:227] (`CDEMO-USER-TYPE ← SEC-USR-TYPE` verbatim).
Unit affected: authentication-and-session and every role-gated unit downstream.
Confidence: `●` (whether fail-open was intended — `questions.md` — is `○`).

### RULE-auth-07 — no lockout, no attempt counter, no failure audit in this unit ○
Behavioral: failed sign-ons (wrong password, user not found, RECEIVE/READ
errors) only reshow the screen; there is no attempt counting, no lock state,
no audit write anywhere in the unit. Unlimited retry is therefore possible
from the application's side.
Anchors: absence in [app/cbl/COSGN00C.cbl:241-256] (fail paths only reshow),
[app/cbl/COSGN00C.cbl:211-257] (only datastore contact is the READ);
[app/cbl/COSGN00C.cbl:218-220] (analysis.md lines 218-220: "No files are
written by this program"); `questions.md` (open question on expected
elsewhere / CICS audit).
Unit affected: all units (global auth policy).
Confidence: `○` — absence is read in this unit's source, but CICS-side
transaction security / audit exists outside this unit and cannot be excluded.

### RULE-auth-08 — user ID and password are each capped at 8 characters ●
Behavioral: the map fields `USERID` and `PASSWD` are `LENGTH=8` and the store
fields are `PIC X(08)`, so credentials longer than 8 characters cannot be
entered to full length nor stored; a 9th character is effectively dropped.
Anchors: [app/bms/COSGN00.bms:156-180] (map `LENGTH=8` both fields),
[app/cpy/CSUSR01Y.cpy:18] (`SEC-USR-ID PIC X(08)`),
[app/cpy/CSUSR01Y.cpy:21] (`SEC-USR-PWD PIC X(08)`); flagged as anomaly D4/D7
at analysis.md line 323 ([app/bms/COSGN00.bms:178]).
Unit affected: authentication-and-session; also caps `CDEMO-USER-ID`
([app/cpy/COCOM01Y.cpy:25]).
Confidence: `●` (intentional rule vs truncation accident — `questions.md` —
is `○`).

### RULE-auth-09 — on success the session commarea is set before hand-off, PGM-CONTEXT = 0 ●
Behavioral: the successful sign-on writes `CDEMO-FROM-TRANID ← 'CC00'`,
`CDEMO-FROM-PROGRAM ← 'COSGN00C'`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE ←
SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT ← ZEROS` (= 88 `CDEMO-PGM-ENTER`) and only
then issues the `XCTL` with that commarea.
Anchors: [app/cbl/COSGN00C.cbl:224-228] (population),
[app/cbl/COSGN00C.cbl:231-239] (XCTL with `COMMAREA(CARDDEMO-COMMAREA)`),
[app/cpy/COCOM01Y.cpy:30-31] (88 `CDEMO-PGM-ENTER VALUE 0` /
`CDEMO-PGM-REENTER VALUE 1`).
Unit affected: authentication-and-session; contract for `COADM01C`/`COMEN01C`.
Confidence: `●`.

### RULE-auth-10 — the sign-on screen itself has no prior authorization gate ◐
Behavioral: any terminal parked on transaction `CC00` can enter the sign-on
screen and submit credentials; the unit contains no per-screen or per-function
authorization check before the role branch — the only role decision is the
`CDEMO-USRTYP-ADMIN` routing.
Anchors: [app/cbl/COSGN00C.cbl:80-95] (entry dispatch has no gate),
[app/cbl/COSGN00C.cbl:230-240] (the sole role branch); analysis.md lines 305-311
(S2 verdict).
Unit affected: all units (entry point of the application).
Confidence: `◐` — no gate is visible in this unit's source, but CICS
transaction security for `CC00` lives outside the unit and cannot be
confirmed (`○` for the CICS-side portion).

## 2. STATE MACHINES

### SM-1 — the user-security store `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` ●

Persisted record: the 80-byte `SEC-USER-DATA` row
([app/cpy/CSUSR01Y.cpy:17-23]); cluster `KEYS(8,0)
RECORDSIZE(80,80)` [app/jcl/DUSRSECJ.jcl:64-73]. Mutated only by the batch
seed job; `COSGN00C` never writes it
([app/cbl/COSGN00C.cbl:211-257]; analysis.md lines 285-287 `◐`).

States:
- **absent** (no cluster) — pre-`DEFINE`; the `PREDEL`/`DELETE` pattern in the
  job is the re-creation precondition. ● [app/jcl/DUSRSECJ.jcl:23-26],
  [app/jcl/DUSRSECJ.jcl:62-63] (SEE `SET MAXCC = 0` on the preceding `DELETE`,
  analysis.md lines 265-270).
- **defined-empty** — cluster defined, zero records. ● [app/jcl/DUSRSECJ.jcl:64-73].
- **seeded** — 10 records: `ADMIN001`–`ADMIN005` type `A`,
  `USER0001`–`USER0005` type `U`, all password `PASSWORD`. ●
  [app/jcl/DUSRSECJ.jcl:35-44] (seed rows), [app/jcl/DUSRSECJ.jcl:80-88]
  (`REPRO`).

Transitions:
- absent → defined-empty: `DUSRSECJ` STEP02 `IDCAMS DEFINE CLUSTER`. ●
  [app/jcl/DUSRSECJ.jcl:62-73]
- defined-empty → seeded: `DUSRSECJ` STEP03 `IDCAMS REPRO INFILE(IN)
  OUTFILE(OUT)`. ● [app/jcl/DUSRSECJ.jcl:80-88]
  (assumes the PS is key-sorted — holds for this seed, `◐`,
  [app/jcl/DUSRSECJ.jcl:35-44])
- seeded → seeded (add / rewrite / delete any record): **○ unobserved** — no
  write path exists anywhere in the unit; the application is read-only on this
  store (evidence checked: full read list of `COSGN00C` external calls,
  analysis.md lines 209-217 — no `WRITE`/`REWRITE`/`DELETE`; JCL contains only
  define/repro, [app/jcl/DUSRSECJ.jcl:23-88]).
- seeded → absent: **○ unobserved** — only the PS (`AWS.M2.CARDDEMO.USRSEC.PS`)
  is deleted by the job, never the KSDS
  ([app/jcl/DUSRSECJ.jcl:23-26] deletes the PS).
- any state → same state (online sign-on): the `CICS READ` is non-mutating. ●
  [app/cbl/COSGN00C.cbl:211-219]

### SM-2 — the session role state `CARDDEMO-COMMAREA` ◐

Not a datastore record; CICS-held runtime context parked on the terminal
across `CICS RETURN`. Listed because it is where the **role state is mutated
and carried across program boundaries** in this unit. Persistence beyond the
CICS terminal attachment is not asserted: **○ unobserved** whether CICS
retains the commarea after terminal disconnect (CICS-side, outside the unit).

Persisted field (per unit's own files): `CDEMO-USER-TYPE` `PIC X(01)`
[app/cpy/COCOM01Y.cpy:26], written at [app/cbl/COSGN00C.cbl:227], shipped at
[app/cbl/COSGN00C.cbl:100-101] and [app/cbl/COSGN00C.cbl:233],
[app/cbl/COSGN00C.cbl:238].

States:
- **zeroed / unpopulated** — fresh entry, `EIBCALEN = 0`
  ([app/cbl/COSGN00C.cbl:80]), or any failed sign-on pass, which still falls
  through to `CICS RETURN TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA)` with a
  commarea that was never populated
  ([app/cbl/COSGN00C.cbl:98-102], [app/cbl/COSGN00C.cbl:241-256]). `●` for the
  code paths; flows.md lines 23-27 note the WS-commarea is all-zeros on fresh
  entry `◐`.
- **populated (authenticated)** — `CDEMO-FROM-TRANID 'CC00'`,
  `CDEMO-FROM-PROGRAM 'COSGN00C'`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE`
  (`'A'`/`'U'`), `CDEMO-PGM-CONTEXT 0`. ● [app/cbl/COSGN00C.cbl:224-228],
  [app/cbl/COSGN00C.cbl:231-239].

Transitions:
- zeroed → populated: `COSGN00C` successful sign-on (password match). ●
  [app/cbl/COSGN00C.cbl:223-228]
- populated → zeroed / re-populated by consumer: **○ unobserved** —
  `COADM01C`/`COMEN01C` are out of scope; when the child issues `CICS RETURN
  TRANSID('CC00')`, `COSGN00C` re-enters with whatever commarea the child
  passed back ([app/cbl/COSGN00C.cbl:80], [app/cbl/COSGN00C.cbl:231-239];
  flows.md lines 69-74 `◐` for the CICS task semantics).
- populated (role `'U'`) → populated (role `'A'`) in the same commarea: **○
  unobserved / not prevented** — nothing in this unit detects an overwritten
  `CDEMO-USER-TYPE` before the next `XCTL`/`RETURN` round-trip (S2 evidence,
  section 3 below).

Evidence checked for other persisted-and-mutated entities: none qualify —
the KSDS is the only datastore (SM-1); `SEC-USER-DATA` is read-only at
runtime ([app/cbl/COSGN00C.cbl:211-257]); BMS map items (`COSGN0AI`/`COSGN0AO`,
[app/cpy-bms/COSGN00.CPY:17], [app/cpy-bms/COSGN00.CPY:85-152]) and WS fields
are transient (`●`, [app/cbl/COSGN00C.cbl:36-46]); no other file write exists
(analysis.md lines 218-220, `◐`).

## 3. PERMISSIONS

### 3.1 The persisted role field ●
- Field: **`SEC-USR-TYPE`**, `PIC X(01)`, byte 49 of the 80-byte
  `SEC-USER-DATA` row. Declared [app/cpy/CSUSR01Y.cpy:22].
- Record / store: `SEC-USER-DATA` in the KSDS
  `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` ([app/cpy/CSUSR01Y.cpy:17-23],
  [app/jcl/DUSRSECJ.jcl:64-73]).
- Domain values as stored: **`A`** (5 seed rows `ADMIN001`–`ADMIN005`) and
  **`U`** (5 seed rows `USER0001`–`USER0005`)
  [app/jcl/DUSRSECJ.jcl:35-44]; declared 88-domain on the commarea side:
  `CDEMO-USRTYP-ADMIN VALUE 'A'` / `CDEMO-USRTYP-USER VALUE 'U'`
  [app/cpy/COCOM01Y.cpy:27-28]. Any other byte is accepted as USER by the
  routing logic (RULE-auth-06).

### 3.2 Enforcement points where role is checked ●
- **Exactly one** in this unit: the `IF CDEMO-USRTYP-ADMIN` branch selecting
  `XCTL COADM01C` vs `XCTL COMEN01C`. ● [app/cbl/COSGN00C.cbl:230-239]
  (88 defined [app/cpy/COCOM01Y.cpy:27-28]; role loaded from the KSDS at
  [app/cbl/COSGN00C.cbl:227]).
- No other role test, no per-screen gate, no per-function gate exists in the
  unit (evidence checked: the complete decision surface of `COSGN00C` —
  MAIN-PARA dispatch [app/cbl/COSGN00C.cbl:75-102], PROCESS-ENTER-KEY
  [app/cbl/COSGN00C.cbl:110-140], READ-USER-SEC-FILE
  [app/cbl/COSGN00C.cbl:211-256]; analysis.md S2 verdict, lines 305-311).
- Fine-grained enforcement, if any, lives in `COADM01C`/`COMEN01C`
  (out of scope): **○ unobserved**. ◐
  (analysis.md lines 309-311, [app/cbl/COSGN00C.cbl:230-240]).

### 3.3 Divergence between persisted role data and runtime role data ● / ○
- Persisted: `SEC-USR-TYPE` (KSDS byte, re-readable on every sign-on)
  [app/cpy/CSUSR01Y.cpy:22]. Runtime: `CDEMO-USER-TYPE` (in-memory commarea
  byte), copied **verbatim** at
  [app/cbl/COSGN00C.cbl:227].
- The runtime copy is the **trusted** role for the session: once copied, this
  unit performs **no signature, no re-read, no re-check** of the KSDS value
  for the life of the commarea. A client of a later screen can overwrite
  `CDEMO-USER-TYPE` in the same commarea before the next `XCTL`/`RETURN`
  round-trip, and nothing in this unit detects it. ● (the copy and the
  absence of any check are read in source) **○** (whether the CICS/task
  environment prevents commarea tampering — not source-determinable).
  **S2 marker, required evidence: analysis.md line 312 — "CDEMO-USER-TYPE is
  copied verbatim from the KSDS into the commarea … this unit provides no
  signature or re-read to detect that."** [app/cbl/COSGN00C.cbl:227]

### 3.4 Actions with NO authorization check (feed anomaly class S2)
- **Sign-on screen entry and credential submission**: no gate at all —
  reachable by any terminal on `CC00` (RULE-auth-10). ◐
  [app/cbl/COSGN00C.cbl:80-95]
- **Role selection at sign-on**: not checked against anything independent —
  it is the role data itself driving a branch (self-justifying), and the
  only discriminator is `'A'` vs everything-else (RULE-auth-05/06). ●
  [app/cbl/COSGN00C.cbl:230-240]
- **Downstream access to `COADM01C`**: the admin menu is reached by `XCTL`
  with a commarea whose role byte is trusted, not verified
  (see 3.3; analysis.md line 312 marker). ● (the `XCTL`) / ○ (whether
  `COADM01C` re-checks — out of scope, [app/cbl/COSGN00C.cbl:231-234]).

## 4. CROSS-UNIT NOTES

- **Commarea contract for `COADM01C` / `COMEN01C`** (both out of this unit):
  on success they receive `CDEMO-FROM-TRANID = 'CC00'`,
  `CDEMO-FROM-PROGRAM = 'COSGN00C'`, `CDEMO-USER-ID` (uppercased, ≤ 8 B),
  `CDEMO-USER-TYPE` (`'A'`/`'U'`), `CDEMO-PGM-CONTEXT = 0`. They must read
  these before mutating anything they rely on. ●
  [app/cbl/COSGN00C.cbl:224-239].
- **`CDEMO-TO-TRANID` / `CDEMO-TO-PROGRAM` are never set by this unit** — the
  commarea goes out with the destination fields blank; the receivers must
  either set them or ignore them. ● (never written, read in source) ○
  (consumer behaviour, out of scope). [app/cpy/COCOM01Y.cpy:23-24],
  [app/cbl/COSGN00C.cbl:224-228].
- **Re-entry contract**: `COSGN00C` stays on the CICS task stack after the
  `XCTL`; when the child `RETURN`s `TRANSID('CC00')`, `COSGN00C` re-enters
  with `EIBCALEN > 0` and whatever commarea the child passed — so a child
  that corrupts or drops the commarea fields re-enters an unpopulated
  sign-on context. ◐ (CICS XCTL/RETURN semantics) ● (the code paths)
  [app/cbl/COSGN00C.cbl:80], [app/cbl/COSGN00C.cbl:231-239].
- **Failed sign-on still ships a commarea**: every reject path falls through
  to `CICS RETURN TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA)` with a never-
  populated (zeroed) commarea — downstream/CICS must tolerate a zeroed
  commarea parked on `CC00`. ● (the return) ○ (whether expected —
  `questions.md`). [app/cbl/COSGN00C.cbl:98-102],
  [app/cbl/COSGN00C.cbl:241-256].
- **CICS file binding**: the online name `'USRSEC  '` must resolve to
  `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` via the CICS FILE definition, which is
  outside this unit — any unit reading credentials depends on that mapping.
  ○ [app/cbl/COSGN00C.cbl:39], [app/jcl/DUSRSECJ.jcl:64].
- **Credential policy shared with other units**: all units that display or
  transmit the identity work with the uppercased 8-char `CDEMO-USER-ID`
  (RULE-auth-03, RULE-auth-08); all 10 seeded accounts share password
  `PASSWORD` in plaintext (S1, [app/jcl/DUSRSECJ.jcl:35-44]).
