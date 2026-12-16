# Architecture — CardDemo System

Lens 3 (Architecture) interpretation of the CardDemo system, focused on the
three in-scope units: `authentication-and-session`, `interest-calculation`,
and `transaction-posting`. The broader system has 15 domain units (see
`retrospec/ledger/units.json`); this document anchors detail only on the
in-scope three and references the rest at the context level.

## Overview

CardDemo is a mainframe credit-card demo application with a hybrid
architecture: **CICS online** (pseudo-conversational COBOL programs with
BMS screen maps) for interactive operator access, and **COBOL batch**
(JCL-submitted programs) for interest calculation, transaction posting,
and file provisioning. Data is stored in **VSAM KSDS** files with
sequential flat-file (PS) intermediates and **generation data groups
(GDG)** for append-only output. ● [app/csd/CARDDEMO.CSD:1-99] (CICS file
definitions for VSAM datasets), ● [app/jcl/INTCALC.jcl:22-41] (batch
interest calculation), ● [app/jcl/POSTTRAN.jcl:23-42] (batch
transaction posting).

The system has no relational database in the in-scope units; the
transaction-type reference data lives in DB2 in a separate unit
(`transaction-type-reference`), and authorization processing uses
IMS/DB2/MQ in another unit (`authorization-processing`). ◐
[retrospec/ledger/units.json:207-283] (unit definitions for DB2 and
IMS-based units, out of scope for this analysis).

## Architecture style

- **Online tier:** CICS transaction server, pseudo-conversational
  COBOL programs using `EXEC CICS RETURN TRANSID(...)` to maintain
  state across terminal interactions via the DFHCOMMAREA. ●
  [app/cbl/COSGN00C.cbl:98-102] (pseudo-conversational return pattern).
  Programs communicate via `EXEC CICS XCTL PROGRAM(...) COMMAREA(...)`
  to transfer control between transactions. ●
  [app/cbl/COSGN00C.cbl:230-239].

- **Batch tier:** JCL-submitted COBOL programs (`PGM=...`) with DD
  allocations mapping to VSAM KSDS datasets (DISP=SHR for input,
  DISP=(NEW,CATLG,DELETE) for GDG output) and sequential files. ●
  [app/jcl/INTCALC.jcl:22-41], ● [app/jcl/POSTTRAN.jcl:23-42].

- **Storage:** VSAM KSDS as the primary keyed store (account master,
  card cross-reference, transaction master, transaction category
  balance, disclosure group, user security). Sequential PS files for
  daily transaction input and GDG entries for system transaction output
  and daily rejects. ● [app/csd/CARDDEMO.CSD:1-99], ●
  [app/jcl/INTCALC.jcl:37-41], ● [app/jcl/POSTTRAN.jcl:34-38].

- **Inter-program communication:** CICS commarea (`CARDDEMO-COMMAREA`)
  for online; flat-file hand-off and GDG generation for batch. No
  MQ, no REST, no stored procedures in the in-scope units. ●
  [app/cpy/COCOM01Y.cpy:19-44].

## Module map

### In-scope units and their programs

```
authentication-and-session
  └─ COSGN00C (CICS, transid CC00)
       ├─ reads USRSEC (VSAM KSDS) — credential lookup
       ├─ XCTL → COADM01C (admin menu) or COMEN01C (user menu)
       └─ populates CARDDEMO-COMMAREA on success

interest-calculation
  └─ CBACT04C (batch, JCL INTCALC)
       ├─ reads TCATBALF (VSAM KSDS, sequential) — category balances
       ├─ reads DISCGRP (VSAM KSDS, random) — interest rate lookup
       ├─ reads XREFFILE (VSAM KSDS, random by alt key) — card number
       ├─ reads/writes ACCTFILE (VSAM KSDS, I-O) — account master
       └─ writes TRANSACT (sequential GDG) — interest transactions

transaction-posting
  ├─ CBTRN01C (batch, read-only/display — no JCL in this unit executes it)
  │    ├─ reads DALYTRAN (sequential) — daily transactions
  │    ├─ reads XREFFILE (VSAM KSDS, random) — card lookup
  │    └─ reads ACCTFILE (VSAM KSDS, random) — account lookup
  │
  └─ CBTRN02C (batch, JCL POSTTRAN)
       ├─ reads DALYTRAN (sequential) — daily transactions
       ├─ reads XREFFILE (VSAM KSDS, random) — card → account resolution
       ├─ reads/writes ACCTFILE (VSAM KSDS, I-O) — account update
       ├─ reads/writes TCATBALF (VSAM KSDS, I-O) — category balance update
       ├─ writes TRANFILE (VSAM KSDS, OUTPUT) — transaction master
       └─ writes DALYREJS (sequential GDG) — rejected transactions
```

