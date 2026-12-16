# Architecture — CardDemo legacy system (Lens 3, interpret)

Scope: whole `app/**` corpus, seen from the architecture lens. Three units carry
excavated analyses (`retrospec/units/interest-calculation/`,
`retrospec/units/transaction-posting/`,
`retrospec/units/authentication-and-session/`); statements about other units
are anchored to their sources directly and marked `◐` where they rest on graph
or ledger evidence rather than a full read. Corpus size is script-computed:
240 files, 57 116 lines (`retrospec/ledger/inventory.json`).

---

## 1. System overview

CardDemo is an IBM mainframe credit-card demo application: a pseudo-conversational
CICS online region backed by VSAM master files, a nightly z/OS batch pipeline over
the same files, and three bolt-on "extension" trees that each introduce an
additional middleware technology (DB2, IMS, MQ).

- ● **Online.** Operators sign on through transaction `CC00` (program `COSGN00C`),
  which validates User ID / Password against the `USRSEC` VSAM file and hands a
  160-byte commarea session context to the admin menu (`COADM01C`) or the user
  menu (`COMEN01C`) via `XCTL` [app/cbl/COSGN00C.cbl:230-239]. Menu programs
  dispatch to per-screen transaction programs for cards, accounts, transactions,
  bill payment, user administration and reports ◐ (unit purposes,
  `retrospec/ledger/units.json`; CICS transactions `CAUP`, `CAVW`, `CCUP`, `CCDL`,
  `CCLI`, `CT00`-`CT02`, `CB00`, `CR00`, `CU00`-`CU03`, `CA00` defined in
  [app/csd/CARDDEMO.CSD:306-480]).
- ● **Batch.** A daily pipeline posts card transactions to the account master,
  transaction master and category-balance file [app/cbl/CBTRN02C.cbl:424-578],
  accrues monthly interest into new `SYSTRAN` generations [app/cbl/CBACT04C.cbl:188-222],
  and sort-merges backup + system transactions back into the transaction master
  [app/jcl/COMBTRAN.jcl:22-48]. Reference-data provisioning (VSAM cluster
  delete/define/reload) is done with IDCAMS jobs [app/jcl/TRANFILE.jcl:22-122],
  [app/jcl/DISCGRP.jcl:22-61].
- ● **Extensions.** An authorization-processing subsystem receives authorization
  requests over MQ, stores authorization history in an IMS HIDAM database and
  writes fraud flags to a DB2 table [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:400],
  [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:21-23],
  [app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:222-223]; a
  transaction-type reference subsystem holds type/category codes in DB2
  [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1544-1545]; an MQ extraction
  pair exposes account/date inquiries over queues
  [app/app-vsam-mq/cbl/COACCT01.cbl:182].
- ● **Substrate.** Batch windows are choreographed against the CICS region by
  SDSF console commands (`CEMT SET FIL(...) CLO/OPE`) [app/jcl/CLOSEFIL.jcl:22-30],
  [app/jcl/OPENFIL.jcl:22-30], scheduled in two parallel scheduler formats
  (CA-7 and Control-M) [app/scheduler/CardDemo.ca7:1], [app/scheduler/CardDemo.controlm:3-20].

The system's defining architectural trait is that **one set of VSAM master files
is shared, read-modify-write, between the online region and batch jobs**, with no
locking discipline beyond "close the files in CICS first" (see debt D-16, D-17).

---

## 2. Module map

The ledger's decomposition (`retrospec/ledger/units.json`, granularity `domain`)
contains 15 units; its `depends_on` arrays are **empty for every unit** — no
dependency edges were recorded by the survey. The relationships below are
reconstructed from shared datasets, shared copybooks (graph god-nodes) and
control flow read in the excavated units, and are marked accordingly.

### 2.1 The 15 units

