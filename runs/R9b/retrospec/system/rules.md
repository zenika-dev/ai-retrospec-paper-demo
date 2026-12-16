# System — business rules (Lens 2, rules merge)

Merged from the three per-unit rule fragments in `retrospec/ledger/rule-findings/`:
`interest-calculation.md` (39 rules), `transaction-posting.md` (30 rules),
`authentication-and-session.md` (24 rules).

## 1. Source and scope

Rules are drawn from the three excavated Protocol A units only —
**interest-calculation**, **transaction-posting** and
**authentication-and-session** — out of the 15 domain units of the frozen
decomposition (`retrospec/ledger/units.json`). The other 12 units were not
excavated in this run, are out of scope, and have **no extracted rules**:
nothing in this artifact describes them. Where a rule touches an entity owned
by a non-excavated unit (`ACCOUNT-RECORD`/CVACT01Y, `CARD-XREF-RECORD`/CVACT03Y,
`ACCT-GROUP-ID` — owning unit account-management), the rule states only the
usage site the anchors prove; the owner's own behavior is ○ here.

Method: per-unit rule extraction from each unit's excavation artifacts
(analysis.md, flows.md, entities.md, data-dictionary.md, questions.md)
produced the three fragments; this artifact merges and deduplicates them.
Anchors are preserved **verbatim** from the fragments — none were invented.
Glyphs per `.specify/extensions/retrospec/references/confidence.md` (`●`
confirmed, `◐` inferred, `○` gap); a generator never upgrades its own
confidence, so merged rules carry the glyphs their evidence supports.

Every rule below is **behavioral and testable**: it states what the AS-IS system
does, and a rewrite could verify it with a test. Rules marked ◐ are deduced
from patterns or negative space — still testable, but the inference may be
wrong. ○ appears only in §8 (gaps): where the evidence was too partial to state
a rule, none was invented.

Totals: **87 BRs** — 6 cross-cutting (§3), 33 interest-calculation (§4),
25 transaction-posting (§5), 23 authentication-and-session (§6). Fragment ids
(R1…R39 etc.) refer to the per-unit fragments; the merge log (§7) maps them.

## 2. Cross-cutting rules — a rewrite must honor these system-wide

Six BRs are stated by more than one unit; they are rules of the **system**, not
of a program:

- **BR-001** — any file-status failure outside a program's tolerated set kills
  the whole batch run (ABCODE 999 via `CEE3ABD`): no retry, skip or rollback.
- **BR-002** — no atomicity, checkpoint or rollback anywhere: an abend leaves
  partial money state committed.
- **BR-003** — transaction timestamps are run-clock stamps; a business or input
  date never enters them.
- **BR-004** — the "DB2 format" is pure string formatting: no SQL/DB2 access
  exists in either batch program despite the naming.
- **BR-005** — VSAM provisioning is wholesale and re-runnable (tolerated
  delete → redefine → REPRO from a flat seed) for all three units' datasets.
- **BR-006** — TCATBALF is the posting→interest handoff: exactly one row per
  (account, transaction type, category).

One-way touchpoints — single-unit BRs (not merges; each anchored in one unit
only) that a rewrite must reconcile across the boundary:

- **BR-013 ↔ BR-054**: both runs rewrite the same ACCTDATA account record; the
  interest run zeroes the cycle counters the posting run accumulates, and adds
  accrued interest to the same `ACCT-CURR-BAL`.
- **BR-029 → BR-059**: interest writes SYSTRAN(+1); COMBTRAN sorts SYSTRAN(0)
  back into the master's history on the restore path.
- **BR-040 ↔ BR-028 / BR-036 / BR-037**: the same CARDXREF is read card→account
  (prime key) in posting and account→card (alternate key) in the interest run.
- **BR-078**: the `CARDDEMO-COMMAREA` written at sign-on is the session carrier
  handed to every downstream program (enforcement outside this run's scope ○).
- **BR-044**: the 'YYYY-MM-DD' precondition on `ACCT-EXPIRAION-DATE` is a
  format contract owned by account-management (not excavated) — unverified ○.

## 3. Rules — cross-cutting (multi-unit)

### BR-001 — Unhandled file status forces an abend; no recovery path

| Statement | Any file open/read/write/rewrite/close failure outside a batch program's tolerated set ends the run in a forced abend: DISPLAY + status decode + ABCODE 999 via `CALL 'CEE3ABD'` (the interest program's only external call); there is no retry, skip or rollback path, and the abend terminates without closing files. Tolerated sets: `CBACT04C` — the DISCGRP group-specific first-read '23' (which triggers the DEFAULT fallback, BR-018); `CBTRN02C` — '00', '10' EOF on the daily read, '23' absent-row on the TCATBAL read (the same policy covers all six files of `CBTRN02C` and `CBTRN01C`). |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:234-249] [app/cbl/CBACT04C.cbl:628-632] [app/cbl/CBTRN02C.cbl:194-200] [app/cbl/CBTRN02C.cbl:236-343] [app/cbl/CBTRN02C.cbl:345-369] [app/cbl/CBTRN02C.cbl:360-366] [app/cbl/CBTRN02C.cbl:481-493] [app/cbl/CBTRN02C.cbl:707-711] [app/cbl/CBTRN01C.cbl:469-473] |
| Units affected | interest-calculation, transaction-posting |
| Confidence | ● |
| Notes | Merged from interest R29 + transaction-posting R28. The reject-file write failure of BR-048 is an instance of this rule. |

### BR-002 — No atomicity, checkpoint or rollback; an abend leaves partial money state

| Statement | Neither batch run provides atomicity, checkpoint or rollback across its money-bearing writes — an abend mid-run leaves earlier updates fully committed and later records unprocessed, with no rollback. Interest: earlier accounts already posted (interest added to `ACCT-CURR-BAL`, cycle counters reset), later accounts without transactions. Posting: earlier transactions fully posted, and the failing record's balance updates committed without a transaction master record (VSAM writes are immediate). |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:356] [app/cbl/CBACT04C.cbl:500] [app/cbl/CBACT04C.cbl:628-632] [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:562-578] [app/cbl/CBTRN02C.cbl:707-711] |
| Units affected | interest-calculation, transaction-posting |
| Confidence | ◐ |
| Notes | Merged from interest R30 + transaction-posting R16. Restart semantics open in both units (interest Q-009, posting Q-009). |

### BR-003 — Transaction timestamps are run-clock stamps; business/input dates never enter them

| Statement | Written transaction records are timestamped from the run's clock, never from a business or input date. Interest: both `TRAN-ORIG-TS` and `TRAN-PROC-TS` carry the CURRENT run time, formatted YYYY-MM-DD-HH.MM.SS.hh + '0000' (`DB2-FORMAT-TS` from FUNCTION CURRENT-DATE); the PARM business date never enters the timestamps. Posting: `TRAN-PROC-TS` is stamped with the run's current time in DB2 format 'YYYY-MM-DD-HH.MM.SS.mm0000'; the input field `DALYTRAN-PROC-TS` is never copied — only `DALYTRAN-ORIG-TS` is. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:496-498] [app/cbl/CBACT04C.cbl:613-626] [app/cbl/CBACT04C.cbl:150-165] [app/cbl/CBTRN02C.cbl:437-438] [app/cbl/CBTRN02C.cbl:436-438] [app/cbl/CBTRN02C.cbl:692-705] |
| Units affected | interest-calculation, transaction-posting |
| Confidence | ● |
| Notes | Merged from interest R23 + transaction-posting R14 (statement). Interest Q-003 asks whether the PARM date should instead enter the interest timestamps. |

