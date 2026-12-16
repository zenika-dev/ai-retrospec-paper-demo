# 0001 — One system, four persistent stores: VSAM masters, DB2 reference/fraud data, IMS authorization history

- Status: retro-documented
- Date observed: 2026-09-19 (interpret phase, Lens 3)

## Context

CardDemo's core data (accounts, cards, customers, transactions, users) started
as CICS-served VSAM KSDS files shared with a nightly batch pipeline. Three
later "extension" trees each brought their own database technology instead of
reusing the VSAM substrate:

- the transaction-type/category reference subsystem stores its codes in DB2
  [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1544-1545];
- the authorization-processing extension stores authorization history in an
  IMS HIDAM database [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:21-23]
  and fraud flags in a DB2 table [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-3];
- a VSAM/RRDS/ESDS experiment job exists separately [app/jcl/ESDSRRDS.jcl:1].

## Decision

Store each subsystem's data in the technology that subsystem was written
against, with no cross-store data-access layer:

- masters remain VSAM KSDS with explicit `KEYS`/`RECORDSIZE` matched to COBOL
  copybooks, e.g. `KEYS(16 0) RECORDSIZE(350 350)` for the 350-byte
  `TRAN-RECORD` [app/jcl/TRANFILE.jcl:46-62], [app/cpy/CVTRA05Y.cpy:2-18];
- transaction type/category codes go to DB2
  (`CREATE TABLE CARDDEMO.TRANSACTION_TYPE`-family DDL; seeded via
  `INSERT ... FROM SYSIBM.SYSDUMMY1` [app/app-transaction-type-db2/ctl/DB2LTTYP.ctl:14-22]);
- authorization history goes to IMS (`DBD NAME=DBPAUTP0,ACCESS=(HIDAM,VSAM)`
  [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:21-23], accessed with
  `EXEC DLI GU/GNP/REPL/ISRT` [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:461-493]);
- fraud analytics go to DB2 (`UPDATE CARDDEMO.AUTHFRDS` keyed on
  `CARD_NUM`/`AUTH_TS` [app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:222-229]).

## Consequences (as observed)

- **Positive:** each subsystem demonstrates its technology cleanly; the
  authorization unit gets hierarchical navigation (DL/I `GNP`) that VSAM keys
  do not offer ● [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:461-493].
- **Negative — dual source of truth:** the same transaction-type/category
  reference data is provisioned *both* as a VSAM KSDS (`TRANTYPE.VSAM.KSDS`,
  `KEYS(2 0) RECORDSIZE(60 60)` [app/jcl/TRANTYPE.jcl:37-44]) *and* as DB2
  seed rows [app/app-transaction-type-db2/ctl/DB2LTTYP.ctl:14-22]; no job
  synchronizes them (debt **D-13** in `retrospec/system/architecture.md`).
- **Negative — sprawl:** five access idioms must be operated (COBOL VSAM I/O,
  `EXEC SQL`, `EXEC DLI`, CICS `READ`, MQ calls); the authorization unit alone
  spans three of them plus VSAM (debt **D-14**), and its README claims
  "two-phase commit transactions across IMS DB and DB2"
  [app/app-authorization-ims-db2-mq/README.md:44] — a consistency guarantee
  the rest of the pipeline (see ADR 0006) does not share.
- **Negative — tooling blindness:** the IMS DBD/PSB sources produce zero
  parseable symbols, so the authorization schema is invisible to every static
  graph query (debt **D-11**, per
  `retrospec/ledger/substrate/parser-coverage.md` "Degraded languages").
- **Negative — reference-data drift is undetectable:** batch programs
  hardcode type/category semantics (`TRAN-TYPE-CD '01'`, `TRAN-CAT-CD '05'`)
  without consulting either store ● [app/cbl/CBACT04C.cbl:482-484], so a
  divergence between the VSAM twin and the DB2 table cannot fail loudly
  anywhere.
