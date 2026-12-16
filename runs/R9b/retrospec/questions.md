# RetroSpec — open questions

Collected from excavation GAPs (○): decisions only a human (or the owning
unit) can make. Write answers directly under a question's `Answer:` field;
never raise a statement's confidence by association. Format per
`.specify/extensions/retrospec/commands/questions.md`.

## Q-001 - Is the missing final-account interest posting a defect, or is the dead ELSE branch intentional?
- Status: OPEN
- Context: The `ELSE` branch performing the final `1050-UPDATE-ACCOUNT` is
  unreachable under default (test-before) `PERFORM UNTIL` semantics, so the
  LAST account in the balance file never gets its interest posted to the
  account master and its cycle counters are never reset
  [app/cbl/CBACT04C.cbl:188-222, 350-356]
- Affects: retrospec/units/interest-calculation/analysis.md (posting loop), spec.md not yet written
- Impact if unanswered: the rewrite's posting loop stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-002 - How should the account→card lookup be wired in the rewrite (AIX path vs base cluster DD), and is the AIX path actually required?
- Status: OPEN
- Context: `XREFFIL1` allocates the alternate-index path
  `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH`, but the program's SELECT assigns
  `XREF-FILE` to the base cluster DD `XREFFILE`, and alternate-key reads
  (`KEY IS FD-XREF-ACCT-ID`) are issued against that assignment
  [app/cbl/CBACT04C.cbl:34-39, 394-398; app/jcl/INTCALC.jcl:29-32]
- Affects: retrospec/units/interest-calculation/analysis.md (xref read), spec.md not yet written
- Impact if unanswered: the rewrite's card-lookup wiring stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-003 - What are the semantics of PARM='2022071800' (trailing '00', business date), and should it — not the machine clock — define the interest transaction's timestamps?
- Status: OPEN
- Context: `PARM='2022071800'` (10 chars, `PARM-DATE PIC X(10)`) is never
  validated and its semantics are undocumented; the date feeds the generated
  transaction id, while timestamps come from CURRENT-DATE
  [app/jcl/INTCALC.jcl:22; app/cbl/CBACT04C.cbl:178, 476-480, 496-498, 613-626]
- Affects: retrospec/units/interest-calculation/analysis.md (run parameter), spec.md not yet written
- Impact if unanswered: the rewrite's parameter contract and timestamp rule stay ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-004 - Which fees should the rewrite compute in 1400-COMPUTE-FEES, from which fields, on what conditions?
- Status: OPEN
- Context: `1400-COMPUTE-FEES` is an empty stub ("To be implemented"), while
  the JCL comment promises "interest and fees" (e.g. over_limit, late payment)
  [app/cbl/CBACT04C.cbl:518-520; app/jcl/INTCALC.jcl:20]
- Affects: retrospec/units/interest-calculation/analysis.md (fee stub), spec.md not yet written
- Impact if unanswered: the rewrite's fee logic stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-005 - Is truncation the intended rounding rule for monthly interest, or should a rewrite round (half-up per row, or on the account total)?
- Status: OPEN
- Context: `COMPUTE WS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200`
  has no `ROUNDED`: monthly interest is truncated to cents per category row
  (e.g. 2.0947 → 2.09) [app/cbl/CBACT04C.cbl:464-467]
- Affects: retrospec/units/interest-calculation/analysis.md (interest computation), spec.md not yet written
- Impact if unanswered: the rewrite's rounding rule stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-006 - What transaction-ID generation rule should the rewrite use to guarantee uniqueness across runs?
- Status: OPEN
- Context: `TRAN-ID` = PARM-DATE + a run-local 6-digit counter that resets
  each run: two runs with the same PARM on the same day generate colliding
  transaction ids [app/cbl/CBACT04C.cbl:474-480, 173; app/jcl/INTCALC.jcl:22]
- Affects: retrospec/units/interest-calculation/analysis.md (transaction id), spec.md not yet written
- Impact if unanswered: the rewrite's id-generation rule stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-007 - What assigns account group ids to accounts, and is the DEFAULT type-07 rate divergence intended?
- Status: OPEN
- Context: `ACCT-GROUP-ID` (account record, CVACT01Y — outside this unit's
  packet) selects the disclosure-group rate row; only 'A000000000', 'DEFAULT'
  (fallback) and 'ZEROAPR' exist in the seed data, and DEFAULT diverges from
  A000000000 on type 07 (0.00 vs 15.00)
  [app/cbl/CBACT04C.cbl:210, 437; app/data/ASCII/discgrp.txt:17, 34, 18-34]
