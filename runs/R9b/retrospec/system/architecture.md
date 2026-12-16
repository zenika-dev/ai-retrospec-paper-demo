# CardDemo — architecture (Lens 3: overview, module map, technology debt)

Built from the three excavated Protocol A units (`retrospec/units/*/analysis.md`),
the canonical ledger (`retrospec/ledger/canonical.md`), the frozen decomposition
(`retrospec/ledger/units.json`), the final anomaly report (`retrospec/anomalies.md`,
A-001…A-197), the merged rules (`retrospec/system/rules.md`, BR-001…BR-087), the
parser-coverage report (`retrospec/ledger/substrate/parser-coverage.md`) and the
sibling Lens 2/3 artifacts. Glyphs per `references/confidence.md`: `●` the cited
line was read (by a gated excavation or a targeted read anchored here), `◐`
inferred/structural, `○` gap. Corpus figures are cited from
`retrospec/ledger/inventory.json` (script-computed), never counted by hand.

---

## 1. Overview

### 1.1 What the system is

CardDemo is a CICS COBOL credit-card application — the sign-on screen states it
verbatim: "This is a Credit Card Demo Application for Mainframe Modernization"
● [app/bms/COSGN00.bms:94-144]. The corpus is 240 files
(`retrospec/ledger/inventory.json`: 44 `.cbl`, 62 `.cpy`, 46 `.jcl`, 21 `.bms`,
4 `.csd`, plus DB2/IMS/scheduler material), decomposed into 15 domain units
(`retrospec/ledger/units.json`). Two execution worlds share one set of stores;
the bridge is the data, not code.

**Online world — CICS region CICSAWSA.** Pseudo-conversational COBOL programs
behind BMS 24x80 screens (`COSGN0A DFHMDI ... SIZE=(24,80)` ●
[app/bms/COSGN00.bms:26-28]). Entry is transaction `CC00`, bound to sign-on
program `COSGN00C` ● [app/csd/CARDDEMO.CSD:378-379]; the region is named by the
batch commands that close and reopen its files (`CEMT SET FIL(TRANSACT ) CLO`
against `CICSAWSA`) ● [app/jcl/TRANFILE.jcl:26-27]. A task survives only one
terminal key: programs end with
`EXEC CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA)`, re-arming the
transaction and storing a 160-byte ◐ session context for the next invocation ●
[app/cbl/COSGN00C.cbl:98-102]; the context contract `CARDDEMO-COMMAREA`
(copybook `COCOM01Y`) is shared by every online unit ● [app/cpy/COCOM01Y.cpy:19-44]
(§2.3, Kernel A).

**Batch world — JES jobs over the same masters.** Posting: `//POSTTRAN` runs
`STEP15 EXEC PGM=CBTRN02C` ● [app/jcl/POSTTRAN.jcl:23]. Interest: `//INTCALC`
runs `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` ● [app/jcl/INTCALC.jcl:22].
History merge: `//COMBTRAN` SORTs `TRANSACT.BKUP(0)` + `SYSTRAN(0)` by `TRAN-ID`
and REPROs the merge into the master ● [app/jcl/COMBTRAN.jcl:22-48]. Wholesale
provisioning jobs (TRANFILE, TRANIDX, DUSRSECJ, DISCGRP, DALYREJS) delete,
redefine and REPRO the clusters ● [app/jcl/TRANFILE.jcl:32-41] ●
[app/jcl/DUSRSECJ.jcl:54-74] (BR-005). The schedulers drive a close/open batch
window: CA7 runs `CLOSEFIL`, `POSTTRAN`, `OPENFIL` ● [app/scheduler/CardDemo.ca7:24]
● [app/scheduler/CardDemo.ca7:78] ● [app/scheduler/CardDemo.ca7:132]; Control-M
chains `CLOSEFIL` → `TRANBKP` → `WAITSTEP` → `OPENFIL` for the transaction backup
● [app/scheduler/CardDemo.controlm:4] ● [app/scheduler/CardDemo.controlm:8] ●
[app/scheduler/CardDemo.controlm:14] ● [app/scheduler/CardDemo.controlm:20], and
`CLOSEFIL` → `DISCGRP` → `WAITSTEP` → `OPENFIL` for the weekly rate refresh ◐
(bounded-contexts.md BC8).

