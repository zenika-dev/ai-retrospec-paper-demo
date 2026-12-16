# ADR-0001 — VSAM KSDS files as the system of record, not a relational database

- **Status:** `retro-documented`
- **Deciders / date:** `○` no decision record, design note or dated rationale exists in the repository.
- **Coverage:** reconstructed from 3 of 15 units — see `0000-adr-index.md`.

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

## Context

`●` Every business entity the excavated units read or write is a record in a
VSAM key-sequenced data set, defined by an IDCAMS `DEFINE CLUSTER` in JCL. The
transaction master is `KEYS(16 0) RECORDSIZE(350 350) INDEXED`
[app/jcl/TRANFILE.jcl:44-62]; the rate table is `KEYS(16 0) RECORDSIZE(50 50)`
[app/jcl/DISCGRP.jcl:36-49]; the security file is `KEYS(8,0) RECORDSIZE(80,80)
REUSE INDEXED` [app/jcl/DUSRSECJ.jcl:64-73].

`●` Where a second access path is needed, it is an IDCAMS alternate index rather
than a secondary index in a catalogue: the transaction master's
`TRAN-PROC-TS` path is `DEFINE ALTERNATEINDEX … KEYS(26 304) NONUNIQUEKEY
UPGRADE` [app/jcl/TRANIDX.jcl:25-34], and the account link on the
cross-reference is a COBOL `ALTERNATE RECORD KEY` declared in the program itself
[app/cbl/CBACT04C.cbl:37-38].

`◐` The estate is not uniformly VSAM: transaction-type reference data also
exists as DB2 tables [app/app-transaction-type-db2/ddl/TRNTYPE.ddl:1-3], and
authorization processing carries DB2, IMS DL/I and MQ
[app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-28],
[app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41],
[app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262]. Those units are not
excavated; what follows is about the VSAM core.

## Decision as observed

**Persist every core entity in a VSAM KSDS, key it on a single application
field, and let application code — not the store — enforce every relationship,
every type and every invariant.**

`●` The consequence is visible in the read path: the poster resolves a card to
an account by `READ`ing the cross-reference and *rejecting* with reason `0100`
when the read fails [app/cbl/CBTRN02C.cbl:380-392] — an application check, in
COBOL, where a foreign key would be a declaration.

## Consequences as observed

### What it buys

1. `●` Direct keyed access with no intermediate layer: one `READ` by
   `DIS-GROUP-KEY` gets the rate [app/cbl/CBACT04C.cbl:416]; one sequential
   `START`/`READ NEXT` over `TCATBALF` drives the whole interest run
   [app/cbl/CBACT04C.cbl:236].
2. `●` Batch and online share the same physical cluster with `DISP=SHR` and no
   gateway, driver or connection pool [app/jcl/POSTTRAN.jcl:28-42].

### What it costs — observed, not predicted

1. `●` **No referential integrity anywhere.** `TRAN-TYPE-CD` and `TRAN-CAT-CD`
   are stamped on every transaction by both writers
   [app/cbl/CBTRN02C.cbl:426-427], [app/cbl/CBACT04C.cbl:482-483] and validated
   against nothing: neither program reads a type or category table
   [app/cbl/CBTRN02C.cbl:29-61], [app/cbl/CBACT04C.cbl:28-56]. The one place in
   the estate where integrity *is* declared is the DB2 twin, with a real
   `FOREIGN KEY … ON DELETE RESTRICT`
   [app/app-transaction-type-db2/ddl/TRNTYCAT.ddl:6-7] — and `○` which of the
   two stores is authoritative is stated nowhere.
2. `●` **No recovery model.** All eight CICS file definitions are
   `RECOVERY(NONE) FWDRECOVLOG(NO) JOURNAL(NO)` [app/csd/CARDDEMO.CSD:7-9] —
   debt item **D-16**. `◐` (declaration read, the owning units are not
   excavated.)
3. `●` **No schema language, therefore no schema.** Because the cluster carries
   only a key length and a record length [app/jcl/TRANFILE.jcl:53-54], the
   record layout has to live somewhere else — which is ADR-0005 and every debt
   item it drags with it (**D-26** … **D-29**).
4. `●` **No temporal columns, so no history.** The rate table has no effective
   date, expiry or version field at all [app/cpy/CVTRA02Y.cpy:4-10] — debt item
   **D-24**; see ADR-0007.
5. `◐` **Four persistence technologies in one estate**, each with its own schema
   language and its own recovery model — debt item **D-33**
   [app/app-transaction-type-db2/ddl/TRNTYPE.ddl:1-3],
   [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41].
6. `●` **Inconsistent physical naming** follows from every cluster being defined
   by hand in its own JCL member: `.DAT`/`.IDX` here
   [app/jcl/DUSRSECJ.jcl:72-73], `.DATA`/`.INDEX` there
   [app/jcl/TRANFILE.jcl:59-62] — debt item **D-30**.

## Alternatives

`○` None are recorded. No comment, README or commit message in the repository
weighs VSAM against DB2 for the core entities, although both technologies are
present in the same estate [app/app-transaction-type-db2/ddl/TRNTYPE.ddl:1-3].

## Related

`retrospec/system/architecture.md` §2.3, §3 (D-16, D-24, D-30, D-33);
`retrospec/system/erd.md` §4; ADR-0005, ADR-0006, ADR-0007.
