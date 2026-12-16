# CardDemo — AS-IS architecture

Confidence glyphs per `references/confidence.md`: `●` confirmed, `◐` inferred, `○` gap.

## 1. Overview

CardDemo is a bank card system whose excavated surface consists of three
interlocking pieces, all in COBOL. The online front is a CICS sign-on
program `COSGN00C`: it validates an 8-byte user ID and 8-byte password by a
keyed `CICS READ` of the `USRSEC` CICS file, branches on a single
`A`/else user-type byte, and `XCTL`s the matching menu program carrying a
shared 5-field commarea (`CDEMO-USER-ID`, `CDEMO-USER-TYPE`,
`CDEMO-FROM-PROGRAM`, `CDEMO-FROM-TRANID`, `CDEMO-PGM-CONTEXT`) that is the
only session context the unit produces [app/cbl/COSGN00C.cbl:228-239],
[app/cpy/COCOM01Y.cpy:19-44]. Credentials are write-once: seeded in
plaintext from in-stream JCL into a KSDS keyed on the user ID by `DUSRSECJ`,
and never read again for update [app/jcl/DUSRSECJ.jcl:23-88].

The batch heart is interest accrual. `CBACT04C` walks the
transaction-category balance file `TCATBALF` sequentially, looks up an
annual rate per (account group, type, category) in the `DISCGRP` KSDS with a
`DEFAULT` group fallback, computes `(balance * rate) / 1200` per line with
no `ROUNDED`, and for non-zero lines writes a type-`01`/cat-`05`
"interest" transaction to `SYSTRAN` while accumulating the total into the
account record's current balance and zeroing the cycle credit/debit
counters [app/cbl/CBACT04C.cbl:180-356], [app/cbl/CBACT04C.cbl:462-515].
The fee half of the same run is an unimplemented stub
[app/cbl/CBACT04C.cbl:518-520].

Daily transactions are validated and posted by the batch program
`CBTRN02C`, which reads `DALYTRAN.PS` sequentially, checks card→account
resolution, credit limit and expiry, then posts in a fixed non-atomic
order — TCATBAL create-or-add, account `ACCT-CURR-BAL` plus
sign-split cycle accumulators, transaction-master WRITE — routing failures
to a 5-generation SCRATCH rejects GDG with an 80-byte reason trailer, and
returning code 4 on any reject [app/cbl/CBTRN02C.cbl:202-234],
[app/cbl/CBTRN02C.cbl:424-579], [app/jcl/DALYREJS.jcl:21-29]. The sign
convention of the whole money path is: positive amount = credit, negative
= debit [app/cbl/CBTRN02C.cbl:548-552]. A second program, `CBTRN01C`,
claims the same "post the records from daily transaction file" function in
its header but opens all six files `INPUT` and writes nothing
[app/cbl/CBTRN01C.cbl:5,254,273,291,309,327,345]. The transaction master
built by this pipeline (`TRANSACT` KSDS, primary key on the 16-byte
`TRAN-ID`, non-unique AIX on `TRAN-PROC-TS`) is fed system-generated
interest lines back in through a SORT + REPRO combine
[app/jcl/TRANFILE.jcl:46-112], [app/jcl/COMBTRAN.jcl:19-49].

## 2. Module map

Purposes verbatim from `retrospec/ledger/units.json`. `excavated` = full
analysis on disk.

| Unit | Purpose (units.json) | Status |
|---|---|---|
| authentication-and-session | Sign-on, credential check and the shared CICS session/commarea context. | ● |
| user-administration | Create, update, delete and list security users; admin menu. | ○ |
| menu-navigation | Main menu and dispatch to the transaction programs. | ○ |
| card-management | Card list, detail view and update against the card master and cross-reference. | ○ |
| account-management | Account master inquiry and update, and the batch readers over it. | ○ |
| interest-calculation | Monthly interest accrual by account group and the disclosure-group rate lookup. | ● |
| transaction-posting | Daily transaction validation and posting to accounts and the transaction master. | ● |
| transaction-inquiry | Transaction list, add and view screens. | ○ |
| bill-payment | Online bill payment against the account balance. | ○ |
| customer-data-management | Customer master access, and the export/import of the card corpus. | ○ |
| transaction-type-reference | Transaction type and category reference data, held in DB2. | ○ |
| authorization-processing | Pending-authorization capture, enquiry and purge over IMS/DB2 with MQ. | ○ |
| statements | Customer statement generation in text and HTML. | ○ |
| reporting | Transaction reports and category-balance printing. | ○ |
| batch-orchestration | Job scheduling, the CICS resource definitions and the utility steps. | ○ |

## 3. Technology