| Unit | Purpose (from `units.json`) | Key programs | Storage touched |
|---|---|---|---|
| authentication-and-session ● | Sign-on, credential check, shared CICS commarea | `COSGN00C` [app/cbl/COSGN00C.cbl:22-23] | `USRSEC` KSDS [app/cbl/COSGN00C.cbl:211-219] |
| user-administration ◐ | CRUD + list security users, admin menu | `COADM01C`, `COUSR00C`-`COUSR03C` | `USRSEC` [app/csd/CARDDEMO.CSD:88] |
| menu-navigation ◐ | Main menu, dispatch to transaction programs | `COMEN01C` [app/cbl/COMEN01C.cbl:23] | commarea only ◐ |
| card-management ◐ | Card list/detail/update on card master + xref | `COCRDLIC`, `COCRDUPC` | `CARDDAT`, `CCXREF` [app/csd/CARDDEMO.CSD:25-48] |
| account-management ◐ | Account master inquiry/update, batch readers | `COACTUPC`, `COACTVWC`, `CBACT01C`-`03C` | `ACCTDAT` [app/csd/CARDDEMO.CSD:1] |
| interest-calculation ● | Monthly interest accrual + rate lookup | `CBACT04C` [app/cbl/CBACT04C.cbl:23] | `TCATBALF`, `DISCGRP`, `ACCTDATA`, `CARDXREF`, `SYSTRAN(+1)` [app/jcl/INTCALC.jcl:27-41] |
| transaction-posting ● | Daily transaction validation and posting | `CBTRN02C` [app/cbl/CBTRN02C.cbl:22-23] (`CBTRN01C` dead ◐) | `DALYTRAN`, `TRANSACT`, `ACCTDATA`, `TCATBALF`, `DALYREJS(+1)` [app/jcl/POSTTRAN.jcl:28-42] |
| transaction-inquiry ◐ | Transaction list/add/view screens | `COTRN00C`-`COTRN02C` | `TRANSACT` [app/csd/CARDDEMO.CSD:76] |
| bill-payment ◐ | Online bill payment against account balance | `COBIL00C` | `ACCTDAT` ◐ |
| customer-data-management ◐ | Customer master access; corpus export/import | `CBCUS01C`, `CBEXPORT`, `CBIMPORT` | `CUSTDAT` [app/csd/CARDDEMO.CSD:50] |
| transaction-type-reference ◐ | Transaction type/category reference data in DB2 | `COTRTLIC`, `COTRTUPC` | DB2 `CARDDEMO.TRANSACTION_TYPE` [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1544-1545] + VSAM twin [app/jcl/TRANTYPE.jcl:37-44] |
| authorization-processing ◐ | Pending-auth capture, enquiry, purge over IMS/DB2 with MQ | `COPAUA0C`, `COPAUS0C`-`2C`, `CBPAUP0C` | IMS HIDAM [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:21-23], DB2 `AUTHFRDS` [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-3], MQ [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262] |
| statements ◐ | Customer statements in text and HTML | `CBSTM03A`/`B` [app/cbl/CBSTM03A.CBL:2] | `TRXFL` VSAM + `STATEMNT.HTML` ◐ (`retrospec/ledger/communities.json`, community 6) |
| reporting ◐ | Transaction reports, category-balance printing | `CBTRN03C`, `CORPT00C` | `TRANSACT`, `TCATBALF` ◐ (community 5) |
| batch-orchestration ◐ | Job scheduling, CICS resource definitions, utility steps | schedulers, `COBSWAIT`, assemblers | CSDs + scheduler files [app/scheduler/CardDemo.ca7:1] |

Not covered by any unit: the `app-vsam-mq` programs `COACCT01` / `CODATE01`
(transactions `CDRA` / `CDRD` in their own CSD [app/app-vsam-mq/csd/CRDDEMOM.csd:17-28])
sit in `units.json` `unassigned` as "unclassified residue" — two live MQ
transactions outside the 15-unit decomposition ◐ (a finding, not a gap to hide).

### 2.2 Relationship graph

Edges are labelled with the evidence that establishes them. ● = read in an
excavated unit; ◐ = inferred from shared datasets/copybooks or graph structure
(`retrospec/ledger/communities.json`).