**The bridge is the stores.** The transaction master is defined
`SHAREOPTIONS(2 3)` — cross-region shareable, integrity not enforced across
regions ◐ ● [app/jcl/TRANFILE.jcl:55]; batch reaches it through a plain DD card
● [app/jcl/POSTTRAN.jcl:28-29] while CICS binds the same cluster as FILE
`TRANSACT` ● [app/csd/CARDDEMO.CSD:76-78], and the account master likewise as
FILE `ACCTDAT` ● [app/csd/CARDDEMO.CSD:1-3] vs DD `ACCTFILE` ●
[app/jcl/POSTTRAN.jcl:39-40]. No batch program invokes online code: the only
external call in both excavated batch programs is the Language Environment
abend service `CALL 'CEE3ABD'` ● [app/cbl/CBTRN02C.cbl:707-711] ●
[app/cbl/CBACT04C.cbl:628-632]. No external system is evidenced anywhere in the
excavated units (`c4-context.md`).

### 1.2 The stores

- VSAM KSDS masters: `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (user security,
  `KEYS(8,0)` `RECORDSIZE(80,80)`) ● [app/jcl/DUSRSECJ.jcl:64-71];
  `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (transaction master, `KEYS(16 0)`
  `RECORDSIZE(350 350)`, AIX on the processed timestamp `KEYS(26 304)
  NONUNIQUEKEY UPGRADE`) ● [app/jcl/TRANFILE.jcl:49-62] ● [app/jcl/TRANFILE.jcl:79-91];
  `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` ● [app/jcl/ACCTFILE.jcl:36],
  `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` ● [app/jcl/XREFFILE.jcl:39],
  `AWS.M2.CARDDEMO.CARDDATA.VSAM.KSDS` ● [app/jcl/CARDFILE.jcl:50] (defined by
  the account/card units); `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` (category
  balances — cluster defined by the reporting unit) ● [app/jcl/TCATBALF.jcl:36];
  `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` (rate table) ● [app/jcl/DISCGRP.jcl:36-41].
- Sequential and GDG datasets: daily input `AWS.M2.CARDDEMO.DALYTRAN.PS` ●
  [app/jcl/POSTTRAN.jcl:30-31]; system transactions `AWS.M2.CARDDEMO.SYSTRAN(+1)`
  ● [app/jcl/INTCALC.jcl:37-41]; rejects `AWS.M2.CARDDEMO.DALYREJS(+1)`
  (`LIMIT(5) SCRATCH`) ● [app/jcl/DALYREJS.jcl:21-28]; history merge inputs
  `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` + `SYSTRAN(0)` ● [app/jcl/COMBTRAN.jcl:23-26].
- Transient: the 160-byte ◐ `CARDDEMO-COMMAREA` session context — CICS-managed,
  never persisted (`state-machines.md`).

### 1.3 Evidence scope, stated honestly

- **3 of the 15 units carry excavation evidence** (Protocol A, declared in
  `retrospec-config.yml` `analysis.scope_units`): `authentication-and-session`,
  `transaction-posting`, `interest-calculation` — full end-to-end reads
  (`retrospec/units/*/analysis.md`). Everything behavioral in §3's debt table
  that touches those units is `●`-anchored.
- The other 12 units appear in §2 as **structural substrate**: charters and file
  lists from `retrospec/ledger/units.json`, placements already anchored by the
  sibling artifacts (`c4-*.md`, `erd.md`, `bounded-contexts.md`), and targeted
  reads of CSD/COPY/JCL/scheduler lines — each anchored, but those units'
  internal behavior was NOT excavated in this run; their claims carry `◐` and
  their internals are `○`.
- Part of the substrate is **parser-unreadable**: assembler, IMS DBD/PSB and XML
  files produce no AST and no symbols, and 17 files produced nothing at all,
  including the Control-M scheduler deck and the date-edit copybooks
  (`retrospec/ledger/substrate/parser-coverage.md`) — see TD-17.

---

## 2. Module map — the 15 units of the frozen decomposition

Purposes are verbatim from `retrospec/ledger/units.json`; the context column
matches `bounded-contexts.md` (BC1–BC8). `●` = excavated this run; `◐` =
structural placement.

### 2.1 Online world (CICS region CICSAWSA)

