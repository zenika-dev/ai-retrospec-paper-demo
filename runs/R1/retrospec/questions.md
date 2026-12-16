# Open questions

Questions that only a domain expert can answer. Each one is answerable without
reading code: it asks about intent and business truth, and carries the anchors
that raised it.

The entries below come from the excavated units, converted from each unit's
own `questions.md`:

- `Q-001` … `Q-026` — `interest-calculation` (first unit excavated), from
  `retrospec/units/interest-calculation/questions.md`.
- `Q-027` … `Q-048` — `transaction-posting` (second unit excavated), from
  `retrospec/units/transaction-posting/questions.md`.
- `Q-049` … `Q-074` — `authentication-and-session` (third unit excavated), from
  `retrospec/units/authentication-and-session/questions.md`.

Numbering is global and continuous: later units append their questions here
starting at `Q-075`, never renumbering what is already written.

`Answer:` and `Answered by:` are for a human to fill in. When an answer is
written, set `Status: ANSWERED` and run
`/speckit.retrospec.questions integrate` — the answer then flows into the
artifacts with the provenance label `● (expert: Q-NNN)`.

Downstream artifacts (`specs/`, `retrospec/rules.md`, `retrospec/anomalies.md`)
do not exist yet, so `Affects:` points at the unit artifacts these questions
bear on. It is re-pointed at FR-NNN / A-NNN identifiers once those are
generated.

---

# Unit `interest-calculation`

### Correctness of the money path

## Q-001 - Is the unreachable `1050-UPDATE-ACCOUNT` ELSE branch a known defect, or is the last account's balance corrected downstream?
- Status: OPEN
- Context: The `ELSE PERFORM 1050-UPDATE-ACCOUNT` branch is unreachable, so the
  LAST account in the TCATBALF file gets its interest transactions written but
  its `ACCT-CURR-BAL` never updated and its cycle totals never reset.
  [app/cbl/CBACT04C.cbl:188-221], [app/cbl/CBACT04C.cbl:350-356]