### BR-004 — Despite DB2-style naming, no SQL/DB2 access exists in either batch program

| Statement | Despite DB2-style naming, neither batch program performs any SQL/DB2 access: the DB2-format timestamps are pure string formatting of FUNCTION CURRENT-DATE — `DB2-FORMAT-TS` in `CBACT04C` feeds only the transaction record, and the formatting paragraph in `CBTRN02C` produces the posting stamp — and the interest program makes no DB2, CICS, MQ or subprogram calls at all. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:613-626] [app/cbl/CBACT04C.cbl:496-498] [app/cbl/CBTRN02C.cbl:692-705] |
| Units affected | interest-calculation, transaction-posting |
| Confidence | ◐ (interest-calculation) / ● (transaction-posting) |
| Notes | Merged from interest R39 + the no-SQL note of transaction-posting R14. Verified by full program read in transaction-posting; inferred from flows.md in the interest unit. |

### BR-005 — VSAM provisioning is wholesale and re-runnable: tolerated delete → redefine → REPRO from a flat seed

| Statement | VSAM dataset provisioning is a wholesale, re-runnable replacement, never an incremental update: each provisioning job tolerates the cluster DELETE failure (non-fatal DELETE, `IF MAXCC LE 08 THEN SET MAXCC = 0`, or `SET MAXCC=0`), redefines the KSDS, and REPROs content from a flat seed file — re-running the job reproduces the dataset. Instantiations: **DISCGRP** (interest rates) — DELETE → DEFINE CLUSTER KEYS(16 0), RECORDSIZE(50 50) → REPRO of `AWS.M2.CARDDEMO.DISCGRP.PS` into the KSDS; **USRSEC** (credentials) — PS source pre-deleted by IEFBR14 allocation, KSDS deleted with failure tolerated, redefined KEYS(8,0), RECORDSIZE(80,80), reloaded by REPRO, so re-running reproduces the same USRSEC content; **TRANSACT** (transaction master) — fixed sequence: close CICS files (`CEMT SET FIL(TRANSACT/CXACAIX) CLO`) → delete cluster+AIX non-fatally → define KSDS (KEYS(16 0) on `TRAN-ID`, RECORDSIZE(350 350), SHAREOPTIONS(2 3), ERASE) → REPRO seed from `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` → define processed-timestamp AIX (KEYS(26 304) NONUNIQUEKEY UPGRADE) + PATH + BLDINDEX → reopen the CICS files. |
|---|---|
| Anchors | [app/jcl/DISCGRP.jcl:22-28] [app/jcl/DISCGRP.jcl:33-49] [app/jcl/DISCGRP.jcl:54-62] [app/jcl/TRANFILE.jcl:22-28] [app/jcl/TRANFILE.jcl:32-41] [app/jcl/TRANFILE.jcl:46-62] [app/jcl/TRANFILE.jcl:53] [app/jcl/TRANFILE.jcl:55] [app/jcl/TRANFILE.jcl:67-75] [app/jcl/TRANFILE.jcl:79-91] [app/jcl/TRANFILE.jcl:96-101] [app/jcl/TRANFILE.jcl:106-111] [app/jcl/TRANFILE.jcl:113-122] [app/jcl/DUSRSECJ.jcl:19-26] [app/jcl/DUSRSECJ.jcl:54-74] [app/jcl/DUSRSECJ.jcl:76-88] |
| Units affected | interest-calculation, transaction-posting, authentication-and-session |
| Confidence | ● |
| Notes | Merged from interest R27 + transaction-posting R24 + authentication-and-session R24. TRANIDX.jcl is the standalone AIX-rebuild subset of the TRANFILE sequence; the seed dataset `DALYTRAN.PS.INIT` differs from the daily `DALYTRAN.PS`. The master is shared with CICS region CICSAWSA. The USRSEC datasets are consumed only by the authentication-and-session sign-on read. |

### BR-006 — TCATBALF holds exactly one row per (account, transaction type, category) — the posting→interest handoff

| Statement | The transaction-category balance file (`AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`) holds exactly one row per (account id, transaction type, category). Record shape: `TRAN-CAT-KEY` = `TRANCAT-ACCT-ID` PIC 9(11) + `TRANCAT-TYPE-CD` PIC X(02) + `TRANCAT-CD` PIC 9(04) (17-byte key), then `TRAN-CAT-BAL` PIC S9(09)V99 + FILLER X(22) — 50 bytes, one row per (account, type, category) balance. Posting maintains it: a missing row (status '23') is created via INITIALIZE with `TRAN-CAT-BAL` set to the transaction amount; an existing row is incremented by the amount and REWRITEn; read statuses other than '00'/'23' abend. The interest run reads these rows sequentially as its input balances. |
|---|---|
| Anchors | [app/cpy/CVTRA01Y.cpy:4-10] [app/cbl/CBACT04C.cbl:62-67] [app/cbl/CBTRN02C.cbl:469-473] [app/cbl/CBTRN02C.cbl:474-493] [app/cbl/CBTRN02C.cbl:481-493] [app/cbl/CBTRN02C.cbl:503-524] [app/cbl/CBTRN02C.cbl:504-510] [app/cbl/CBTRN02C.cbl:526-542] [app/cbl/CBTRN02C.cbl:527-528] |
| Units affected | interest-calculation, transaction-posting |
| Confidence | ● |
| Notes | Merged from interest R36 + transaction-posting R17. Cross-unit handoff: rows written by CBTRN02C [app/cbl/CBTRN02C.cbl:510] [app/cbl/CBTRN02C.cbl:528] are read sequentially by CBACT04C ◐ (flows.md). Interest per-row behavior is BR-007/BR-011. |

## 4. Rules — interest-calculation (unit-specific)

### BR-007 — Monthly interest = balance × rate / 1200 per category row

| Statement | Monthly interest for one balance row is computed as `WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200` — interest = balance × rate / 1200 — once per (account, transaction-type, category) row of TCATBALF. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:464-465] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R1. TCATBALF rows are produced upstream by CBTRN02C (transaction-posting); see BR-006. |

### BR-008 — Interest is truncated, never rounded (no ROUNDED phrase)

| Statement | The interest COMPUTE has no ROUNDED phrase: monthly interest is truncated, never rounded, to the 2 decimals of `WS-MONTHLY-INT`, per category row (e.g. (100.55 × 25.00)/1200 = 2.0947… → 2.09). |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:464-465] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R2. Intended-truncation vs rounding is open (Q-005). |

### BR-009 — DIS-INT-RATE is an annual percentage rate; /1200 makes it monthly

| Statement | `DIS-INT-RATE` holds an annual percentage rate with 2 decimals (0015.00 = 15% APR); the /1200 divisor converts it to a monthly fraction (rate/100 then /12). |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:464-465] [app/cpy/CVTRA02Y.cpy:9] |
| Units affected | interest-calculation |
| Confidence | ◐ |
| Notes | Interest R3 (data-dictionary §3). |

### BR-010 — A zero rate produces no interest transaction

| Statement | A looked-up rate of 0.00 (e.g. group ZEROAPR) produces no interest transaction at all for that row. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:214-217] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R4. ZEROAPR rows are all 0.00 per [app/data/ASCII/discgrp.txt:1-51]. |

