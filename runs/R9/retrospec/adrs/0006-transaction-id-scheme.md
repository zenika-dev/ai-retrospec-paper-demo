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

- Build system-generated transaction ids by concatenating the run parameter
  with a per-run counter: `STRING PARM-DATE, WS-TRANID-SUFFIX INTO TRAN-ID`,
  suffix `PIC 9(06)` incremented per row ● [app/cbl/CBACT04C.cbl:473-480], run
  parameter `PARM='2022071800'` ● [app/jcl/INTCALC.jcl:22] — 10 + 6 = 16 bytes
  matching the master key ● [app/cbl/CBACT04C.cbl:91].
- Reconcile backup + system streams by sorting on that key: `SYMNAMES` field
  `TRAN-ID,1,16,CH`, `SORT FIELDS=(TRAN-ID,A)` over the concatenation of
  `TRANSACT.BKUP(0)` and `SYSTRAN(0)`, output `TRANSACT.COMBINED(+1)` ●
  [app/jcl/COMBTRAN.jcl:22-37], then `REPRO` into the KSDS ●
  [app/jcl/COMBTRAN.jcl:41-48].
- Treat duplicate keys as fatal at write time: a non-zero status on the
  master `WRITE` displays and abends ● [app/cbl/CBTRN02C.cbl:562-578].

## Consequences (as observed)

- **Positive:** no separate id-generator subsystem; ids sort chronologically
  for free because the prefix is date-shaped ● [app/cbl/CBACT04C.cbl:476-480];
  the merge is one SORT step with a declarative field map [app/jcl/COMBTRAN.jcl:27-31].
- **Negative — uniqueness is run-local only:** nothing ties ids to a run
  identity; two runs with the same `PARM` produce colliding `TRAN-ID`s, and
  the 6-digit counter has no `ON SIZE ERROR` — it wraps silently past 999 999
  ● [app/cbl/CBACT04C.cbl:474-480] (debt **D-10** in
  `retrospec/system/architecture.md`; open question Q-001 in
  `retrospec/questions.md`).
- **Negative — duplicates fail late and expensively:** the collision surfaces
  as an abend in whichever producer writes second — posting's `WRITE` status
  `'22'` path ● [app/cbl/CBTRN02C.cbl:562-578] — or as an IDCAMS `REPRO`
  failure during the merge ◐ [app/jcl/COMBTRAN.jcl:43-48] (open question in
  the transaction-posting unit analysis: whether the daily cycle empties the
  cluster first is undeclared).
- **Negative — the scheme leaks into business semantics:** generated rows use
  fixed `TRAN-TYPE-CD '01'` / `TRAN-CAT-CD '05'` regardless of the source
  category ● [app/cbl/CBACT04C.cbl:482-484], a (type, cat) combination with no
  rate row in the seed data ◐ [app/data/ASCII/discgrp.txt:1-4] — if such rows
  ever flow back into category balances, the next interest run's rate lookup
  misses and abends (open question Q-004 in `retrospec/questions.md`).
- **Negative — "original" timestamps are synthesized:** both `TRAN-ORIG-TS`
  and `TRAN-PROC-TS` of generated rows are set to the run's wall clock ●
  [app/cbl/CBACT04C.cbl:496-498], so the master's alternate-index-on-timestamp
  (`KEYS(26 304)` on `TRAN-PROC-TS` ● [app/jcl/TRANFILE.jcl:79-92]) orders
  interest rows by generation time, not by any business event time.