| Unit (context) | Purpose (verbatim) | Key programs / transactions | Key stores |
|---|---|---|---|
| authentication-and-session (BC1) **●** | Sign-on, credential check and the shared CICS session/commarea context. | `COSGN00C`, transaction `CC00` ● [app/csd/CARDDEMO.CSD:378-379]; map `COSGN0A` ● [app/bms/COSGN00.bms:26-28] | `USRSEC` CICS FILE → `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` ● [app/csd/CARDDEMO.CSD:88-89] |
| user-administration (BC1) ◐ | Create, update, delete and list security users; admin menu. | `COADM01C`, transaction `CA00` ● [app/cbl/COADM01C.cbl:37]; `COUSR00C`–`COUSR03C` (dispatch table ● [app/cpy/COADM02Y.cpy:29-44]) | `USRSEC` write side ○ (unexcavated) |
| menu-navigation (BC1) ◐ | Main menu and dispatch to the transaction programs. | `COMEN01C`, transaction `CM00` ● [app/cbl/COMEN01C.cbl:37]; option table ● [app/cpy/COMEN02Y.cpy:28-89] | none (dispatch by `CDEMO-MENU-OPT-USRTYPE` ● [app/cpy/COMEN02Y.cpy:94-98]) |
| card-management (BC2) ◐ | Card list, detail view and update against the card master and cross-reference. | `COCRDLIC`, `COCRDSLC`, `COCRDUPC` | `AWS.M2.CARDDEMO.CARDDATA.VSAM.KSDS` ● [app/jcl/CARDFILE.jcl:50]; `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` ● [app/jcl/XREFFILE.jcl:39] |
| account-management (BC2) ◐ | Account master inquiry and update, and the batch readers over it. | online `COACTVWC`/`COACTUPC`; batch readers `CBACT01C`–`CBACT03C` ● [app/cbl/CBACT01C.cbl:236-238] | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` ● [app/jcl/ACCTFILE.jcl:36] (bound online as `ACCTDAT` ● [app/csd/CARDDEMO.CSD:1-3]) |
| transaction-inquiry (BC3) ◐ | Transaction list, add and view screens. | `COTRN00C`/`COTRN01C`/`COTRN02C`, transactions `CT00`–`CT02` ● [app/csd/CARDDEMO.CSD:419-440] | transaction master online ◐ |
| bill-payment (BC3) ◐ | Online bill payment against the account balance. | `COBIL00C`, transaction `CB00` ● [app/csd/CARDDEMO.CSD:337-338] | writes the transaction master and rewrites the account master ◐ [app/cbl/COBIL00C.cbl:80-82] |
| transaction-type-reference (BC5) ◐ | Transaction type and category reference data, held in DB2. | `COTRTLIC`/`COTRTUPC` (admin-menu options ● [app/cpy/COADM02Y.cpy:49] ● [app/cpy/COADM02Y.cpy:53]); record nouns ● [app/cpy/CVTRA03Y.cpy:2-4] ● [app/cpy/CVTRA04Y.cpy:2-4] | DB2 tables (DCLGENs/DDL, structural ◐) |
| authorization-processing (BC6) ◐ | Pending-authorization capture, enquiry and purge over IMS/DB2 with MQ. | `COPAUS0C` etc.; own language "PENDING AUTHORIZATION REQUEST" ● [app/app-authorization-ims-db2-mq/cpy/CCPAURQY.cpy:2] | IMS DBDs/PSBs + DB2 + MQ (structural ◐); conformist to the master records ● [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:144-153] |
| reporting, online screen (BC7) ◐ | Transaction reports and category-balance printing. | `CORPT00C` (report noun ● [app/cpy/CVTRA07Y.cpy:2-6]) | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` defined here ● [app/jcl/TCATBALF.jcl:36] |

### 2.2 Batch world (JES jobs)