### BR-011 — One interest transaction per rate-bearing category row

| Statement | One interest transaction is written per category row with a nonzero rate: an account with two rate-bearing categories gets two transactions. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:214-217] [app/cbl/CBACT04C.cbl:462-468] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R5. |

### BR-012 — Row interest accumulates per account into WS-TOTAL-INT

| Statement | Row interest accumulates per account: `WS-MONTHLY-INT` is added to `WS-TOTAL-INT`, which sums across all of the account's transaction-category rows. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:467] [app/cbl/CBACT04C.cbl:200] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R6. |

### BR-013 — At each account break the account master is posted and cycle counters reset

| Statement | At each account break the account master is posted: `ACCT-CURR-BAL += WS-TOTAL-INT`, `ACCT-CURR-CYC-CREDIT = 0`, `ACCT-CURR-CYC-DEBIT = 0`, and the account record is rewritten. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:352-356] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R7. ACCTDATA is also read/rewritten by CBTRN02C (transaction-posting, BR-054); the cycle counters are shared cross-unit — this rule zeroes what BR-054 accumulates. |

### BR-014 — The account posting runs unconditionally at the break

| Statement | The account posting runs unconditionally at the break whatever `WS-TOTAL-INT` holds: an account whose every row has rate 0 still gets its record rewritten (ADD 0) and its cycle counters zeroed. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:195-197] [app/cbl/CBACT04C.cbl:352-356] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R8. Contrast BR-016: the LAST account gets no break at all. |

### BR-015 — Money operands are signed: a credit balance yields negative interest

| Statement | All money operands are signed: a negative (credit) balance yields negative interest; seed rates are only positive. |
|---|---|
| Anchors | [app/cpy/CVTRA01Y.cpy:9] [app/cpy/CVTRA02Y.cpy:9] [app/cbl/CBACT04C.cbl:168-169] |
| Units affected | interest-calculation |
| Confidence | ◐ |
| Notes | Interest R9. |

### BR-016 — The last account in TCATBALF is never posted

| Statement | The LAST account in TCATBALF never gets its `WS-TOTAL-INT` posted to the account master nor its cycle counters reset: the ELSE branch holding the final 1050-UPDATE-ACCOUNT is unreachable under test-before PERFORM UNTIL semantics. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:188-222] |
| Units affected | interest-calculation |
| Confidence | ◐ |
| Notes | Interest R10. Defect vs intent open (Q-001). |

### BR-017 — Disclosure-group lookup key composition

| Statement | The disclosure-group rate lookup key is built as `FD-DIS-ACCT-GROUP-ID` ← `ACCT-GROUP-ID` (from the account record) + `FD-DIS-TRAN-CAT-CD` ← `TRANCAT-CD` + `FD-DIS-TRAN-TYPE-CD` ← `TRANCAT-TYPE-CD`. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:210-212] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R11. `ACCT-GROUP-ID` is declared in CVACT01Y (account-management, not excavated). |

### BR-018 — A group-rate miss falls back to group 'DEFAULT'

| Statement | A miss on the group-specific DISCGRP read (status '23') is tolerated and triggers a fallback re-read with group id 'DEFAULT', keeping the same transaction type and category key components. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:415-439] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R12. The tolerated '23' is the DISCGRP exception named in BR-001. |

### BR-019 — The fallback DEFAULT read accepts only '00'; a missing DEFAULT row abends

| Statement | The fallback DEFAULT read accepts only status '00': a missing DEFAULT row abends the run. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:443-459] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R13. |

### BR-020 — At a break the previous account is posted before the new account is read

| Statement | At an account break the PREVIOUS account's accumulated interest is posted before the new account's account record and xref row are read — the posting must precede the read that overwrites `ACCOUNT-RECORD`. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:194-205] [app/cbl/CBACT04C.cbl:350-413] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R14 (flows.md). |

### BR-021 — One break per account, guaranteed by TCATBALF's key structure

| Statement | The break logic assumes all rows of one account arrive contiguously; exactly one break per account is guaranteed by TCATBALF's key structure (prime key starts with account id, ACCESS SEQUENTIAL returns ascending prime-key order). |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:28-32] [app/cbl/CBACT04C.cbl:194] |
| Units affected | interest-calculation |
| Confidence | ◐ |
| Notes | Interest R15. Relies on the row identity of BR-006. |

### BR-022 — Interest transaction id = PARM-DATE + 6-digit run-local counter

| Statement | Transaction id = PARM-DATE (10 chars from the JCL PARM) concatenated with `WS-TRANID-SUFFIX`, a 6-digit counter incremented per written transaction (e.g. '2022071800' + '000001' = 16 bytes, matching `FD-TRANS-ID` PIC X(16)). |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:474-480] [app/cbl/CBACT04C.cbl:173] [app/jcl/INTCALC.jcl:22] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R16. Contrast BR-052: posting takes ids verbatim from input. |

### BR-023 — Interest TRAN-ID uniqueness is run-local only

| Statement | TRAN-ID uniqueness rests only on the PARM string plus the run-local 6-digit counter, which resets to 0 each run: two runs with the same PARM generate colliding ids, and the counter saturates at 999999. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:474-480] [app/cbl/CBACT04C.cbl:173] [app/jcl/INTCALC.jcl:22] |
| Units affected | interest-calculation |
| Confidence | ◐ |
| Notes | Interest R17 (Q-006). Cross-unit touchpoint with BR-057: a duplicate TRAN-ID fails the master WRITE and abends the posting run. |

### BR-024 — Interest transactions carry hard-coded classification

| Statement | Interest transactions carry hard-coded classification: `TRAN-TYPE-CD` = '01', `TRAN-CAT-CD` = '05', `TRAN-SOURCE` = 'System'. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:482-484] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R18. |

### BR-025 — Interest transaction description = 'Int. for a/c ' + ACCT-ID

| Statement | Interest transaction description = 'Int. for a/c ' + `ACCT-ID` (STRING DELIMITED BY SIZE). |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:485-489] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R19. |

### BR-026 — The interest transaction amount is the per-row interest, not the account total

| Statement | The transaction amount is the per-row monthly interest (`TRAN-AMT` ← `WS-MONTHLY-INT`), not the account total. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:490] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R20. |

### BR-027 — Merchant fields are neutralized on interest transactions

| Statement | Merchant fields are neutralized on interest transactions: `TRAN-MERCHANT-ID` ← 0, merchant name/city/zip ← SPACES. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:491-494] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R21. |

### BR-028 — The interest transaction's card number comes from the account→card xref lookup

| Statement | The transaction's card number comes from the card/account xref row read by account id (`TRAN-CARD-NUM` ← `XREF-CARD-NUM`). |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:495] [app/cbl/CBACT04C.cbl:394-398] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R22. CARDXREF is owned by account-management (not excavated). See BR-036/BR-037 for the lookup's wiring. |

### BR-029 — Interest transactions go to a new SYSTRAN GDG generation; a write error abends

| Statement | Interest transactions are written to a new generation of the SYSTRAN GDG: DISP=(NEW,CATLG,DELETE), DSN=`AWS.M2.CARDDEMO.SYSTRAN(+1)`, RECFM=F, LRECL=350; a write error abends. |
|---|---|
| Anchors | [app/jcl/INTCALC.jcl:37-41] [app/cbl/CBACT04C.cbl:500-514] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R24. Consumers downstream of this unit ○ (flows.md); the SYSTRAN(0) generation is COMBTRAN's input (BR-059). |

