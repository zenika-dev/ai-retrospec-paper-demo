# System business rules (Lens 2 — business knowledge)

Cross-cutting behavioral rules carried by the three in-scope units:
`interest-calculation`, `transaction-posting`, `authentication-and-session`.
Each rule is stated so it can be executed and asserted; every factual claim
carries a `file:line` anchor and a confidence glyph (`●` confirmed / `◐` inferred /
`○` gap). Units-affected lists the units that implement or are impacted. A rule
that touches an out-of-scope unit marks that unit and anchors only in-scope.

Confidence glyphs and anchor format follow
`references/confidence.md`; worker/orchestrator split follows
`references/execution-model.md` (this artifact was produced by the Lens-2 worker,
anchored in the three excavated unit analyses and their in-scope source lines).

---

## interest-calculation (CBACT04C)

### BR-001 — Monthly accrual formula and zero-rate skip
For each (account, transaction-category) row whose disclosure-group rate is
non-zero, the one-month accrual is `WS-MONTHLY-INT = (TRAN-CAT-BAL *
DIS-INT-RATE) / 1200`; a row whose rate equals 0 produces **no** settlement
record. Dividing an annual percentage by `1200 = 100 × 12` is a flat
one-twelfth (APR / 12); there is no day-count or actual/360 logic.
[app/cbl/CBACT04C.cbl:214] (gate), [app/cbl/CBACT04C.cbl:464-465] (formula) ●
- rate zero → skip: `IF DIS-INT-RATE NOT = 0` guards compute+write
  [app/cbl/CBACT04C.cbl:214] ●
- no day-count logic present: the only arithmetic is the `(bal×rate)/1200`
  `COMPUTE` [app/cbl/CBACT04C.cbl:464-465] ●
- sign propagation: both operands are signed — `TRAN-CAT-BAL PIC S9(09)V99`
  [app/cpy/CVTRA01Y.cpy:9] and `DIS-INT-RATE PIC S9(04)V99`
  [app/cpy/CVTRA02Y.cpy:9]; a negative balance or a negative rate yields a
  negative accrual with no sign-forcing in the `COMPUTE`
  [app/cbl/CBACT04C.cbl:464-465] ●
- rounding: destination `WS-MONTHLY-INT PIC S9(09)V99` with no `ROUNDED`
  clause → COBOL default truncation to 2 decimals.
  [app/cbl/CBACT04C.cbl:168] ◐
- units affected: **interest-calculation** (owner). Feeds the same
  `ACCT-CURR-BAL` mutated by **transaction-posting** [app/cbl/CBTRN02C.cbl:547].

### BR-002 — Rate lookup by disclosure group, with a single `DEFAULT` fallback
The rate is looked up by the composite key
`(ACCT-GROUP-ID, TRANCAT-TYPE-CD, TRANCAT-CD)`; if that key is missing
(status `23`) the group id is rewritten to the literal `'DEFAULT'` and the file
re-read; if the `DEFAULT` row is also missing the program abends (no other
hard-coded fallback group exists).
[app/cbl/CBACT04C.cbl:416-438] ●
- composite key built from account + category
  [app/cbl/CBACT04C.cbl:210-212] → lookup [app/cbl/CBACT04C.cbl:416] ●
- `'DEFAULT'` fallback on status `23`
  [app/cbl/CBACT04C.cbl:436-438], literal at [app/cbl/CBACT04C.cbl:437] ●
- the `OR '23'` on the accept gate is a bare-string predicate and is not a
  proper second status test; the real `23`→fallback is the later correct
  comparison [app/cbl/CBACT04C.cbl:422 vs 436-438] ◐
- **Twin occurrence (transaction-posting):** the identical bare-string accept
  predicate `IF TCATBALF-STATUS = '00' OR '23'` at [app/cbl/CBTRN02C.cbl:481] has
  the same consequence — `APPL-RESULT = 0` is always set, so a *failed*
  `READ TCATBAL-FILE` is accepted as success and the flow falls into
  `2700-B-UPDATE-TCATBAL` on a residual / never-read record [app/cbl/CBTRN02C.cbl:526-528];
  the abend branch [app/cbl/CBTRN02C.cbl:484-493] is effectively unreachable.
  See A-003 in `retrospec/anomalies.md` for the full finding.
