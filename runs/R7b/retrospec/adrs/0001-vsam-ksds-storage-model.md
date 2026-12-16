# ADR-0001: VSAM KSDS as the storage model

- **Status:** retro-documented
- **Date:** 2022-02-19 (earliest CSD change time for USRSEC; approximate)
- **Decided by:** inferred from the codebase

## Context

CardDemo needs persistent keyed storage for user security records,
account masters, card cross-references, transaction masters, category
balances, and disclosure groups. The system runs on IBM mainframe
infrastructure with CICS for online access and JCL for batch.

## Decision

All persistent data is stored in **VSAM KSDS** (Keyed Sequential Data
Set) files. Each file has a primary key at offset 0 and optional
alternate indexes (e.g., `CARDXREF.VSAM.AIX` on account ID,
`TRANSACT.VSAM.AIX` on processed timestamp). Sequential PS files are
used as intermediates for data provisioning (IEBGENER → IDCAMS REPRO).
Generation data groups (GDG) are used for append-only output
(`SYSTRAN(+1)`, `DALYREJS(+1)`). ● [app/csd/CARDDEMO.CSD:1-99],
[app/jcl/DUSRSECJ.jcl:64-71, app/jcl/TRANFILE.jcl:46-63,
app/jcl/DISCGRP.jcl:36-49].

## Consequences (as observed)

### Positive

- Direct keyed access by primary and alternate keys is efficient for
  both online (CICS READ) and batch (COBOL READ with FILE STATUS)
  random lookups. ● [app/cbl/COSGN00C.cbl:211-219,
  app/cbl/CBTRN02C.cbl:275-280, app/cbl/CBACT04C.cbl:416-420].
- Sequential access (ACCESS MODE IS SEQUENTIAL) for the TCATBALF
  file enables the account-break processing pattern in interest
  calculation without a separate sort. ●
  [app/cbl/CBACT04C.cbl:28-32, 188-222].
- GDG output provides automatic generation cycling and retention
  (LIMIT 5 for DALYREJS). ● [app/jcl/DALYREJS.jcl:25-27].

### Negative

- **No transactional integrity across files.** Batch programs open
  multiple VSAM files independently with `DISP=SHR`; there is no CICS
  SYNCPOINT for batch, no two-phase commit, and no rollback. If
  `CBTRN02C` fails after updating `TCATBALF` but before updating
  `ACCTFILE`, the system is left in an inconsistent state with no
  automatic recovery. ● [app/cbl/CBTRN02C.cbl:440-442, 554-559]
  (see debt D4 in architecture.md).
- **No relational integrity constraints.** Foreign key relationships
  (account → card, account → category balance) are enforced only by
  application code, not by the storage layer. A missing XREF record
  causes a validation failure (reason 100), not a referential
  integrity error. ● [app/cbl/CBTRN02C.cbl:385-387].
- **No ad-hoc query capability.** All access is by pre-defined keys
  (primary or alternate). There is no SQL access to the data; queries
  require dedicated COBOL programs (e.g., the `reporting` unit's
  `CBTRN03C`). ◐ [retrospec/ledger/units.json:299-323].
- **Sequential access pattern assumption.** `CBACT04C` assumes
  TCATBALF records are grouped by account ID for sequential
  account-break processing. If the file is not sorted by account ID,
  the break logic produces incorrect results. ●
  [app/cbl/CBACT04C.cbl:194-201].
- **File provisioning is destructive.** VSAM KSDS files are
  re-defined and re-loaded by JCL (DELETE → DEFINE → REPRO), which
  destroys existing data. The `TRANFILE.jcl` even closes and re-opens
  CICS files around the operation. ● [app/jcl/TRANFILE.jcl:22-28,
  116-122].

## Links

- Debt D4 (non-atomic multi-file posting) — architecture.md
- Debt D14 (no VSAM transactional integrity) — architecture.md