### BR-030 — The interest run is a single-step batch job with no other caller

| Statement | The interest run is a single-step batch job: `//INTCALC` `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'`; program entry is `PROCEDURE DIVISION USING EXTERNAL-PARMS`, and no other program calls it. |
|---|---|
| Anchors | [app/jcl/INTCALC.jcl:1] [app/jcl/INTCALC.jcl:22] [app/cbl/CBACT04C.cbl:180] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R25 (analysis.md, flows.md). |

### BR-031 — The main loop is a sequential TCATBALF scan; the EOF record is not processed

| Statement | The main loop is a sequential scan of TCATBALF: READ next record until status '10' → END-OF-FILE with that record not processed; EOF is handled as a normal condition only for TCATBALF reads. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:188] [app/cbl/CBACT04C.cbl:326] [app/cbl/CBACT04C.cbl:330-331] [app/cbl/CBACT04C.cbl:339-340] [app/cbl/CBACT04C.cbl:135] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R26. |

### BR-032 — A missing account row or xref row abends the interest run

| Statement | A missing account row or a missing xref row for an account abends the run (DISPLAY + 9999-ABEND-PROGRAM). |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:372-390] [app/cbl/CBACT04C.cbl:393-412] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R28. Contrast the posting run's per-record rejects (BR-040/BR-041): interest is strict, posting skips. |

### BR-033 — No fee is computed: the fee hook is an empty stub

| Statement | No fee is computed in the AS-IS: 1400-COMPUTE-FEES is an empty stub ("To be implemented") despite the JCL comment promising "interest and fees"; the fee hook sits inside the IF DIS-INT-RATE NOT = 0 branch, so fee logic would only ever run for rate-bearing rows. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:518-520] [app/cbl/CBACT04C.cbl:214-217] [app/jcl/INTCALC.jcl:20] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R31 (Q-004). |

### BR-034 — PARM-DATE is never validated and feeds only the TRAN-ID prefix

| Statement | PARM-DATE is never validated (no format/parse check) and feeds only the TRAN-ID prefix — it does not affect computation, amounts or timestamps. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:476-480] [app/cbl/CBACT04C.cbl:178] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R32 (data-dictionary §9; Q-003). |

### BR-035 — Every TCATBALF record is echoed to SYSOUT

| Statement | Every TCATBALF record (account id + balance) is echoed to SYSOUT (DISPLAY TRAN-CAT-BAL-RECORD). |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:193] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R33 (Q-008: audit trace vs PII concern). |

### BR-036 — The account→card lookup reads the AIX key against the base cluster; XREFFIL1 is never referenced

| Statement | The account→card lookup issues alternate-key reads (KEY IS `FD-XREF-ACCT-ID`) against the base-cluster ASSIGN (XREFFILE), while the JCL allocates a separate XREFFIL1 DD for the AIX path that the SELECT never references. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:34-39] [app/cbl/CBACT04C.cbl:394-398] [app/jcl/INTCALC.jcl:29-32] |
| Units affected | interest-calculation |
| Confidence | ◐ |
| Notes | Interest R34 (Q-002: wiring decision for the rewrite). |

### BR-037 — At most one card row per account (alternate key has no DUPLICATES)

| Statement | The xref alternate key `FD-XREF-ACCT-ID` has no WITH DUPLICATES clause: at most one card row per account may exist for the account→card lookup. |
|---|---|
| Anchors | [app/cbl/CBACT04C.cbl:38] |
| Units affected | interest-calculation |
| Confidence | ◐ |
| Notes | Interest R35 (data-dictionary §2). |

### BR-038 — DISCGRP record shape

| Statement | DISCGRP record shape: `DIS-GROUP-KEY` = `DIS-ACCT-GROUP-ID` PIC X(10) + `DIS-TRAN-TYPE-CD` PIC X(02) + `DIS-TRAN-CAT-CD` PIC 9(04) (16-byte key matching KSDS KEYS(16 0)), then `DIS-INT-RATE` PIC S9(04)V99 + FILLER X(28) — 50 bytes (RECORDSIZE(50 50)). |
|---|---|
| Anchors | [app/cpy/CVTRA02Y.cpy:4-10] [app/jcl/DISCGRP.jcl:40] [app/jcl/DISCGRP.jcl:41] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R37 (data-dictionary §3). |

### BR-039 — Seed rate table: A000000000/DEFAULT/ZEROAPR; DEFAULT type 07 is 0.00

| Statement | Seed rate table: groups 'A000000000', 'DEFAULT', 'ZEROAPR'; types '01'-'07'; categories '0001'-'0004'; rates 15.00, 25.00, 0.00; DEFAULT mirrors 'A000000000' except type 07 → 0.00 (vs 15.00), and ZEROAPR is all 0.00 — so accounts falling back to DEFAULT accrue nothing on type 07. |
|---|---|
| Anchors | [app/data/ASCII/discgrp.txt:1-51] [app/data/ASCII/discgrp.txt:17] [app/data/ASCII/discgrp.txt:34] |
| Units affected | interest-calculation |
| Confidence | ● |
| Notes | Interest R38 (Q-007: group assignment open). |

## 5. Rules — transaction-posting (unit-specific)

### BR-040 — Unknown card number → reject 100 'INVALID CARD NUMBER FOUND'

| Statement | A daily transaction whose `DALYTRAN-CARD-NUM` has no record in the card/account xref (read by prime key `FD-XREF-CARD-NUM`) is rejected with reason 100 'INVALID CARD NUMBER FOUND'. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:380-392] [app/cbl/CBTRN02C.cbl:385-387] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R1. `CARD-XREF-RECORD` (CVACT03Y) owned by account-management (not excavated). |

### BR-041 — No account record → reject 101 'ACCOUNT RECORD NOT FOUND'

| Statement | A transaction whose xref-derived account id (`XREF-ACCT-ID`) has no account record is rejected with reason 101 'ACCOUNT RECORD NOT FOUND'. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:393-399] [app/cbl/CBTRN02C.cbl:397-399] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R2. `ACCOUNT-RECORD` (CVACT01Y) owned by account-management (not excavated). |

### BR-042 — Overlimit → reject 102; exact exhaustion of the limit is accepted

| Statement | A transaction is rejected with reason 102 'OVERLIMIT TRANSACTION' when `ACCT-CREDIT-LIMIT < ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`; a transaction that exactly exhausts the limit (equality) is accepted. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:403-413] [app/cbl/CBTRN02C.cbl:403-407] [app/cbl/CBTRN02C.cbl:407] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R3. The limit caps net current-cycle activity + new amount; counters maintained by BR-054, reset by BR-013. |

### BR-043 — The credit limit is never compared against the outstanding balance

| Statement | The credit limit is never compared against the outstanding balance `ACCT-CURR-BAL` — no balance-vs-limit check exists; the balance field is only incremented at posting. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:403-413] [app/cbl/CBTRN02C.cbl:547] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R4 (negative space, whole program read; intended semantics open, Q-004). |

### BR-044 — Expired account → reject 103, by alphanumeric string compare; expiry-day equality accepted

