# ADR-0001: VSAM KSDS as sole persistent store

**Status:** retro-documented

**Date:** Unknown (observed in code)

## Context

CardDemo needs persistent storage for core business data: accounts, cards,
customers, transactions, user security, cross-references, and
disclosure-group rates. The application runs on CICS with batch COBOL
programs.

## Decision

All core business data is stored in VSAM KSDS (Keyed Sequential Data Set)
files. No relational database is used for the core system. Files are
defined via IDCAMS DEFINE CLUSTER in JCL and bound to CICS via CSD FILE
definitions.

## Evidence

- CSD defines files `ACCTDAT`, `CARDDAT`, `CCXREF`, `CUSTDAT`, `TRANSACT`,
  `USRSEC`, `DISCGRP`, `TCATBALF` — all pointing to `*.VSAM.KSDS` DSNs. ●
  [app/csd/CARDDEMO.CSD:1-5, 25-36, 37-49, 50-62, 76-87, 88-99]
- JCL `INTCALC.jcl` binds DD cards to VSAM DSNs: `TCATBALF`, `XREFFILE`,
  `ACCTFILE`, `DISCGRP`. ● [app/jcl/INTCALC.jcl:28-41]
- JCL `POSTTRAN.jcl` binds `TRANFILE`, `XREFFILE`, `ACCTFILE`, `TCATBALF`
  to VSAM DSNs. ● [app/jcl/POSTTRAN.jcl:28-42]

## Consequences (observed)

- **Positive:** Simple deployment — no database management system to
  install or tune. VSAM access is native to COBOL and CICS. Record-level
  locking via `UPDATEMODEL(LOCKING)` provides basic concurrency. ●
  [app/csd/CARDDEMO.CSD:6]
- **Negative:** No referential integrity enforcement. Relationships
  between accounts, cards, and customers are maintained only by
  application logic (e.g. `XREF-ACCT-ID` in `CARD-XREF-RECORD` points to
  `ACCT-ID` in `ACCOUNT-RECORD`, but nothing enforces this). ●
  [app/cpy/CVACT03Y.cpy:7] [app/cpy/CVACT01Y.cpy:5]
- **Negative:** No transactional integrity beyond CICS file-level locking.
  Batch programs that read and update multiple files (e.g. `CBTRN02C`
  updates `TCATBAL`, `ACCOUNT-FILE`, and `TRANSACT-FILE`) have no
  two-phase commit. A failure mid-posting leaves partial updates. ●
  [app/cbl/CBTRN02C.cbl:440-442, 554-559]
- **Negative:** Schema evolution requires rebuilding the VSAM cluster
  (IDCAMS DELETE/DEFINE/REPRO), causing downtime. ●
  [app/jcl/TRANFILE.jcl:22-122]
- **Links to debt:** TD-01 in architecture.md
