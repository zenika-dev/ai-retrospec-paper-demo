# ADR-0003: JCL-driven batch processing model

**Status:** retro-documented

**Date:** Unknown (observed in code)

## Context

CardDemo needs batch processing for daily transaction posting, monthly
interest accrual, statement generation, reporting, and file maintenance.
These jobs must run unattended on a schedule.

## Decision

Batch processing is implemented as JCL jobs that execute COBOL programs
with DD card bindings to VSAM files and sequential data sets. Jobs are
scheduled by Control-M and/or CA7. Some jobs use IDCAMS for VSAM cluster
definition and REPRO, and SORT for merging files.

## Evidence

- `INTCALC.jcl` executes `PGM=CBACT04C` with `PARM='2022071800'` and DD
  bindings to VSAM DSNs. ● [app/jcl/INTCALC.jcl:22, 28-41]
- `POSTTRAN.jcl` executes `PGM=CBTRN02C` with DD bindings. ●
  [app/jcl/POSTTRAN.jcl:23, 28-42]
- `TRANFILE.jcl` uses IDCAMS to DEFINE CLUSTER, REPRO seed data, define
  AIX and path. ● [app/jcl/TRANFILE.jcl:22-122]
- `COMBTRAN.jcl` uses SORT to merge backup and system transactions, then
  IDCAMS REPRO. ● [app/jcl/COMBTRAN.jcl:22-49]
- `DALYREJS.jcl` defines a GDG base with `LIMIT(5)` and `SCRATCH`. ●
  [app/jcl/DALYREJS.jcl:24-28]
- Control-M scheduler defines daily and weekly job folders
  (`DAILY-TransactionBackup`, `WEEKLY-TransactionTypesDBRefresh`,
  `WEEKLY-DisclosureGroupsRefresh`). ●
  [app/scheduler/CardDemo.controlm:3-4, 26, 32]
- CA7 scheduler definitions are also present. ●
  [app/scheduler/CardDemo.ca7:1]

## Consequences (observed)

- **Positive:** Batch jobs are self-documenting — the JCL shows every file
  binding, program, and parameter. The scheduler definitions encode
  dependencies via INCOND/OUTCOND conditions. ●
  [app/scheduler/CardDemo.controlm:5-6, 9-11]
- **Positive:** GDG (Generation Data Group) for rejects
  (`DALYREJS(+1)`) provides automatic generation management with
  `LIMIT(5)` retention. ● [app/jcl/DALYREJS.jcl:24-28]
- **Negative:** Dual scheduler definitions (Control-M and CA7) create
  ambiguity about which is authoritative — a maintenance burden and
  potential for divergence. ● [app/scheduler/CardDemo.controlm:1]
  [app/scheduler/CardDemo.ca7:1]
- **Negative:** No restart/checkpoint mechanism in the batch programs —
  a failure mid-run requires manual intervention to determine what was
  already posted. The partial-posting risk in `CBTRN02C` (TD-15) is
  exacerbated by the absence of restart logic. ●
  [app/cbl/CBTRN02C.cbl:554-559]
- **Negative:** COMBTRAN REPRO loads combined data into the transaction
  master without first deleting existing records, potentially
  duplicating or overwriting keys. ● [app/jcl/COMBTRAN.jcl:41-49]
- **Links to debt:** TD-16, TD-21 in architecture.md