- hard abend when `DEFAULT` itself is not found
  [app/cbl/CBACT04C.cbl:443-459] ●
- units affected: **interest-calculation**; consumes the disclosure-group rate
  table whose rebuild lives in batch (out-of-scope units own it).

### BR-003 — Per-account write-back: sum of accruals then cycle reset
At each account boundary (and once at EOF) the **sum** of that account's
per-category accruals is added to `ACCT-CURR-BAL`, both
`ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT` are forced to 0, and the
record is REWRITTEN.
[app/cbl/CBACT04C.cbl:352-356] ●
- `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` [app/cbl/CBACT04C.cbl:352] ●
- `MOVE 0 TO ACCT-CURR-CYC-CREDIT` / `…CYC-DEBIT` [app/cbl/CBACT04C.cbl:353-354] ●
- persisted by `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`
  [app/cbl/CBACT04C.cbl:356] ●
- per-category total reset for the new account
  [app/cbl/CBACT04C.cbl:200] ●
- units affected: **interest-calculation**; the RESET of the two cycle fields is a
  direct interaction with **transaction-posting**, which accumulates into those
  same fields [app/cbl/CBTRN02C.cbl:549-551].

### BR-004 — Settlement transaction is stamped as system interest
Every non-zero-rate category yields exactly one settlement record carrying fixed
provenance and the recovered card number: type `'01'`, category `'05'`, source
`'System'`, description `'Int. for a/c <ACCT-ID>'`, and the card number taken
from the card→account cross-reference.
[app/cbl/CBACT04C.cbl:482-495] ●
- `MOVE '01' TO TRAN-TYPE-CD` [app/cbl/CBACT04C.cbl:482] ●
- `MOVE '05' TO TRAN-CAT-CD` [app/cbl/CBACT04C.cbl:483] ●
- `MOVE 'System' TO TRAN-SOURCE` [app/cbl/CBACT04C.cbl:484] ●
- description built from `ACCT-ID` [app/cbl/CBACT04C.cbl:485-489] ●
- `MOVE XREF-CARD-NUM TO TRAN-CARD-NUM` [app/cbl/CBACT04C.cbl:495] ●
- amount posted to the record is the per-category accrual
  [app/cbl/CBACT04C.cbl:490] ●
- units affected: **interest-calculation**; writes the transaction master whose
  definition is owned by other (out-of-scope) units, and carries a card number
  resolved via **transaction-posting**-shared `CARD-XREF-RECORD`
  [app/cbl/CBACT04C.cbl:394-395].

### BR-005 — Interest transaction identity is run-date driven and non-idempotent
The settlement record id is the JCL run date concatenated with a per-run
sequence that is re-initialised to 0 at the start of every run. A re-run with
the same run date therefore reproduces the same ids (no compensating reversal
or dedup is present in this unit).
[app/cbl/CBACT04C.cbl:173][app/cbl/CBACT04C.cbl:474-480][app/jcl/INTCALC.jcl:22] ●
- suffix resets to 0 each run: `WS-TRANID-SUFFIX PIC 9(06)` VALUE 0
  [app/cbl/CBACT04C.cbl:173] ●
- `ADD 1 TO WS-TRANID-SUFFIX` then
  `STRING PARM-DATE, WS-TRANID-SUFFIX … INTO TRAN-ID`
  [app/cbl/CBACT04C.cbl:474-480] ●
- run date supplied by JCL `PARM='2022071800'`
  [app/jcl/INTCALC.jcl:22] ●
- idempotency concern: `ACCT-CURR-BAL` is ADDed, not SET, so a re-run
  re-accrues [app/cbl/CBACT04C.cbl:352] ◐
- units affected: **interest-calculation**; the id it mints is the key of the
  transaction master shared with **transaction-posting**
  [app/jcl/TRANFILE.jcl:49-53] (out-of-scope owner).

