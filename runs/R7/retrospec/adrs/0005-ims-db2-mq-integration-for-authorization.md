# ADR-0005: IMS DB, DB2, and MQ integration for authorization processing

**Status:** retro-documented

**Date:** Unknown (observed in code)

## Context

The authorization extension needs to process real-time credit card
authorization requests from external systems, store authorization details
hierarchically, track fraud analytics relationally, and handle
asynchronous message-based communication.

## Decision

The authorization extension integrates three additional technologies
alongside the VSAM-based core:
- **IMS DB** (HIDAM) for hierarchical authorization storage (`DBPAUTP0`)
- **DB2** for fraud analytics (`AUTHFRDS` table) and transaction-type
  reference data (`TRTYP`, `TRCAT`)
- **IBM MQ** for message-based authorization request/response

The extension has its own CSD (`CRDDEMO2.csd`) and its own set of CICS
programs, copybooks, and JCL.

## Evidence

- README describes the extension as integrating "IMS DB, DB2, and MQ
  technologies". ● [app/app-authorization-ims-db2-mq/README.md:1-7, 48-57]
- IMS DB: `DBPAUTP0.dbd` (HIDAM primary), `DBPAUTX0.dbd` (index). ●
  [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1]
  [app/app-authorization-ims-db2-mq/ims/DBPAUTX0.dbd:1]
- DB2: `AUTHFRDS.ddl` (fraud table), `XAUTHFRD.ddl` (unique index). ●
  [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1]
  [app/app-authorization-ims-db2-mq/ddl/XAUTHFRD.ddl:1]
- IMS PSBs: `PSBPAUTB.psb` (BMP), `PSBPAUTL.psb` (load). ●
  [app/app-authorization-ims-db2-mq/ims/PSBPAUTB.psb:1]
  [app/app-authorization-ims-db2-mq/ims/PSBPAUTL.psb:1]
- MQ: authorization request/response via message queue. ●
  [app/app-authorization-ims-db2-mq/README.md:56]
- Separate CSD: `CRDDEMO2.csd`. ●
  [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:1]
- Batch programs: `CBPAUP0C` (purge), `PAUDBLOD`/`PAUDBUNL` (IMS DB
  load/unload). ●
  [app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:1]
  [app/app-authorization-ims-db2-mq/cbl/PAUDBLOD.CBL:1]
- DB2 DCL copybooks: `AUTHFRDS.dcl`. ●
  [app/app-authorization-ims-db2-mq/dcl/AUTHFRDS.dcl:1]
- Transaction-type reference in DB2: `DCLTRTYP.dcl`, `DCLTRCAT.dcl`. ●
  [app/app-transaction-type-db2/dcl/DCLTRTYP.dcl:1]
  [app/app-transaction-type-db2/dcl/DCLTRCAT.dcl:1]

## Consequences (observed)

- **Positive:** Technology fit — IMS DB's hierarchical model suits the
  nested authorization data; DB2's relational model suits fraud analytics
  with SQL queries; MQ provides asynchronous decoupling from external
  POS systems.
- **Positive:** The extension is modular with its own CSD, reducing
  coupling to the core application.
- **Negative:** Three additional middleware products (IMS, DB2, MQ)
  increase operational complexity, licensing cost, and skill
  requirements. The base application runs without any of them.
- **Negative:** Two-phase commit across IMS DB and DB2 is mentioned in
  the README ("two-phase commit transactions across IMS DB and DB2"),
  adding transaction coordination complexity. ●
  [app/app-authorization-ims-db2-mq/README.md:44]
- **Negative:** The transaction-type reference data is in DB2 while the
  core transaction data is in VSAM — there is no runtime referential
  check between the two stores. ◐
- **Negative:** The extension adds 5 COBOL programs, 10 copybooks, 4
  IMS DBDs, 4 PSBs, 2 DDL files, 2 DCL files, and 6 JCL files — a
  significant maintenance surface for one extension. ●
  [retrospec/ledger/inventory.json:94-332]
