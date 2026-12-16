# ADR-0004: Batch COBOL for interest calculation and transaction posting

- **Status:** retro-documented
- **Date:** 2022-07-19 (version stamp in JCL files)
- **Decided by:** inferred from the codebase

## Context

CardDemo needs to process daily transactions (validation, posting to
account balances and category balances, writing to the transaction
master) and compute monthly interest by account group. These
operations involve reading sequential input files, performing
keyed lookups against multiple VSAM files, and updating multiple
files in sequence.

## Decision

Interest calculation (`CBACT04C`) and transaction posting
(`CBTRN02C`) are implemented as **batch COBOL programs** submitted
via JCL, not as CICS online transactions. The batch programs:

- Read input sequentially (DALYTRAN for posting, TCATBALF for
  interest). ● [app/cbl/CBTRN02C.cbl:29-32, 238,
  app/cbl/CBACT04C.cbl:28-32, 326].
- Perform random keyed lookups against VSAM files (XREF, account
  master, disclosure group). ● [app/cbl/CBTRN02C.cbl:275-280,
  app/cbl/CBACT04C.cbl:373, 416].
- Update VSAM files in I-O mode (REWRITE account and category
  balance records). ● [app/cbl/CBTRN02C.cbl:311, 329,
  app/cbl/CBACT04C.cbl:291].
- Write output to VSAM KSDS (transaction master) and GDG (system
  transactions, daily rejects). ● [app/cbl/CBTRN02C.cbl:256, 293,
  app/cbl/CBACT04C.cbl:309].
- Use JCL PARM for parameter passing (date string for transaction ID
  generation). ● [app/jcl/INTCALC.jcl:22, app/cbl/CBACT04C.cbl:176-178].

Online programs (`COSGN00C`, menus, inquiry screens) handle
interactive operations only; they do not perform batch posting or
interest calculation.

## Consequences (as observed)

### Positive

- Batch processing can handle large volumes of transactions in a
  single run without holding CICS resources or terminal sessions. ●
  [app/jcl/POSTTRAN.jcl:23, app/jcl/INTCALC.jcl:22].
- Sequential file processing (DALYTRAN, TCATBALF) is efficient for
  bulk operations; no random-access overhead for the primary input.
  ● [app/cbl/CBTRN02C.cbl:29-32, app/cbl/CBACT04C.cbl:28-32].
- JCL provides a clear orchestration layer: job steps, DD allocations,
  and conditional execution are visible in the JCL source. ●
  [app/jcl/POSTTRAN.jcl:23-42, app/jcl/INTCALC.jcl:22-41].
- Batch jobs can be scheduled by CA7 or Control-M without operator
  intervention. ◐ [app/scheduler/CardDemo.ca7,
  app/scheduler/CardDemo.controlm].

### Negative

- **Offline processing windows.** Transactions are not posted in real
  time; there is a delay between the daily transaction feed arriving
  and the posting batch running. Operators must wait for the batch to
  complete before seeing updated balances. ●
  [app/jcl/POSTTRAN.jcl:23] (single-step batch job, no online
  equivalent).
- **Non-atomic multi-file updates.** `CBTRN02C` updates TCATBALF,
  ACCTFILE, and TRANFILE in sequence with no unit-of-work. A failure
  after TCATBALF but before ACCTFILE leaves a partial post. ●
  [app/cbl/CBTRN02C.cbl:440-442, 554-559] (see debt D4).
- **No restart/recovery logic.** If the batch ABENDs (via `CEE3ABD`
  code 999), there is no checkpoint/restart mechanism. The operator
  must manually determine what was processed and re-run from the
  beginning. ● [app/cbl/CBACT04C.cbl:628-632,
  app/cbl/CBTRN02C.cbl:707-711].
- **Hard ABEND on file errors.** Any file open/read/write/close error
  causes an immediate ABEND via `CEE3ABD`, terminating the entire
  batch run. There is no retry or skip-and-continue logic. ●
  [app/cbl/CBACT04C.cbl:234-250, app/cbl/CBTRN02C.cbl:262-267].
- **Return code not checked by JCL.** `CBTRN02C` sets `RETURN-CODE =
  4` when rejects occur, but `POSTTRAN.jcl` has no `COND` parameter to
  condition downstream steps on this. The reject signal may be lost
  if not monitored by the scheduler. ●
  [app/cbl/CBTRN02C.cbl:229-231, app/jcl/POSTTRAN.jcl:23] (no COND
  on STEP15).
- **Dead program `CBTRN01C`.** A read-only display version of the
  posting program exists but no JCL executes it, suggesting it was
  superseded by `CBTRN02C` but never removed. ●
  [app/cbl/CBTRN01C.cbl:5, app/jcl/POSTTRAN.jcl:23] (see debt D6,
  D17).

## Links

- Debt D4 (non-atomic multi-file posting) — architecture.md
- Debt D6 (dead code: CBTRN01C opens 3 files it never uses) — architecture.md
- Debt D14 (no VSAM transactional integrity) — architecture.md
- Debt D17 (CBTRN01C is a dead program) — architecture.md