| Unit (context) | Purpose (verbatim) | Key programs / jobs | Key stores |
|---|---|---|---|
| interest-calculation (BC4) **●** | Monthly interest accrual by account group and the disclosure-group rate lookup. | `CBACT04C`, job `INTCALC` ● [app/jcl/INTCALC.jcl:22]; provisioning `DISCGRP` ● [app/jcl/DISCGRP.jcl:33-49] | reads `TCATBALF`/`CARDXREF`/`ACCTDATA`/`DISCGRP`, rewrites `ACCTDATA`, writes `SYSTRAN(+1)` ● [app/jcl/INTCALC.jcl:27-41] |
| transaction-posting (BC3) **●** | Daily transaction validation and posting to accounts and the transaction master. | `CBTRN02C`, job `POSTTRAN` ● [app/jcl/POSTTRAN.jcl:23]; `CBTRN01C` (display-only, no JCL runs it — TD-12); provisioning `TRANFILE`/`TRANIDX` ● [app/jcl/TRANFILE.jcl:46-62]; merge `COMBTRAN` ● [app/jcl/COMBTRAN.jcl:22-48]; rejects `DALYREJS` ● [app/jcl/DALYREJS.jcl:21-28] | rewrites `TCATBALF` (I-O ● [app/cbl/CBTRN02C.cbl:329]) and `ACCTDATA` (I-O ● [app/cbl/CBTRN02C.cbl:311]), writes `TRANSACT` (OUTPUT ● [app/cbl/CBTRN02C.cbl:256]) and `DALYREJS(+1)` ● [app/jcl/POSTTRAN.jcl:34-38] |
| account-management, batch side (BC2) ◐ | (same unit as §2.1) batch readers over the account master | `CBACT01C`–`CBACT03C` ● [app/cbl/CBACT02C.cbl:74-81] ● [app/cbl/CBACT03C.cbl:74-81] | `ACCTDATA` ◐ |
| customer-data-management (BC2) ◐ | Customer master access, and the export/import of the card corpus. | `CBCUS01C`, `CBEXPORT`, `CBIMPORT`; export layout `01 EXPORT-RECORD` ● [app/cpy/CVEXPORT.cpy:9] | customer master + 500-byte multi-record export ● [app/cpy/CVEXPORT.cpy:2] |
| statements (BC7) ◐ | Customer statement generation in text and HTML. | `CBSTM03A`/`CBSTM03B`; job `CREASTMT` re-keys the master ("CREATE COPY OF TRANSACT FILE WITH CARD NUMBER AND TRAN ID AS KEY" ● [app/jcl/CREASTMT.JCL:42] ● [app/jcl/CREASTMT.JCL:45]) | own KSDS copy + `AWS.M2.CARDDEMO.STATEMNT.HTML` ● [app/jcl/CREASTMT.JCL:71] |
| reporting, batch side (BC7) ◐ | (same unit as §2.1) transaction reports and category-balance printing | `CBTRN03C`; `PRTCATBL` ("Print Trasaction Category Balance File", verbatim) ● [app/jcl/PRTCATBL.jcl:1] | prints `TCATBALF` ◐ |
| batch-orchestration (BC8) ◐ | Job scheduling, the CICS resource definitions and the utility steps. | CA7 ● [app/scheduler/CardDemo.ca7:24]; Control-M ● [app/scheduler/CardDemo.controlm:4]; CICS quiesce jobs `CEMT SET FIL(...) CLO` ● [app/jcl/CLOSEFIL.jcl:26-30] / reopen ● [app/jcl/OPENFIL.jcl:26-30]; CSD resource definitions ● [app/csd/CARDDEMO.CSD:1-3] | the run calendar ◐ (owns no business entity — bounded-contexts.md BC8) |

### 2.3 Cross-world: the shared copybook kernels

**Kernel A — the session contract.** `CARDDEMO-COMMAREA` (`COCOM01Y`) is
declared in the authentication unit's packet ● [app/cpy/COCOM01Y.cpy:19],
populated at sign-on ● [app/cbl/COSGN00C.cbl:224-228], handed to every
downstream program via `XCTL`/`RETURN COMMAREA` ● [app/cbl/COSGN00C.cbl:230-240],
and copied by online programs of every unit: menu-navigation ●
[app/cbl/COMEN01C.cbl:50], user-administration ● [app/cbl/COUSR01C.cbl:46] ●
[app/cbl/COUSR00C.cbl:66], account-management ● [app/cbl/COACTVWC.cbl:211] ●
[app/cbl/COACTUPC.cbl:650], card-management ● [app/cbl/COCRDUPC.cbl:272] ●
[app/cbl/COCRDLIC.cbl:227], transaction-inquiry ● [app/cbl/COTRN01C.cbl:52],
bill-payment ● [app/cbl/COBIL00C.cbl:63], reporting ● [app/cbl/CORPT00C.cbl:138],
transaction-type-reference ● [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:292],
authorization-processing ● [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:116].
The screen-chrome books ride the same kernel — `CSDAT01Y` ●
[app/cpy/CSDAT01Y.cpy:17], `COTTL01Y` ● [app/cpy/COTTL01Y.cpy:17], `CSMSG01Y` ●
[app/cpy/CSMSG01Y.cpy:17] (e.g. `COSGN00C` copies all of them ●
[app/cbl/COSGN00C.cbl:48-55]) — and so does the security record `CSUSR01Y` ●
[app/cbl/COACTVWC.cbl:241] ● [app/cbl/COCRDLIC.cbl:227] ●
[app/app-transaction-type-db2/cbl/COTRTUPC.cbl:277]. **The batch world cannot
see this kernel at all**: no batch program carries a commarea, which is why no
batch path can consult the session's role (TD-02, BR-063).