● [app/cbl/COSGN00C.cbl:36-39, 211-219, 230-239], ●
[app/cbl/CBACT04C.cbl:28-56, 182-186], ● [app/cbl/CBTRN01C.cbl:29-62,
155-162], ● [app/cbl/CBTRN02C.cbl:29-61, 194-200].

### Cross-unit relationships (in-scope units share physical files)

| Shared file | Writer (unit) | Reader (unit) | Access pattern | Anchor |
|---|---|---|---|---|
| `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | CBTRN02C (transaction-posting) — REWRITE | CBACT04C (interest-calculation) — READ/REWRITE | Both open I-O; CBTRN02C updates balances during posting, CBACT04C reads balance and posts interest | [app/jcl/POSTTRAN.jcl:39-40, app/jcl/INTCALC.jcl:33-34] |
| `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | CBTRN02C (transaction-posting) — WRITE/REWRITE | CBACT04C (interest-calculation) — READ sequential | CBTRN02C creates/updates category balances; CBACT04C reads them sequentially for interest computation | [app/jcl/POSTTRAN.jcl:41-42, app/jcl/INTCALC.jcl:27-28] |
| `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | (not written by in-scope units) | CBTRN02C (transaction-posting) — READ, CBACT04C (interest-calculation) — READ by alt key | Both read-only; card cross-reference is provisioned by `card-management` unit (out of scope) | [app/jcl/POSTTRAN.jcl:32-33, app/jcl/INTCALC.jcl:29-32] |
| `AWS.M2.CARDDEMO.SYSTRAN(+1)` (GDG) | CBACT04C (interest-calculation) — WRITE | COMBTRAN.jcl (transaction-posting JCL) — SORT + REPRO to TRANSACT.VSAM.KSDS | CBACT04C writes system-generated interest transactions; COMBTRAN combines them with backup transactions and loads to transaction master | [app/jcl/INTCALC.jcl:37-41, app/jcl/COMBTRAN.jcl:22-49] |
| `CARDDEMO-COMMAREA` (CICS commarea) | COSGN00C (authentication-and-session) — populate on sign-on | COADM01C, COMEN01C (out of scope) — consume on entry | Shared kernel: identity and context passed between all online transactions | [app/cbl/COSGN00C.cbl:224-228, app/cpy/COCOM01Y.cpy:19-44] |

### Broader system context (15 units)

The in-scope units interact with the broader system through shared
VSAM files and the CICS commarea. Key out-of-scope units that share
data with the in-scope units:

- **menu-navigation** (`COMEN01C`): receives the commarea from
  `COSGN00C` via XCTL and dispatches to other online transactions. ●
  [app/cbl/COSGN00C.cbl:235-239].
- **user-administration** (`COADM01C`): admin menu, receives the
  commarea from `COSGN00C` via XCTL. ● [app/cbl/COSGN00C.cbl:230-234].
- **account-management** (`COACTUPC`, `COACTVWC`): online account
  update and view, sharing the `ACCTDATA.VSAM.KSDS` with both
  `interest-calculation` and `transaction-posting`. ◐
  [retrospec/ledger/units.json:89-113].
- **card-management** (`COCRDLIC`, `COCRDSLC`, `COCRDUPC`): online card
  management, sharing `CARDXREF.VSAM.KSDS` with in-scope units. ◐
  [retrospec/ledger/units.json:66-87].
- **batch-orchestration**: CICS resource definitions (`CARDDEMO.CSD`),
  job scheduling (CA7, Control-M), and utility steps. ◐
  [retrospec/ledger/units.json:328-348].

## Technology debt table

Debt is a first-class output. Each item is anchored in the source.

| # | Debt item | Anchor | Unit | Confidence |
|---|---|---|---|---|
| D1 | **Plain-text password storage and comparison** — passwords stored as `PIC X(08)` clear text in `SEC-USER-DATA`; compared with plain `=` operator, no hashing or obfuscation. | [app/cpy/CSUSR01Y.cpy:21, app/cbl/COSGN00C.cbl:223] | authentication-and-session | ● |
| D2 | **No account lockout or failed-attempt counter** — wrong password simply re-displays the screen; no attempt limit, no lockout, no rate limiting. | [app/cbl/COSGN00C.cbl:241-245] | authentication-and-session | ● |
| D3 | **Password only masked by BMS DRK attribute** — `DRK` (dark/non-display) on the BMS map is the sole password masking; the field is transmitted and compared in clear text. | [app/bms/COSGN00.bms:175] | authentication-and-session | ● |
| D4 | **Non-atomic multi-file posting** — `CBTRN02C` updates `TCATBALF`, `ACCTFILE`, and `TRANFILE` in sequence with no unit-of-work; if `ACCTFILE` REWRITE fails (reason 109), `TCATBALF` is already updated with no rollback. | [app/cbl/CBTRN02C.cbl:440-442, 554-559] | transaction-posting | ● |
| D5 | **Dead code: `1400-COMPUTE-FEES` is a stub** — called for every interest-bearing record but contains only `* To be implemented` and an `EXIT`; fees are never charged. | [app/cbl/CBACT04C.cbl:518-520] | interest-calculation | ● |
| D6 | **Dead code: `CBTRN01C` opens 3 files it never uses** — `CUSTOMER-FILE`, `CARD-FILE`, and `TRANSACT-FILE` are opened INPUT and closed without any read/write. No JCL in this unit executes `CBTRN01C`. | [app/cbl/CBTRN01C.cbl:155-162, 188-193] | transaction-posting | ● |
| D7 | **Wrong error message in `0200-DISCGRP-OPEN`** — displays "ERROR OPENING DALY REJECTS FILE" instead of disclosure group on open failure. | [app/cbl/CBACT04C.cbl:281] | interest-calculation | ● |
| D8 | **Wrong file status in `9000-DALYTRAN-CLOSE` (CBTRN01C)** — checks `DALYTRAN-STATUS` but moves `CUSTFILE-STATUS` to `IO-STATUS` on error, displays "ERROR CLOSING CUSTOMER FILE". | [app/cbl/CBTRN01C.cbl:361-377] | transaction-posting | ● |
| D9 | **Wrong file status in `9300-DALYREJS-CLOSE` (CBTRN02C)** — checks `DALYREJS-STATUS` but moves `XREFFILE-STATUS` to `IO-STATUS` on error. | [app/cbl/CBTRN02C.cbl:637-653] | transaction-posting | ● |
| D10 | **Field name collisions across FD records** — `FD-CUST-DATA` defined twice with different PICs (X(334) vs X(491)) and `FD-ACCT-DATA` defined twice (X(289) vs X(334)) in `CBTRN01C`; ambiguous unqualified references. | [app/cbl/CBTRN01C.cbl:69, 74, 89, 94] | transaction-posting | ● |
| D11 | **Credit limit check only on cycle net, not on total balance** — `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`; does not check `ACCT-CURR-BAL` against the limit, so a transaction can push the total balance over the limit. | [app/cbl/CBTRN02C.cbl:403-407] | transaction-posting | ● |
| D12 | **`ACCT-EXPIRAION-DATE` spelling error** — the field name "EXPIRAION" is a typo for "EXPIRATION", preserved verbatim per source convention. Propagated through copybook `CVACT01Y`. | [app/cpy/CVACT01Y.cpy:11] | transaction-posting (shared) | ● |
| D13 | **`DB2-STREEP-1/2/3` typo** — field name "STREEP" in timestamp REDEFINES layout, likely intended "STRIP" or "SEP"; preserved verbatim. Present in both `CBACT04C` and `CBTRN02C`. | [app/cbl/CBACT04C.cbl:153-157, app/cbl/CBTRN02C.cbl:161-166] | interest-calculation, transaction-posting | ● |
| D14 | **No VSAM transactional integrity across files** — batch programs open multiple VSAM files independently with `DISP=SHR`; no CICS SYNCPOINT or batch commit/restart logic; a failure mid-processing leaves files in an inconsistent state. | [app/jcl/INTCALC.jcl:27-36, app/jcl/POSTTRAN.jcl:28-42] | interest-calculation, transaction-posting | ● |
| D15 | **Dead DISPLAY messages before ABEND** — `1100-GET-ACCT-DATA` and `1110-GET-XREF-DATA` display "ACCOUNT NOT FOUND" on INVALID KEY but then unconditionally ABEND; the display is a dead message before the abend. | [app/cbl/CBACT04C.cbl:374-390, 396-412] | interest-calculation | ● |
| D16 | **`COSGN00C` commarea carries customer/account/card state** — the `CARDDEMO-COMMAREA` is a monolithic structure carrying identity, customer, account, card, and navigation state; all online programs share it, creating tight coupling. | [app/cpy/COCOM01Y.cpy:19-44] | authentication-and-session (shared kernel) | ● |
| D17 | **`CBTRN01C` is a dead program** — no JCL in the in-scope unit executes it; it is registered in the CSD but serves no operational purpose (read-only display with no output). | [app/cbl/CBTRN01C.cbl:5, app/jcl/POSTTRAN.jcl:23] | transaction-posting | ● |

## CICS resource definitions (in-scope)

The CICS system definition file (`CARDDEMO.CSD`) defines the file
resources, programs, transactions, and mapsets for the CardDemo
group. Key definitions for the in-scope units:

### File definitions (VSAM resources)

| CICS file name | DSN | Properties | Anchor |
|---|---|---|---|
| `USRSEC` | `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` | SHARE, LOCKING, READ YES/UPDATE YES/ADD YES | [app/csd/CARDDEMO.CSD:88-99] |
| `ACCTDAT` | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | SHARE, LOCKING, READ YES/UPDATE YES/ADD YES | [app/csd/CARDDEMO.CSD:1-12] |
| `CCXREF` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | SHARE, LOCKING, READ YES/UPDATE YES/ADD YES | [app/csd/CARDDEMO.CSD:37-49] |
| `CXACAIX` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` | SHARE, LOCKING | [app/csd/CARDDEMO.CSD:63-75] |
| `TRANSACT` | `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` | SHARE, LOCKING, READ YES/UPDATE YES/ADD YES | [app/csd/CARDDEMO.CSD:76-87] |

