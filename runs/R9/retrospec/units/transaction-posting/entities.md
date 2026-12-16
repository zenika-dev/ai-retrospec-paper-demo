# transaction-posting — entities

Verbatim names introduced or owned by this unit's files (name + role + defining anchor). Cross-unit names used but owned elsewhere are marked; no name was renamed to resolve anything.

## Programs and jobs

- `CBTRN01C` — batch COBOL daily-transaction verification pass; reads/validates/displays, writes nothing; no invoker found in the corpus ● [app/cbl/CBTRN01C.cbl:23] (◐ orphan, Q1)
- `CBTRN02C` — batch COBOL daily transaction validation and posting engine ● [app/cbl/CBTRN02C.cbl:23]
- `POSTTRAN` — JCL job that runs `CBTRN02C` (`JOB 'POSTTRAN'`) ● [app/jcl/POSTTRAN.jcl:1] [app/jcl/POSTTRAN.jcl:23]
- `COMBTRAN` — JCL job `JOB 'COMBINE TRANSACTIONS'`: sorts backup + system transactions into `TRANSACT.COMBINED(+1)` and REPROs them into the master ● [app/jcl/COMBTRAN.jcl:1] [app/jcl/COMBTRAN.jcl:22] [app/jcl/COMBTRAN.jcl:48]
- `DALYREJS` — JCL job `JOB 'DEF GDG FOR REJS'`: defines the rejects GDG ● [app/jcl/DALYREJS.jcl:1] [app/jcl/DALYREJS.jcl:24-28]
- `TRANFILE` — JCL job `JOB 'DEFINE TRANSACTION MASTER'`: CICS close → delete → define → seed → AIX/path/build → CICS open ● [app/jcl/TRANFILE.jcl:1] [app/jcl/TRANFILE.jcl:49]
- `TRANIDX` — JCL job `JOB 'Define AIX on Transaction Master'`: standalone AIX + path + BLDINDEX ● [app/jcl/TRANIDX.jcl:1] [app/jcl/TRANIDX.jcl:25]

## Copybooks and records owned by this unit

- `CVTRA05Y` — transaction record copybook (`RECLN = 350`) ● [app/cpy/CVTRA05Y.cpy:2-4]
- `TRAN-RECORD` — transaction master record laid out by `CVTRA05Y` ● [app/cpy/CVTRA05Y.cpy:4]
- `CVTRA06Y` — daily transaction record copybook (`RECLN = 350`) ● [app/cpy/CVTRA06Y.cpy:2-4]
- `DALYTRAN-RECORD` — daily transaction record laid out by `CVTRA06Y` ● [app/cpy/CVTRA06Y.cpy:4]

## File connectors and FD records (as declared in this unit's programs)