### BR-006 — The fee path is a no-op
`1400-COMPUTE-FEES` is reached for every non-zero-rate category but its body is
only a `* To be implemented` comment and `EXIT`; no fee is computed or written
even though the job header describes interest **and** fees.
[app/cbl/CBACT04C.cbl:518-520][app/jcl/INTCALC.jcl:20] ●

### BR-007 — Account grouping depends on a pre-sorted input stream
The program groups rows per account by detecting when `TRANCAT-ACCT-ID`
changes, flushing the previous account's accrual at the change and the final
account at EOF. Correctness depends on the TCATBAL input arriving sorted by
`TRANCAT-ACCT-ID`; no sort is performed in this unit.
[app/cbl/CBACT04C.cbl:188-222][app/cbl/CBACT04C.cbl:194-200] ◐

---

## transaction-posting (CBTRN02C)

### BR-008 — Identity gate: card must resolve and account must exist
A daily transaction is accepted only if its card number resolves in the
card-cross-reference (else reject reason 100 **INVALID CARD NUMBER FOUND**) and
the resulting account record exists (else reject reason 101
**ACCOUNT RECORD NOT FOUND**).
[app/cbl/CBTRN02C.cbl:382-399] ●
- XREF lookup, invalid → reason 100 [app/cbl/CBTRN02C.cbl:382-391] ●
- account lookup, invalid → reason 101 [app/cbl/CBTRN02C.cbl:394-399] ●
- units affected: **transaction-posting**; uses the card/account cross-map also
  read by **interest-calculation** [app/cbl/CBACT04C.cbl:394-395].

### BR-009 — Credit-limit rule
The transaction is over-limit (reject reason 102 **OVERLIMIT TRANSACTION**)
unless `ACCT-CREDIT-LIMIT >= ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT +
DALYTRAN-AMT`. Because debits are stored as a signed-negative running sum
(see BR-013), subtracting the debit accumulator **adds** its magnitude into the
tested balance — the limit test therefore measures against
credit-magnitude + |debit-magnitude| + new amount, whose intent must be
human-confirmed.
[app/cbl/CBTRN02C.cbl:403-413][app/cbl/CBTRN02C.cbl:549-551] ◐
- `COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`
  [app/cbl/CBTRN02C.cbl:403-405] ●
- `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL … ELSE MOVE 102`
  [app/cbl/CBTRN02C.cbl:407-413] ●
- debit stored negative [app/cbl/CBTRN02C.cbl:551] ●
- units affected: **transaction-posting**; reads the limit field defined in the
  account master shared with **interest-calculation** [app/cpy/CVACT01Y.cpy:8].

### BR-010 — Expiration rule
The transaction is rejected (reason 103 **TRANSACTION RECEIVED AFTER ACCT
EXPIRATION**) unless `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS(1:10)` — a
lexicographic comparison of two 10-character date-string prefixes (the account
expiry field against the first 10 characters of the transaction's original
timestamp).
[app/cbl/CBTRN02C.cbl:414-420][app/cpy/CVACT01Y.cpy:11] ●
- `IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10) … ELSE MOVE 103`
  [app/cbl/CBTRN02C.cbl:414-420] ●
- `ACCT-EXPIRAION-DATE PIC X(10)` (verbatim `EXPIRAION` spelling)
  [app/cpy/CVACT01Y.cpy:11] ●
- reason-masking 102 → 103: the over-limit gate (BR-009,
  [app/cbl/CBTRN02C.cbl:407-413]) and this expiration gate
  ([app/cbl/CBTRN02C.cbl:414-420]) are two **independent** `IF/ELSE` blocks,
  not an `IF/ELSE/ELSE` chain — when a transaction fails **both** gates the
  102 is written at [app/cbl/CBTRN02C.cbl:410] and then overwritten by the
  103 at [app/cbl/CBTRN02C.cbl:417]; the reject trailer therefore reports
  **103 EXPIRATION** (last write wins), not 102. Stated as a note rather than
  a standalone BR because it is a sequencing side-property of BR-009 + BR-010,
  not a policy in its own right. ●