| Statement | A transaction is rejected with reason 103 'TRANSACTION RECEIVED AFTER ACCT EXPIRATION' when `ACCT-EXPIRAION-DATE` (source spelling) < `DALYTRAN-ORIG-TS (1:10)`; a transaction dated exactly on the expiration date is accepted. The decision is an alphanumeric string compare, correct only if both sides are 'YYYY-MM-DD'. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:414-420] [app/cbl/CBTRN02C.cbl:414] [app/cpy/CVTRA06Y.cpy:16] [app/cbl/CBTRN02C.cbl:160-174] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R5. The 'YYYY-MM-DD' precondition on `ACCT-EXPIRAION-DATE` is a format contract owned by account-management (CVACT01Y, outside packet) and unconfirmed — format divergence silently mis-decides. |

### BR-045 — Validation is exactly the four checks — and explicitly incomplete

| Statement | Validation consists solely of the four checks xref/100, account/101, overlimit/102, expiration/103 — no amount-format, length, merchant, category or type-validity check exists; the placeholder `* ADD MORE VALIDATIONS HERE` marks the set explicitly incomplete, and unvalidated `DALYTRAN-AMT` feeds the money arithmetic directly. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:370-378] [app/cbl/CBTRN02C.cbl:377] [app/cpy/CVTRA06Y.cpy:10] [app/cbl/CBTRN02C.cbl:403-405] [app/cbl/CBTRN02C.cbl:508] [app/cbl/CBTRN02C.cbl:527] [app/cbl/CBTRN02C.cbl:547] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R6 (negative space). A malformed amount can raise a data exception on the money path (analysis S3, Q-008). |

### BR-046 — When both overlimit and expired, only reason 103 is recorded

| Statement | The overlimit and expiration checks both run even after reason 102 is set; when a transaction fails both, the reject trailer records only reason 103 (sequential assignment, last writer wins — 102 is masked). |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:407-420] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R7 (Q-007: intent open). |

### BR-047 — Reason 0 → posted; any nonzero reason → reject; no third path

| Statement | A record with validation reason 0 is posted; any nonzero reason increments `WS-REJECT-COUNT` and appends a reject record — no third path exists. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:211-216] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R8 (flows.md Flow B). |

### BR-048 — A reject record is the input verbatim + an 80-byte trailer; a write failure abends

| Statement | A reject record is the original 350-byte `DALYTRAN-RECORD` verbatim plus an 80-byte trailer (`WS-VALIDATION-FAIL-REASON` PIC 9(04) + 76-byte description); a failure writing a reject record abends the entire run (rejects are not spooled or skipped). |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:446-465] [app/cbl/CBTRN02C.cbl:447-448] [app/cbl/CBTRN02C.cbl:176-182] [app/cbl/CBTRN02C.cbl:81-84] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R9. Rejects output is allocated one primary cylinder `SPACE=(CYL,(1,1),RLSE)`; exhausting it fails this per-record WRITE and abends mid-file ◐ (analysis D4). The write-failure abend is an instance of BR-001. |

### BR-049 — Rejects go to a new DALYREJS generation; the GDG keeps only 5

| Statement | Rejects are written to a new generation `AWS.M2.CARDDEMO.DALYREJS(+1)` (RECFM=F, LRECL=430); the GDG base retains only 5 generations (`LIMIT(5) SCRATCH`) — generation 6 scratches the oldest reject set. |
|---|---|
| Anchors | [app/jcl/POSTTRAN.jcl:34-38] [app/jcl/DALYREJS.jcl:21-28] [app/jcl/DALYREJS.jcl:26] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R10 (flows.md Flow D). |

### BR-050 — Any reject ends the run with RETURN-CODE 4; rejects never abend by themselves

| Statement | If any record was rejected, the posting run ends with `RETURN-CODE` 4; rejects never abend the run by themselves. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:229-231] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R11 (flows.md Flow B). |

### BR-051 — 'TRANSACTIONS PROCESSED' includes rejected records

| Statement | `WS-TRANSACTION-COUNT` is incremented per input record before validation, so the closing 'TRANSACTIONS PROCESSED :' display includes rejected records; rejects are counted separately in `WS-REJECT-COUNT`. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:206] [app/cbl/CBTRN02C.cbl:214] [app/cbl/CBTRN02C.cbl:227-228] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R12. 'processed' ≠ 'posted'; reconciliation metric open (Q-011). |

### BR-052 — Posting copies all thirteen transaction fields verbatim; TRAN-ID is never generated

| Statement | Posting copies all thirteen transaction fields verbatim from the daily record into `TRAN-RECORD`; `TRAN-ID` is the input `DALYTRAN-ID` verbatim — no id is generated. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:425-436] [app/cbl/CBTRN02C.cbl:425] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R13 (data-dictionary §2). Contrast BR-022: the interest run generates its ids. |

### BR-053 — Posting updates in fixed order: category balance, account master, transaction master

| Statement | Posting updates in fixed order: transaction-category balance first, account master second, transaction master record last. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:440-442] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R15 (flows.md Flow B). |

### BR-054 — Per posted transaction the account balance and cycle counters are updated

| Statement | Per posted transaction the account record is updated: `ACCT-CURR-BAL += DALYTRAN-AMT` always; additionally `ACCT-CURR-CYC-CREDIT += amount` when amount >= 0, else `ACCT-CURR-CYC-DEBIT += amount`; then REWRITE. Positive amounts raise balance and cycle-credit; negative amounts reduce balance and deepen the (negative) cycle-debit counter. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:545-554] [app/cbl/CBTRN02C.cbl:547-552] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R18 (sign-convention interpretation ◐ per analysis; consistent with BR-042). Cross-unit touchpoint with BR-013: the interest run zeroes the counters this rule accumulates. |

### BR-055 — A failed account REWRITE is silently ignored (reason 109 is never read)

| Statement | A failed account REWRITE sets reason 109 'ACCOUNT RECORD NOT FOUND' which no code ever reads — the transaction is still written to the master, the category balance stays updated, and no reject record or abend results (silent fallback on the money path). |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:554-559] [app/cbl/CBTRN02C.cbl:555-558] [app/cbl/CBTRN02C.cbl:556] [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:211] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R19. The 109 message text is also wrong for a REWRITE of a validated record; compensation semantics open (Q-003). |

### BR-056 — No ON SIZE ERROR on any money ADD

| Statement | None of the money ADDs (`TRAN-CAT-BAL`, `ACCT-CURR-BAL`, cycle counters) has `ON SIZE ERROR` — overflow past `PIC S9(09)V99` leaves the destination undefined and the run continues. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:508] [app/cbl/CBTRN02C.cbl:527] [app/cbl/CBTRN02C.cbl:547-552] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R20 (negative space). `TRAN-CAT-BAL` PIC from the canonical ledger: `PIC S9(09)V99` (declared outside packet). |

### BR-057 — TRAN-ID is the master prime key; a duplicate id abends the run mid-file

| Statement | `TRAN-ID` is the master KSDS prime key; a duplicate transaction id in the daily input fails the master WRITE and abends the entire run mid-file (no per-record rejection; balances of prior records already updated). |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:562-578] [app/cbl/CBTRN02C.cbl:425] [app/cbl/CBTRN02C.cbl:564] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R21. Idempotency/restart semantics open (Q-005). Cross-unit touchpoint with BR-023: interest-generated ids can collide across runs. |

### BR-058 — Each posting run destructively reloads the transaction master

