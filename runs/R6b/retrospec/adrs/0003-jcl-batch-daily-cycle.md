# ADR-0003 — JCL + CA-7 / Control-M nightly cycle for interest and posting

- **Status**: retro-documented

## Context

The daily cycle is driven by two scheduler definitions — `CardDemo.ca7`
(`1LJOB,JOB=CLOSEFIL,LIST=ALL` at [app/scheduler/CardDemo.ca7:17]) and
`CardDemo.controlm`, a CA-7/Control-M XML table whose jobs chain through
`INCOND`/`OUTCOND` conditions (CLOSEFIL → TRANBKP → WAITSTEP → OPENFIL, each
`TIMETO="23:00"`, `MAXRERUN="5"`) [app/scheduler/CardDemo.controlm:3-6] — plus
standalone batch jobs `INTCALC` → `CBACT04C` [app/jcl/INTCALC.jcl:20-24] and
`POSTTRAN` → `CBTRN02C` [app/jcl/POSTTRAN.jcl:20-25]. All data movement is
file-to-file through JCL DDs, with no transaction boundary in the COBOL.

## Decision

Implement the nightly cycle as declarative JCL steps chained by the
schedulers, letting each program abend (`CEE3ABD`) on I/O error and relying on
job sequencing rather than intra-program recovery
([app/jcl/INTCALC.jcl:22], abend pattern
[app/cbl/CBACT04C.cbl:628-632], [app/cbl/CBTRN02C.cbl:707-711]).

## Consequences (as observed)

**Positive**

- Fully declarative dependency order: the Control-M table chains jobs by
  explicit `INCOND` on the predecessor's `OUTCOND` (TRANBKP gates on
  `DAILY-TransactionBackup-CLOSEFIL`, WAITSTEP gates on `...-TRANBKP`)
  [app/scheduler/CardDemo.controlm:3-6] ●, and the CA-7 sheet is the
  equivalent 1-level job list [app/scheduler/CardDemo.ca7:17] — the ordering
  is visible to an operator and not embedded in program logic.

**Negative**

- `CBTRN01C`'s header claims "Post the records from daily transaction file"
  while the program "opens every file it touches in INPUT mode and never
  writes or rewrites any record ... no posting, no validation, no amount
  arithmetic" — all six `OPEN INPUT` at [app/cbl/CBTRN01C.cbl:254-359]
  against the header at [app/cbl/CBTRN01C.cbl:5]; the posting analysis flags
  this as header/behavior divergence and notes "No CBTRN01C step exists in
  any JCL in this unit's packet"
  [retrospec/units/transaction-posting/analysis.md:12, 261, 311] ●.
- No locking or atomicity on the account record rewrite: `1050-UPDATE-ACCOUNT`
  is an `ADD` + a bare `REWRITE` ([app/cbl/CBACT04C.cbl:352-356]), and the
  interest analysis records "if the TCATBAL file is empty, the EOF flush
  `PERFORM 1050-UPDATE-ACCOUNT` executes `REWRITE` of an account record that
  was never `READ`, a runtime error condition"
  [retrospec/units/interest-calculation/analysis.md:154] ●; the posting
  side is equally non-atomic — "three separate writes (TCATBAL then ACCOUNT
  then TRANSACTION master) with no back-out"
  [retrospec/units/transaction-posting/analysis.md:191] ●.