**Kernel B — the data-record language.** The master record copybooks are shared
as layout, not as code: `ACCOUNT-RECORD` (CVACT01Y) is consumed by both excavated
batch units (posting rewrites `ACCT-CURR-BAL` from it ● [app/cbl/CBTRN02C.cbl:545-554];
interest adds accrued interest ● [app/cbl/CBACT04C.cbl:352-356]);
`CARD-XREF-RECORD` (CVACT03Y) is the shared card→account resolver ●
[app/cbl/CBTRN02C.cbl:112] ● [app/cbl/CBACT04C.cbl:102]; `TRAN-RECORD`
(CVTRA05Y) is written by the interest unit into `SYSTRAN(+1)` ●
[app/cbl/CBACT04C.cbl:476-498]; `TRAN-CAT-BAL-RECORD` (CVTRA01Y) is written by
posting and read sequentially by interest — the posting→interest handoff
(BR-006) ● [app/cpy/CVTRA01Y.cpy:4-10]. Each program re-declares its own FD
wrappers around these records, and the canonical ledger records the resulting
name conflicts verbatim rather than renaming: `FD-ACCT-DATA` is `PIC X(289)` in
one FD and `PIC X(334)` in another in both `CBTRN01C` ● [app/cbl/CBTRN01C.cbl:89]
● [app/cbl/CBTRN01C.cbl:94] and `CBACT04C` ● [app/cbl/CBACT04C.cbl:87] ●
[app/cbl/CBACT04C.cbl:92] (A-089, A-099 — TD-12).

---

## 3. Technology debt table (ranked by severity)

Debt is a first-class output of this artifact, not an afterthought: every row is
anchored to the code that exhibits it and linked to the final anomaly ids
(`retrospec/anomalies.md`, A-001…A-197) and/or rule ids
(`retrospec/system/rules.md`, BR-001…BR-087). The retroactive ADRs in
`retrospec/adrs/` reference these rows (TD-01…TD-17). Severity follows the
anomaly report's own ratings where an A-id carries one.