| Statement | Each posting run opens the transaction master for OUTPUT, which under VSAM semantics deletes all existing records — after a run the master contains only that run's valid daily transactions (destructive reload). |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:256] [app/jcl/POSTTRAN.jcl:28-29] [app/jcl/COMBTRAN.jcl:23-26] [app/jcl/COMBTRAN.jcl:22-48] |
| Units affected | transaction-posting |
| Confidence | ◐ |
| Notes | Transaction-posting R22. VSAM OUTPUT semantics inferred; corroborated by COMBTRAN's reload existence (BR-059). Restart between POSTTRAN and COMBTRAN loses the master (Q-002). |

### BR-059 — Master history is restored only by COMBTRAN: SORT BKUP(0)+SYSTRAN(0) → REPRO

| Statement | Master history is restored only by the COMBTRAN job: SORT the concatenation of `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` + `AWS.M2.CARDDEMO.SYSTRAN(0)` ascending on `TRAN-ID,1,16,CH` into `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)`, then REPRO COMBINED into the master KSDS. |
|---|---|
| Anchors | [app/jcl/COMBTRAN.jcl:22-37] [app/jcl/COMBTRAN.jcl:27-31] [app/jcl/COMBTRAN.jcl:29-31] [app/jcl/COMBTRAN.jcl:33-37] [app/jcl/COMBTRAN.jcl:41-48] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R23 (flows.md Flow C). Cross-unit touchpoint with BR-029: `SYSTRAN(0)` is produced by interest-calculation's INTCALC ◐ [app/jcl/COMBTRAN.jcl:25-26]; `TRANSACT.BKUP` producer outside packet ○. |

### BR-060 — The posting program is entered only via //POSTTRAN; no JCL runs CBTRN01C

| Statement | The posting program is entered only via `//POSTTRAN` `STEP15 EXEC PGM=CBTRN02C` (no PARM); no JCL in the unit executes `CBTRN01C` — its scheduler, if any, is outside the packet. |
|---|---|
| Anchors | [app/jcl/POSTTRAN.jcl:1] [app/jcl/POSTTRAN.jcl:23] [app/jcl/COMBTRAN.jcl:22] [app/jcl/COMBTRAN.jcl:41] [app/jcl/DALYREJS.jcl:21] [app/jcl/TRANFILE.jcl:22] [app/jcl/TRANFILE.jcl:32] [app/jcl/TRANFILE.jcl:46] [app/jcl/TRANFILE.jcl:67] [app/jcl/TRANFILE.jcl:79] [app/jcl/TRANFILE.jcl:96] [app/jcl/TRANFILE.jcl:106] [app/jcl/TRANFILE.jcl:116] [app/jcl/TRANIDX.jcl:22] [app/jcl/TRANIDX.jcl:39] [app/jcl/TRANIDX.jcl:49] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R25. CBTRN01C dead-code vs verification-pass unresolved ○ (Q-001). |

### BR-061 — CBTRN01C performs display-only verification; nothing is persisted

| Statement | `CBTRN01C` performs display-only verification: all six files are opened INPUT, no WRITE/REWRITE/DELETE exists in the program, and a failed card lookup only DISPLAYs 'CARD NUMBER … COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-…' — nothing is persisted and no reject file exists. |
|---|---|
| Anchors | [app/cbl/CBTRN01C.cbl:156-197] [app/cbl/CBTRN01C.cbl:254] [app/cbl/CBTRN01C.cbl:273] [app/cbl/CBTRN01C.cbl:291] [app/cbl/CBTRN01C.cbl:309] [app/cbl/CBTRN01C.cbl:327] [app/cbl/CBTRN01C.cbl:345] [app/cbl/CBTRN01C.cbl:180-184] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R26 (flows.md Flow E). Every daily record incl. 16-byte PAN echoed to SYSOUT [app/cbl/CBTRN01C.cbl:168]; three of six opened files never read. |

### BR-062 — In CBTRN01C the EOF guard covers only the DISPLAY; lookups run one extra iteration

| Statement | In `CBTRN01C` the post-read EOF guard covers only the record DISPLAY, not the lookups: the xref and account lookups run one extra iteration after EOF, so the last record is looked up twice and an empty daily file produces one spurious lookup iteration. |
|---|---|
| Anchors | [app/cbl/CBTRN01C.cbl:164-186] [app/cbl/CBTRN01C.cbl:164] [app/cbl/CBTRN01C.cbl:165] [app/cbl/CBTRN01C.cbl:170-172] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R27. Control flow ●; the re-looked-up record being the stale last one depends on the unchanged INTO area at EOF ◐; no money impact (the program writes nothing). |

### BR-063 — No authorization or role check exists in the batch posting path

| Statement | No authorization or role check exists anywhere in the unit's programs or JCL — the posting function is guarded only by z/OS dataset/job security outside the packet. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:193-234] [app/jcl/POSTTRAN.jcl:1-42] |
| Units affected | transaction-posting |
| Confidence | ● |
| Notes | Transaction-posting R29. In-packet absence verified by full reads of all nine packet files; external z/OS security posture not visible in packet ○ (analysis S2). |

### BR-064 — No record locking: the overlimit decision can be stale

| Statement | The account master and TCATBAL are validated by a read and later REWRITEn with no record locking, while the transaction master is shared with a CICS region (`SHAREOPTIONS(2 3)`, CEMT close/open steps) — a concurrent update between the validation read and the posting rewrite is neither detected nor serialized, so the overlimit decision can be stale. |
|---|---|
| Anchors | [app/cbl/CBTRN02C.cbl:395-413] [app/cbl/CBTRN02C.cbl:547-554] [app/jcl/TRANFILE.jcl:55] [app/jcl/TRANFILE.jcl:26-27] [app/jcl/TRANFILE.jcl:120-121] |
| Units affected | transaction-posting |
| Confidence | ◐ |
| Notes | Transaction-posting R30 (negative space — no locking code exists; analysis D2). Isolation requirement for the rewrite open (Q-010). |

## 6. Rules — authentication-and-session (unit-specific)

### BR-065 — CC00 is served by COSGN00C; fresh entry shows the sign-on screen

| Statement | Transaction `CC00` is served by program `COSGN00C`; a fresh entry (EIBCALEN=0, no commarea) initializes the map output area to LOW-VALUES and displays sign-on screen `COSGN0A` with the cursor placed on the User ID field. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:37] [app/cbl/COSGN00C.cbl:80-83] [app/csd/CARDDEMO.CSD:378-379] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R1. The CC00→COSGN00C binding is an out-of-packet targeted read. |

### BR-066 — Blank User ID is rejected; the credential lookup is skipped

| Statement | On ENTER, a blank User ID (SPACES or LOW-VALUES) is rejected with the message 'Please enter User ID ...' and the cursor placed on the User ID field; the credential lookup is skipped. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:118-122] [app/cbl/COSGN00C.cbl:138-140] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R2. The `IF NOT ERR-FLG-ON` guard is what skips the read. |

### BR-067 — Blank Password is rejected; the credential lookup is skipped

| Statement | On ENTER, a blank Password (SPACES or LOW-VALUES) with a non-blank User ID is rejected with 'Please enter Password ...' and the cursor placed on the Password field; the credential lookup is skipped. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:123-127] [app/cbl/COSGN00C.cbl:138-140] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R3. |

### BR-068 — Credential matching is case-insensitive (both fields upper-cased)

