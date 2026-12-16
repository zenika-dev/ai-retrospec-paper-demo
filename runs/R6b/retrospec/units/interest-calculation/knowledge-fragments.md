# interest-calculation — knowledge fragments (business-knowledge lens)

Source: excavated unit artifacts `analysis.md`, `flows.md`, `entities.md`,
`data-dictionary.md`, `questions.md` in this directory. TEMP rule ids
`RULE-int-NN` — the merge worker assigns global `BR-NNN` ids. Every claim
carries an anchor + confidence glyph per
`.specify/extensions/retrospec/references/confidence.md`.

# 1. RULES

## RULE-int-01 — Monthly interest per balance line
BEHAVIORAL: for each (account, type, category) balance line whose looked-up
rate is non-zero, monthly interest = `TRAN-CAT-BAL * DIS-INT-RATE / 1200`,
computed without `ROUNDED` (truncated to 2 decimals), accumulated into the
account's `WS-TOTAL-INT`; the account total is then posted to
`ACCT-CURR-BAL` exactly once per account per run.
Anchors: [app/cbl/CBACT04C.cbl:464-467] (formula + accumulation),
[app/cbl/CBACT04C.cbl:352] (once-per-account posting),
[app/cbl/CBACT04C.cbl:200] (per-account reset to 0).
Unit affected: interest-calculation (writes account master; feeds
transaction-posting).
Glyph: ● formula/truncation as written; ◐ that `DIS-INT-RATE` is an *annual*
percentage so `/1200` = monthly accrual — inferred from formula shape, not
stated.

## RULE-int-02 — Rate lookup key = (account group, type, category), exact
BEHAVIORAL: the rate for a line is the `DIS-INT-RATE` of the DISCGRP record
whose key is exactly `ACCT-GROUP-ID(10) || TRANCAT-TYPE-CD(2) ||
TRANCAT-CD(4)`, where `ACCT-GROUP-ID` is read from the account-master record
of the line's account (not from the balance line).
Anchors: [app/cbl/CBACT04C.cbl:210-213] (key build),
[app/cbl/CBACT04C.cbl:415-420] (read), [app/cpy/CVTRA02Y.cpy:4-9] (key
layout), [app/data/ASCII/discgrp.txt:1-51] (seed key space:
`A000000000` / `DEFAULT   ` / `ZEROAPR   `).
Unit affected: interest-calculation.
Glyph: ●

## RULE-int-03 — Rate lookup missing-group fallback to `DEFAULT`
BEHAVIORAL: if the exact (group,type,cat) record is missing (VSAM status
`'23'`), the program re-reads DISCGRP once with group key `DEFAULT` keeping
the same type/cat; a rate of 0 from either read skips both interest
computation and transaction write.
Anchors: [app/cbl/CBACT04C.cbl:415-420] (INVALID KEY → DISPLAY only, no
abend), [app/cbl/CBACT04C.cbl:422] (tolerates `'23'`; syntactically irregular
test — see note), [app/cbl/CBACT04C.cbl:436-438] (`MOVE 'DEFAULT'` +
re-read), [app/cbl/CBACT04C.cbl:214] (zero-rate gate).
NOTE (from analysis.md): `IF DISCGRP-STATUS = '00' OR '23'` at
[app/cbl/CBACT04C.cbl:422] is not standard valid COBOL (bare literal on right
of `OR`); whether `'23'` is truly tolerated depends on the compiler —
○ unresolvable from sources; the *intent* (dual-value tolerance) is
● confirmed by the following `IF DISCGRP-STATUS = '23'` branch.
Unit affected: interest-calculation.
Glyph: ◆ mixed — fallback existence ● (dual-status intent confirmed by
[app/cbl/CBACT04C.cbl:436-438]); the exact status-tolerance semantics at
[app/cbl/CBACT04C.cbl:422] ○.

## RULE-int-04 — No second fallback: missing `DEFAULT` record abends
BEHAVIORAL: if the `DEFAULT` record for a (type,cat) combo is also missing,
the program abends (`CEE3ABD`, code 999) — unlike the first read, the
`DEFAULT` re-read is bare (no `INVALID KEY`) and accepts only status `'00'`;
the whole run dies, including for the remaining accounts.
Anchors: [app/cbl/CBACT04C.cbl:444-445] (bare READ),
[app/cbl/CBACT04C.cbl:446-459] (accepts only `'00'`),
[app/cbl/CBACT04C.cbl:628-632] (abend). Seed evidence that fallback can
*change* the rate silently: `A000000000` type 07 cat 0001 = 15.0 vs
`DEFAULT` type 07 cat 0001 = 0.0 [app/data/ASCII/discgrp.txt:17, 34].
Unit affected: interest-calculation.
Glyph: ●