| id | sev | Debt item | Observed evidence (anchored) | Registry links | ADR |
|---|---|---|---|---|---|
| TD-01 | HIGH | Plaintext credential storage, one shared seed password, case-insensitive matching, unlimited retries. `SEC-USR-PWD PIC X(08)` compared by plain equality ● [app/cpy/CSUSR01Y.cpy:21] ● [app/cbl/COSGN00C.cbl:222-223]; all 10 seed users share the literal password `PASSWORD` in in-stream JCL ● [app/jcl/DUSRSECJ.jcl:35-44]; both fields upper-cased before compare ● [app/cbl/COSGN00C.cbl:132-136]; no counter/lockout/delay ● [app/cbl/COSGN00C.cbl:241-256]; the user-administration screens write typed passwords back unencrypted ● [app/cbl/COUSR01C.cbl:157-159] ● [app/cbl/COUSR01C.cbl:240-248] | A-005, A-006, A-007, A-008, A-014; BR-068, BR-070, BR-074, BR-086, BR-087 | ADR-0004 |
| TD-02 | HIGH | No in-code authorization on the money-moving paths; the only role check in the excavated evidence is the sign-on routing fork. Admin/user routing ● [app/cbl/COSGN00C.cbl:230-240]; batch posting runs with no user identity, role or session ● [app/jcl/POSTTRAN.jcl:23] ● [app/cbl/CBTRN02C.cbl:193-234]; batch interest rewrites account balances the same way ● [app/jcl/INTCALC.jcl:22] ● [app/cbl/CBACT04C.cbl:352-356]; the same absence recurs across the online units per the anomaly report (A-015, A-026, A-033, A-052, A-066, A-076, A-125, A-132, A-154, A-167) | BR-063; permissions.md §4 (rows 4–5: "no check found") | ADR-0003 |
| TD-03 | HIGH | No atomicity, locking, checkpoint or rollback on masters shared cross-region. Master defined `SHAREOPTIONS(2 3)` ● [app/jcl/TRANFILE.jcl:55]; posting validates by READ then REWRITEs with no record locking ● [app/cbl/CBTRN02C.cbl:395-413] ● [app/cbl/CBTRN02C.cbl:547-554]; three writes per transaction with the master record last ● [app/cbl/CBTRN02C.cbl:440-442]; every error path abends via `CEE3ABD` without closing files or rolling back ● [app/cbl/CBTRN02C.cbl:707-711] ● [app/cbl/CBACT04C.cbl:628-632] | A-104, A-106, A-086, A-092, A-112; BR-001, BR-002, BR-064 | ADR-0001, ADR-0006 |
| TD-04 | HIGH | Destructive transaction-master maintenance: posting opens the existing master OUTPUT (wipe ◐ VSAM semantics), history is restored only by the downstream COMBTRAN merge whose `BKUP(0)` input is produced outside the unit; a duplicate input id then abends the run mid-file after balances were committed. ● [app/cbl/CBTRN02C.cbl:256] ● [app/jcl/POSTTRAN.jcl:28-29] ● [app/jcl/COMBTRAN.jcl:23-26]; `TRAN-ID` taken verbatim as prime key ● [app/cbl/CBTRN02C.cbl:425]; duplicate WRITE has no per-record rejection ● [app/cbl/CBTRN02C.cbl:562-578] | A-100, A-108; BR-052, BR-057, BR-058, BR-059 | ADR-0006 |
| TD-05 | HIGH | The interest control-break flush is dead code: the LAST account in TCATBALF is never posted — its `WS-TOTAL-INT` never reaches `ACCT-CURR-BAL` and its cycle counters are not reset. The post-loop `ELSE` holding the final `1050-UPDATE-ACCOUNT` is unreachable under test-before `PERFORM UNTIL` ● [app/cbl/CBACT04C.cbl:188-222] ● [app/cbl/CBACT04C.cbl:219-221] ● [app/cbl/CBACT04C.cbl:352-356] | A-079, A-080; BR-016 | ADR-0005 |
| TD-06 | MEDIUM | Truncating, overflow-blind money arithmetic. Interest COMPUTE has no `ROUNDED` — per-row interest truncates to cents ● [app/cbl/CBACT04C.cbl:464-465]; no `ON SIZE ERROR` on any money ADD — overflow past `PIC S9(09)V99` leaves the destination undefined and posting continues ● [app/cbl/CBTRN02C.cbl:508] ● [app/cbl/CBTRN02C.cbl:527] ● [app/cbl/CBTRN02C.cbl:547-552]; run counters overflow silently ● [app/cbl/CBTRN02C.cbl:185-186] | A-085, A-091, A-105; BR-008, BR-056 | ADR-0005 |
| TD-07 | MEDIUM | Run-local interest transaction ids: `PARM-DATE` + a 6-digit counter that resets each run and saturates at 999999 — two same-PARM runs collide, and a colliding id later abends the posting run at the master WRITE (cross-unit with BR-057). ● [app/cbl/CBACT04C.cbl:474-480] ● [app/cbl/CBACT04C.cbl:173] ● [app/jcl/INTCALC.jcl:22] | A-078; BR-022, BR-023 | ADR-0005 |
| TD-08 | MEDIUM | Silent fallbacks at decision points: a failed account REWRITE sets reason 109 that nothing reads — the transaction is still written and the category balance stays updated ● [app/cbl/CBTRN02C.cbl:554-559] ● [app/cbl/CBTRN02C.cbl:556]; the sign-on's RECEIVE captures RESP/RESP2 that are never evaluated — a failed receive proceeds on stale input ● [app/cbl/COSGN00C.cbl:110-115]; invalid-key re-sends skip the `LOW-VALUES` re-init ● [app/cbl/COSGN00C.cbl:91-94]; reason 102 masked by 103 when both fail ● [app/cbl/CBTRN02C.cbl:407-420]; unvalidated `SEC-USR-TYPE` routes any non-'A' silently to the user menu ● [app/cbl/COSGN00C.cbl:230-240] | A-002, A-003, A-010, A-103, A-106, A-107; BR-055, BR-077, BR-083 | ADR-0003, ADR-0006 |
| TD-09 | MEDIUM | Dates as untyped text: the expiration decision is a raw alphanumeric compare `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)`, correct only if both sides are 'YYYY-MM-DD' — a format contract owned by an unexcavated unit ○ ● [app/cbl/CBTRN02C.cbl:414-420]; every excavated screen displays mm/dd/yy, century truncated ● [app/cbl/COSGN00C.cbl:188]; timestamps are 26-byte text stamps ● [app/cpy/CVTRA06Y.cpy:16] | A-001 (and the display family A-021, A-030, A-057, A-115, A-126, A-143, A-179), A-102; BR-003, BR-044 | ADR-0002 |
| TD-10 | MEDIUM | Financial data and PANs echoed to job logs: every TCATBALF record (account ids + balances) DISPLAYed ● [app/cbl/CBACT04C.cbl:193]; full 350-byte daily records including the 16-byte card number DISPLAYed per record ● [app/cbl/CBTRN01C.cbl:168] with card ids echoed again in lookup messages ● [app/cbl/CBTRN01C.cbl:181-183] | A-084, A-096; BR-035, BR-061 | — |
| TD-11 | MEDIUM | Unimplemented stubs on money paths: `1400-COMPUTE-FEES` is empty ("To be implemented") despite the JCL comment promising "interest and fees", and the stub sits inside the `IF DIS-INT-RATE NOT = 0` guard so future fee logic would never run for zero-rate rows ● [app/cbl/CBACT04C.cbl:518-520] ● [app/cbl/CBACT04C.cbl:216] ● [app/jcl/INTCALC.jcl:20]; posting validation is marked incomplete — `* ADD MORE VALIDATIONS HERE` ● [app/cbl/CBTRN02C.cbl:377] | A-083, A-101; BR-033, BR-045 | ADR-0005 |
| TD-12 | MEDIUM | Dead modules and resources: `CBTRN01C` is commented "Post the records from daily transaction file." but performs display-only lookups — no WRITE/REWRITE exists ● [app/cbl/CBTRN01C.cbl:5], and no JCL in the corpus runs it ◐; three of its six opened files are never read ● [app/cbl/CBTRN01C.cbl:254] ● [app/cbl/CBTRN01C.cbl:273] ● [app/cbl/CBTRN01C.cbl:309] ● [app/cbl/CBTRN01C.cbl:345] with two copybooks copied and never referenced ● [app/cbl/CBTRN01C.cbl:104] ● [app/cbl/CBTRN01C.cbl:114]; dead counters/flags ● [app/cbl/CBACT04C.cbl:172] ● [app/cbl/CBACT04C.cbl:192]; duplicated FD identifiers across payloads ● [app/cbl/CBTRN01C.cbl:89] ● [app/cbl/CBTRN01C.cbl:94]; the EOF guard covers only the DISPLAY, so the last record is looked up twice ● [app/cbl/CBTRN01C.cbl:164-186] | A-081, A-089, A-093, A-094, A-095, A-097, A-099, A-113; BR-060, BR-061 | — |
| TD-13 | MEDIUM | Misleading diagnostics and comments: close-error branches report the wrong file's message and status ● [app/cbl/CBTRN01C.cbl:372-373] ● [app/cbl/CBTRN02C.cbl:648-649]; the DISCGRP open error displays 'ERROR OPENING DALY REJECTS FILE' ● [app/cbl/CBACT04C.cbl:281]; the rejects-GDG job comment describes deleting the transaction master ● [app/jcl/DALYREJS.jcl:19-28] | A-087, A-098, A-110, A-111 | — |
| TD-14 | MEDIUM | Hardcoded capacity limits on evidence paths: rejects GDG retains only 5 generations (`LIMIT(5) SCRATCH`) ● [app/jcl/DALYREJS.jcl:26]; the per-run reject file gets one primary cylinder ● [app/jcl/POSTTRAN.jcl:37] and a reject-write failure abends the money run (BR-048/BR-001); the merged-history SORTOUT gets the same one-cylinder allocation for the full `BKUP(0)`+`SYSTRAN(0)` history ● [app/jcl/COMBTRAN.jcl:36] | BR-048, BR-049 | — |
| TD-15 | MEDIUM | Seed-data debt on the pricing path: fallback group 'DEFAULT' mirrors 'A000000000' EXCEPT type 07 → 0.00 vs 15.00 — accounts falling back to DEFAULT accrue nothing on type 07 ● [app/data/ASCII/discgrp.txt:17] ● [app/data/ASCII/discgrp.txt:34]; the same provisioning re-runs reset all rate data wholesale (BR-005) | A-090; BR-039 | ADR-0005 |
| TD-16 | LOW | Fragile alternate-index wiring: the account→card lookup issues alternate-key reads against the base-cluster ASSIGN while the JCL allocates the AIX path to a separate `XREFFIL1` DD the SELECT never references — the wiring resolves only via catalog/runtime convention ◐ ● [app/cbl/CBACT04C.cbl:34-39] ● [app/cbl/CBACT04C.cbl:394-398] ● [app/jcl/INTCALC.jcl:29-32] | A-088; BR-036 | ADR-0002 |
| TD-17 | MEDIUM | Substrate debt — parser-unreadable files: assembler, IMS DBD/PSB and XML files produce no AST and no symbols, and 17 files produced nothing at all, including the Control-M deck ● [app/scheduler/CardDemo.controlm:4] and the date-edit copybooks the online update path copies ● [app/cpy/CSUTLDPY.cpy:18-20] ● [app/cbl/COACTUPC.cbl:4232] (`retrospec/ledger/substrate/parser-coverage.md`: degraded languages `assembler` 4, `ims-dbd` 4, `ims-psb` 4, `xml` 1). Consequences already surfaced: the shared date validator can never report a date valid under its documented entry (A-191 HIGH) and its century window names only centuries 19/20 (A-190) | A-190, A-191 | — |

