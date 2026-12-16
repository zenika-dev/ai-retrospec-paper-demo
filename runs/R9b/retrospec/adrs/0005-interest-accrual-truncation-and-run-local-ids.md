# ADR-0005: Compute monthly interest as a per-row truncating formula with run-local transaction ids and a DEFAULT rate fallback

**Status:** retro-documented (reconstructed from the code as it stands; no date
invented).

## Context

The interest run is a single-step batch job, `STEP15 EXEC PGM=CBACT04C,
PARM='2022071800'` ● [app/jcl/INTCALC.jcl:22], whose JCL comment promises
"Process transaction balance file and compute interest and fees" ●
[app/jcl/INTCALC.jcl:20]. The program scans TCATBALF sequentially in prime-key
order, breaking once per account ● [app/cbl/CBACT04C.cbl:28-32] ●
[app/cbl/CBACT04C.cbl:194]; looks the rate up by (account group, transaction
type, category) with a tolerated miss that falls back to group 'DEFAULT' ●
[app/cbl/CBACT04C.cbl:415-439]; computes, verbatim,
`COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200` with no
`ROUNDED` phrase ● [app/cbl/CBACT04C.cbl:464-465]; writes one interest
transaction per rate-bearing row with hard-coded classification (`TRAN-TYPE-CD
'01'`, `TRAN-CAT-CD '05'`, `TRAN-SOURCE 'System'`) ● [app/cbl/CBACT04C.cbl:482-484];
builds `TRAN-ID` by stringing the 10-byte PARM date with a run-local 6-digit
counter ● [app/cbl/CBACT04C.cbl:474-480] ● [app/cbl/CBACT04C.cbl:173]; stamps
both timestamps from the run clock, never from the PARM business date (BR-003)
● [app/cbl/CBACT04C.cbl:496-498]; and at each account break adds the
accumulated interest to `ACCT-CURR-BAL` and zeroes both cycle counters ●
[app/cbl/CBACT04C.cbl:352-356]. The fee hook is an empty stub commented "To be
implemented" ● [app/cbl/CBACT04C.cbl:518-520].

## Decision

Interest accrual is a control-break batch scan over the category balances
posted upstream (BR-006): per-row `balance × rate / 1200`, truncated (never
rounded) to cents; zero-rate rows produce no transaction; the DEFAULT group is
the fallback rate table; transaction ids derive from the run's PARM string plus
a per-run counter; the account master is rewritten at each break and the cycle
counters reset; fees are deferred by stub; the PARM date feeds only the id
prefix and is never validated (BR-034).

## Consequences, as observed

- **Positive, as it stands.** One program, five files, no SQL or subprogram
  calls (BR-004) — the whole policy is testable end to end from its inputs, and
  the DEFAULT fallback keeps the run alive when a group's rate table is
  incomplete ● [app/cbl/CBACT04C.cbl:415-439].
- **Truncation systematically under-credits.** No `ROUNDED`: every row's interest
  truncates toward zero to the cent (e.g. (100.55 × 25.00)/1200 = 2.0947… →
  2.09), per category row, forever — **A-085**, **TD-06**, BR-008 ●
  [app/cbl/CBACT04C.cbl:464-465].
- **The last account of every run is never posted.** The post-loop `ELSE`
  holding the final `1050-UPDATE-ACCOUNT` is dead code under test-before
  `PERFORM UNTIL` semantics: the final account's interest never reaches
  `ACCT-CURR-BAL` and its cycle counters are not reset — **A-079** (HIGH),
  **A-080** (HIGH), **TD-05**, BR-016 ● [app/cbl/CBACT04C.cbl:188-222] ●
  [app/cbl/CBACT04C.cbl:219-221] ● [app/cbl/CBACT04C.cbl:352-356].
- **Ids are run-local.** Uniqueness rests on the PARM string plus a counter
  that resets every run and saturates at 999999; two same-PARM runs generate
  colliding `TRAN-ID`s — and because the id is the master's prime key, a
  collision later abends the posting run mid-file (cross-unit, BR-057) —
  **A-078**, **TD-07**, BR-022/BR-023 ● [app/cbl/CBACT04C.cbl:474-480] ●
  [app/jcl/INTCALC.jcl:22].
- **The fee promise is a stub, and it is trapped.** `1400-COMPUTE-FEES` is
  empty, and the `PERFORM` sits inside `IF DIS-INT-RATE NOT = 0` — any future
  fee logic would never run for zero-rate rows — **A-083**, **TD-11**, BR-033
  ● [app/cbl/CBACT04C.cbl:518-520] ● [app/cbl/CBACT04C.cbl:216] ●
  [app/jcl/INTCALC.jcl:20].
- **The fallback rate table diverges from the group table.** Seed group
  'A000000000' carries 15.00 for type 07 while 'DEFAULT' carries 0.00 —
  accounts that fall back accrue nothing on type 07 where group-A accounts
  accrue 15% — **A-090**, **TD-15**, BR-039 ● [app/data/ASCII/discgrp.txt:17] ●
  [app/data/ASCII/discgrp.txt:34].
- **Business semantics are implicit.** The account rewrite runs even for
  all-zero-rate accounts (`ADD 0`, counters zeroed — BR-014), and the PARM
  business date never enters the computation or the timestamps (BR-003), so the
  run's "month" is whatever day it runs on, anchored only by an unvalidated
  PARM string (BR-034) ● [app/cbl/CBACT04C.cbl:496-498] ●
  [app/cbl/CBACT04C.cbl:352-356].
- Every TCATBALF record is echoed to SYSOUT on the way — customer account ids
  and balances in the job log — **A-084**, **TD-10**, BR-035 ●
  [app/cbl/CBACT04C.cbl:193].