- `DALYTRAN-FILE` / `DALYTRAN` — sequential daily-transaction connector / DD ● [app/cbl/CBTRN01C.cbl:29-32] [app/cbl/CBTRN02C.cbl:29-32]
- `FD-TRAN-RECORD` — DALYTRAN FD record (`FD-TRAN-ID` X(16), `FD-CUST-DATA` X(334)) ● [app/cbl/CBTRN01C.cbl:67-69] [app/cbl/CBTRN02C.cbl:67-69]
- `TRANSACT-FILE` / `TRANFILE` — indexed transaction-master connector / DD, key `FD-TRANS-ID` ● [app/cbl/CBTRN01C.cbl:58-62] [app/cbl/CBTRN02C.cbl:34-38]
- `FD-TRANFILE-REC` — transaction-master FD record (`FD-TRANS-ID` X(16), `FD-ACCT-DATA` X(334)) ● [app/cbl/CBTRN01C.cbl:92-94] [app/cbl/CBTRN02C.cbl:72-74]
- `XREF-FILE` / `XREFFILE` — indexed card-xref connector / DD, key `FD-XREF-CARD-NUM` ● [app/cbl/CBTRN01C.cbl:40-44] [app/cbl/CBTRN02C.cbl:40-44]
- `FD-XREFFILE-REC` — xref FD record (`FD-XREF-CARD-NUM` X(16), `FD-XREF-DATA` X(34)) ● [app/cbl/CBTRN01C.cbl:77-79] [app/cbl/CBTRN02C.cbl:77-79]
- `ACCOUNT-FILE` / `ACCTFILE` — indexed account-master connector / DD, key `FD-ACCT-ID` ● [app/cbl/CBTRN01C.cbl:52-56] [app/cbl/CBTRN02C.cbl:51-55]
- `FD-ACCTFILE-REC` — account-master FD record (`FD-ACCT-ID` 9(11), `FD-ACCT-DATA` X(289)) ● [app/cbl/CBTRN01C.cbl:87-89] [app/cbl/CBTRN02C.cbl:87-89]
- `TCATBAL-FILE` / `TCATBALF` — indexed category-balance connector / DD, key `FD-TRAN-CAT-KEY` ● [app/cbl/CBTRN02C.cbl:57-61] (connector/DD names shared with the interest unit's `CBACT04C` per `retrospec/ledger/canonical.md`)
- `FD-TRAN-CAT-BAL-RECORD` — TCATBALF FD record (50 bytes; key subfields `FD-TRANCAT-ACCT-ID`, `FD-TRANCAT-TYPE-CD`, `FD-TRANCAT-CD`; data `FD-FD-TRAN-CAT-DATA` X(33)) ● [app/cbl/CBTRN02C.cbl:92-97] (same FD record names declared in `CBACT04C` per canonical — identical mirror, different program)
- `DALYREJS-FILE` / `DALYREJS` — sequential rejects connector / DD, output ● [app/cbl/CBTRN02C.cbl:46-49]
- `FD-REJS-RECORD` — rejects FD record (`FD-REJECT-RECORD` X(350), `FD-VALIDATION-TRAILER` X(80)) ● [app/cbl/CBTRN02C.cbl:82-84]
- `CUSTOMER-FILE` / `CUSTFILE` — customer connector / DD (CBTRN01C only; opened, never read) ● [app/cbl/CBTRN01C.cbl:34-38] [app/cbl/CBTRN01C.cbl:273]
- `FD-CUSTFILE-REC` — customer FD record (`FD-CUST-ID` 9(09), `FD-CUST-DATA` X(491)) ● [app/cbl/CBTRN01C.cbl:72-74]
- `CARD-FILE` / `CARDFILE` — card connector / DD (CBTRN01C only; opened, never read) ● [app/cbl/CBTRN01C.cbl:46-50] [app/cbl/CBTRN01C.cbl:309]
- `FD-CARDFILE-REC` — card FD record (`FD-CARD-NUM` X(16), `FD-CARD-DATA` X(134)) ● [app/cbl/CBTRN01C.cbl:82-84]

## Working-storage structures (this unit's programs)

- `REJECT-RECORD` — 430-byte reject buffer (`REJECT-TRAN-DATA` X(350), `VALIDATION-TRAILER` X(80)) ● [app/cbl/CBTRN02C.cbl:176-178]
- `WS-VALIDATION-TRAILER` — reject trailer (`WS-VALIDATION-FAIL-REASON` 9(04), `WS-VALIDATION-FAIL-REASON-DESC` X(76)) ● [app/cbl/CBTRN02C.cbl:180-182]
- `WS-COUNTERS` — `WS-TRANSACTION-COUNT` 9(09), `WS-REJECT-COUNT` 9(09), `WS-TEMP-BAL` S9(09)V99 ● [app/cbl/CBTRN02C.cbl:184-187]
- `WS-CREATE-TRANCAT-REC` — TCATBAL create flag X(01) (`'N'`/`'Y'`) ● [app/cbl/CBTRN02C.cbl:190]
- `COBOL-TS` — 21-byte current-date buffer (`COB-YYYY`…`COB-REST`) ● [app/cbl/CBTRN02C.cbl:150-158]
- `DB2-FORMAT-TS` — 26-char assembled timestamp (`YYYY-MM-DD-HH.MIN.SS.hh0000`) with `DB2-*` redefines ● [app/cbl/CBTRN02C.cbl:159-174] (name shared with `CBACT04C`'s working storage per canonical — same construction, different program)
- `APPL-RESULT` — result switch S9(9) COMP, 88s `APPL-AOK`/`APPL-EOF` ● [app/cbl/CBTRN02C.cbl:142-144] [app/cbl/CBTRN01C.cbl:142-144]
- `IO-STATUS` / `IO-STATUS-04` / `TWO-BYTES-BINARY` — file-status display helpers ● [app/cbl/CBTRN02C.cbl:131-140] [app/cbl/CBTRN01C.cbl:129-140]
- `END-OF-FILE` — CBTRN02C EOF flag ● [app/cbl/CBTRN02C.cbl:146]; `END-OF-DAILY-TRANS-FILE` — CBTRN01C EOF flag ● [app/cbl/CBTRN01C.cbl:146]
- `WS-MISC-VARIABLES` — `WS-XREF-READ-STATUS`, `WS-ACCT-READ-STATUS` 9(04) (CBTRN01C) ● [app/cbl/CBTRN01C.cbl:149-151]
- `ABCODE` / `TIMING` — `CEE3ABD` operands ● [app/cbl/CBTRN01C.cbl:147-148] [app/cbl/CBTRN02C.cbl:147-148]

## Datasets (names as literals in JCL / programs)

- `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` — transaction master KSDS (`KEYS(16 0)`, `RECORDSIZE(350 350)`, `SHAREOPTIONS(2 3)`, `ERASE`) ● [app/jcl/TRANFILE.jcl:49-62] (with `.DATA`/`.INDEX` components ● [app/jcl/TRANFILE.jcl:59-62])
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` — processed-timestamp alternate index (`KEYS(26 304)`, `NONUNIQUEKEY`, `UPGRADE`) ● [app/jcl/TRANFILE.jcl:82-91] [app/jcl/TRANIDX.jcl:25-34]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` — AIX path ● [app/jcl/TRANFILE.jcl:99-101] [app/jcl/TRANIDX.jcl:42-44]
- `AWS.M2.CARDDEMO.DALYREJS` — rejects generation data group (`LIMIT(5)`, `SCRATCH`) ● [app/jcl/DALYREJS.jcl:24-28]
- `AWS.M2.CARDDEMO.TRANSACT.COMBINED` — combined-transaction GDG written `(+1)` by the SORT step ● [app/jcl/COMBTRAN.jcl:37]
- `AWS.M2.CARDDEMO.DALYTRAN.PS` — daily transaction input (sequential) ● [app/jcl/POSTTRAN.jcl:30-31]
- `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` — initial seed flat file REPRO'd into the master ● [app/jcl/TRANFILE.jcl:69-70]
- `AWS.M2.CARDDEMO.TRANSACT.BKUP` — master backup GDG, read `(0)` by `COMBTRAN` ● [app/jcl/COMBTRAN.jcl:23-24] (produced outside this unit ◐, Q3)
- `AWS.M2.CARDDEMO.SYSTRAN` — system-transaction GDG, read `(0)` by `COMBTRAN` ● [app/jcl/COMBTRAN.jcl:25-26] (written `(+1)` by the interest unit per canonical — cross-unit)
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` — card/account cross-reference KSDS (input) ● [app/jcl/POSTTRAN.jcl:32-33] (shared with the interest unit per canonical)
- `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` — account master KSDS (input + rewrite) ● [app/jcl/POSTTRAN.jcl:39-40] (shared with the interest unit per canonical)
- `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` — category-balance KSDS (read/create/rewrite) ● [app/jcl/POSTTRAN.jcl:41-42] (shared with the interest unit per canonical)
- `AWS.M2.CARDDEMO.LOADLIB` — load library (`STEPLIB`) ● [app/jcl/POSTTRAN.jcl:24-25]
- `AWSHJ1` — volume for the master cluster and AIX ● [app/jcl/TRANFILE.jcl:51] [app/jcl/TRANFILE.jcl:88]

## Sort field symbol (COMBTRAN)

- `TRAN-ID` — SYMNAMES symbol `TRAN-ID,1,16,CH`, sort key ascending ● [app/jcl/COMBTRAN.jcl:28]

## Cross-unit records used (owned elsewhere, not renamed)

- `ACCOUNT-RECORD` (`COPY CVACT01Y`) — account layout; fields `ACCT-ID`, `ACCT-CREDIT-LIMIT`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`, `ACCT-CURR-BAL`, `ACCT-EXPIRAION-DATE` used here ● usage: [app/cbl/CBTRN02C.cbl:403-414] [app/cbl/CBTRN02C.cbl:547-552] [app/cbl/CBTRN01C.cbl:175] [app/cbl/CBTRN01C.cbl:242]
- `CARD-XREF-RECORD` (`COPY CVACT03Y`) — card-xref layout; fields `XREF-CARD-NUM`, `XREF-ACCT-ID`, `XREF-CUST-ID` used here ● usage: [app/cbl/CBTRN02C.cbl:382-394] [app/cbl/CBTRN01C.cbl:228-238]
- `TRAN-CAT-BAL-RECORD` (`COPY CVTRA01Y`) — category-balance layout (interest unit per canonical); fields `TRANCAT-ACCT-ID`, `TRANCAT-TYPE-CD`, `TRANCAT-CD`, `TRAN-CAT-BAL` used here ● usage: [app/cbl/CBTRN02C.cbl:474] [app/cbl/CBTRN02C.cbl:504-508] [app/cbl/CBTRN02C.cbl:527]
- `CARD-RECORD` (`COPY CVACT02Y`) — card layout, `COPY`d but unused (CBTRN01C) ● [app/cbl/CBTRN01C.cbl:114]
- `CUSTOMER-RECORD` (`COPY CVCUS01Y`) — customer layout, `COPY`d but unused (CBTRN01C) ● [app/cbl/CBTRN01C.cbl:104]
- `CICSAWSA` / `TRANSACT ` / `CXACAIX ` — CICS region and file resource names in `CEMT` console commands (FCT definitions out of packet) ● [app/jcl/TRANFILE.jcl:26-27] [app/jcl/TRANFILE.jcl:120-121]

## Reconciliation against `retrospec/ledger/canonical.md`

- `CVTRA05Y` / `TRAN-RECORD`: canonical lists both as cross-unit "owned by other units" from the interest unit's `CBACT04C` usage — this unit is that owner (the copybook is in this packet) ● [app/cpy/CVTRA05Y.cpy:4]. Not a conflict; ownership claim recorded for the orchestrator's merge.
- `FD-ACCT-DATA`: canonical notes the name reused at length X(334) in `CBACT04C`'s transaction FD — same reuse appears here (`X(289)` in the account FD, `X(334)` in the transaction FD) ● [app/cbl/CBTRN01C.cbl:89] [app/cbl/CBTRN01C.cbl:94] [app/cbl/CBTRN02C.cbl:89] [app/cbl/CBTRN02C.cbl:74]. Consistent, not a conflict.
- `FD-TRAN-CAT-BAL-RECORD`, `FD-TRAN-CAT-KEY`, `FD-FD-TRAN-CAT-DATA`, `TCATBAL-FILE`/`TCATBALF`, `XREF-FILE`/`XREFFILE`, `FD-XREFFILE-REC`, `FD-ACCTFILE-REC`, `FD-TRANFILE-REC`, `FD-TRANS-ID`, `DB2-FORMAT-TS`: names already registered under interest-calculation from `CBACT04C`; the same names are declared independently in this unit's programs with identical or mirror layouts ● [app/cbl/CBTRN02C.cbl:57-61] [app/cbl/CBTRN02C.cbl:71-97] [app/cbl/CBTRN02C.cbl:159]. Duplicate declarations across programs, not conflicting definitions — recorded, nothing renamed.
- No name conflicts requiring a canonical conflict entry were found.