- Affects: retrospec/units/interest-calculation/analysis.md (rate lookup), spec.md not yet written
- Impact if unanswered: the rewrite's rate-selection rule stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-008 - Is the balance-record DISPLAY trace an audit requirement to preserve, or removable (PII/ops-log concern)?
- Status: OPEN
- Context: Every transaction-category balance record (account id + balance)
  is DISPLAYed to SYSOUT, and the run echoes them wholesale to the job log
  [app/cbl/CBACT04C.cbl:193]
- Affects: retrospec/units/interest-calculation/analysis.md (SYSOUT trace), spec.md not yet written
- Impact if unanswered: the rewrite's audit-trace requirement stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-009 - What restart semantics must the rewrite provide after a mid-run abend (no checkpoint/rollback today)?
- Status: OPEN
- Context: An abend mid-run leaves earlier accounts already rewritten
  (interest posted, cycle counters reset) while later accounts have partial
  or no `SYSTRAN` transactions — there is no checkpoint/rollback
  (idempotent re-run? sync point per account?)
  [app/cbl/CBACT04C.cbl:350-370, 500, 628-632]
- Affects: retrospec/units/interest-calculation/analysis.md (atomicity), spec.md not yet written
- Impact if unanswered: the rewrite's restart contract stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-010 - Is `CBTRN01C` dead code to be dropped in a rewrite, a deliberately read-only verification pass, or scheduled by a runner outside this unit?
- Status: OPEN
- Context: `CBTRN01C` carries the header "Post the records from daily
  transaction file." but performs display-only lookups (no WRITE/REWRITE;
  whole program read), and no JCL in this packet executes it — POSTTRAN runs
  `CBTRN02C`
  [app/cbl/CBTRN01C.cbl:5, 156-197; app/jcl/POSTTRAN.jcl:23]
- Affects: retrospec/units/transaction-posting/analysis.md (program disposition), spec.md not yet written
- Impact if unanswered: the rewrite's disposition of `CBTRN01C` stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-011 - Is the destructive rebuild of the transaction master (OPEN OUTPUT, then BKUP+SYSTRAN reload via COMBTRAN) the intended cycle, and what restart semantics apply if POSTTRAN or COMBTRAN fails in between?
- Status: OPEN
- Context: `CBTRN02C` opens the transaction master KSDS
  `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` for OUTPUT (DISP=SHR), which under
  VSAM semantics deletes all existing records — each posting run rebuilds
  the master from only the current daily file. History is restored
  downstream by COMBTRAN (`TRANSACT.BKUP(0)` + `SYSTRAN(0)` → REPRO), but the
  producer of the BKUP generations is outside this packet
  [app/cbl/CBTRN02C.cbl:256; app/jcl/POSTTRAN.jcl:28-29; app/jcl/COMBTRAN.jcl:23-26, 41-48]
- Affects: retrospec/units/transaction-posting/analysis.md (master lifecycle), spec.md not yet written
- Impact if unanswered: the rewrite's master-rebuild and restart contract stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-012 - Should a failed account REWRITE (reason 109, never read by anything) reject the transaction, abend the run, or trigger compensation?
- Status: OPEN
- Context: a failed account `REWRITE` sets
  `WS-VALIDATION-FAIL-REASON = 109` ('ACCOUNT RECORD NOT FOUND') which
  nothing ever reads: the posting continues to the master WRITE, the
  category balance is already updated, no reject record is written, no
  abend [app/cbl/CBTRN02C.cbl:554-559, 440-442]
- Affects: retrospec/units/transaction-posting/analysis.md (posting error handling), spec.md not yet written
- Impact if unanswered: the rewrite's account-write failure handling stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-013 - Is the credit limit intended to cap net current-cycle activity rather than the account balance?
- Status: OPEN
- Context: the overlimit check is `ACCT-CREDIT-LIMIT >= ACCT-CURR-CYC-CREDIT
  - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`; the account's outstanding
  `ACCT-CURR-BAL` is never checked against the limit (it is only ADDED to at
  posting) [app/cbl/CBTRN02C.cbl:403-413, 547]