Reading notes on the table:

- TD-01…TD-05 are the five HIGH rows: two security (credentials, authorization),
  three money-integrity (concurrency, destructive maintenance, the never-posted
  last account). Every one of them is `●`-anchored in excavated code — none is
  speculation about the 12 unexcavated units.
- TD-02's online-unit A-ids (A-015, A-026, A-033, A-052, A-066, A-076, A-125,
  A-132, A-154, A-167) come from the judged anomaly report, not from excavation;
  they are cited as registry links, and the row's own anchors stay inside the
  excavated evidence.
- A `-` in the ADR column means the row is residue or an operating property of
  the as-is code rather than the consequence of one of the six documented
  decisions; the A-ids and BR-ids still dispose it.

---

## 4. Consistency with the sibling artifacts

- **Names.** Program, transaction, dataset and copybook names here are verbatim
  and identical to `c4-context.md` / `c4-containers.md` / `c4-components.md`
  (region `CICSAWSA`, `CC00`/`COSGN00C`, `CA00`/`COADM01C`, `CM00`/`COMEN01C`,
  `CT00`–`CT02`, `CB00`/`COBIL00C`, jobs `POSTTRAN`/`INTCALC`/`COMBTRAN`), to
  `erd.md`'s entity registry (dataset DSNs and record layouts, incl.
  `ACCT-EXPIRAION-DATE` source spelling), and to `bounded-contexts.md`'s
  BC1–BC8, which this map reuses as its context column.
- **Anchors.** Every anchor used here already appears, verbatim, in a gated
  artifact (the three unit analyses, `rules.md`, `anomalies.md`, or a sibling
  Lens 3 artifact) or was line-verified before writing; the module map makes no
  behavioral claim about an unexcavated unit beyond what those artifacts anchor.
- **Model agreement.** The destructive-reload description in TD-04 matches
  `state-machines.md` diagram 2 (WipedForPostingRun → CurrentRunPosted →
  HistoryMerged); the posting→interest handoff in §2.3 matches BR-006 and
  `state-machines.md` diagrams 1 and 3; the last-account defect TD-05 is the
  "transition never taken" note of diagram 1.
- **Permissions.** TD-02 states exactly what `permissions.md` §4 records (both
  batch money paths: "no check found") and its §3 divergence points feed TD-08
  (unvalidated role copy; the `'U'` 88 never tested at the only enforcement
  point read).
- **Registry ids.** A-ids are the final `retrospec/anomalies.md` numbering
  (A-001…A-197); BR-ids are the merged `retrospec/system/rules.md` numbering
  (BR-001…BR-087). The ADRs under `retrospec/adrs/` link back to the TD rows
  above, as the architecture section's contract requires.