```mermaid
graph TD
    subgraph ONLINE["CICS online region - group CARDDEMO"]
        AUTH["authentication-and-session<br/>COSGN00C / CC00"]
        UADM["user-administration<br/>COADM01C + COUSR00-03C"]
        MENU["menu-navigation<br/>COMEN01C / CM00"]
        CRUD["card / account / transaction-inquiry /<br/>bill-payment / reporting screens"]
    end

    subgraph BATCH["z/OS batch over the same masters"]
        POST["transaction-posting<br/>CBTRN02C / POSTTRAN"]
        INTC["interest-calculation<br/>CBACT04C / INTCALC"]
        MERGE["COMBTRAN (SORT + REPRO)"]
        BKUP["TRANBKP (REPROC + delete)"]
        ORCH["batch-orchestration<br/>CLOSEFIL / WAITSTEP / OPENFIL,<br/>CA-7 + Control-M"]
    end

    subgraph EXT["Extension trees (own CSDs)"]
        AUTHZ["authorization-processing<br/>IMS HIDAM + DB2 + MQ"]
        TTRF["transaction-type-reference<br/>DB2"]
        MQX["app-vsam-mq residue<br/>COACCT01 / CODATE01 (MQ)"]
    end

    VSAM[("Shared VSAM masters:<br/>ACCTDATA, TRANSACT+AIX, TCATBALF,<br/>CARDXREF, CARDDAT, CUSTDAT, USRSEC, DISCGRP")]
    SYSTRAN[("SYSTRAN / DALYREJS /<br/>TRANSACT.BKUP / COMBINED<br/>GDG + PS flat files")]

    AUTH -- "XCTL admin" --> UADM
    AUTH -- "XCTL user" --> MENU
    MENU -- "dispatch" --> CRUD
    UADM --> VSAM
    CRUD --> VSAM
    POST -- "read DALYTRAN,<br/>write 3 masters" --> VSAM
    INTC -- "read TCATBALF/DISCGRP,<br/>REWRITE ACCTDATA" --> VSAM
    INTC -- "WRITE SYSTRAN(+1)" --> SYSTRAN
    SYSTRAN -- "SORT by TRAN-ID + REPRO" --> MERGE
    MERGE -- "reload" --> VSAM
    VSAM -- "REPRO to BKUP(+1),<br/>delete cluster" --> BKUP
    ORCH -- "CEMT CLO/OPE around<br/>the nightly window" --> BATCH
    AUTHZ -- "DL/I GU/REPL/ISRT,<br/>SQL UPDATE, MQ GET/PUT" --> VSAM
    TTRF -- "EXEC SQL" --> VSAM
    MQX -- "MQOPEN/MQGET/MQPUT + VSAM" --> VSAM
```

Anchors for the edges: `AUTH → UADM/MENU` ● [app/cbl/COSGN00C.cbl:230-239];
`MENU → CRUD` ◐ (unit purpose "dispatch to the transaction programs",
`retrospec/ledger/units.json`); online CRUD ↔ VSAM ◐ (CICS file definitions
[app/csd/CARDDEMO.CSD:1-98]); `POST` writes the three masters ● [app/cbl/CBTRN02C.cbl:467-578];
`INTC` reads `TCATBALF`/`DISCGRP` and `REWRITE`s `ACCTDATA` ● [app/cbl/CBACT04C.cbl:188-222],
[app/cbl/CBACT04C.cbl:350-356]; `SYSTRAN(+1)` output ● [app/jcl/INTCALC.jcl:37-41];
`MERGE` ● [app/jcl/COMBTRAN.jcl:22-48]; `BKUP` ● [app/jcl/TRANBKP.jcl:23-40];
`ORCH` choreography ● [app/jcl/CLOSEFIL.jcl:22-30], [app/jcl/OPENFIL.jcl:22-30],
scheduler chain ◐ [app/scheduler/CardDemo.controlm:3-20]; `AUTHZ` DL/I ●
[app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:973], SQL ●
[app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:222-223], MQ ●
[app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:400]; `TTRF` SQL ●
[app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1544-1545]; `MQX` ●
[app/app-vsam-mq/cbl/COACCT01.cbl:182].

Cross-unit coupling runs through copybooks, not calls: the shared screen/session
copybooks are the graph's highest fan-in nodes — `COTTL01Y`, `CSDAT01Y`,
`CSMSG01Y` (fan-in 20 each), `COCOM01Y` (fan-in 19), `CSUSR01Y` (fan-in 13)
◐ (`retrospec/ledger/communities.json`, god-nodes). Batch record layouts are
similarly load-bearing: `CVACT01Y` (13), `CVTRA05Y` (11), `CVCUS01Y` (10) ◐.
Every online program is a separate CICS transaction — there is no shared
runtime module; reuse is textual (`COPY`), which is what debt items D-01/D-02
quantify.

---

## 3. Technology inventory