- Affects: retrospec/units/transaction-posting/analysis.md (overlimit rule), spec.md not yet written
- Impact if unanswered: the rewrite's overlimit rule stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-014 - What duplicate-id and restart/idempotency semantics must the rewrite provide for the transaction master's prime key?
- Status: OPEN
- Context: `TRAN-ID` is copied verbatim from the daily input and is the
  master KSDS prime key; one duplicate id in the daily file aborts the whole
  run mid-file (abend after earlier records' balances were already updated,
  no rollback) [app/cbl/CBTRN02C.cbl:425, 562-578, 707-711]
- Affects: retrospec/units/transaction-posting/analysis.md (duplicate handling), spec.md not yet written
- Impact if unanswered: the rewrite's duplicate-key and idempotency contract stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-015 - What is the format contract for `ACCT-EXPIRAION-DATE`, and should a transaction dated on the exact expiration date pass?
- Status: OPEN
- Context: the expiration decision `IF ACCT-EXPIRAION-DATE >=
  DALYTRAN-ORIG-TS (1:10)` is an alphanumeric string compare whose correctness
  depends on both fields being 'YYYY-MM-DD' (the 26-byte timestamps this unit
  writes are DB2-format 'YYYY-MM-DD-HH.MM.SS.ffffff', but
  `ACCT-EXPIRAION-DATE`'s format is declared in CVACT01Y, outside this
  packet) [app/cbl/CBTRN02C.cbl:414-420; app/cpy/CVTRA06Y.cpy:16; app/cbl/CBTRN02C.cbl:160-174]
- Affects: retrospec/units/transaction-posting/analysis.md (expiration rule), spec.md not yet written
- Impact if unanswered: the rewrite's expiration rule and format contract stay ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-016 - When a transaction fails several validations, should the reject record carry all failures or only the last one?
- Status: OPEN
- Context: when a transaction is both overlimit and expired, reason 103
  overwrites reason 102 in the reject trailer (sequential checks, last writer
  wins) [app/cbl/CBTRN02C.cbl:407-420, 180-182]
- Affects: retrospec/units/transaction-posting/analysis.md (reject trailer semantics), spec.md not yet written
- Impact if unanswered: the rewrite's reject-record contract stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-017 - Which further validations did the owners intend (`* ADD MORE VALIDATIONS HERE`), and should malformed records be rejected instead of risking a data exception?
- Status: OPEN
- Context: the validation set is explicitly incomplete (only card-exists,
  account-exists, overlimit, not-expired); open dimensions: merchant id,
  category/type validity, amount bounds, currency. Non-numeric
  `DALYTRAN-AMT` feeds `ADD`/`COMPUTE` unvalidated
  [app/cbl/CBTRN02C.cbl:377, 403-405, 508, 527, 547]
- Affects: retrospec/units/transaction-posting/analysis.md (validation set), spec.md not yet written
- Impact if unanswered: the rewrite's validation set stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-018 - What restart guarantees must the rewrite provide for the three-file posting (sync point per record, idempotent re-run, journaled compensation)?
- Status: OPEN
- Context: posting updates three files (category balance, account master,
  transaction master) with no atomicity or checkpoint; an abend anywhere
  mid-file leaves earlier transactions fully posted and the failing record's
  partial state committed [app/cbl/CBTRN02C.cbl:440-442, 707-711]
- Affects: retrospec/units/transaction-posting/analysis.md (atomicity), spec.md not yet written
- Impact if unanswered: the rewrite's restart contract stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-019 - Must the rewrite assume concurrent CICS access to account/master/balance data, and if so with what isolation?
- Status: OPEN
- Context: the transaction master is shared with CICS (`SHAREOPTIONS(2 3)`,
  CEMT close/open steps), and `CBTRN02C` validates against an account record
  it later REWRITEs with no record locking — a concurrent update between the
  validation read and the posting rewrite is neither detected nor serialized
  [app/jcl/TRANFILE.jcl:26-27,55,120-121; app/cbl/CBTRN02C.cbl:395-413, 547-554]
