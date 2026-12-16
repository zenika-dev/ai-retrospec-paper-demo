# Unit `interest-calculation` — Open questions

One question per item. Each is answerable by a domain expert and cites the
anchor that raised it. Do NOT edit `retrospec/questions.md` from here — the
orchestrator merges.

---

## Correctness of the money path

- [Q] The `ELSE PERFORM 1050-UPDATE-ACCOUNT` branch is unreachable, so the LAST
  account in the TCATBALF file gets its interest transactions written but its
  `ACCT-CURR-BAL` never updated and its cycle totals never reset. Is this a
  known defect, or is the last account's balance corrected by some downstream
  process?  (context: [app/cbl/CBACT04C.cbl:188-221],
  [app/cbl/CBACT04C.cbl:350-356])

- [Q] The interest COMPUTE carries no `ROUNDED` clause, so
  `(TRAN-CAT-BAL * DIS-INT-RATE) / 1200` is truncated toward zero to 2 decimals
  (e.g. 2.08333… becomes 2.08, always in the customer's favour). Is truncation
  the contractual/regulatory rounding rule for this product, or should it be
  `ROUNDED` (half-up, banker's)?  (context: [app/cbl/CBACT04C.cbl:464-465])

- [Q] A negative (credit) `TRAN-CAT-BAL` produces negative interest that is
  subtracted from `ACCT-CURR-BAL` and written as a transaction with a negative
  `TRAN-AMT`. Is the business intent to pay interest on credit balances, or
  should negative balances be excluded from accrual?
  (context: [app/cbl/CBACT04C.cbl:464-467], [app/cbl/CBACT04C.cbl:490])

- [Q] The divisor 1200 hard-codes "exactly one twelfth of a year" with no
  proration by days, no accrual-period dates and no check against a previous
  run. What is the intended accrual period, and what protects against the job
  being run twice for the same month?  (context: [app/cbl/CBACT04C.cbl:464-465])

- [Q] Neither the COMPUTE nor the two ADDs carry `ON SIZE ERROR`, and the
  accumulator `WS-TOTAL-INT PIC S9(09)V99` is one digit narrower than its target
  `ACCT-CURR-BAL PIC S9(10)V99`. What are the real maximum balance and maximum
  monthly accrual, and is silent high-order truncation acceptable?
  (context: [app/cbl/CBACT04C.cbl:464-467], [app/cbl/CBACT04C.cbl:352],
  [app/cbl/CBACT04C.cbl:169], [app/cpy/CVACT01Y.cpy:7])

## Rate lookup and reference data

- [Q] The DEFAULT fallback replaces only the account group id and keeps the
  transaction type/category. If the account's group is already `DEFAULT`, or the
  (type, category) pair does not exist under `DEFAULT`, the retry misses again
  and the job abends mid-run with accounts already rewritten. What is the
  intended behaviour for an unpriced (type, category)?
  (context: [app/cbl/CBACT04C.cbl:436-439], [app/cbl/CBACT04C.cbl:443-459])

- [Q] Interest transactions are stamped transaction type `'01'` / category
  `'05'`, but the seeded disclosure-group table has no row for type 01 category
  0005 under ANY group, including `DEFAULT`. If interest transactions are ever
  aggregated back into TCATBALF, the next run would abend. Are interest
  transactions excluded from the balance aggregation, or is a 01/0005 rate row
  missing from the reference data?
  (context: [app/cbl/CBACT04C.cbl:482-483], [app/data/ASCII/discgrp.txt:18-21])

- [Q] The disclosure-group record has no effective date, expiry date or version,
  and the DISCGRP job replaces the whole table by DELETE + DEFINE + REPRO with
  `SET MAXCC = 0`. How are rate changes dated, approved and audited, and how
  would a past period be recomputed after a rate change?
  (context: [app/cpy/CVTRA02Y.cpy:4-10], [app/jcl/DISCGRP.jcl:22-28],
  [app/jcl/DISCGRP.jcl:54-61])

- [Q] The `DEFAULT` group mirrors the seeded `A000000000` group on 16 of its 17
  (type, category) rows but diverges on one: type `07` / category `0001` is
  15.00 under `A000000000` and 0.00 under `DEFAULT`. Since the fallback keeps
  the type and category and only swaps the group id, an account whose group is
  missing from the table accrues 0 % there instead of 15 %. Is `DEFAULT`
  intended to mirror the standard rates (making the `07`/`0001` row a data
  error), or is a deliberately lower fallback the policy?
  (context: [app/data/ASCII/discgrp.txt:17], [app/data/ASCII/discgrp.txt:34],
  [app/cbl/CBACT04C.cbl:436-439])

- [Q] What do the `DIS-TRAN-TYPE-CD` values `01`-`07` and the
  `DIS-TRAN-CAT-CD` values `0001`-`0004` mean as business concepts (purchase,
  cash advance, balance transfer, …)? No level-88, comment or lookup table in
  this unit defines them.  (context: [app/cpy/CVTRA02Y.cpy:7-8],
  [app/data/ASCII/discgrp.txt:1-17])

- [Q] Is a rate of exactly 0.00 (the whole `ZEROAPR` group) meant to suppress
  the interest transaction entirely, or should a 0.00 transaction still be
  recorded for statement/audit purposes? Today `IF DIS-INT-RATE NOT = 0`
  suppresses both the accrual and the record.
  (context: [app/cbl/CBACT04C.cbl:214], [app/data/ASCII/discgrp.txt:35-51])

## Scope, integrity and operations

- [Q] The program writes interest transactions to `SYSTRAN(+1)` AND adds the
  same amounts directly to `ACCT-CURR-BAL`. Does any downstream job also post
  `SYSTRAN` amounts to account balances? If so, every accrual is double-counted.
  (context: [app/cbl/CBACT04C.cbl:352], [app/cbl/CBACT04C.cbl:500],
  [app/jcl/INTCALC.jcl:37-41])

- [Q] `1050-UPDATE-ACCOUNT` zeroes `ACCT-CURR-CYC-CREDIT` and
  `ACCT-CURR-CYC-DEBIT`, but only for accounts that appear in TCATBALF. Is the
  cycle reset intentionally owned by the interest program, and what resets the
  cycle totals of accounts with no category balances?
  (context: [app/cbl/CBACT04C.cbl:353-354], [app/cbl/CBACT04C.cbl:194-206])

- [Q] `ACCT-ACTIVE-STATUS` and `ACCT-CREDIT-LIMIT` are never examined, so
  interest accrues on closed/inactive accounts and can push a balance past its
  credit limit without any flag. Is that intended?
  (context: [app/cpy/CVACT01Y.cpy:6], [app/cpy/CVACT01Y.cpy:8],
  [app/cbl/CBACT04C.cbl:352])

- [Q] `TRAN-ID` is `PARM-DATE` + a 6-digit counter that silently wraps after
  999999 transactions per run, and `PARM-LENGTH` is never validated. What
  guarantees transaction-id uniqueness across runs, and what should happen if
  the JCL PARM is missing or malformed?
  (context: [app/cbl/CBACT04C.cbl:474-480], [app/cbl/CBACT04C.cbl:176-178])

- [Q] What is `PARM-DATE` supposed to represent — the accrual cycle date, the
  business run date, or just an id prefix? The JCL hard-codes `'2022071800'` and
  the program uses it only inside `TRAN-ID`.
  (context: [app/jcl/INTCALC.jcl:22], [app/cbl/CBACT04C.cbl:476-479])

- [Q] The program updates the account master record-by-record with `REWRITE`
  and abends via `CEE3ABD` on any unexpected file status, with no checkpoint or
  rollback. What is the operational restart procedure after a mid-run abend,
  given that re-running would re-accrue interest for already-posted accounts?
  (context: [app/cbl/CBACT04C.cbl:356], [app/cbl/CBACT04C.cbl:628-632])

- [Q] `//TRANSACT` is allocated `DISP=(NEW,CATLG,DELETE)`, so an abend deletes
  the entire `SYSTRAN(+1)` generation, while every `REWRITE` already applied to
  the `DISP=SHR` account master is permanent. A failed run therefore leaves
  accounts whose `ACCT-CURR-BAL` was increased with no surviving transaction
  record of that increase. Is the loss of the interest audit trail on abend
  accepted, and how does operations reconstruct which accounts were already
  posted before restarting?
  (context: [app/jcl/INTCALC.jcl:37], [app/cbl/CBACT04C.cbl:352-356],
  [app/cbl/CBACT04C.cbl:628-632])

- [Q] `ACCTFILE` is allocated `DISP=SHR` although the program opens it `I-O`
  and rewrites it. What serialises this job against concurrent online access to
  the account master?  (context: [app/jcl/INTCALC.jcl:33-34],
  [app/cbl/CBACT04C.cbl:291])

- [Q] The card cross-reference alternate key `FD-XREF-ACCT-ID` is declared
  WITHOUT `WITH DUPLICATES`, so exactly one card per account is assumed. Is that
  a real business invariant? If an account can have several cards, which card
  should the interest transaction be attributed to?
  (context: [app/cbl/CBACT04C.cbl:37-38], [app/cbl/CBACT04C.cbl:495])

- [Q] The JCL allocates `//XREFFIL1` (the alternate-index path) but no `SELECT`
  in the program assigns that ddname. Is `XREFFIL1` the runtime's required path
  ddname for the alternate key, or a leftover allocation?
  (context: [app/jcl/INTCALC.jcl:31-32], [app/cbl/CBACT04C.cbl:34-39])

- [Q] Who produces `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`, and what accounting
  period does `TRAN-CAT-BAL` represent (period-end balance, average daily
  balance, something else)? The interest formula's correctness depends entirely
  on this.  (context: [app/jcl/INTCALC.jcl:27-28], [app/cpy/CVTRA01Y.cpy:9])

- [Q] `1400-COMPUTE-FEES` is an empty stub marked "To be implemented", yet the
  INTCALC job description claims the step computes interest AND fees. Are fees
  computed elsewhere, or is this genuinely missing functionality?
  (context: [app/cbl/CBACT04C.cbl:518-520], [app/jcl/INTCALC.jcl:20])

- [Q] `PERFORM 1400-COMPUTE-FEES` sits inside `IF DIS-INT-RATE NOT = 0`, so
  implementing the stub where it stands would compute fees only for (type,
  category) pairs that already carry interest — never for the whole `ZEROAPR`
  group, nor for any type `02` or `03` row of any group, all of which are 0.00.
  Should fees be independent of the interest rate (in which case the call site
  must move out of that `IF`), or are fees genuinely only ever charged
  alongside interest?
  (context: [app/cbl/CBACT04C.cbl:214-217], [app/cbl/CBACT04C.cbl:518-520],
  [app/data/ASCII/discgrp.txt:35-51])

- [Q] No run control totals are produced (`WS-RECORD-COUNT` is incremented but
  never reported; no total interest is displayed), while every individual
  balance record is dumped to SYSOUT via `DISPLAY TRAN-CAT-BAL-RECORD`. What
  reconciliation controls does operations/finance rely on for this run?
  (context: [app/cbl/CBACT04C.cbl:192-193])

- [Q] `TRAN-ORIG-TS` and `TRAN-PROC-TS` are set to the same value with only
  centisecond resolution (`COB-MIL` + literal `'0000'`), so transactions written
  in the same hundredth of a second are indistinguishable by timestamp. Is that
  acceptable for ordering and audit?
  (context: [app/cbl/CBACT04C.cbl:497-498], [app/cbl/CBACT04C.cbl:621-622])
