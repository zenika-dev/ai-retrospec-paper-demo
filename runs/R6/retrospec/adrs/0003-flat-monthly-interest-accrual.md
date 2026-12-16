# ADR-0003: Interest as a flat monthly accrual (`balance × APR / 1200`) driven by a disclosure-group rate table

- **Status:** retro-documented
- **Decided by:** observed in code (formula and rate table coexist on-disk)
- **Date:** observed in code

## Context

Each month the bank must accrue interest on the per-account, per-category
balances already written by posting, and express the result as (a) one
settlement transaction per category and (b) an updated account balance. The
pricing policy is "each (account group, transaction type, transaction
category) tuple has one annual percentage rate, with a `DEFAULT` fallback."

## Decision

- Compute monthly interest as `(TRAN-CAT-BAL × DIS-INT-RATE) / 1200` — an
  explicit annual-percent-over-twelve model, with no day-count, no compounding
  inside the month, no rounding clause
  [app/cbl/CBACT04C.cbl:462-470][app/cpy/CVTRA01Y.cpy:9][app/cpy/CVTRA02Y.cpy:9]. ●
- Hold the rate in a composite-key VSAM looked up by
  `(ACCT-GROUP-ID, TRAN-TYPE-CD, TRAN-CAT-CD)`, with a hard-coded `'DEFAULT'`
  fallback key [app/cbl/CBACT04C.cbl:210-213, 436-438][app/jcl/DISCGRP.jcl:36-62]. ●
- Express the accrual as a fixed `TRAN-TYPE-CD = '01'`, `TRAN-CAT-CD = '05'`,
  `TRAN-SOURCE = 'System'`, with `PARM-DATE ∥ running suffix` as `TRAN-ID`
  [app/cbl/CBACT04C.cbl:476-484][app/jcl/INTCALC.jcl:22]. ●
- Zero out the cycle accumulators (`ACCT-CURR-CYC-CREDIT`,
  `ACCT-CURR-CYC-DEBIT`) at the same moment the balance is topped up
  [app/cbl/CBACT04C.cbl:352-354]. ●

## Consequences (as observed)

Positive:

- The model is self-consistent within the month: the same `TRAN-CAT-BAL` the
  posting unit writes is the one the interest unit reads — no separate
  ledger-of-record is needed for interest
  [app/cbl/CBTRN02C.cbl:467-542][app/cbl/CBACT04C.cbl:325-326]. ●
- The `'DEFAULT'` fallback means a new disclosure group only needs a rate-row
  insertion to avoid the abend path [app/cbl/CBACT04C.cbl:417-419, 436-438]. ●

Negative:

- **The run is not idempotent.** Balance is `ADD`ed, `TRAN-ID` is a date+suffix
  that collides on re-run, and the cycle fields are zeroed — re-running
  `INTCALC` with the same `PARM` re-accrues the interest and the transaction
  master ends up with two identical `TRAN-ID`s (TD-5, TD-17)
  [app/cbl/CBACT04C.cbl:173, 352-356, 476-480]. ●
- **The status predicate is malformed** — `IF DISCGRP-STATUS = '00' OR '23'`
  is a bare-literal comparison, so the abend branch's reachability depends on
  COBOL evaluating a non-numeric condition as always true (TD-6)
  [app/cbl/CBACT04C.cbl:422-435]. ●
- **The interest run relies on TCATBAL arriving pre-sorted by account id** —
  `WS-LAST-ACCT-NUM` boundary detection has no `SORT` in the interest unit
  itself (TD-17) [app/cbl/CBACT04C.cbl:194-198, 200]. ◐
- **Fees are promised in JCL and implemented as an empty paragraph**
  (`* To be implemented`, `EXIT`) — the "interest and fees" label in the JCL
  header is a fiction (TD-8) [app/cbl/CBACT04C.cbl:518-520][app/jcl/INTCALC.jcl:20]. ●
- The `ZEROAPR` disclosure group exists in the seed data with all-zero rates
  but is never referenced by code — pricing policy lives in data that the
  program's fallback logic would skip before it could be honored (TD-18)
  [app/data/ASCII/discgrp.txt:35-51]. ○

## Related

- Debt: TD-5, TD-6, TD-7, TD-8, TD-17, TD-18 (architecture.md)
- Anomaly classes: D8 (dead/contradictory logic) at line 422; D5 (silent
  fallback to `'DEFAULT'`)
- ADR-0002 (rate table lives in the shared VSAM plane), ADR-0004 (writes the
  same `SYSTRAN` feed that `COMBTRAN` loads back into the shared master)