### Transaction definitions (in-scope)

| Transid | Program | Description | Anchor |
|---|---|---|---|
| `CC00` | `COSGN00C` | Login (sign-on) | [app/csd/CARDDEMO.CSD:378-387] |

Batch programs (`CBACT04C`, `CBTRN01C`, `CBTRN02C`) are not defined as
CICS transactions — they run as JCL-submitted batch jobs. ●
[app/jcl/INTCALC.jcl:22, app/jcl/POSTTRAN.jcl:23].

## Data file inventory (in-scope units)

| DSN | Type | Key / LRECL | Writer | Reader | Anchor |
|---|---|---|---|---|---|
| `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` | VSAM KSDS | KEYS(8,0), RECSIZE(80,80) | DUSRSECJ.jcl (provisioning) | COSGN00C (CICS READ) | [app/jcl/DUSRSECJ.jcl:64-71, app/cbl/COSGN00C.cbl:211-219] |
| `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | VSAM KSDS | KEYS(11,0), RECSIZE(300,300) | CBTRN02C (REWRITE), CBACT04C (REWRITE) | CBTRN02C (READ), CBACT04C (READ), CBTRN01C (READ) | [app/jcl/POSTTRAN.jcl:39-40, app/jcl/INTCALC.jcl:33-34] |
| `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | VSAM KSDS | KEYS(16,0), RECSIZE(50,50) | (card-management unit) | CBTRN02C (READ), CBACT04C (READ by alt key) | [app/jcl/POSTTRAN.jcl:32-33, app/jcl/INTCALC.jcl:29-32] |
| `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` | VSAM AIX path | Alt key on ACCT-ID | — | CBACT04C (READ by account ID) | [app/jcl/INTCALC.jcl:31-32] |
| `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | VSAM KSDS | KEYS(17,0), RECSIZE(50,50) | CBTRN02C (WRITE/REWRITE) | CBACT04C (READ sequential) | [app/jcl/POSTTRAN.jcl:41-42, app/jcl/INTCALC.jcl:27-28] |
| `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` | VSAM KSDS | KEYS(16,0), RECSIZE(50,50) | DISCGRP.jcl (provisioning) | CBACT04C (READ random) | [app/jcl/DISCGRP.jcl:36-49, app/jcl/INTCALC.jcl:35-36] |
| `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` | VSAM KSDS | KEYS(16,0), RECSIZE(350,350) | CBTRN02C (WRITE), COMBTRAN.jcl (REPRO) | (transaction-inquiry unit) | [app/jcl/POSTTRAN.jcl:28-29, app/jcl/TRANFILE.jcl:46-63] |
| `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` | VSAM AIX | KEYS(26,304) NONUNIQUEKEY on TRAN-PROC-TS | TRANFILE.jcl (build) | (reporting unit) | [app/jcl/TRANFILE.jcl:82-91] |
| `AWS.M2.CARDDEMO.DALYTRAN.PS` | Sequential PS | LRECL=350 | (external feed) | CBTRN01C (READ), CBTRN02C (READ) | [app/jcl/POSTTRAN.jcl:30-31] |
| `AWS.M2.CARDDEMO.SYSTRAN(+1)` | GDG | LRECL=350, RECFM=F | CBACT04C (WRITE) | COMBTRAN.jcl (SORT + REPRO) | [app/jcl/INTCALC.jcl:37-41, app/jcl/COMBTRAN.jcl:23-26] |
| `AWS.M2.CARDDEMO.DALYREJS(+1)` | GDG (LIMIT 5) | LRECL=430, RECFM=F | CBTRN02C (WRITE) | (operator review) | [app/jcl/POSTTRAN.jcl:34-38, app/jcl/DALYREJS.jcl:25-27] |