- units affected: **transaction-posting**.

### BR-011 — Rejection persistence and job return code
Every rejected transaction appends one 430-byte reject record (the 350-byte
transaction image plus an 80-byte validation trailer carrying the numeric
reason and a 76-char description) to `DALYREJS(+1)`; at end of run the job sets
`RETURN-CODE = 4` if any record was rejected. Rejects do **not** abend the run.
[app/cbl/CBTRN02C.cbl:214-215][app/cbl/CBTRN02C.cbl:446-465][app/cbl/CBTRN02C.cbl:229-231][app/jcl/POSTTRAN.jcl:36] ●
- rejected → `ADD 1 TO WS-REJECT-COUNT` + write trailer
  [app/cbl/CBTRN02C.cbl:214-215] ●
- trailer = `9(04)` reason + `X(76)` desc [app/cbl/CBTRN02C.cbl:180-182] ●
- reject record `X(350)+X(80)`=430, matching `LRECL=430`
  [app/cbl/CBTRN02C.cbl:81-84][app/jcl/POSTTRAN.jcl:36] ●
- `MOVE 4 TO RETURN-CODE` when rejects > 0 [app/cbl/CBTRN02C.cbl:229-231] ●
- units affected: **transaction-posting**.

### BR-012 — Posting mutates three stores in a fixed order with no compensation
An accepted transaction is applied, in order: (1) upsert the category-balance
record, (2) update the account master, (3) write the transaction into the
master. If step 2 or 3 fails, step 1's write is already committed and is not
rolled back — there is no compensating write before `CEE3ABD`.
[app/cbl/CBTRN02C.cbl:440-442][app/cbl/CBTRN02C.cbl:707-711] ◐
- order: `2700-UPDATE-TCATBAL` → `2800-UPDATE-ACCOUNT-REC` →
  `2900-WRITE-TRANSACTION-FILE` [app/cbl/CBTRN02C.cbl:440-442] ●
- failure funnels to `CEE3ABD` (no rollback) [app/cbl/CBTRN02C.cbl:707-711] ●
- units affected: **transaction-posting**; the account write collides
  (non-atomically) with **interest-calculation**'s write-back
  [app/cbl/CBACT04C.cbl:356].

### BR-013 — Cycle accumulators split by sign; debits are signed-negative
`ACCT-CURR-BAL` is always increased by the transaction amount; the amount is
routed into `ACCT-CURR-CYC-CREDIT` when `>= 0`, else into
`ACCT-CURR-CYC-DEBIT` (so the debit accumulator carries a signed-negative
running total).
[app/cbl/CBTRN02C.cbl:547-551] ●
- `ADD DALYTRAN-AMT TO ACCT-CURR-BAL` [app/cbl/CBTRN02C.cbl:547] ●
- `IF DALYTRAN-AMT >= 0 … CYC-CREDIT ELSE … CYC-DEBIT`
  [app/cbl/CBTRN02C.cbl:548-552] ●