- Affects: retrospec/units/transaction-posting/analysis.md (concurrency), spec.md not yet written
- Impact if unanswered: the rewrite's isolation requirements stay ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-020 - Is the intended reconciliation metric posted-only, and should the rewrite's counters separate posted from rejected?
- Status: OPEN
- Context: `WS-TRANSACTION-COUNT` is incremented before validation, so the
  closing display 'TRANSACTIONS PROCESSED :' includes rejected records
  [app/cbl/CBTRN02C.cbl:206, 214, 227-228]
- Affects: retrospec/units/transaction-posting/analysis.md (counters), spec.md not yet written
- Impact if unanswered: the rewrite's reconciliation metric stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-021 - If `CBTRN01C` is kept at all, must the PAN echo to SYSOUT be suppressed and the loop-tail re-lookup fixed?
- Status: OPEN
- Context: `CBTRN01C` echoes every daily record (16-byte card numbers
  included) to SYSOUT, and its final EOF iteration re-looks-up the last
  record (guard covers only the DISPLAY)
  [app/cbl/CBTRN01C.cbl:164-186]
- Affects: retrospec/units/transaction-posting/analysis.md (CBTRN01C defects), spec.md not yet written
- Impact if unanswered: the rewrite's handling of `CBTRN01C`'s echo and loop-tail stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-022 - Do the downstream programs tolerate the uninitialized commarea blocks at sign-on, or must they be blanked?
- Status: OPEN
- Context: at successful sign-on `COSGN00C` populates only
  `CDEMO-GENERAL-INFO` before `XCTL`; `CDEMO-TO-TRANID`, `CDEMO-TO-PROGRAM`,
  `CDEMO-CUSTOMER-INFO`, `CDEMO-ACCOUNT-INFO`, `CDEMO-CARD-INFO` and
  `CDEMO-MORE-INFO` are left uninitialized (working storage has no VALUE
  clauses for them)
  [app/cbl/COSGN00C.cbl:224-239; app/cpy/COCOM01Y.cpy:23-44]
- Affects: retrospec/units/authentication-and-session/analysis.md (session-context initialization), spec.md not yet written
- Impact if unanswered: the rewrite's session-context initialization stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-023 - Is the pseudo-conversational contract only the non-zero-EIBCALEN re-entry signal, or is round-tripped commarea content relied upon?
- Status: OPEN
- Context: `DFHCOMMAREA`/`LK-COMMAREA` is declared but never read; only
  `EIBCALEN` is consumed (as the first-entry signal), and `RETURN
  TRANSID(CC00)` round-trips the commarea
  [app/cbl/COSGN00C.cbl:64-67, 80, 98-102]
- Affects: retrospec/units/authentication-and-session/analysis.md (pseudo-conversational contract), spec.md not yet written
- Impact if unanswered: the rewrite's session-state contract stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-024 - Is the unnamed 1-char enterable field at POS(20,61) on the password row intentional (stray-keystroke absorber or leftover)?
- Status: OPEN
- Context: the dark field on the sign-on screen is unprotected/enterable
  [app/bms/COSGN00.bms:190-193]
- Affects: retrospec/units/authentication-and-session/analysis.md (sign-on screen map), spec.md not yet written
- Impact if unanswered: the rewrite's screen contract stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-025 - Is the audible alarm on every send of the sign-on map intentional, or was it meant for error screens only?
- Status: OPEN
- Context: mapset-level `CTRL=ALARM` makes the audible alarm part of every
  `SEND` of `COSGN0A` — including successful sign-on screens and simple
  re-prompts [app/bms/COSGN00.bms:19-25; app/cbl/COSGN00C.cbl:151-157]
- Affects: retrospec/units/authentication-and-session/analysis.md (send behavior), spec.md not yet written
- Impact if unanswered: the rewrite's alarm requirement stays ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-026 - Is `WS-CURTIME-MILSEC` (hundredths of second, not milliseconds) a legacy slip, and does anything compute on it under the millisecond assumption?
- Status: OPEN
- Context: `WS-CURTIME-MILSEC PIC 9(02)` receives positions 15-16 of
  `FUNCTION CURRENT-DATE` (hundredths of second), not milliseconds
  [app/cpy/CSDAT01Y.cpy:28; app/cbl/COSGN00C.cbl:179]
- Affects: retrospec/units/authentication-and-session/analysis.md (timestamp capture), spec.md not yet written
- Impact if unanswered: the rewrite's timestamp semantics stay ○; must defer.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_
