# ADR-0005: Generation data groups for transaction output

- **Status:** retro-documented
- **Date:** 2022-07-19 (version stamp in JCL files)
- **Decided by:** inferred from the codebase

## Context

The interest calculation batch (`CBACT04C`) generates system
transactions (interest charges) that must be append-only, retained
for audit, and later combined with backup transactions for loading
into the transaction master VSAM file. The transaction posting batch
(`CBTRN02C`) produces rejected transaction records that must be
retained for a limited number of generations for operator review.

## Decision

Transaction output files use **generation data groups (GDG)**:

- **`AWS.M2.CARDDEMO.SYSTRAN(+1)`** — system-generated interest
  transactions, written by `CBACT04C` as sequential output (LRECL=350,
  RECFM=F, DISP=(NEW,CATLG,DELETE)). Each run creates a new
  generation. The current generation (`SYSTRAN(0)`) is consumed by
  `COMBTRAN.jcl` which sorts it with `TRANSACT.BKUP(0)` and REPROs the
  combined result into `TRANSACT.VSAM.KSDS`. ●
  [app/jcl/INTCALC.jcl:37-41, app/jcl/COMBTRAN.jcl:23-26,
  app/cbl/CBACT04C.cbl:53-56, 309].

- **`AWS.M2.CARDDEMO.DALYREJS(+1)`** — daily rejected transactions,
  written by `CBTRN02C` as sequential output (LRECL=430, RECFM=F,
  DISP=(NEW,CATLG,DELETE)). GDG base defined with `LIMIT(5),
  SCRATCH`, so only the 5 most recent generations are retained. ●
  [app/jcl/POSTTRAN.jcl:34-38, app/jcl/DALYREJS.jcl:21-28,
  app/cbl/CBTRN02C.cbl:46-49, 293].

## Consequences (as observed)

### Positive

- **Append-only audit trail.** Each batch run creates a new
  generation, preserving the history of system transactions and
  rejects without overwriting previous output. ●
  [app/jcl/INTCALC.jcl:37-41, app/jcl/POSTTRAN.jcl:34-38].
- **Automatic retention management.** The GDG `LIMIT(5)` on
  `DALYREJS` automatically scratches old generations, preventing
  disk space exhaustion without manual cleanup. ●
  [app/jcl/DALYREJS.jcl:25-27].
- **Easy combination.** `COMBTRAN.jcl` references `SYSTRAN(0)` (the
  current generation) and `TRANSACT.BKUP(0)` as SORTIN, producing a
  combined file sorted by `TRAN-ID`. The GDG generation reference
  (`(0)` = current, `(+1)` = new) simplifies JCL coding. ●
  [app/jcl/COMBTRAN.jcl:23-26].
- **Standard mainframe pattern.** GDGs are a well-understood z/OS
  facility; no custom code is needed for generation management.

### Negative

- **No direct random access.** GDG entries are sequential files; to
  look up a specific transaction by ID, the data must first be loaded
  into the `TRANSACT.VSAM.KSDS` (via `COMBTRAN.jcl` REPRO). This adds
  a processing step between interest calculation and transaction
  inquiry. ● [app/jcl/COMBTRAN.jcl:41-49].
- **Two-step process for interest transactions.** Interest
  transactions go through: (1) `CBACT04C` writes `SYSTRAN(+1)`, (2)
  `COMBTRAN.jcl` sorts and REPROs to `TRANSACT.VSAM.KSDS`. If
  `COMBTRAN.jcl` is not run, interest transactions are not visible in
  the transaction master. ● [app/jcl/INTCALC.jcl:37-41,
  app/jcl/COMBTRAN.jcl:22-49].
- **GDG base must be pre-defined.** `DALYREJS.jcl` must be run once
  to define the GDG base before `POSTTRAN.jcl` can create
  generations. If the base does not exist, the `DALYREJS(+1)`
  allocation fails. ● [app/jcl/DALYREJS.jcl:21-28].
- **No content validation on GDG entries.** The sequential file is
  written as-is; there is no schema check or integrity validation on
  the GDG output before it is loaded into the VSAM master. ●
  [app/cbl/CBACT04C.cbl:500, app/cbl/CBTRN02C.cbl:293].

## Links

- Debt D14 (no VSAM transactional integrity) — architecture.md