| Statement | User ID and Password are both upper-cased before any comparison, so credential matching is case-insensitive (e.g. typed 'password' authenticates as 'PASSWORD'). |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:132-136] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R4 (S1-adjacent: entropy reduction). On validation-error paths the upper-cased attempted id still lands in `CDEMO-USER-ID` of the returned commarea (content unused, see BR-080). |

### BR-069 — The credential lookup is a keyed 8-byte read of USRSEC

| Statement | The credential lookup is a keyed read of CICS FILE `USRSEC  ` using the 8-byte upper-cased User ID as RIDFLD with KEYLENGTH(8); the read only finds a user when that key equals the KSDS prime key `SEC-USR-ID` (KEYS(8,0)). |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:211-219] [app/cbl/COSGN00C.cbl:39] [app/cbl/COSGN00C.cbl:215-216] [app/jcl/DUSRSECJ.jcl:65] [app/cpy/CSUSR01Y.cpy:18] [app/csd/CARDDEMO.CSD:88-89] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R5. FILE→DSN binding (`AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`) outside packet, targeted read. |

### BR-070 — Sign-on succeeds on plaintext password equality

| Statement | Sign-on succeeds on plaintext equality between the stored 8-char `SEC-USR-PWD` and the upper-cased typed password; passwords are stored unencrypted in USRSEC. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:222-223] [app/cpy/CSUSR01Y.cpy:21] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R6 (S1 candidate). |

### BR-071 — Unknown user → 'User not found. Try again ...'; retry permitted

| Statement | An unknown User ID (READ RESP 13, NOTFND) is rejected with 'User not found. Try again ...' and the cursor placed on the User ID field; the conversation continues (retry permitted). |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:247-251] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R7. |

### BR-072 — Wrong password → 'Wrong Password. Try again ...'; retry permitted

| Statement | A wrong password (record found, compare fails) is rejected with 'Wrong Password. Try again ...' and the cursor placed on the Password field; the conversation continues (retry permitted). |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:241-246] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R8. |

### BR-073 — Any other USRSEC read failure → 'Unable to verify the User ...'

| Statement | Any USRSEC read failure other than RESP 0 and 13 is rejected with 'Unable to verify the User ...' and the cursor placed on the User ID field. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:252-256] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R9. |

### BR-074 — No lockout: failed sign-on attempts are unlimited

| Statement | No lockout exists: failed sign-on attempts are unlimited — no attempt counter, lockout, delay or audit write on any failure path. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:241-256] [app/cbl/COSGN00C.cbl:72-257] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R10. Negative space; absence proven by full read (all 9 packet files read fully, none windowed). S1-adjacent. |

### BR-075 — PF3 is the only sign-on exit and ends the pseudo-conversation

| Statement | PF3 is the only sign-on exit: it sends the thank-you message (`CCDA-MSG-THANK-YOU`, 'Thank you for using CardDemo application...') as plain text (SEND TEXT, not the map) and then RETURNs without TRANSID, so CC00 is not re-armed and the pseudo-conversation ends. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:88-90] [app/cbl/COSGN00C.cbl:162-172] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R11. Terminal-release consequence is CICS RETURN semantics ◐ (flows.md F3; code fact ●). |

### BR-076 — Any AID key other than ENTER/PF3 → 'Invalid key pressed'; typed values never read

| Statement | Any AID key other than ENTER or PF3 is rejected with 'Invalid key pressed. Please see below...' and the sign-on screen is re-sent without receiving the terminal's typed values — the typed credentials on this path are never read. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:91-94] [app/cpy/CSMSG01Y.cpy:20-21] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R12. DFHCLEAR and PA keys also fall into WHEN OTHER ◐ (no clear-and-exit convention); re-send is from working storage without LOW-VALUES re-init (D7 candidate: `USERIDO`/`PASSWDO` sent uninitialized after fresh entry). |

### BR-077 — The RECEIVE MAP response is captured but never evaluated

| Statement | The RECEIVE MAP response code is captured but never evaluated: a failed receive (e.g. MAPFAIL) produces no distinct outcome and processing continues with stale/undefined input fields. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:110-115] [app/cbl/COSGN00C.cbl:110-130] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R13. Negative space (D7 candidate). |

### BR-078 — Successful sign-on writes the session context to CARDDEMO-COMMAREA

| Statement | On successful sign-on the session context is written to `CARDDEMO-COMMAREA`: `CDEMO-FROM-TRANID`='CC00', `CDEMO-FROM-PROGRAM`='COSGN00C', `CDEMO-USER-ID` = the upper-cased authenticated id, `CDEMO-USER-TYPE` = the persisted `SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT` = 0 (88 `CDEMO-PGM-ENTER`, the first-entry marker downstream programs test). |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:224-228] [app/cpy/COCOM01Y.cpy:26-28] [app/cpy/COCOM01Y.cpy:29-31] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R14. `CARDDEMO-COMMAREA` is the shared session carrier handed to every downstream program; copybook `COCOM01Y` is also copied by many programs outside this unit ◐. |

### BR-079 — Sign-on initializes only CDEMO-GENERAL-INFO; other commarea blocks stay uninitialized

| Statement | Sign-on initializes only `CDEMO-GENERAL-INFO`: `CDEMO-TO-TRANID`, `CDEMO-TO-PROGRAM` and the customer/account/card/more-info commarea blocks are left uninitialized at handoff — no rule exists requiring them blanked. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:224-228] [app/cpy/COCOM01Y.cpy:23-44] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R15. Negative space; downstream tolerance of the undefined blocks is an open question ○ (questions.md Q1). |

### BR-080 — Fresh vs re-entry is discriminated by EIBCALEN only; the incoming commarea is discarded

| Statement | First-entry vs re-entry is discriminated by EIBCALEN only (0 = fresh entry, non-zero = dispatch on EIBAID); the incoming commarea (`DFHCOMMAREA`/`LK-COMMAREA`) is declared but never referenced — its round-tripped content is discarded and never validated on re-entry. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:64-67] [app/cbl/COSGN00C.cbl:80] [app/cbl/COSGN00C.cbl:98-102] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R16 (D8 candidate). Whether any round-trip content is relied upon anywhere is an open question ○ (questions.md Q2). |

### BR-081 — Every screen re-send path re-arms CC00 via RETURN TRANSID

| Statement | Every path that (re)sends the sign-on screen (fresh entry, validation errors, invalid key, failed credential read) ends with RETURN TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA) LENGTH(LENGTH OF CARDDEMO-COMMAREA), re-arming CC00 for the next terminal input. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:98-102] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R17. Commarea total 160 bytes ◐ (derived from copybook PICs); the RETURN is not reached after XCTL or the PF3 inner RETURN ◐ (CICS control-transfer semantics). |

### BR-082 — Routing after sign-on is by persisted user type: 'A' → COADM01C, else COMEN01C

| Statement | Routing after successful sign-on is by the persisted user type: `CDEMO-USRTYP-ADMIN` ('A', from `SEC-USR-TYPE` in USRSEC) transfers control to program `COADM01C` (admin menu); any other value transfers to `COMEN01C` (user menu); both XCTLs carry the same `CARDDEMO-COMMAREA`. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:227] [app/cbl/COSGN00C.cbl:230-240] [app/cpy/COCOM01Y.cpy:26-28] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R18. `COADM01C`/`COMEN01C` are outside this unit (sources exist in corpus, not read ◐). |

### BR-083 — SEC-USR-TYPE is not validated: any non-'A' value silently routes to the user menu