| Technology | Evidence | Confidence |
|---|---|---|
| CICS (transaction server, command level) | Pseudo-conversational sign-on: `EXEC CICS RETURN TRANSID(COMMAREA)` parking the terminal on `CC00` [app/cbl/COSGN00C.cbl:98-102]; `RECEIVE MAP`/`SEND MAP` [app/cbl/COSGN00C.cbl:110-115], [app/cbl/COSGN00C.cbl:151-157]; `EXEC CICS READ DATASET('USRSEC')` [app/cbl/COSGN00C.cbl:211-219]; region resources in group `CARDDEMO`: 8 files, 17 mapsets, 23 programs, 20 transactions [app/csd/CARDDEMO.CSD:1-480] | ● |
| BMS mapsets | 21 `.bms` sources (`retrospec/ledger/inventory.json`); e.g. `COSGN00` full 24×80 map with `TIOAPFX=YES` [app/bms/COSGN00.bms:19-28]; compiled symbols under `app/cpy-bms/` | ● |
| COBOL, IBM Enterprise dialect | CICS command-level COBOL (`EXEC CICS`), intrinsic `FUNCTION CURRENT-DATE` / `UPPER-CASE` [app/cbl/CBACT04C.cbl:614], [app/cbl/COSGN00C.cbl:132-136]; Language Environment abend service `CALL 'CEE3ABD'` [app/cbl/CBTRN02C.cbl:707-711]; SQL-embedded (`EXEC SQL INCLUDE SQLCA` [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:282-284]) and DL/I-embedded (`EXEC DLI GU USING PCB` [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:973]) COBOL in the extension trees | ● |
| VSAM KSDS (+ AIX, PATH, GDG, PS) | Master clusters defined `INDEXED` with explicit keys, e.g. `KEYS(16 0) RECORDSIZE(350 350) SHAREOPTIONS(2 3)` [app/jcl/TRANFILE.jcl:46-62]; alternate index `KEYS(26 304) NONUNIQUEKEY UPGRADE` + `DEFINE PATH` + `BLDINDEX` [app/jcl/TRANFILE.jcl:79-112]; GDGs with `LIMIT(5)` [app/jcl/DALYREJS.jcl:21-28]; ESDS/RRDS experiments [app/jcl/ESDSRRDS.jcl:1]; catalog listing [app/catlg/LISTCAT.txt:1] | ● |
| DB2 (for z/OS) | `CREATE TABLE CARDDEMO.AUTHFRDS` [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-3]; DCLGEN output [app/app-authorization-ims-db2-mq/dcl/AUTHFRDS.dcl:2]; `UPDATE CARDDEMO.TRANSACTION_TYPE` [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1544-1545]; `DB2TRAN` CSD entries [app/app-transaction-type-db2/csd/CRDDEMOD.csd:52-57]; seed `INSERT INTO CARDDEMO.TRANSACTION_TYPE ... FROM SYSIBM.SYSDUMMY1` [app/app-transaction-type-db2/ctl/DB2LTTYP.ctl:14-22] | ● |
| IMS DB (HIDAM) + DL/I | `DBD NAME=DBPAUTP0,ACCESS=(HIDAM,VSAM)` [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:21-23]; PSBs [app/app-authorization-ims-db2-mq/ims/PSBPAUTB.psb:1]; online DL/I `GU`/`GNP`/`REPL`/`ISRT` [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:461-493], [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:825-830]; BMP purge `GN`/`DLET` with `PROCEDURE DIVISION USING IO-PCB-MASK PGM-PCB-MASK` [app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:132-133], [app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:310-335]; batch driver `DFSRRC00` referenced from unload JCL ◐ (`retrospec/ledger/communities.json`, external god-node) | ● / ◐ |
| IBM MQ | Call-level API from CICS COBOL: `MQOPEN`/`MQGET`/`MQPUT1`/`MQCLOSE` in the authorization listener [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262], [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:400], [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:758], [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:956]; `MQOPEN`/`MQGET`/`MQPUT`/`MQCLOSE` in the extraction pair [app/app-vsam-mq/cbl/COACCT01.cbl:182], [app/app-vsam-mq/cbl/COACCT01.cbl:352], [app/app-vsam-mq/cbl/COACCT01.cbl:479], [app/app-vsam-mq/cbl/COACCT01.cbl:557]; README-documented queues `CARDDEMO.REQUEST.QUEUE` / `CARDDEMO.RESPONSE.QUEUE` [app/app-vsam-mq/README.md:53-55] | ● |
| JCL (z/OS) | 46 job files (`retrospec/ledger/inventory.json`); utilities: IDCAMS (`DELETE`/`DEFINE CLUSTER`/`REPRO`/`BLDINDEX` [app/jcl/TRANFILE.jcl:32-112]), IEBGENER seed generation [app/jcl/DUSRSECJ.jcl:32-52], IEFBR14 deletes [app/jcl/DUSRSECJ.jcl:23-26], DFSORT with `SYMNAMES` field `TRAN-ID,1,16,CH` [app/jcl/COMBTRAN.jcl:27-31], SDSF console [app/jcl/CLOSEFIL.jcl:22-30], internal reader `SYSOUT=(A,INTRDR)` [app/jcl/INTRDRJ1.JCL:14-18], cataloged procs [app/proc/REPROC.prc:1] | ● |
| Assembler + macros | `COBDATFT CSECT ... STM R14,R12,12(R13)` [app/asm/COBDATFT.asm:21-24]; `MVSWAIT START 0` [app/asm/MVSWAIT.asm:17]; wait driver called as `CALL 'MVSWAIT'` from COBOL [app/cbl/COBSWAIT.cbl:37-38]; macros in `app/maclib/` | ● |
| Schedulers: CA-7 + Control-M | CA-7 input [app/scheduler/CardDemo.ca7:1]; Control-M `DEFTABLE` XML chaining `CLOSEFIL → TRANBKP → WAITSTEP → OPENFIL` in folder `DAILY-TransactionBackup` [app/scheduler/CardDemo.controlm:3-20] | ● |