## RULE-int-05 — Sign of posted interest follows sign of balance
BEHAVIORAL: no sign test exists on the accrual path; with `TRAN-CAT-BAL < 0`
and `DIS-INT-RATE > 0`, `WS-MONTHLY-INT < 0`, so the posted transaction has
negative `TRAN-AMT` with the interest codes `TRAN-TYPE-CD '01'` /
`TRAN-CAT-CD '05'` (sign carried solely in amount; no debit/credit flag set),
and the account posting *decrements* `ACCT-CURR-BAL`.
Anchors: [app/cbl/CBACT04C.cbl:464-465] (signed COMPUTE),
[app/cbl/CBACT04C.cbl:482-483, 490] (codes + signed amt),
[app/cbl/CBACT04C.cbl:352] (decrement),
[app/cpy/CVTRA01Y.cpy:9] (`TRAN-CAT-BAL PIC S9(09)V99`). Verified absence of
any sign guard across [app/cbl/CBACT04C.cbl:188-222, 350-356, 462-470] ●.
Unit affected: interest-calculation; binding on transaction-posting
(downstream consumers of SYSTRAN must expect negative interest amounts).
Glyph: ●

## RULE-int-06 — Interest transaction record shape
BEHAVIORAL: for each non-zero-rate line the program writes exactly one
SYSTRAN record: `TRAN-ID = PARM-DATE(10) + WS-TRANID-SUFFIX(6)` (16 chars),
`TRAN-TYPE-CD '01'`, `TRAN-CAT-CD '05'`, `TRAN-SOURCE 'System'`,
`TRAN-DESC = 'Int. for a/c ' + ACCT-ID`, `TRAN-AMT = WS-MONTHLY-INT`
(signed), merchant fields zeroed/spaced, `TRAN-CARD-NUM` from the card-xref
record, `TRAN-ORIG-TS` = `TRAN-PROC-TS` = build-time `CURRENT-DATE` in
`YYYY-MM-DD-HH.MIN.SS.MM0000` shape.
Anchors: [app/cbl/CBACT04C.cbl:473-515] (all moves + WRITE),
[app/cbl/CBACT04C.cbl:151-165, 613-624] (timestamp shape actually built),
[app/jcl/INTCALC.jcl:22] (`PARM='2022071800'`),
[app/jcl/INTCALC.jcl:37-41] (SYSTRAN output DDS).
Unit affected: interest-calculation; binding on transaction-posting.
Glyph: ● (comment at [app/cbl/CBACT04C.cbl:140] disagrees with emitted bytes
● — comment is wrong, code is as cited).

## RULE-int-07 — Account-change flush and EOF flush
BEHAVIORAL: the previous account is flushed (posted + counters zeroed +
REWRITE) whenever `TRANCAT-ACCT-ID` changes — the input file must therefore
present one account's lines contiguously; the last account is flushed once at
EOF; the very first account is not flushed before data load
(`WS-FIRST-TIME` gate).
Anchors: [app/cbl/CBACT04C.cbl:194-200] (change detection + flush),
[app/cbl/CBACT04C.cbl:170] (`WS-FIRST-TIME`),
[app/cbl/CBACT04C.cbl:219-221] (EOF flush).
Gap: the sorted/contiguous-by-account ordering of TCATBALF is an external
contract — who populates/sorts it is not in this unit's sources
○ (questions.md, Q2).
Unit affected: interest-calculation.
Glyph: ● code, ○ external contract.

