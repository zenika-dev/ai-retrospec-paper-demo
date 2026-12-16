# ADR-0004 — Separate IMS/DB2/MQ variant for authorization capture

- **Status**: retro-documented

## Context

Beyond the VSAM core, the corpus ships a second application folder
`app/app-authorization-ims-db2-mq/` whose README states it "enhances CardDemo
with a comprehensive authorization processing system that integrates IMS DB,
DB2, and MQ technologies ... from initial merchant request to approval/decline
decisions, with fraud detection capabilities"
[app/app-authorization-ims-db2-mq/README.md:6-8] ●. It carries its own CICS
programs, copybooks, DBDs, PSBs (`PSBPAUTB.psb`, `PSBPAUTL.psb`,
`PAUTBUNL.PSB`), DDLs (`AUTHFRDS.ddl`, `XAUTHFRD.ddl`) and JCL
[retrospec/ledger/units.json:236-277].

## Decision

Carry authorization intake as a separate application variant on IMS/DB2/MQ
rather than extending the VSAM online region, wiring it through its own PSB
([app/app-authorization-ims-db2-mq/ims/PSBPAUTB.psb:1-12]) and its own DB2
tables [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-10] while the
base application keeps its CICS/VSAM shape [app/jcl/POSTTRAN.jcl:28-42].

## Consequences (as observed)

**Positive**

- Authorization intake is decoupled from the online card region: it runs on
  its own IMS/DB2/MQ technology stack with its own programs (`CBPAUP0C`,
  `COPAUA0C`, `COPAUS0C`) declared as the variant's critical paths
  [retrospec/ledger/units.json:278-281], and its README positions it as an
  independent extension of CardDemo rather than a modification of the core
  [app/app-authorization-ims-db2-mq/README.md:6-8] ● — a failure or rollback
  of the variant does not disturb the VSAM posting/interest cycle, whose data
  sets are entirely distinct [app/jcl/POSTTRAN.jcl:28-42].

**Negative**

- Duplicated module surface in a second app folder that the excavated
  `authorization-processing` unit never analyzed for behavior: the unit's
  file list is 40 files spanning `bms/`, `cbl/`, `cpy/`, `ddr/`, `ims/`,
  `jcl/` [retrospec/ledger/units.json:236-277], none of them among the three
  excavated in-scope units
  (`authentication-and-session`, `interest-calculation`,
  `transaction-posting`) — so the authorization capture path (its README
  claims fraud-detection logic [app/app-authorization-ims-db2-mq/README.md:6])
  has no excavated analysis to anchor against; the only evidence recorded for
  it is the ledger file list and this README head, not a read of its COBOL
  [retrospec/ledger/units.json:278-281] ●.
- The variant's own data plane duplicates the seed-data burden: it ships its
  own IMS data as an EBCDIC `.dat` file
  [retrospec/ledger/units.json:260], adding a third location
  (app folder vs `app/data/ASCII` vs `app/data/EBCDIC`) where reference
  records live, with no sync mechanism visible in the corpus
  [retrospec/ledger/units.json:455-534] ●.