- Affects: retrospec/units/interest-calculation/ analysis.md §7.1 (last
  account's interest never posted), §4.3 (posting the interest), flows.md §3.2
  (main processing loop)
- Impact if unanswered: the control-break defect cannot be classed as
  preserve-or-fix, so the rewrite must reproduce a behaviour nobody has
  confirmed is wanted.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-002 - Is truncation toward zero the contractual rounding rule for interest, or should the COMPUTE be `ROUNDED`?
- Status: OPEN
- Context: The interest COMPUTE carries no `ROUNDED` clause, so
  `(TRAN-CAT-BAL * DIS-INT-RATE) / 1200` is truncated toward zero to 2 decimals
  (e.g. 2.08333… becomes 2.08, always in the customer's favour).
  [app/cbl/CBACT04C.cbl:464-465]
- Affects: retrospec/units/interest-calculation/ analysis.md §4.2 (the
  formula), data-dictionary.md §2 (`DIS-INT-RATE` scale)
- Impact if unanswered: the rounding rule stays ○, so no acceptance criterion
  can pin the expected cent-level result of an accrual.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-003 - Should interest be paid on credit (negative) balances, or should negative balances be excluded from accrual?
- Status: OPEN
- Context: A negative (credit) `TRAN-CAT-BAL` produces negative interest that
  is subtracted from `ACCT-CURR-BAL` and written as a transaction with a
  negative `TRAN-AMT`. [app/cbl/CBACT04C.cbl:464-467],
  [app/cbl/CBACT04C.cbl:490]
- Affects: retrospec/units/interest-calculation/ analysis.md §4.2 (the
  formula), §4.4 (the interest transaction)
- Impact if unanswered: the sign handling of accrual stays ○; the rewrite must
  carry negative-interest behaviour forward untested.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-004 - What is the intended accrual period, and what prevents the interest job being run twice for the same month?
- Status: OPEN
- Context: The divisor 1200 hard-codes "exactly one twelfth of a year" with no
  proration by days, no accrual-period dates and no check against a previous
  run. [app/cbl/CBACT04C.cbl:464-465]
- Affects: retrospec/units/interest-calculation/ analysis.md §4.2 (the
  formula), flows.md §1 (triggers)
- Impact if unanswered: idempotency of the run is undefined, so no
  re-run/restart rule can be specified.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-005 - What are the real maximum balance and maximum monthly accrual, and is silent high-order truncation acceptable?
- Status: OPEN
- Context: Neither the COMPUTE nor the two ADDs carry `ON SIZE ERROR`, and the
  accumulator `WS-TOTAL-INT PIC S9(09)V99` is one digit narrower than its
  target `ACCT-CURR-BAL PIC S9(10)V99`. [app/cbl/CBACT04C.cbl:464-467],
  [app/cbl/CBACT04C.cbl:352], [app/cbl/CBACT04C.cbl:169],
  [app/cpy/CVACT01Y.cpy:7]
- Affects: retrospec/units/interest-calculation/ analysis.md §4.2 (the
  formula), §6 (error and edge handling), data-dictionary.md §6 (working
  storage)
- Impact if unanswered: no overflow boundary can be stated, so the rewrite
  cannot choose a numeric type or an overflow behaviour on evidence.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

### Rate lookup and reference data

## Q-006 - What is the intended behaviour when a (transaction type, category) pair has no price, including under `DEFAULT`?
- Status: OPEN
- Context: The DEFAULT fallback replaces only the account group id and keeps
  the transaction type/category. If the account's group is already `DEFAULT`,
  or the (type, category) pair does not exist under `DEFAULT`, the retry misses
  again and the job abends mid-run with accounts already rewritten.
  [app/cbl/CBACT04C.cbl:436-439], [app/cbl/CBACT04C.cbl:443-459]
- Affects: retrospec/units/interest-calculation/ analysis.md §4.1 (rate
  lookup), flows.md §5 (rate-lookup sub-flow with fallback)
- Impact if unanswered: the unpriced-pair path stays ○ and the rewrite would
  inherit a mid-run abend as if it were the specified behaviour.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-007 - Are interest transactions excluded from the balance aggregation, or is a 01/0005 rate row missing from the reference data?
- Status: OPEN
- Context: Interest transactions are stamped transaction type `'01'` / category
  `'05'`, but the seeded disclosure-group table has no row for type 01 category
  0005 under ANY group, including `DEFAULT`. If interest transactions are ever
  aggregated back into TCATBALF, the next run would abend.
  [app/cbl/CBACT04C.cbl:482-483], [app/data/ASCII/discgrp.txt:18-21]
- Affects: retrospec/units/interest-calculation/ analysis.md §4.4 (the interest
  transaction), §8 (the reference data)
- Impact if unanswered: it is unknown whether the interest run is self-feeding,
  so the compounding behaviour of the product cannot be specified.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-008 - How are rate changes dated, approved and audited, and how would a past period be recomputed after a rate change?
- Status: OPEN
- Context: The disclosure-group record has no effective date, expiry date or
  version, and the DISCGRP job replaces the whole table by DELETE + DEFINE +
  REPRO with `SET MAXCC = 0`. [app/cpy/CVTRA02Y.cpy:4-10],
  [app/jcl/DISCGRP.jcl:22-28], [app/jcl/DISCGRP.jcl:54-61]
- Affects: retrospec/units/interest-calculation/ analysis.md §8 (the reference
  data), flows.md §2 (Flow A — rate table load), data-dictionary.md §2
  (`DIS-GROUP-RECORD`)
- Impact if unanswered: rate-history and restatement requirements stay ○; the
  rewritten data model cannot decide whether rates need temporal versioning.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-009 - Is `DEFAULT` meant to mirror the standard rates (making the 07/0001 row a data error), or is a lower fallback deliberate policy?
- Status: OPEN
- Context: The `DEFAULT` group mirrors the seeded `A000000000` group on 16 of
  its 17 (type, category) rows but diverges on one: type `07` / category `0001`
  is 15.00 under `A000000000` and 0.00 under `DEFAULT`. Since the fallback
  keeps the type and category and only swaps the group id, an account whose
  group is missing from the table accrues 0 % there instead of 15 %.
  [app/data/ASCII/discgrp.txt:17], [app/data/ASCII/discgrp.txt:34],
  [app/cbl/CBACT04C.cbl:436-439]
- Affects: retrospec/units/interest-calculation/ analysis.md §8 (the reference
  data), §4.1 (rate lookup)
- Impact if unanswered: the seeded reference data cannot be classified as
  correct or defective, so it cannot be migrated with confidence.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-010 - What do the transaction type codes `01`-`07` and category codes `0001`-`0004` mean as business concepts?
- Status: OPEN
- Context: What do the `DIS-TRAN-TYPE-CD` values `01`-`07` and the
  `DIS-TRAN-CAT-CD` values `0001`-`0004` mean as business concepts (purchase,
  cash advance, balance transfer, …)? No level-88, comment or lookup table in
  this unit defines them. [app/cpy/CVTRA02Y.cpy:7-8],
  [app/data/ASCII/discgrp.txt:1-17]
- Affects: retrospec/units/interest-calculation/ data-dictionary.md §2
  (disclosure group codes), retrospec/ledger/canonical.md (entries
  `TRANCAT-TYPE-CD` / `DIS-TRAN-TYPE-CD` / `TRAN-TYPE-CD` and `TRANCAT-CD` /
  `DIS-TRAN-CAT-CD` / `TRAN-CAT-CD`)
- Impact if unanswered: the rate table stays a table of opaque codes; no
  domain-meaningful enumeration can be specified for the rewrite.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-011 - Should a 0.00 rate suppress the interest transaction entirely, or should a 0.00 transaction still be recorded for statement/audit?
- Status: OPEN
- Context: Is a rate of exactly 0.00 (the whole `ZEROAPR` group) meant to
  suppress the interest transaction entirely, or should a 0.00 transaction
  still be recorded for statement/audit purposes? Today
  `IF DIS-INT-RATE NOT = 0` suppresses both the accrual and the record.
  [app/cbl/CBACT04C.cbl:214], [app/data/ASCII/discgrp.txt:35-51]
- Affects: retrospec/units/interest-calculation/ analysis.md §4.4 (the interest
  transaction), flows.md §3.2 (main processing loop)
- Impact if unanswered: the statement contents for zero-APR accounts stay ○ and
  cannot be given acceptance criteria.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

### Scope, integrity and operations

## Q-012 - Does any downstream job also post `SYSTRAN` amounts to account balances, double-counting every accrual?
- Status: OPEN
- Context: The program writes interest transactions to `SYSTRAN(+1)` AND adds
  the same amounts directly to `ACCT-CURR-BAL`. Does any downstream job also
  post `SYSTRAN` amounts to account balances? If so, every accrual is
  double-counted. [app/cbl/CBACT04C.cbl:352], [app/cbl/CBACT04C.cbl:500],
  [app/jcl/INTCALC.jcl:37-41]
- Affects: retrospec/units/interest-calculation/ analysis.md §10
  (double-posting exposure), flows.md §3.4 (persisted effects)
- Impact if unanswered: the boundary of this unit's write responsibility stays
  ○, and a rewrite could silently double or halve posted interest.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-013 - Is the cycle-total reset intentionally owned by the interest program, and what resets accounts with no category balances?
- Status: OPEN
- Context: `1050-UPDATE-ACCOUNT` zeroes `ACCT-CURR-CYC-CREDIT` and
  `ACCT-CURR-CYC-DEBIT`, but only for accounts that appear in TCATBALF.
  [app/cbl/CBACT04C.cbl:353-354], [app/cbl/CBACT04C.cbl:194-206]
- Affects: retrospec/units/interest-calculation/ analysis.md §4.3 (posting the
  interest), flows.md §3.4 (persisted effects)
- Impact if unanswered: ownership of the billing-cycle reset is undefined, so
  the rewrite cannot place that responsibility in a module.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-014 - Is accruing interest on closed/inactive accounts and past the credit limit intended?
- Status: OPEN
- Context: `ACCT-ACTIVE-STATUS` and `ACCT-CREDIT-LIMIT` are never examined, so
  interest accrues on closed/inactive accounts and can push a balance past its
  credit limit without any flag. [app/cpy/CVACT01Y.cpy:6],
  [app/cpy/CVACT01Y.cpy:8], [app/cbl/CBACT04C.cbl:352]
- Affects: retrospec/units/interest-calculation/ analysis.md §4.3 (posting the
  interest), data-dictionary.md §3 (`ACCOUNT-RECORD`)
- Impact if unanswered: eligibility rules for accrual stay ○; the spec can
  state no precondition on account status or limit.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-015 - What guarantees transaction-id uniqueness across runs, and what should happen if the JCL PARM is missing or malformed?
- Status: OPEN
- Context: `TRAN-ID` is `PARM-DATE` + a 6-digit counter that silently wraps
  after 999999 transactions per run, and `PARM-LENGTH` is never validated.
  [app/cbl/CBACT04C.cbl:474-480], [app/cbl/CBACT04C.cbl:176-178]
- Affects: retrospec/units/interest-calculation/ analysis.md §4.4 (the interest
  transaction), data-dictionary.md §5 (`TRAN-RECORD`), §6 linkage
  (program parameters)
- Impact if unanswered: the uniqueness invariant of `TRAN-ID` stays ○, so no
  key constraint can be specified for the rewritten transaction store.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-016 - What is `PARM-DATE` supposed to represent — the accrual cycle date, the business run date, or just an id prefix?
- Status: OPEN
- Context: The JCL hard-codes `'2022071800'` and the program uses it only
  inside `TRAN-ID`. [app/jcl/INTCALC.jcl:22], [app/cbl/CBACT04C.cbl:476-479]
- Affects: retrospec/units/interest-calculation/ flows.md §1 (triggers),
  data-dictionary.md §6 linkage (program parameters)
- Impact if unanswered: the run's business date semantics stay ○, and the
  rewrite cannot decide whether the date drives the accrual or only labels it.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-017 - What is the operational restart procedure after a mid-run abend, given that re-running would re-accrue already-posted interest?
- Status: OPEN
- Context: The program updates the account master record-by-record with
  `REWRITE` and abends via `CEE3ABD` on any unexpected file status, with no
  checkpoint or rollback. [app/cbl/CBACT04C.cbl:356],
  [app/cbl/CBACT04C.cbl:628-632]
- Affects: retrospec/units/interest-calculation/ analysis.md §6 (error and edge
  handling), flows.md §3.4 (persisted effects)
- Impact if unanswered: recovery requirements stay ○; the rewrite cannot choose
  between transactional posting and a resumable batch.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-018 - Is the loss of the interest audit trail on abend accepted, and how does operations reconstruct which accounts were already posted?
- Status: OPEN
- Context: `//TRANSACT` is allocated `DISP=(NEW,CATLG,DELETE)`, so an abend
  deletes the entire `SYSTRAN(+1)` generation, while every `REWRITE` already
  applied to the `DISP=SHR` account master is permanent. A failed run therefore
  leaves accounts whose `ACCT-CURR-BAL` was increased with no surviving
  transaction record of that increase. [app/jcl/INTCALC.jcl:37],
  [app/cbl/CBACT04C.cbl:352-356], [app/cbl/CBACT04C.cbl:628-632]
- Affects: retrospec/units/interest-calculation/ analysis.md §9 (JCL / runtime
  observations), §6 (error and edge handling), flows.md §3.4 (persisted
  effects)
- Impact if unanswered: the audit-trail durability requirement stays ○, so the
  rewrite has no stated recovery contract to satisfy.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-019 - What serialises this job against concurrent online access to the account master?
- Status: OPEN
- Context: `ACCTFILE` is allocated `DISP=SHR` although the program opens it
  `I-O` and rewrites it. [app/jcl/INTCALC.jcl:33-34],
  [app/cbl/CBACT04C.cbl:291]
- Affects: retrospec/units/interest-calculation/ analysis.md §9 (JCL / runtime
  observations), flows.md §1 (triggers)
- Impact if unanswered: the concurrency contract on the account master stays ○;
  the rewrite cannot state a locking or batch-window requirement.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-020 - Is one card per account a real business invariant, and if not, which card should the interest transaction be attributed to?
- Status: OPEN
- Context: The card cross-reference alternate key `FD-XREF-ACCT-ID` is declared
  WITHOUT `WITH DUPLICATES`, so exactly one card per account is assumed.
  [app/cbl/CBACT04C.cbl:37-38], [app/cbl/CBACT04C.cbl:495]
- Affects: retrospec/units/interest-calculation/ data-dictionary.md §4
  (`CARD-XREF-RECORD`), analysis.md §4.4 (the interest transaction)
- Impact if unanswered: the account-to-card cardinality stays ◐/○, so the
  rewritten data model cannot fix the relationship.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-021 - Is `XREFFIL1` the runtime's required path ddname for the alternate key, or a leftover allocation?
- Status: OPEN
- Context: The JCL allocates `//XREFFIL1` (the alternate-index path) but no
  `SELECT` in the program assigns that ddname. [app/jcl/INTCALC.jcl:31-32],
  [app/cbl/CBACT04C.cbl:34-39]
- Affects: retrospec/units/interest-calculation/ analysis.md §9 (JCL / runtime
  observations), §2 (files)
- Impact if unanswered: the job's true input set stays uncertain, so the
  migration inventory of required datasets is not final.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-022 - Who produces the TCATBALF file, and what accounting period does `TRAN-CAT-BAL` represent?
- Status: OPEN
- Context: Who produces `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`, and what
  accounting period does `TRAN-CAT-BAL` represent (period-end balance, average
  daily balance, something else)? The interest formula's correctness depends
  entirely on this. [app/jcl/INTCALC.jcl:27-28], [app/cpy/CVTRA01Y.cpy:9]
- Affects: retrospec/units/interest-calculation/ data-dictionary.md §1
  (`TRAN-CAT-BAL-RECORD`), analysis.md §4.2 (the formula), flows.md §1
  (triggers)
- Impact if unanswered: the meaning of the multiplicand in the interest formula
  stays ○, so the whole accrual rule cannot be validated.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-023 - Are fees computed elsewhere, or is the fee functionality genuinely missing?
- Status: OPEN
- Context: `1400-COMPUTE-FEES` is an empty stub marked "To be implemented", yet
  the INTCALC job description claims the step computes interest AND fees.
  [app/cbl/CBACT04C.cbl:518-520], [app/jcl/INTCALC.jcl:20]
- Affects: retrospec/units/interest-calculation/ analysis.md §4.5 (fees),
  flows.md §3.2 (main processing loop)
- Impact if unanswered: the unit's functional scope stays ○ — the rewrite
  cannot tell an unimplemented feature from one owned by another system.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-024 - Should fees be independent of the interest rate, or are fees genuinely only ever charged alongside interest?
- Status: OPEN
- Context: `PERFORM 1400-COMPUTE-FEES` sits inside `IF DIS-INT-RATE NOT = 0`,
  so implementing the stub where it stands would compute fees only for (type,
  category) pairs that already carry interest — never for the whole `ZEROAPR`
  group, nor for any type `02` or `03` row of any group, all of which are 0.00.
  In that case the call site must move out of that `IF`.
  [app/cbl/CBACT04C.cbl:214-217], [app/cbl/CBACT04C.cbl:518-520],
  [app/data/ASCII/discgrp.txt:35-51]
- Affects: retrospec/units/interest-calculation/ analysis.md §4.5 (fees),
  flows.md §3.2 (main processing loop)
- Impact if unanswered: the placement of the fee step cannot be specified, so
  the rewrite would copy a call site that may itself be the defect.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-025 - What reconciliation controls does operations/finance rely on for this run?
- Status: OPEN
- Context: No run control totals are produced (`WS-RECORD-COUNT` is incremented
  but never reported; no total interest is displayed), while every individual
  balance record is dumped to SYSOUT via `DISPLAY TRAN-CAT-BAL-RECORD`.
  [app/cbl/CBACT04C.cbl:192-193]
- Affects: retrospec/units/interest-calculation/ analysis.md §7.3
  (uninstrumented record counter), §3 (main control flow)
- Impact if unanswered: the run's observability and reconciliation requirements
  stay ○; the rewrite has no stated control totals to emit.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-026 - Is centisecond timestamp resolution acceptable for ordering and audit of interest transactions?
- Status: OPEN
- Context: `TRAN-ORIG-TS` and `TRAN-PROC-TS` are set to the same value with
  only centisecond resolution (`COB-MIL` + literal `'0000'`), so transactions
  written in the same hundredth of a second are indistinguishable by timestamp.
  [app/cbl/CBACT04C.cbl:497-498], [app/cbl/CBACT04C.cbl:621-622]
- Affects: retrospec/units/interest-calculation/ analysis.md §5 (timestamp
  construction), data-dictionary.md §5 (`TRAN-RECORD`)
- Impact if unanswered: the ordering guarantee on generated transactions stays
  ○, so no audit-ordering acceptance criterion can be written.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

---

# Unit `transaction-posting`

## Q-027 - Is there a business step in which a day's transaction file is only *checked* against the card and account files, without any money being posted?
- Status: OPEN
- Context: If such a step exists today or existed historically — producing a
  printed or on-screen list of unverifiable cards and missing accounts — who
  consumes that list and what do they do with it? A second program exists whose
  entire behaviour is to read the daily file, resolve card and account, and
  print the outcome, persisting nothing [app/cbl/CBTRN01C.cbl:154-197]; it is
  described as a poster [app/cbl/CBTRN01C.cbl:5] but nothing is posted, and no
  job schedules it [app/jcl/POSTTRAN.jcl:23]
- Affects: retrospec/units/transaction-posting/ analysis.md §0 (how the two
  programs relate), §1 (`CBTRN01C` — daily transaction verification pass),
  flows.md §4 (`CBTRN01C` critical path)
- Impact if unanswered: the purpose and the scheduling of `CBTRN01C` stay ○, so
  the rewrite cannot say whether the verification pass is a required business
  step or dead code.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-028 - What is the intended daily running order of the posting run, the interest run and the recombine job, and is the transaction master meant to hold only the current day or full history?
- Status: OPEN
- Context: In particular: is the transaction master expected to hold only the
  current day's transactions between the posting run and the recombine run, or
  is it expected to hold full history at all times? The posting step reloads
  the master from scratch [app/cbl/CBTRN02C.cbl:256],
  [app/jcl/POSTTRAN.jcl:28-29], while a separate job merges a backup generation
  with the system-generated transactions back into it
  [app/jcl/COMBTRAN.jcl:22-48]; no schedule or run book states the order
- Affects: retrospec/units/transaction-posting/ flows.md §1 (job-level map),
  §6 (cross-unit flow), analysis.md §3.1 (`POSTTRAN`), §3.2 (`COMBTRAN`)
- Impact if unanswered: the retention semantics of the transaction master stay
  ○, so no acceptance criterion can state what the master contains at any point
  of the day.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-029 - In what calendar format are account expiry and transaction origination expressed, and is a plain character comparison of the two always correct?
- Status: OPEN
- Context: The question is whether a left-to-right character comparison is
  guaranteed to give the correct "before / after" answer for every value that
  can legitimately appear. The expiry cut-off is decided by comparing a
  10-character account expiry field against the first 10 characters of a
  transaction timestamp [app/cbl/CBTRN02C.cbl:414], [app/cpy/CVACT01Y.cpy:11],
  [app/cpy/CVTRA06Y.cpy:16]; neither field declares or documents its format
- Affects: retrospec/units/transaction-posting/ analysis.md §2.3 (validation
  rules — exact order and meaning), data-dictionary.md §1.4
  (`ACCOUNT-RECORD`), §2.1 (`DALYTRAN-RECORD`)
- Impact if unanswered: the expiry check's correctness stays ○; the rewrite
  would reproduce a character comparison whose date semantics nobody has
  confirmed.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-030 - Were there ever rejection reasons 104 to 108, what business checks did they represent, and why were they withdrawn?
- Status: OPEN
- Context: The rejection reasons in use are numbered 100, 101, 102 and 103, and
  then jump to 109. The code defines exactly those five values and no others
  [app/cbl/CBTRN02C.cbl:385], [app/cbl/CBTRN02C.cbl:397],
  [app/cbl/CBTRN02C.cbl:410], [app/cbl/CBTRN02C.cbl:417],
  [app/cbl/CBTRN02C.cbl:556]
- Affects: retrospec/units/transaction-posting/ analysis.md §2.3 (validation
  rules — exact order and meaning), §2.7 (the rejection path)
- Impact if unanswered: the completeness of the validation rule set stays ○, so
  the rewrite cannot tell a deliberately withdrawn check from one that was lost.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-031 - Is the "current cycle debit" figure meant to be a positive magnitude or a signed (negative) running total, and should a payment or refund raise or lower available credit?
- Status: OPEN
- Context: Within one cycle — that is, between two runs of the interest job,
  which is what empties the figure — is it meant to be a POSITIVE magnitude of
  everything debited since that reset, or a SIGNED running total that is
  negative? The posting run only ever adds to the cycle-debit figure, and adds
  negative amounts to it [app/cbl/CBTRN02C.cbl:551], while the credit-limit
  check subtracts that same figure [app/cbl/CBTRN02C.cbl:403-405]; with the
  current data a 300.00 payment raises the measured exposure by 300.00 rather
  than lowering it. The figure is returned to zero only by the interest run
  [app/cbl/CBACT04C.cbl:353-354] — evidence from the sibling unit
  `interest-calculation` — so the sign question only has a well-defined answer
  relative to that reset; see Q-048
- Affects: retrospec/units/transaction-posting/ analysis.md §2.5 (balance
  mutation), §2.3 (validation rules), flows.md §6.1 (who resets the cycle
  buckets)
- Impact if unanswered: the sign convention of `ACCT-CURR-CYC-DEBIT` stays ○,
  so no acceptance criterion can pin the available-credit figure after a
  payment or refund.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-032 - When a transaction is rejected, what business process follows — who is notified, by when, and how is a corrected transaction resubmitted?
- Status: OPEN
- Context: Is a corrected transaction resubmitted through the next day's feed,
  keyed in manually, or discarded? Rejected transactions are written to a daily
  rejects file with the full original record and a reason code
  [app/cbl/CBTRN02C.cbl:446-465], but nothing in the system reads that file
  back [app/jcl/POSTTRAN.jcl:34-38], [app/jcl/DALYREJS.jcl:21-28]
- Affects: retrospec/units/transaction-posting/ analysis.md §2.7 (the rejection
  path), §3.1 (`POSTTRAN`), §3.3 (`DALYREJS`)
- Impact if unanswered: the downstream owner of the rejects file stays ○, so
  the rewrite has no stated consumer or SLA for rejected transactions.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-033 - If the nightly posting run fails part-way through, what is the operator supposed to do, and who authorises restoring the balance files before a re-run?
- Status: OPEN
- Context: Some transactions are already applied to balances and the rest are
  not; is there a documented procedure for restoring the account and category
  balance files before re-running? The run applies each transaction directly to
  the live account and category balance files with no unit of work and no
  back-out [app/cbl/CBTRN02C.cbl:547], [app/cbl/CBTRN02C.cbl:508],
  [app/jcl/POSTTRAN.jcl:39-42]; the rejects file created by the run is deleted
  on abnormal termination [app/jcl/POSTTRAN.jcl:34]
- Affects: retrospec/units/transaction-posting/ analysis.md §2.8 (partial-batch
  consistency), §3.1 (`POSTTRAN`), flows.md §7 (what survives an abend)
- Impact if unanswered: the restart procedure stays ○, so the rewrite cannot
  state the recovery guarantees it must preserve or replace.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-034 - Who produces the transaction-history backup the recombine job consumes, at what point in the day, and is it a backup of the master before or after posting?
- Status: OPEN
- Context: The recombine job reads a generation of a backup dataset as one of
  its two sort inputs [app/jcl/COMBTRAN.jcl:23-24]; nothing in this unit
  creates it
- Affects: retrospec/units/transaction-posting/ analysis.md §3.2 (`COMBTRAN`),
  flows.md §1 (job-level map)
- Impact if unanswered: the provenance of the backup input stays ○, so the
  content of the recombined master cannot be specified.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-035 - What values does the daily feed put in the transaction "source" field, what do they mean, and is any value reserved for system-generated transactions?
- Status: OPEN
- Context: The posting run copies the source field through unchanged from the
  feed [app/cbl/CBTRN02C.cbl:428], [app/cpy/CVTRA06Y.cpy:8], while the interest
  run stamps its own transactions with a fixed marker
  [app/cbl/CBACT04C.cbl:484]; both land in the same transaction master
- Affects: retrospec/units/transaction-posting/ analysis.md §2.4 (the posting
  algorithm), data-dictionary.md §1.1 (`TRAN-RECORD`), §2.1
  (`DALYTRAN-RECORD`), flows.md §6 (cross-unit flow)
- Impact if unanswered: the domain of `TRAN-SOURCE` stays ○, so no rule can be
  written for telling fed from generated transactions in the master.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-036 - When a transaction would bring an account to exactly its credit limit, should it be approved or declined?
- Status: OPEN
- Context: Not one cent over — exactly on the limit. The check approves the
  equality case [app/cbl/CBTRN02C.cbl:407]
- Affects: retrospec/units/transaction-posting/ analysis.md §2.3 (validation
  rules — exact order and meaning), §2.6 (worked numeric examples)
- Impact if unanswered: the boundary behaviour of the credit-limit rule stays
  ○, so its acceptance criterion cannot be written.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-037 - When one transaction breaches more than one rule, which reason should be reported, and is reporting only one of them acceptable?
- Status: OPEN
- Context: For instance a transaction that is both over the credit limit and
  arrived after the account expired. The expiration reason overwrites the
  over-limit reason, so the over-limit condition never appears in the rejects
  file [app/cbl/CBTRN02C.cbl:410], [app/cbl/CBTRN02C.cbl:417]
- Affects: retrospec/units/transaction-posting/ analysis.md §2.3 (validation
  rules — exact order and meaning), §2.7 (the rejection path)
- Impact if unanswered: the reason-code precedence rule stays ○, so the rewrite
  would copy an overwrite whose intent is unconfirmed.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-038 - Should a transaction post to an account that is closed, blocked or otherwise not active, and if not, with which reason should it be rejected?
- Status: OPEN
- Context: Or should it be referred to someone? The account record carries an
  active-status indicator [app/cpy/CVACT01Y.cpy:6] that the posting run never
  consults [app/cbl/CBTRN02C.cbl:393-422]
- Affects: retrospec/units/transaction-posting/ analysis.md §2.3 (validation
  rules — exact order and meaning), data-dictionary.md §1.4 (`ACCOUNT-RECORD`)
- Impact if unanswered: whether the missing account-status check is a defect or
  a deliberate omission stays ○, so it cannot be classed preserve-or-fix.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-039 - Is there a separate cash-advance limit distinct from the overall credit limit, and should the daily posting run enforce it?
- Status: OPEN
- Context: The account record carries a cash credit limit
  [app/cpy/CVACT01Y.cpy:9] that no check in the posting run uses
  [app/cbl/CBTRN02C.cbl:403-413]
- Affects: retrospec/units/transaction-posting/ analysis.md §2.3 (validation
  rules — exact order and meaning), data-dictionary.md §1.4 (`ACCOUNT-RECORD`)
- Impact if unanswered: the scope of the authorisation check stays ○, so the
  unused cash-limit field cannot be classed as missing rule or dead data.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-040 - If the same day's transaction file were posted twice, what does the business expect — a no-op, a refusal, or operations' responsibility alone?
- Status: OPEN
- Context: By operator error or after a failed run. Nothing checks whether a
  transaction identifier has already been posted before applying its amount to
  the balances [app/cbl/CBTRN02C.cbl:547], [app/cbl/CBTRN02C.cbl:508], and the
  transaction master is reloaded from scratch each run
  [app/cbl/CBTRN02C.cbl:256], so the double application would not be visible
  there
- Affects: retrospec/units/transaction-posting/ analysis.md §2.9 (duplicate
  detection and idempotency), §2.5 (balance mutation)
- Impact if unanswered: the idempotency requirement of the run stays ○, so no
  re-run acceptance criterion can be written.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-041 - Should the authorisation check measure spend since the start of the billing cycle or the total outstanding balance, and may available credit depend on when the interest job last ran?
- Status: OPEN
- Context: Are the two expected to agree? The check uses only the two
  current-cycle figures [app/cbl/CBTRN02C.cbl:403-405] and never the account's
  current balance [app/cpy/CVACT01Y.cpy:7], even though the latter is what the
  posting then updates [app/cbl/CBTRN02C.cbl:547]. The two cycle figures are
  never returned to zero by the posting run, which only adds to them
  [app/cbl/CBTRN02C.cbl:549], [app/cbl/CBTRN02C.cbl:551]; the interest run is
  what zeroes them [app/cbl/CBACT04C.cbl:353-354] — evidence from the sibling
  unit `interest-calculation` — so "current cycle" means "since that job last
  ran on this account", not a date range; see Q-048
- Affects: retrospec/units/transaction-posting/ analysis.md §2.3 (validation
  rules — exact order and meaning), §2.5 (balance mutation), flows.md §6.1 (who
  resets the cycle buckets)
- Impact if unanswered: the quantity the credit-limit rule is meant to measure
  stays ○, so the rule cannot be specified independently of the interest job's
  schedule.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-042 - If updating an account's balance fails technically during posting, must the run stop, reject the transaction or alert someone — and may the transaction still be recorded in history?
- Status: OPEN
- Context: Is it ever acceptable to record the transaction in the transaction
  history when the account balance was not actually updated? A failed account
  update sets a reason code that no later step ever reads; the transaction is
  written to the master anyway and the run continues with a clean return code
  [app/cbl/CBTRN02C.cbl:554-559], [app/cbl/CBTRN02C.cbl:441-442]
- Affects: retrospec/units/transaction-posting/ analysis.md §2.10 (file I/O and
  FILE STATUS — checked, and checked-then-ignored), §2.5 (balance mutation)
- Impact if unanswered: the required behaviour on a failed REWRITE stays ○, so
  the swallowed error cannot be classed preserve-or-fix.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-043 - How long must rejected-transaction records be retained for audit or regulatory purposes?
- Status: OPEN
- Context: The rejects dataset keeps only the five most recent daily
  generations and physically erases older ones [app/jcl/DALYREJS.jcl:24-28]
- Affects: retrospec/units/transaction-posting/ analysis.md §3.3 (`DALYREJS` —
  GDG base definition), data-dictionary.md §5.2 (datasets referenced but
  defined elsewhere)
- Impact if unanswered: the retention requirement stays ○, so the `LIMIT(5)
  SCRATCH` policy cannot be confirmed as compliant.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-044 - Can the daily feed contain two records with the same transaction identifier — a resend, correction or reversal — and how should the second be treated?
- Status: OPEN
- Context: The transaction identifier is the unique key of the transaction
  master [app/jcl/TRANFILE.jcl:53], the identifier is taken unchanged from the
  feed [app/cbl/CBTRN02C.cbl:425], and a collision terminates the run
  [app/cbl/CBTRN02C.cbl:566-578]
- Affects: retrospec/units/transaction-posting/ analysis.md §2.9 (duplicate
  detection and idempotency), §3.4 (`TRANFILE`), data-dictionary.md §5 (files
  and their keys)
- Impact if unanswered: the duplicate-key behaviour stays ○, so the rewrite has
  no stated alternative to abending the whole run.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-045 - Is it acceptable, under the card-scheme and data-protection rules that apply here, for complete card numbers to appear in readable job output?
- Status: OPEN
- Context: Operators and anyone with access to the job log can read it. The
  verification program prints whole transaction records and card numbers to the
  job output [app/cbl/CBTRN01C.cbl:168], [app/cbl/CBTRN01C.cbl:181],
  [app/cbl/CBTRN01C.cbl:236]
- Affects: retrospec/units/transaction-posting/ analysis.md §1.2 (`CBTRN01C`
  algorithm, numbered), §1.3 (`CBTRN01C` error handling)
- Impact if unanswered: the PAN-exposure constraint stays ○, so no masking
  requirement can be stated for the rewrite.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-046 - Does the business need transactions retrievable in exact processing order, or is "same batch / same hundredth of a second" precise enough?
- Status: OPEN
- Context: Is there any requirement that two transactions never share a
  processing stamp? The master carries a secondary index on the processing
  timestamp declared explicitly as allowing duplicate values
  [app/jcl/TRANIDX.jcl:27-28], and the stamp is generated with only
  hundredth-of-a-second precision, zero-padded [app/cbl/CBTRN02C.cbl:700-701]
- Affects: retrospec/units/transaction-posting/ analysis.md §2.11 (timestamp
  construction), §3.5 (`TRANIDX` — the alternate index)
- Impact if unanswered: the ordering guarantee on posted transactions stays ○,
  so no audit-ordering acceptance criterion can be written.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-047 - Must the online (CICS) service be shut down while the nightly posting run updates the account master, or may it stay available?
- Status: OPEN
- Context: The posting job shares the account and balance files without
  excluding other users [app/jcl/POSTTRAN.jcl:39-42], whereas the job that
  rebuilds the transaction master explicitly closes the online files first and
  reopens them afterwards [app/jcl/TRANFILE.jcl:22-28],
  [app/jcl/TRANFILE.jcl:116-122]
- Affects: retrospec/units/transaction-posting/ analysis.md §3.1 (`POSTTRAN`),
  §3.4 (`TRANFILE`)
- Impact if unanswered: the concurrency contract between batch and online stays
  ○, so the rewrite cannot state an availability window.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-048 - What is the intended billing-cycle boundary, and what must happen to authorisations if the interest job that empties the cycle figures is skipped, delayed or fails?
- Status: OPEN
- Context: The "credit used this cycle" figures that the authorisation check
  relies on are emptied by the monthly interest job, not by the daily posting
  run. Is a running total that never gets cleared — so that every transaction
  on an affected account is eventually declined as "over limit" — an acceptable
  failure mode, or must the posting run be blocked until the reset has
  happened? The daily posting run only ever ADDS to the two current-cycle
  figures [app/cbl/CBTRN02C.cbl:549], [app/cbl/CBTRN02C.cbl:551] and reads
  exactly those two — and no other balance — when deciding whether a
  transaction is within the credit limit [app/cbl/CBTRN02C.cbl:403-405],
  [app/cbl/CBTRN02C.cbl:407]. Nothing in this unit resets them. The reset is
  performed by the interest program, which sets both to zero when it updates an
  account [app/cbl/CBACT04C.cbl:353-354] — evidence read directly in the
  sibling unit `interest-calculation`, cited here because the dependency is on
  the money path and is not documented anywhere. No schedule, condition code or
  run parameter ties the two jobs together [app/jcl/POSTTRAN.jcl:1-42]
- Affects: retrospec/units/transaction-posting/ analysis.md §2.5 (balance
  mutation), flows.md §6.1 (who resets the cycle buckets);
  retrospec/units/interest-calculation/ analysis.md §4.3 (posting the
  interest); Q-013 asks the same coupling from the interest side (ownership of
  the cycle-total reset) — answer both together
- Impact if unanswered: the cycle boundary and the job-ordering dependency stay
  ○ on both sides, so neither unit's spec can state when available credit is
  reset.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

---

# Unit `authentication-and-session`

### Credentials, their storage and their comparison

## Q-049 - Is the list of ten sign-on accounts the real user population of this application, or demonstration data that a real installation replaces?
- Status: OPEN
- Context: Five accounts are named "ADMIN" and five "USER". If it is demo data,
  who owns the real list and where does it come from?
  [app/jcl/DUSRSECJ.jcl:35-44]
- Affects: retrospec/units/authentication-and-session/ analysis.md §4.1 (seeded
  credential data — the entire user population), data-dictionary.md §8 (seeded
  data records)
- Impact if unanswered: the real user population stays ○, so the rewrite cannot
  tell demonstration data that must be dropped from data that must be migrated.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-050 - Are staff genuinely expected to sign on with a password that is the same for every account, or has the password been changed since the system was set up?
- Status: OPEN
- Context: If it has been changed, by what process — there is no
  password-change function anywhere in this part of the system. Any replacement
  password would also have to be exactly eight characters and all capitals to be
  usable (see Q-058 and Q-055), so please confirm what has actually been set.
  [app/jcl/DUSRSECJ.jcl:35-44], [app/cpy/CSUSR01Y.cpy:21],
  [app/cbl/COSGN00C.cbl:223]
- Affects: retrospec/units/authentication-and-session/ analysis.md §4.1 (seeded
  credential data), §5 (consolidated security findings for the rewrite),
  flows.md §B.2 (persisted effect)
- Impact if unanswered: the credential baseline stays ○, so no migration or
  cut-over rule for existing passwords can be written.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-051 - Is there a business or regulatory requirement that sign-on passwords be unreadable at rest?
- Status: OPEN
- Context: Today the password is held and compared as ordinary readable text, so
  anyone able to read the security file or the set-up job can read every
  password. [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:223]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.5
  (`READ-USER-SEC-FILE` — the credential check, security findings on this path),
  §5 (consolidated security findings for the rewrite), data-dictionary.md §1
  (`SEC-USER-DATA`)
- Impact if unanswered: the at-rest protection requirement stays ○, so the
  rewrite has no stated storage contract for credentials.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-052 - Should the sign-on screen tell the person whether the user id exists?
- Status: OPEN
- Context: Today an unknown id and a known id with the wrong password produce
  two different messages, so anyone can discover which user ids are valid. Is
  that distinction wanted for helpdesk reasons, or should both say the same
  thing? [app/cbl/COSGN00C.cbl:242], [app/cbl/COSGN00C.cbl:249]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.5
  (security findings on this path), §5 (consolidated security findings),
  flows.md §A.4 (re-entry — ENTER: validation and credential check)
- Impact if unanswered: the failure-message policy stays ○, so no acceptance
  criterion can be written for what a failed sign-on tells the person.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-053 - What is the intended policy after repeated failed sign-on attempts — how many are allowed, should the account lock, and for how long?
- Status: OPEN
- Context: Nothing counts, delays or blocks attempts today, and the security
  record has no place to store an attempt count or a lock.
  [app/cbl/COSGN00C.cbl:209-257], [app/cpy/CSUSR01Y.cpy:17-23]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.5 (the
  credential check), §5 (consolidated security findings), data-dictionary.md §1
  (`SEC-USER-DATA`)
- Impact if unanswered: the repeated-failure policy stays ○, so the rewrite has
  no lockout, delay or counter requirement to implement, and the security record
  has no field to hold one.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-054 - Must successful and failed sign-ons be recorded for audit — who signed on, when, from which terminal?
- Status: OPEN
- Context: Nothing is written anywhere today, so a sign-on leaves no trace.
  [app/cbl/COSGN00C.cbl:211-219]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.5 (the
  credential check), §5 (consolidated security findings), flows.md §A.5
  (persisted effects of Flow A)
- Impact if unanswered: the sign-on audit requirement stays ○, so no logging or
  retention criterion can be specified.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-055 - Are passwords meant to be case-sensitive?
- Status: OPEN
- Context: Today whatever the person types is converted to capitals before it is
  checked, so "password" and "PASSWORD" are the same, and a password stored in
  lower case could never be accepted. [app/cbl/COSGN00C.cbl:135-136],
  [app/cbl/COSGN00C.cbl:223]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.4
  (`PROCESS-ENTER-KEY` — input capture and presence checks), §1.5 (the
  credential check), flows.md §A.4 (re-entry — ENTER)
- Impact if unanswered: the case sensitivity of credentials stays ○, so the
  comparison rule cannot be specified and the upper-casing cannot be classed
  preserve-or-fix.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-056 - Is the eight-character limit on user ids and passwords a business rule, a screen constraint, or an accident of the original design?
- Status: OPEN
- Context: Are there minimum length or complexity rules that should apply and
  currently do not? Note that for the password it is not merely a maximum: in
  practice the password has to be EXACTLY eight characters to be usable at all
  (see Q-058), which is a rule nobody wrote down and nobody can see on the
  screen. Should the replacement keep a fixed length, or accept shorter
  passwords? [app/bms/COSGN00.bms:156-160], [app/bms/COSGN00.bms:175-180],
  [app/cbl/COSGN00C.cbl:223]
- Affects: retrospec/units/authentication-and-session/ analysis.md §3.1 (the
  password field), §3.2 (the user id field and the rest of the map),
  data-dictionary.md §4 (BMS map `COSGN0A` of mapset `COSGN00`)
- Impact if unanswered: the length and complexity rules for credentials stay ○,
  so the rewrite cannot choose a field width or a validation rule on evidence.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-057 - Has anyone reported that pressing ENTER without typing a password gives a "wrong password" message rather than "please enter password", and is that the behaviour the business expects?
- Status: OPEN
- Context: The sign-on screen sends the password field pre-filled with eight
  underscore characters, so the presence check never sees an empty field.
  [app/bms/COSGN00.bms:175-180], [app/cbl/COSGN00C.cbl:123-127]
- Affects: retrospec/units/authentication-and-session/ analysis.md §3.1 (the
  password field), §1.4 (`PROCESS-ENTER-KEY` — input capture and presence
  checks), flows.md §A.4 (re-entry — ENTER)
- Impact if unanswered: whether the blank-password path is a defect or accepted
  behaviour stays ○, so it cannot be classed preserve-or-fix.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-058 - Is every password in this business exactly eight characters long, and has anyone ever been unable to sign on with a short password they believed was correct?
- Status: OPEN
- Context: The password box arrives on the screen already filled with eight
  underscore characters. If someone types a password shorter than eight — say
  six — the last two positions still hold underscores when they press ENTER, and
  the system compares all eight positions exactly. So a password of fewer than
  eight characters can never be accepted unless the person deliberately presses
  the space bar to blank out the leftover positions, which nothing on the screen
  tells them to do. (The user id box does NOT behave this way — it is not
  pre-filled.) [app/bms/COSGN00.bms:175-180], [app/cbl/COSGN00C.cbl:223],
  [app/bms/COSGN00.bms:156-160]
- Affects: retrospec/units/authentication-and-session/ analysis.md §3.1 (the
  password field), §1.5 (the credential check), flows.md §A.4 (re-entry —
  ENTER), data-dictionary.md §4 (BMS map `COSGN0A`)
- Impact if unanswered: the effective "exactly eight characters" password rule
  stays ○ — an undocumented constraint the rewrite would either drop silently or
  reproduce without knowing it is wanted.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

### Roles, session and the protection boundary

## Q-059 - Besides "administrator" and "regular user", are there other kinds of user the business needs (read-only, supervisor, auditor, service account)?
- Status: OPEN
- Context: Today only a single one-character role exists and only the value
  meaning "administrator" is recognised. [app/cpy/COCOM01Y.cpy:26-28],
  [app/cbl/COSGN00C.cbl:230]
- Affects: retrospec/units/authentication-and-session/ data-dictionary.md §2
  (`CARDDEMO-COMMAREA`), analysis.md §1.7 (the commarea contract — what is
  actually carried)
- Impact if unanswered: the role domain stays ○, so no authorisation model can
  be specified beyond the single administrator value.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-060 - If a user's role value is blank, missing or something unexpected, should that person be let in as a regular user or refused?
- Status: OPEN
- Context: Today they are let in as a regular user.
  [app/cbl/COSGN00C.cbl:230-240]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.5 (the
  credential check), §1.7 (the commarea contract), flows.md §A.6 (calls out of
  the unit)
- Impact if unanswered: the default-role behaviour for an unknown or blank role
  stays ○, so the fail-open branch cannot be classed preserve-or-fix.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-061 - Once someone has signed on, can they reach the administrator screens or any other function without signing on again, and which screens is the business relying on sign-on to protect?
- Status: OPEN
- Context: For example by typing a different transaction code straight at the
  terminal. And in the other direction: is the sign-on screen only ever reached
  by the person typing its transaction code, or does some other program hand
  control to it? We can see that the sign-on program ignores anything a caller
  would pass it, but nothing in the files we hold can tell us whether such a
  caller exists. [app/cbl/COSGN00C.cbl:231-239], [app/cpy/COCOM01Y.cpy:25-28],
  [app/cbl/COSGN00C.cbl:64-67], [app/cbl/COSGN00C.cbl:72-73]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.3 (entry
  point and the pseudo-conversational loop), §1.7 (the commarea contract),
  flows.md §A.7 (re-entry with a forged or truncated commarea), §A.6 (calls out
  of the unit); retrospec/ledger/canonical.md (the `◐` halves of the `COSGN00C`
  and `SEC-USR-TYPE` entries)
- Impact if unanswered: the protection boundary of sign-on stays ○ on both sides
  — which screens it guards and who may call it — so no authorisation or
  entry-point requirement can be stated.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-062 - Is a signed-on session supposed to expire — after a period of inactivity, at end of day, or not at all?
- Status: OPEN
- Context: Nothing in the session context records when sign-on happened or when
  it should stop being valid. [app/cpy/COCOM01Y.cpy:19-31],
  [app/cbl/COSGN00C.cbl:224-228]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.7 (the
  commarea contract), data-dictionary.md §2 (`CARDDEMO-COMMAREA`), flows.md §A.5
  (persisted effects of Flow A)
- Impact if unanswered: session lifetime stays ○, so no timeout or
  re-authentication criterion can be written.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-063 - Does the installation have a central security product (such as RACF or an equivalent) that owns user identities, and if so should this application be using it instead of its own private user file?
- Status: OPEN
- Context: The sign-on reads a private VSAM user file directly.
  [app/cbl/COSGN00C.cbl:211-219]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.5 (the
  credential check), §5 (consolidated security findings for the rewrite)
- Impact if unanswered: the ownership of user identity stays ○, so the rewrite
  cannot decide between keeping a private user file and delegating to an
  external security product.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

### Screen, operations and the security file

## Q-064 - Is it acceptable for the sign-on screen — visible before anyone has proved who they are — to display the name of the mainframe region and system it is running on?
- Status: OPEN
- Context: The header fields are populated before any credential is checked.
  [app/cbl/COSGN00C.cbl:198-204], [app/bms/COSGN00.bms:80-93]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.6
  (`SEND-SIGNON-SCREEN` and `POPULATE-HEADER-INFO`), §3.2 (the user id field and
  the rest of the map), data-dictionary.md §4 (BMS map `COSGN0A`)
- Impact if unanswered: the pre-authentication disclosure constraint stays ○, so
  no masking requirement for the sign-on header can be stated.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-065 - Which physical user file does the online sign-on actually read, and who maintains that mapping?
- Status: OPEN
- Context: The program refers to it by a short internal name only; we have
  matched it by name and size to the file the set-up job builds, but nothing in
  the code proves the link. [app/cbl/COSGN00C.cbl:39],
  [app/jcl/DUSRSECJ.jcl:64]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.1
  (identity and constants), §4 (`DUSRSECJ` — defining and loading the security
  file), data-dictionary.md §7 (files and datasets), flows.md §C (the cross-flow
  dependency)
- Impact if unanswered: the link from the online file name to the physical
  dataset stays ◐, so the migration inventory of required datasets is not final.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-066 - How are users added, changed or removed in day-to-day operation, and who is authorised to do it?
- Status: OPEN
- Context: Re-running the set-up job rebuilds the file from its built-in list and
  would discard anything added since. Is there another procedure?
  [app/jcl/DUSRSECJ.jcl:62-73], [app/jcl/DUSRSECJ.jcl:87]
- Affects: retrospec/units/authentication-and-session/ analysis.md §4
  (`DUSRSECJ` — defining and loading the security file), flows.md §B.1 (steps),
  §B.2 (persisted effect)
- Impact if unanswered: the day-to-day user-administration procedure stays ○, so
  the rewrite has no stated user-lifecycle requirement and the destructive
  reload cannot be classed preserve-or-fix.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-067 - Is the user set-up job allowed to run while the online application is available to staff?
- Status: OPEN
- Context: It deletes and rebuilds the user file without first taking it out of
  service online. [app/jcl/DUSRSECJ.jcl:58-88]
- Affects: retrospec/units/authentication-and-session/ analysis.md §4
  (`DUSRSECJ`), flows.md §B.0 (trigger), §B.1 (steps)
- Impact if unanswered: the concurrency contract between the load job and the
  online sign-on stays ○, so no availability window can be specified.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-068 - When the user file cannot be reached at all, who should be alerted, and does the business need a distinguishable message or an operations alarm?
- Status: OPEN
- Context: Not there, not open, hardware error — the screen says only "Unable to
  verify the User". [app/cbl/COSGN00C.cbl:252-256]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.5 (the
  credential check), §1.8 (every `EXEC CICS` command and its response handling),
  flows.md §A.4 (re-entry — ENTER)
- Impact if unanswered: the operational alerting requirement for an unreachable
  security file stays ○, so no error-handling or monitoring criterion can be
  written.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-069 - Should the sign-on screen offer anything besides ENTER and F3 — for instance a "forgotten password" or "change password" path?
- Status: OPEN
- Context: Today every other key is simply rejected as invalid.
  [app/cbl/COSGN00C.cbl:91-94], [app/bms/COSGN00.bms:205]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.3 (entry
  point and the pseudo-conversational loop), flows.md §A.3 (re-entry — any AID
  other than ENTER or F3), data-dictionary.md §4 (BMS map `COSGN0A`)
- Impact if unanswered: the supported-function set of the sign-on screen stays
  ○, so the rewrite cannot tell a deliberate omission from a missing feature.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-070 - Is a two-digit year acceptable on the screen header, or is a four-digit year required on operator screens?
- Status: OPEN
- Context: The screen header shows the date as a two-digit year.
  [app/cbl/COSGN00C.cbl:188], [app/cpy/CSDAT01Y.cpy:30-35]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.6
  (`SEND-SIGNON-SCREEN` and `POPULATE-HEADER-INFO`), data-dictionary.md §6
  (`WS-DATE-TIME`)
- Impact if unanswered: the date-presentation requirement stays ○, so no
  acceptance criterion can pin the header format.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-071 - Was the intention to greet the user by name, or are the stored first and last names kept purely for administration?
- Status: OPEN
- Context: The user's first and last names are held on the security record but
  are never shown anywhere during or after sign-on.
  [app/cpy/CSUSR01Y.cpy:19-20], [app/cbl/COSGN00C.cbl:224-228]
- Affects: retrospec/units/authentication-and-session/ data-dictionary.md §1
  (`SEC-USER-DATA`), analysis.md §1.7 (the commarea contract — what is actually
  carried)
- Impact if unanswered: the purpose of the stored name fields stays ○, so the
  rewrite cannot tell an unimplemented greeting from administration-only data.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-072 - Is the card number a purely numeric value across the business?
- Status: OPEN
- Context: The session context declares it as digits only, while the stored
  records elsewhere in the system treat it as free text — which is correct for
  the business? [app/cpy/COCOM01Y.cpy:41]
- Affects: retrospec/units/authentication-and-session/ data-dictionary.md §2
  (`CARDDEMO-COMMAREA`); retrospec/ledger/canonical.md (the recorded concept
  overlap `CDEMO-CARD-NUM`, marked DISAGREE against the ledger's `PIC X(16)`
  card-number entries)
- Impact if unanswered: the card-number type stays ○ across the estate, so the
  rewritten data model cannot settle the numeric-versus-text disagreement
  recorded in the ledger.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-073 - Does the business accept that the password just typed goes back down the line to the terminal when a failed sign-on is redrawn, or must the replacement clear it first?
- Status: OPEN
- Context: When a sign-on fails, the screen is redrawn with the error message —
  and the way the program is built, the password just typed is part of what is
  sent. It is not shown to anyone: the password box is set to display nothing.
  But the value is in the terminal's memory rather than only in the mainframe's.
  Is that acceptable for the terminals and emulators actually in use (including
  any that record or replay sessions, or run over a network)? Is there a policy
  or audit finding on this already? [app/cbl/COSGN00C.cbl:151-157],
  [app/cpy-bms/COSGN00.CPY:85], [app/bms/COSGN00.bms:175]
- Affects: retrospec/units/authentication-and-session/ analysis.md §1.6
  (`SEND-SIGNON-SCREEN` and `POPULATE-HEADER-INFO`), §3.1 (the password field),
  data-dictionary.md §4.1 (symbolic map `COSGN0AI` / `COSGN0AO`), flows.md §A.4
  (re-entry — ENTER)
- Impact if unanswered: the handling of the password on the outbound data stream
  stays ○, so no acceptance criterion can require it to be cleared before the
  screen is redrawn.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_

## Q-074 - After a failed sign-on the user id stays filled in on the screen — is that the behaviour the business wants kept, and should the password box keep or clear whatever was typed?
- Status: OPEN
- Context: The person only has to retype the password. It is not written
  anywhere in the program — it happens as a side effect of how the screen is
  redrawn — so a rewrite would not reproduce it unless it is asked for.
  [app/bms/COSGN00.bms:156], [app/cbl/COSGN00C.cbl:151-157],
  [app/cpy-bms/COSGN00.CPY:85]
- Affects: retrospec/units/authentication-and-session/ analysis.md §3.2 (the
  user id field and the rest of the map), §1.6 (`SEND-SIGNON-SCREEN`), flows.md
  §A.4 (re-entry — ENTER), data-dictionary.md §4.1 (symbolic map `COSGN0AI` /
  `COSGN0AO`)
- Impact if unanswered: the field-retention behaviour after a failed sign-on
  stays ○, so a rewrite would not reproduce it and cannot be told whether it
  must.
- Answer: _(human writes here)_
- Answered by: _(name/role, so provenance is attributable)_