Environment markers: dataset high-level qualifier `AWS.M2.CARDDEMO.*` and volume
`AWSHJ1` ● [app/jcl/TRANFILE.jcl:46-52]; CICS region named `CICSAWSA` ●
[app/jcl/CLOSEFIL.jcl:25]; LE/COBOL runtime ● [app/cbl/CBTRN02C.cbl:707-711].

---

## 4. Technology debt table

First-class output. Every item carries an anchor and a one-line observed
consequence. ADRs in `retrospec/adrs/` reference these IDs.

| ID | Category | Debt item (anchored) | Consequence |
|---|---|---|---|
| D-01 | Copybook duplication | `Z-GET-DB2-FORMAT-TIMESTAMP` hand-copied per program with identical working-storage layout: ● [app/cbl/CBACT04C.cbl:613-626], [app/cbl/CBTRN02C.cbl:692-705] | A timestamp-format change must be replicated by hand in every copy; the copies already disagree with their own header comment [app/cbl/CBACT04C.cbl:140] |
| D-02 | Copybook duplication | File-status display paragraph re-implemented in ≥8 batch programs (`9910-DISPLAY-IO-STATUS` / `Z-DISPLAY-IO-STATUS`): ● [app/cbl/CBACT01C.cbl:413], [app/cbl/CBACT02C.cbl:161], [app/cbl/CBACT03C.cbl:161], [app/cbl/CBACT04C.cbl:635], [app/cbl/CBTRN01C.cbl:476], [app/cbl/CBTRN02C.cbl:714], [app/cbl/CBTRN03C.cbl:633], [app/cbl/CBCUS01C.cbl:161] | The copies drift: known copy-paste slips report the wrong file/status in close-error paths [app/cbl/CBTRN01C.cbl:361-377], [app/cbl/CBTRN02C.cbl:648-651] |
| D-03 | Copybook duplication | Twin 350-byte record layouts re-declared with different prefixes: `TRAN-RECORD` [app/cpy/CVTRA05Y.cpy:2-18] vs `DALYTRAN-RECORD` [app/cpy/CVTRA06Y.cpy:2-18]; parallel menu-option copybooks [app/cpy/COADM02Y.cpy:19], [app/cpy/COMEN02Y.cpy:1] | Adding a field means editing twins in lockstep; a missed edit silently misaligns one side of the pipe |
| D-04 | Copybook duplication | Same field name `FD-ACCT-DATA` declared twice with different lengths/meanings in one program (`X(289)` vs `X(334)`) ● [app/cbl/CBACT04C.cbl:84-92] | Legal-by-qualification reuse is a silent-corruption trap for maintainers |
| D-05 | Swallowed errors | Account-master `REWRITE INVALID KEY` sets reject reason 109 that nothing consumes — no display, no reject, no abend ● [app/cbl/CBTRN02C.cbl:554-559], reset at [app/cbl/CBTRN02C.cbl:208] | A failed account update leaves category balance and transaction master updated: money state diverges silently |
| D-06 | Swallowed errors | `RECEIVE MAP` captures `RESP`/`RESP2` but never tests them; `MAPFAIL` surfaces as "Please enter User ID ..." ● [app/cbl/COSGN00C.cbl:110-130] | Real I/O errors are indistinguishable from blank input; diagnostics mislead operators |
| D-07 | Swallowed errors | Interest batch echoes every balance record (account ids + balances) to `SYSOUT` and keeps a counter that is never read ● [app/cbl/CBACT04C.cbl:192-193] | Job logs carry customer data as noise; real diagnostics drown |
| D-08 | Hardcoded limits | GDG `LIMIT(5)` for rejects ● [app/jcl/DALYREJS.jcl:26]; `SPACE=(CYL,(1,1),RLSE)` outputs ● [app/jcl/POSTTRAN.jcl:37], [app/jcl/COMBTRAN.jcl:36]; `CYLINDERS(1 5)` masters ● [app/jcl/TRANFILE.jcl:50], [app/jcl/DISCGRP.jcl:37] | Any overflow fails the allocating job at runtime; limits are per-job literals, not capacity plans |
| D-09 | Hardcoded literals | MQ reply queue name hardcoded in program text (`'CARD.DEMO.REPLY.ACCT'`) ● [app/app-vsam-mq/cbl/COACCT01.cbl:198], while the README documents `CARDDEMO.RESPONSE.QUEUE` ● [app/app-vsam-mq/README.md:53-55] | Queue rename requires recompilation; program literal and documented topology already disagree ◐ |
| D-10 | Hardcoded limits | Interest transaction id = run parameter ++ 6-digit run-local counter, no `ON SIZE ERROR`, no cross-run uniqueness ● [app/cbl/CBACT04C.cbl:473-480], [app/jcl/INTCALC.jcl:22] | Counter wraps silently past 999 999; two runs with the same `PARM` produce colliding ids that later abend posting (`WRITE` status `'22'`) [app/cbl/CBTRN02C.cbl:562-578] |
| D-11 | Parser-coverage gap | Assembler, IMS DBD, IMS PSB and XML sources have no AST and no symbols (per `retrospec/ledger/substrate/parser-coverage.md`, "Degraded languages"); e.g. [app/asm/COBDATFT.asm:21-24], [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:21-23], [app/app-authorization-ims-db2-mq/ims/PSBPAUTB.psb:1], [app/scheduler/CardDemo.controlm:1] | The IMS database structure, the wait assembler and the Control-M schedule are invisible to every graph query; they must be re-read by hand each phase |
| D-12 | Parser-coverage gap | 17 files in otherwise-covered languages produce zero symbols (per `retrospec/ledger/substrate/parser-coverage.md`, "Files with no symbols"), incl. [app/cpy/CSSETATY.cpy:1], [app/cpy/CSSTRPFY.cpy:1], [app/app-transaction-type-db2/ctl/DB2LTCAT.ctl:1] | These copybooks/controls silently drop out of symbol-level reasoning; nothing flags them at a glance |
| D-13 | Storage sprawl | The same transaction-type reference data provisioned twice: VSAM KSDS `AWS.M2.CARDDEMO.TRANTYPE.VSAM.KSDS` (`KEYS(2 0) RECORDSIZE(60 60)`) ● [app/jcl/TRANTYPE.jcl:37-44] and DB2 `CARDDEMO.TRANSACTION_TYPE` seeded separately ● [app/app-transaction-type-db2/ctl/DB2LTTYP.ctl:14-22] (same pattern for category: [app/jcl/TRANCATG.jcl:1], [app/app-transaction-type-db2/ctl/DB2LTCAT.ctl:1]) | Two sources of truth for type/category codes with no synchronization job; drift between batch meaning and DB2-maintained codes is undetectable |
| D-14 | Storage sprawl | One system, four persistent stores + one transport: VSAM masters [app/jcl/TRANFILE.jcl:46-62], DB2 [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-3], IMS HIDAM [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:21-23], GDG/PS flat files [app/jcl/INTCALC.jcl:37-41], MQ [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:400] | Five access idioms to operate and license; the authorization unit alone spans DL/I, SQL, MQ and VSAM [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:973], [app/app-authorization-ims-db2-mq/cbl/COPAUS2C.cbl:222-223], and claims "two-phase commit transactions across IMS DB and DB2" [app/app-authorization-ims-db2-mq/README.md:44] |
| D-15 | Storage sprawl | Transaction lifecycle spread over four dataset shapes: `TRANSACT` KSDS (+AIX) [app/jcl/TRANFILE.jcl:46-92], `SYSTRAN` GDG [app/jcl/INTCALC.jcl:37-41], `TRANSACT.COMBINED` GDG [app/jcl/COMBTRAN.jcl:32-37], `TRANSACT.BKUP` GDG [app/jcl/TRANBKP.jcl:33] | Reconstructing "current truth" for one account requires reconciling a keyed master with three GDG streams; recovery ordering is tribal knowledge |
| D-16 | Scheduler duplication | The same nightly flow maintained in two scheduler formats: CA-7 [app/scheduler/CardDemo.ca7:1] and Control-M XML [app/scheduler/CardDemo.controlm:3-20] | Every schedule change is made twice in incompatible formats; nothing cross-checks the two |
| D-17 | Batch/online sharing | Batch jobs `REWRITE` the shared masters under `DISP=SHR` while the CICS region holds the same files open: ● [app/jcl/POSTTRAN.jcl:39-42], [app/cbl/CBTRN02C.cbl:545-554] vs [app/jcl/TRANFILE.jcl:116-122]; same for `INTCALC` [app/jcl/INTCALC.jcl:33-34], [app/cbl/CBACT04C.cbl:350-356] | Long read-to-rewrite windows invite lost updates from the online region; open question Q-007 in `retrospec/questions.md` |
| D-18 | CICS choreography in JCL | Online files closed/reopened via SDSF console text `/F CICSAWSA,'CEMT SET FIL(...) CLO/OPE'` inside jobs: ● [app/jcl/CLOSEFIL.jcl:22-30], [app/jcl/OPENFIL.jcl:22-30], [app/jcl/TRANFILE.jcl:22-28] | The outage window is encoded as console text bound to region name `CICSAWSA`; untestable, fails silently on rename |
| D-19 | Nightly window design | Fixed busy-wait between backup and reopen: `WAITSTEP EXEC PGM=COBSWAIT` `PARM 00003600` (36 s) ● [app/jcl/WAITSTEP.jcl:22-26], [app/cbl/COBSWAIT.cbl:37-38], assembler [app/asm/MVSWAIT.asm:17], chained nightly ● [app/scheduler/CardDemo.controlm:3-20] | The sleep is a guess: too short races the backup, too long extends the outage; the whole nightly flow is offline by design |
| D-20 | Security debt | Cleartext shared passwords seeded in JCL and compared by string equality ● [app/jcl/DUSRSECJ.jcl:35-44], [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:222-223]; both credential halves case-folded ● [app/cbl/COSGN00C.cbl:132-136] | Anyone with `USRSEC` read access has every credential; case folding shrinks the keyspace; no hash, lockout or delay exists [app/cbl/COSGN00C.cbl:241-246] |
| D-21 | Dead code | `CBTRN01C` ("Post the records...") contains no `WRITE`/`REWRITE` and has no invoker anywhere in the corpus — `POSTTRAN.jcl` runs `CBTRN02C` ● [app/cbl/CBTRN01C.cbl:5], [app/jcl/POSTTRAN.jcl:23] | 494 lines of near-duplicate code that a maintainer can "fix" in the wrong twin (the two programs already drifted: EOF-tail bug only in `CBTRN01C` [app/cbl/CBTRN01C.cbl:164-186]) |

Related latent defects observed during excavation (kept in the unit analyses,
listed here for cross-reference, not re-linted): the interest batch's final
account is never posted (unreachable EOF flush) ● [app/cbl/CBACT04C.cbl:188-222];
the fee step is a performed stub ● [app/cbl/CBACT04C.cbl:518-520]; validation is
explicitly extensible (`* ADD MORE VALIDATIONS HERE`) ● [app/cbl/CBTRN02C.cbl:377];
posting is non-atomic across three masters (no rollback/checkpoint) ● [app/cbl/CBTRN02C.cbl:440-442].