| Technology | Evidence | Status |
|---|---|---|
| COBOL + CICS | `EXEC CICS READ/XCTL/SEND/RETURN` in the sign-on program [app/cbl/COSGN00C.cbl:95-115, 211-239]; BMS map `COSGN00` `SIZE=(24,80)` [app/bms/COSGN00.bms:19-28]; CICS files `TRANSACT`/`CXACAIX` closed/reopened via `CEMT SET FIL` around the master rebuild [app/jcl/TRANFILE.jcl:22-28]; CSD `CARDDEMO.CSD` present in the batch-orchestration unit (not excavated) ○ | ● |
| JCL + CA-7 / Control-M scheduler | Job streams in every unit's file list (e.g. [app/jcl/POSTTRAN.jcl:23-42], [app/jcl/INTCALC.jcl:22]); scheduler definitions `CardDemo.ca7` and `CardDemo.controlm` declared in batch-orchestration (not excavated) ○ | ● (JCL) ◐ (schedulers present, binding not read) |
| VSAM KSDS | IDCAMS `DEFINE CLUSTER ... KSDS` keyed 8-byte user ID `RECORDSIZE(80,80)` [app/jcl/DUSRSECJ.jcl:58-73]; master `KEYS(16 0) RECORDSIZE(350 350)` + AIX `KEYS(26 304) NONUNIQUEKEY` [app/jcl/TRANFILE.jcl:46-112]; `DISCGRP` KSDS `KEYS(16 0)` [app/jcl/DISCGRP.jcl:33-61] | ● |
| DB2 | `DB2-FORMAT-TS` timestamps assembled into transaction fields [app/cbl/CBTRN02C.cbl:692-705], [app/cbl/CBACT04C.cbl:613-624]; DB2 control/DDD/DCL files `DB2LTCAT.ctl`, `DCLTRTYP.dcl`, `MNTTRDB2.jcl` declared in the unexcavated transaction-type-reference and authorization-processing units ○ [retrospec/ledger/units.json:217-221, 255-260] | ◐ |
| IMS | `ims/*.dbd` DBDs, `IMSFUNCS.cpy`, PL1-ish PCB copybooks declared in the unexcavated authorization-processing unit ○ [retrospec/ledger/units.json:255-271] | ○ |
| MQ | name-only: unit purpose "over IMS/DB2 with MQ" and folder `app-authorization-ims-db2-mq` [retrospec/ledger/units.json:235]; no MQ code read | ○ |

## 4. Technology debt

- **DD-01** — `CBTRN01C` carries the header "Post the records from daily
  transaction file" but opens all six files `INPUT`-only and performs no
  WRITE, REWRITE, validation or arithmetic; it is also invoked by no JCL in
  the packet, so a dead/mislabelled module sits beside the real posting
  program. [retrospec/units/transaction-posting/analysis.md:12],
  [app/cbl/CBTRN01C.cbl:5,254-345], [app/cbl/CBTRN01C.cbl:180-184] ● —
  unit: transaction-posting.
- **DD-02** — ten sign-on credentials (5 admins, 5 users) are hardcoded
  in-stream in a checked-in job stream, all with the same plaintext
  password `PASSWORD`, no hash or transform; the KSDS is then read-only
  forever. [retrospec/units/authentication-and-session/analysis.md:261],
  [app/jcl/DUSRSECJ.jcl:35-44], [app/cbl/COSGN00C.cbl:223] ● — unit:
  authentication-and-session.
- **DD-03** — parallel application folders duplicate the base code tree:
  the base `app/` and `app/app-transaction-type-db2/` each carry a
  `REPROCT.ctl`, and the whole authorization surface lives in
  `app/app-authorization-ims-db2-mq/` while residue copybooks
  (`CSDB2RPY.cpy`, `CSDB2RWY.cpy`) are unassigned duplicates of the base —
  two divergent copies of the same functions to maintain.
  [retrospec/ledger/units.json:303,311,356-358] ◐ — units:
  transaction-type-reference, authorization-processing, reporting.
- **DD-04** — every seed corpus is stored twice, once ASCII
  (`app/data/ASCII/*.txt`) and once EBCDIC
  (`app/data/EBCDIC/AWS.M2.CARDDEMO.*.PS`); REPRO loads load verbatim from
  the ASCII copies [app/jcl/DISCGRP.jcl:54-61], and the ASCII seed itself
  carries a non-digit `{` inside every `DIS-INT-RATE` field, so the two
  copies are not even numerically consistent with the code's assumption.
  [retrospec/ledger/units.json:456-534], [app/data/ASCII/discgrp.txt:1-51]
  ● (duplication, contaminated seed) — unit: interest-calculation.
- **DD-05** — the transaction-ID suffix `WS-TRANID-SUFFIX` is an unsigned
  `9(06)` incremented with no overflow guard and never reset; after
  999999 interest transactions it wraps to 000000 and `TRAN-ID`
  (`PARM-DATE + suffix`, 16 bytes, the master's primary key) collides with
  earlier IDs. [retrospec/units/interest-calculation/analysis.md:162],
  [app/cbl/CBACT04C.cbl:173,474,476-480] ● — unit: interest-calculation.
- **DD-06** — the batch posting path enforces no identity, role or
  source-authenticity: validation is exactly the four data checks ending in
  `* ADD MORE VALIDATIONS HERE`, `DALYTRAN-SOURCE` is never tested, and
  COMBTRAN bulk-loads records into POSTED state bypassing all of them; any
  batch operator can post any record.
  [retrospec/units/transaction-posting/knowledge-fragments.md:124-133],
  [app/cbl/CBTRN02C.cbl:370-378,425-436], [app/jcl/COMBTRAN.jcl:19-49] ● —
  units: transaction-posting, batch-orchestration.