| Statement | `SEC-USR-TYPE` is not validated against a domain before routing: any stored value other than 'A' silently routes to the non-admin menu `COMEN01C` — unexpected values are neither rejected nor logged (fail-closed to the user menu). |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:227] [app/cbl/COSGN00C.cbl:230-240] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R19. Negative space (S2-adjacent); observed 'A'/'U' domain comes from seed data only ◐ (no 88s on `SEC-USR-TYPE` in CSUSR01Y). |

### BR-084 — The password entry field is non-display (never echoed)

| Statement | The password entry field is non-display (BMS attribute DRK): typed password characters are never echoed to the terminal. |
|---|---|
| Anchors | [app/bms/COSGN00.bms:175-180] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R20. Display rule gating security behavior (password masking). |

### BR-085 — User ID and Password are each at most 8 characters

| Statement | User ID and Password are each at most 8 characters (map field LENGTH=8; `USERIDI`/`PASSWDI` PIC X(8)); credentials longer than 8 characters cannot be submitted through this screen. |
|---|---|
| Anchors | [app/bms/COSGN00.bms:156-160] [app/bms/COSGN00.bms:175-180] [app/cpy-bms/COSGN00.CPY:72] [app/cpy-bms/COSGN00.CPY:78] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R21. Over-length typing is bounded by the 3270 terminal ◐ (D4). |

### BR-086 — The online sign-on path is read-only against USRSEC

| Statement | The online sign-on path is read-only against USRSEC: no password change, user registration or security-file write exists online — USRSEC content can only change through the batch job `DUSRSECJ`. |
|---|---|
| Anchors | [app/cbl/COSGN00C.cbl:39] [app/cbl/COSGN00C.cbl:211-219] [app/cbl/COSGN00C.cbl:72-257] |
| Units affected | authentication-and-session |
| Confidence | ● |
| Notes | Auth R22. Negative space; absence proven by full read. The batch path is BR-005; the seed content is BR-087. |

### BR-087 — Seed users all share the plaintext password 'PASSWORD'

| Statement | The provisioned USRSEC contains the seed users ADMIN001–ADMIN005 (type 'A') and USER0001–USER0005 (type 'U'), and every seed record carries the same plaintext password 'PASSWORD' — sign-on therefore succeeds for any seed user with password 'PASSWORD' in any case. |
|---|---|
| Anchors | [app/jcl/DUSRSECJ.jcl:35-44] [app/cpy/CSUSR01Y.cpy:17-23] |
| Units affected | authentication-and-session |
| Confidence | ◐ |
| Notes | Auth R23. Per-record decomposition verified ● for ADMIN001 [app/jcl/DUSRSECJ.jcl:35] and USER0001 [app/jcl/DUSRSECJ.jcl:40]; the remaining records decompose by the same 80-byte layout ◐; record count ● [app/jcl/DUSRSECJ.jcl:34-45]. S1 candidate. |

## 7. Merge log

93 fragment rules → 87 BRs. 13 rule statements from the fragments state the
same behaviors and were merged into the 6 cross-cutting BRs (7 duplicate
statements collapsed); transaction-posting R14 contributed two distinct facts
(timestamp stamping → BR-003; the no-SQL note → BR-004), which is why 93
fragment rows reduce by 6 while 7 duplicate statements were merged. No fragment
rule was dropped; every distinct rule survives as a BR.

| BR | Merged from | Duplicates collapsed |
|---|---|---|
| BR-001 | interest R29 + transaction-posting R28 | 1 |
| BR-002 | interest R30 + transaction-posting R16 | 1 |
| BR-003 | interest R23 + transaction-posting R14 (statement) | 1 |
| BR-004 | interest R39 + transaction-posting R14 (no-SQL note) | 1 |
| BR-005 | interest R27 + transaction-posting R24 + authentication-and-session R24 | 2 |
| BR-006 | interest R36 + transaction-posting R17 | 1 |

All other fragment rules carry over 1:1 as unit-specific BRs: interest R1–R22,
R24–R26, R28, R31–R35, R37–R38 → BR-007…BR-039 (33); transaction-posting
R1–R13, R15, R18–R23, R25–R27, R29, R30 → BR-040…BR-064 (25);
authentication-and-session R1–R23 → BR-065…BR-087 (23). Where a fragment
statement was loose, it was tightened to the testable core its anchors support,
never beyond them.

## 8. Gaps carried forward

Rules the evidence was too partial to state — carried forward from the
fragments, not filled with invention. These are candidate questions for a
human, not deferred work a rewrite can derive from this artifact.

### interest-calculation

- PARM '2022071800' semantics (meaning of the trailing '00', whether the date
  is the business/statement date) are undocumented in this unit's evidence ○ —
  no rule can state what the PARM means beyond the TRAN-ID prefix (Q-003;
  BR-022/BR-034).
- Field-level shape rules for `TRAN-RECORD` (CVTRA05Y), `ACCOUNT-RECORD`
  (CVACT01Y) and `CARD-XREF-RECORD` (CVACT03Y) cannot be stated from this
  unit: their declarations are outside the packet ○ — only usage sites are
  anchored.
- The TCATBALF KSDS cluster definition is not in the packet ○
  (data-dictionary §1) — its key/record-size parameters are unverified.
- Intention is undeterminable for: truncation vs rounding (Q-005), the missing
  final-account posting (Q-001), fee rules (Q-004), and the DEFAULT type-07
  divergence / group assignment (Q-007) — only AS-IS behavior is stated in
  BR-008, BR-016, BR-033, BR-039.
- Whether `app/data/ASCII/discgrp.txt` is the content of
  `AWS.M2.CARDDEMO.DISCGRP.PS` is repo convention ◐, not anchored — BR-005 and
  BR-039 depend on it for seed-level tests.

### transaction-posting

- Whether the credit limit should cap outstanding balance or cycle activity is
  a business decision the evidence cannot state (BR-043 records the AS-IS;
  questions.md Q-004).
- The `ACCT-EXPIRAION-DATE` format contract backing BR-044's string compare is
  declared in CVACT01Y (account-management unit, not excavated) and
  unconfirmed — BR-044's 'YYYY-MM-DD' precondition could not be verified from
  this unit's evidence.
- Producers of `AWS.M2.CARDDEMO.DALYTRAN.PS` and
  `AWS.M2.CARDDEMO.TRANSACT.BKUP` are outside the packet — no rule can be
  stated about input guarantees or backup cadence.
- No rule can state when `CBTRN01C` runs (no invoker in the packet; dead code
  vs verification pass unresolved ○, Q-001).
- Intended duplicate-id, restart and idempotency semantics are unstated; the
  AS-IS (abend, no rollback, no checkpoint) is recorded in BR-002 and BR-057
  only.

### authentication-and-session

- No rule could be stated about whether downstream programs or other `CCxx`
  transactions enforce the session context established here — the sign-on is
  the only gate in this unit and out-of-packet enforcement is ○ (BR-078/BR-083
  context).
- No rule could be stated on downstream tolerance of the uninitialized
  commarea blocks (BR-079 states only the AS-IS non-initialization) ○, nor on
  whether the round-tripped commarea content is relied upon anywhere (BR-080
  covers only `COSGN00C`'s own behavior) ○.
- No behavioral rule was extractable for the unnamed dark field at POS(20,61)
  or the `CTRL=ALARM` intent (questions.md Q3, Q4) — undocumented display
  intent only.