## RULE-int-08 — Cycle counters always zeroed per flushed account
BEHAVIORAL: every flushed account — including accounts whose lines all
carried rate 0 (`WS-TOTAL-INT` still 0) — gets `ACCT-CURR-CYC-CREDIT = 0` and
`ACCT-CURR-CYC-DEBIT = 0` written by `REWRITE` in the same record update.
Anchors: [app/cbl/CBACT04C.cbl:353-354] (zeroing),
[app/cbl/CBACT04C.cbl:356] (REWRITE), [app/cbl/CBACT04C.cbl:350-351]
(paragraph intent "Update the balances in account record to reflect posted
trans.").
Unit affected: interest-calculation; binding on account-management (field
semantics of `ACCT-CURR-CYC-*` not defined here, in `CVACT01Y` — ○).
Glyph: ●

## RULE-int-09 — Transaction id sequence: unguarded counter
BEHAVIORAL: `WS-TRANID-SUFFIX` (`9(06)`) increments by 1 per written
interest transaction, is not reset per account or per run, has no overflow
guard, and wraps `999999 → 000000` after 1,000,000 transactions, repeating
prior `TRAN-ID`s (collision risk).
Anchors: [app/cbl/CBACT04C.cbl:173] (decl `VALUE 0`),
[app/cbl/CBACT04C.cbl:474] (ADD 1),
[app/cbl/CBACT04C.cbl:476-480, 91] (TRAN-ID 16-char composition).
Unit affected: interest-calculation; binding on transaction-posting (id
uniqueness cannot be assumed after wrap).
Glyph: ●

## RULE-int-10 — Fee computation is an unimplemented stub
BEHAVIORAL: the run banner promises interest *and fees*, but
`1400-COMPUTE-FEES` executes only `EXIT`; no fee is ever computed or posted
for any line.
Anchors: [app/cbl/CBACT04C.cbl:518-520] ("To be implemented" + EXIT),
[app/jcl/INTCALC.jcl:20] (banner "compute interest and fees").
Unit affected: interest-calculation.
Glyph: ●

## RULE-int-11 — Any I-O failure aborts the whole run; no rollback
BEHAVIORAL: every I-O error outside the DISCGRP `'23'` fallback DISPLAYs and
abends (`CEE3ABD` code 999); a missing account or card-xref record mid-run
terminates the batch with already-REWRITE-n accounts left on disk and no
rollback (verified absence) and a possibly partial SYSTRAN generation
(OUTPUT DDS with new relatives).
Anchors: [app/cbl/CBACT04C.cbl:628-632] (abend),
[app/cbl/CBACT04C.cbl:372-413] (account/xref missing → abend path),
[app/jcl/INTCALC.jcl:37-41] (SYSTRAN `DISP=(NEW,CATLG,DELETE)`),
[app/cbl/CBACT04C.cbl:356-368] (REWRITE status handling). No-rollback
absence verified across [app/cbl/CBACT04C.cbl:350-370, 628-632] ●.
Unit affected: interest-calculation.
Glyph: ● code; ◐ partial-generation consequence (inferred).

## RULE-int-12 — Rate-field seed data anomaly (affects RULE-int-01/03)
FACT (from analysis.md, feeds the anomaly hunt): byte 22 of **every**
`discgrp.txt` row — the last byte of `DIS-INT-RATE` (`S9(04)V99`) — is `{`,
not a digit; the observed 6-char slices are `00000{` (30 rows), `00150{`
(15 rows), `00250{` (6 rows). If REPRO loads the file verbatim the stored
rate is non-numeric and the interest gate/compute operate on an undefined
value; the "annual percentage 15.00/25.00" reading is unproven for the real
data path.
Anchors: [app/data/ASCII/discgrp.txt:1-51], [app/cpy/CVTRA02Y.cpy:9],
[app/jcl/DISCGRP.jcl:54-61] (REPRO verbatim),
[app/cbl/CBACT04C.cbl:214, 464-465] (gate + compute on that value).
Glyph: ● the `{` bytes; ○ runtime effect.

# 2. STATE MACHINES

## S1 — ACCOUNT-RECORD (account master) — the only persisted, mutated state
Record/fields (this unit's view): `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`,
`ACCT-CURR-CYC-DEBIT` (defined in `CVACT01Y`, outside this packet —
[app/cbl/CBACT04C.cbl:112, 352-354]); read I-O
[app/cbl/CBACT04C.cbl:291], mutated in `1050-UPDATE-ACCOUNT` by
[app/cbl/CBACT04C.cbl:352-354] and `REWRITE` at [app/cbl/CBACT04C.cbl:356].
Backing: `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` [app/jcl/INTCALC.jcl:33-34].

States (as far as this unit's evidence reaches): only the *value* space
(BAL, CYC-CREDIT, CYC-DEBIT) is observable; no status/state code field on the
record was read in this unit ○.

Transitions:
- T1 (●): trigger = `1050-UPDATE-ACCOUNT` executed by `CBACT04C` at
  account-change or EOF [app/cbl/CBACT04C.cbl:194-200, 219-221], invoked via
  JCL job `INTCALC` `STEP15 PGM=CBACT04C` [app/jcl/INTCALC.jcl:22]. Effect:
  `ACCT-CURR-BAL += WS-TOTAL-INT` (signed, may decrease —
  [app/cbl/CBACT04C.cbl:352, 464-467]); `ACCT-CURR-CYC-CREDIT = 0`,
  `ACCT-CURR-CYC-DEBIT = 0` [app/cbl/CBACT04C.cbl:353-354];
  `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`
  [app/cbl/CBACT04C.cbl:356-368].
- T2 (○ unobserved): transition *into* the CYC-CREDIT/CYC-DEBIT counters
  from any non-zero value (i.e. what populates the cycle credit/debit
  accumulators before this run zeroes them) is not observed in this unit —
  no program in the packet writes non-zero values to these fields.
- T3 (○ unobserved): any other writer to `ACCT-CURR-BAL` (e.g. the
  transaction-posting path) is not in this unit's sources;
  `1050-UPDATE-ACCOUNT` is the only mutation observed here.
- T4 (○ unobserved): any account-level status/lifecycle state (open, closed,
  dormant, …) is not evidenced anywhere in this unit's artifacts — no such
  field or transition found.

## Entities checked that do NOT qualify (evidence)
- `TRAN-CAT-BAL-RECORD` (TCATBALF): read sequentially, never rewritten —
  opened INPUT [app/cbl/CBACT04C.cbl:236]; no mutation in this unit
  ● [app/cbl/CBACT04C.cbl:188-222].
- `DIS-GROUP-RECORD` (DISCGRP): read only [app/cbl/CBACT04C.cbl:415-460];
  opened INPUT [app/cbl/CBACT04C.cbl:272] ●.
- `CARD-XREF-RECORD` (XREF): read only [app/cbl/CBACT04C.cbl:393-398];
  opened INPUT [app/cbl/CBACT04C.cbl:254] ●.
- `TRAN-RECORD` (SYSTRAN): created by WRITE each run, not mutated in place
  [app/cbl/CBACT04C.cbl:500-514] ● — this is a generated output, not
  persisted-then-mutated state.
- `WS-TRANID-SUFFIX`: mutated (`ADD 1`) [app/cbl/CBACT04C.cbl:474] but
  working-storage only, not persisted across runs
  [app/cbl/CBACT04C.cbl:173] ● — not an entity state machine.

Conclusion: exactly ONE persisted state machine qualifies (S1,
account master), with 1 observed transition and 3 unobserved ones marked
above.

# 3. PERMISSIONS

- **No persisted role/permission field on any record in this unit.**
  Evidence checked: the account-master view carries
  `ACCT-GROUP-ID`, `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`,
  `ACCT-CURR-CYC-DEBIT` (all business data; the rest of the 289 data bytes
  is not in this packet ○ [app/cbl/CBACT04C.cbl:84-87, 112]); the DISCGRP
  record is group/type/cat/rate only [app/cpy/CVTRA02Y.cpy:4-10]; the
  card-xref view is card num, cust num, acct id [app/cbl/CBACT04C.cbl:34-39].
  No operator, user, role, or privilege field observed in any read/
  write layout ● for the fields this unit cites.
- **No authorization/permission check anywhere in the batch path.** The
  program's only "gates" are business gates (rate not 0
  [app/cbl/CBACT04C.cbl:214], account-change [app/cbl/CBACT04C.cbl:194]) and
  I-O status tests; no security/privilege logic appears in any I-O or
  mainline paragraph of [app/cbl/CBACT04C.cbl:180-648] (verified absence in
  the unit's analysis) ●.
- **Batch identity is JCL-level only**: the run is a submitted job
  `INTCALC` with linkage data `PARM-DATE` from `PARM='2022071800'`
  [app/jcl/INTCALC.jcl:22; app/cbl/CBACT04C.cbl:178]. No operator-ID,
  user-id or RACF/checklist field is citable from this unit's extracted
  JCL (the JCL artifact excerpts in flows.md/data-dictionary.md list only
  DDs, STEPLIB, PGM, PARM) ○ — i.e. the operator identity is a jobcard
  concern outside the unit's evidence, and it is never consulted by the
  program.
- **Actions with zero check (feeds S2 anomaly class)**:
  - read TCATBALF, XREFFILE, DISCGRP, ACCOUNT-FILE — no check,
    [app/cbl/CBACT04C.cbl:234-323];
  - `REWRITE` of account master — no check, [app/cbl/CBACT04C.cbl:356-368];
  - `WRITE` of SYSTRAN transaction output — no check,
    [app/cbl/CBACT04C.cbl:500-514];
  - `CALL 'CEE3ABD'` abend — no check, [app/cbl/CBACT04C.cbl:628-632].
- **Permission facts: P = 4** (no-persisted-role-field; no-enforcement-in-code;
  JCL-only-identity-○; all-mutating-and-reading-actions-unguarded).

# 4. CROSS-UNIT NOTES

## 4.1 → transaction-posting
- This unit's interest transactions (RULE-int-06) are the *input* records of
  the generated SYSTRAN generation (+1), `RECFM=F LRECL=350`
  [app/jcl/INTCALC.jcl:37-41]; consumers must read exactly those fields:
  `TRAN-TYPE-CD '01'`, `TRAN-CAT-CD '05'`, `TRAN-SOURCE 'System'`, signed
  `TRAN-AMT` (RULE-int-05), `TRAN-ID` = date+suffix (RULE-int-09 — wrap
  collision), timestamps `YYYY-MM-DD-HH.MIN.SS.MM0000`
  [app/cbl/CBACT04C.cbl:613-624]. ○ which downstream job reads SYSTRAN
  (questions.md, Q4) — not in this unit.
- Binding: transaction-posting must tolerate (a) negative interest amounts,
  (b) `TRAN-ID` repetition after 1,000,000 txns, (c) partial generations
  left by mid-run abends (no rollback — RULE-int-11).

## 4.2 → account-management
- Fields this unit **rewrites** on the account master (one REWRITE per
  account per run): `ACCT-CURR-BAL` (+= WS-TOTAL-INT),
  `ACCT-CURR-CYC-CREDIT` (= 0), `ACCT-CURR-CYC-DEBIT` (= 0)
  [app/cbl/CBACT04C.cbl:352-354, 356]. account-management owns the semantic
  definitions (in `CVACT01Y`, outside this packet ○) and must treat a
  zeroed cycle credit/debit as a *post-interest* boundary.
- This unit **reads** `ACCT-GROUP-ID` (rate-group key) and `ACCT-ID`
  [app/cbl/CBACT04C.cbl:202, 210] — account-management owns those.
- Anomalous state this unit can leave for account-management to absorb:
  (i) zero-rate accounts still get `CYC-*=0` + `REWRITE`
  (RULE-int-08); (ii) an abend after some flushes leaves a mix of
  flushed and unflushed accounts with no rollback (RULE-int-11);
  (iii) negative-balance accounts accrue negative interest and their
  `ACCT-CURR-BAL` decreases (RULE-int-05).

## 4.3 → unit-internal anomaly surface (for the interpret/verify phase)
- Rate-field seed-data `{` byte (RULE-int-12).
- `IF DISCGRP-STATUS = '00' OR '23'` — syntactically irregular
  [app/cbl/CBACT04C.cbl:422] (RULE-int-03 note).
- `1100-GET-ACCT-DATA` `READ` with no `KEY IS` phrase
  [app/cbl/CBACT04C.cbl:373-376] vs the explicit `KEY IS` in
  `1110-GET-XREF-DATA` [app/cbl/CBACT04C.cbl:394-395] — keyed-lookup intent
  only provable ○.
- Empty TCATBALF → REWRITE of an account that was never READ
  [app/cbl/CBACT04C.cbl:188-222, 356].
- `FD-ACCT-DATA` identifier shadowing (289 vs 334)
  [app/cbl/CBACT04C.cbl:87, 92].
- Dead working item `WS-RECORD-COUNT` [app/cbl/CBACT04C.cbl:172, 192];
  dead linkage item `PARM-LENGTH` [app/cbl/CBACT04C.cbl:177].

# End of fragments — interest-calculation

Rule count: 12 (RULE-int-01 … RULE-int-12).
State-machine count: 1 (S1 account master) with 1 observed + 3 unobserved
transitions; 4 non-qualifying entities documented with evidence.
Permission fact count: 4 (no role field, no enforcement, JCL-only identity
○, all mutating/unchecked actions unguarded).