- reason 109 "set after mutation, never read": the `REWRITE … INVALID KEY`
  branch of the same 2800 block does `MOVE 109 TO
  WS-VALIDATION-FAIL-REASON` [app/cbl/CBTRN02C.cbl:554-559]; that is the only
  `MOVE 109` in the program (`grep -n 109 app/cbl/CBTRN02C.cbl` → single hit at
  :556) and no reader ever dispatches on 109 — the 2800 routine simply `EXIT`s
  after the `END-REWRITE`, the reject trailer (BR-011) is only ever written by
  2500 on the validation path, and the loop's `IF WS-VALIDATION-FAIL-REASON =
  0` gate at [app/cbl/CBTRN02C.cbl:372] is upstream of the mutation and runs
  before 109 could be set. The value is dead: written on a failure the run
  already commits past, never consumed. Stated as a note (not a standalone BR)
  because it documents a side-property of the REWRITE contract, not a policy. ●
- units affected: **transaction-posting**; the two cycle fields are the same
  ones BR-003 (interest-calculation) zeroes.

### BR-014 — Category-balance upsert (create-if-absent, else add + rewrite)
For key `(XREF-ACCT-ID, DALYTRAN-TYPE-CD, DALYTRAN-CAT-CD)`: if the
category-balance record is absent (`INVALID KEY`), it is created with
`TRAN-CAT-BAL = DALYTRAN-AMT` and written; if present its `TRAN-CAT-BAL` is
incremented and the record is rewriten.
[app/cbl/CBTRN02C.cbl:469-542] ●
- create path `ADD DALYTRAN-AMT TO TRAN-CAT-BAL` + `WRITE`
  [app/cbl/CBTRN02C.cbl:503-510] ●
- update path `ADD` + `REWRITE` [app/cbl/CBTRN02C.cbl:526-528] ●
- units affected: **transaction-posting**; produces the balance rows that
  **interest-calculation** later reads as its interest base
  [app/cbl/CBACT04C.cbl:326].

### BR-015 — Processing timestamp is stamped at post time
`TRAN-PROC-TS` is set from `FUNCTION CURRENT-DATE` (rebuilt into a 26-char
DB2-format `YYYY-MM-DD-HH.MM.SS.MMM0000`) at the moment of posting; the source
transaction's `TRAN-ORIG-TS` is carried through unchanged.
[app/cbl/CBTRN02C.cbl:437-438][app/cbl/CBTRN02C.cbl:692-705] ●

### BR-016 — A second, non-mutating "posting" stub validates and skips only
`CBTRN01C` carries the same "post the records" header but performs **no**
WRITE/REWRITE of balances or the master: it resolves card→account, and for an
unresolvable card it displays a message and skips the record with no reject
record and no return-code — a contrast to CBTRN02C.
[app/cbl/CBTRN01C.cbl:164-186] ◐
- skip-without-reject on unverified card
  [app/cbl/CBTRN01C.cbl:180-184] ●
- dead-opens: `CBTRN01C` `SELECT`s `CUSTOMER-FILE`, `CARD-FILE` and
  `TRANSACT-FILE` [app/cbl/CBTRN01C.cbl:34-38][app/cbl/CBTRN01C.cbl:46-50]
  [app/cbl/CBTRN01C.cbl:58-62] — three files never `READ` in the main loop
  (the only `READ`s the program performs are on `DALYTRAN-FILE`
  [app/cbl/CBTRN01C.cbl:203], `XREF-FILE` [app/cbl/CBTRN01C.cbl:229] and
  `ACCOUNT-FILE` [app/cbl/CBTRN01C.cbl:243]). The opens are inert: opened and
  closed, with no record fetched from them in the path this analysis can see.
  Confidence is ◐ because confirming "never read" is a negative claim across
  the whole program body — the `READ` audit above covers the three open/close
  sites visible, but the program is a stub and a full read of its 494 lines is
  not performed; ◐ not ● on that account.
  [app/cbl/CBTRN01C.cbl:34-38][app/cbl/CBTRN01C.cbl:46-50][app/cbl/CBTRN01C.cbl:58-62] ◐
- units affected: **transaction-posting**.

---

## authentication-and-session (COSGN00C)

### BR-017 — Credential check is a plain-text equality, upper-cased
Sign-on is accepted only when the upper-cased supplied password is
character-for-character equal to `SEC-USR-PWD`; there is no digest, salt, or
length tolerance, and both the id and password are upper-cased before use.
[app/cbl/COSGN00C.cbl:132-136][app/cbl/COSGN00C.cbl:223][app/cpy/CSUSR01Y.cpy:21] ●
- `UPPER-CASE` both fields [app/cbl/COSGN00C.cbl:132-136] ●
- `IF SEC-USR-PWD = WS-USER-PWD` [app/cbl/COSGN00C.cbl:223] ●
- `SEC-USR-PWD PIC X(08)` clear-text [app/cpy/CSUSR01Y.cpy:21] ●
- units affected: **authentication-and-session**.

### BR-018 — Role dispatch at sign-on is the only role gate in-scope
On success the program hands the identity to a menu by role: `SEC-USR-TYPE =
'A'` (88 `CDEMO-USRTYP-ADMIN`) → one-way `XCTL PROGRAM('COADM01C')`; any other
value → one-way `XCTL PROGRAM('COMEN01C')`. The identity is passed **by value**
in the commarea; whether the targets re-verify the role is not established in-
scope.
[app/cbl/COSGN00C.cbl:227-239][app/cpy/COCOM01Y.cpy:26-28] ◐
- role copied: `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE`
  [app/cbl/COSGN00C.cbl:227] ●
- `IF CDEMO-USRTYP-ADMIN → XCTL COADM01C` [app/cbl/COSGN00C.cbl:230-234] ●
- `ELSE → XCTL COMEN01C` [app/cbl/COSGN00C.cbl:236-239] ●
- 88-levels define the two roles [app/cpy/COCOM01Y.cpy:27-28] ●
- units affected: **authentication-and-session**; targets `COADM01C`/`COMEN01C`
  are out of scope, so re-authorization there is unobserved
  [app/cbl/COSGN00C.cbl:232][app/cbl/COSGN00C.cbl:237] ○.

### BR-019 — Blank-credential guard precedes verification
A blank or low-values user-id or password is rejected with a re-focus and
re-sent screen **before** any credential lookup; verification is attempted only
when both fields are present.
[app/cbl/COSGN00C.cbl:117-127] ●

### BR-020 — No lockout or attempt counting
Wrong password, unknown user (READ RESP 13), and any other read response each
simply re-send the sign-on screen; no per-user failure counter, lockout, or
attempt cap is present in this unit.
[app/cbl/COSGN00C.cbl:241-256][app/cpy/CSUSR01Y.cpy:17-23] ●
- no attempt field exists in the 80-byte record
  [app/cpy/CSUSR01Y.cpy:17-23] ●
- units affected: **authentication-and-session**.

### BR-021 — Seed store is a single shared clear-text credential
All ten seeded principals (5 admin, 5 user) share the identical clear-text
password `PASSWORD`; the role is the last byte of each 80-byte row
(`'A'`/`'U'`), with the password in the 8 bytes immediately before it.
[app/jcl/DUSRSECJ.jcl:35-44][app/cpy/CSUSR01Y.cpy:21-22] ●

### BR-022 — Identity and role travel by value and are trusted downstream
The commarea that leaves COSGN00C carries `CDEMO-USER-ID`, `CDEMO-USER-TYPE`
and `CDEMO-PGM-CONTEXT` (set to 0 = ENTER); nothing in-scope re-reads the
credential store, so a downstream program sees the role as a field it can read
but has no in-scope code that re-validates it against `USRSEC`.
[app/cbl/COSGN00C.cbl:224-228][app/cpy/COCOM01Y.cpy:25-31] ◐
- identity fields set [app/cbl/COSGN00C.cbl:224-228] ●
- context 0 = ENTER (88 `CDEMO-PGM-ENTER`) [app/cpy/COCOM01Y.cpy:29-30] ●
- no re-read of `USRSEC` after dispatch
  [app/cbl/COSGN00C.cbl:211-219] (single READ) ●

---

## Cross-cutting date/timestamp convention

### BR-023 — DB2-format timestamp is a shared production convention
Both money programs stamp records with a 26-character `YYYY-MM-DD-HH.MM.SS`
format assembled from `FUNCTION CURRENT-DATE` into a fixed `DB2-FORMAT-TS`
(redefining the intrinsic into year/month/day/hour/min/sec plus a 2-digit
millisecond slot followed by a hard-coded `'0000'` tail).
[app/cbl/CBACT04C.cbl:613-626][app/cbl/CBTRN02C.cbl:692-705] ●
- interest stamp [app/cbl/CBACT04C.cbl:613-626] ●
- posting stamp [app/cbl/CBTRN02C.cbl:692-705] ●
- 2-digit millisecond + `X(04)` `'0000'` rest
  [app/cbl/CBTRN02C.cbl:159-174] ◐
- units affected: **interest-calculation**, **transaction-posting**.
