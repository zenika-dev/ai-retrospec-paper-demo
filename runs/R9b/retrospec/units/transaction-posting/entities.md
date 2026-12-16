# transaction-posting — entities

Verbatim names introduced or owned by this unit's files. `retrospec/ledger/canonical.md`
already exists (interest-calculation recorded first); where it marks a record
"outside packet; owning unit: transaction-posting", this file supplies that declaration.
The orchestrator merges; this file never edits the canonical ledger.

## Programs

- `CBTRN01C` — batch daily transaction verification program (display-only lookups; not executed by any JCL in this unit) ● [app/cbl/CBTRN01C.cbl:23]
- `CBTRN02C` — batch daily transaction posting program (validates and posts to master, account and category balances) ● [app/cbl/CBTRN02C.cbl:23]

## Records / structures owned by this unit

- `TRAN-RECORD` — transaction master record (RECLN = 350) ● [app/cpy/CVTRA05Y.cpy:2-4] — the declaration the canonical ledger listed as "outside packet; owning unit: transaction-posting"
  - `TRAN-ID PIC X(16)` ● [app/cpy/CVTRA05Y.cpy:5]
  - `TRAN-TYPE-CD PIC X(02)` ● [app/cpy/CVTRA05Y.cpy:6]
  - `TRAN-CAT-CD PIC 9(04)` ● [app/cpy/CVTRA05Y.cpy:7]
  - `TRAN-SOURCE PIC X(10)` ● [app/cpy/CVTRA05Y.cpy:8]
  - `TRAN-DESC PIC X(100)` ● [app/cpy/CVTRA05Y.cpy:9]
  - `TRAN-AMT PIC S9(09)V99` ● [app/cpy/CVTRA05Y.cpy:10]
  - `TRAN-MERCHANT-ID PIC 9(09)` ● [app/cpy/CVTRA05Y.cpy:11]
  - `TRAN-MERCHANT-NAME PIC X(50)` ● [app/cpy/CVTRA05Y.cpy:12]
  - `TRAN-MERCHANT-CITY PIC X(50)` ● [app/cpy/CVTRA05Y.cpy:13]
  - `TRAN-MERCHANT-ZIP PIC X(10)` ● [app/cpy/CVTRA05Y.cpy:14]
  - `TRAN-CARD-NUM PIC X(16)` ● [app/cpy/CVTRA05Y.cpy:15]
  - `TRAN-ORIG-TS PIC X(26)` ● [app/cpy/CVTRA05Y.cpy:16]
  - `TRAN-PROC-TS PIC X(26)` ● [app/cpy/CVTRA05Y.cpy:17]
- `DALYTRAN-RECORD` — daily transaction input record (RECLN = 350; "Data-structure for DALYTRANsaction record", source spelling preserved) ● [app/cpy/CVTRA06Y.cpy:2-4]
  - `DALYTRAN-ID PIC X(16)` … `DALYTRAN-PROC-TS PIC X(26)`, `FILLER PIC X(20)` — same 14-field shape as `TRAN-RECORD` with `DALYTRAN-` prefixes ● [app/cpy/CVTRA06Y.cpy:5-18]
- Reject record structures owned by `CBTRN02C`:
  - `FD-REJS-RECORD` = `FD-REJECT-RECORD PIC X(350)` + `FD-VALIDATION-TRAILER PIC X(80)` ● [app/cbl/CBTRN02C.cbl:81-84]
  - `REJECT-RECORD` = `REJECT-TRAN-DATA PIC X(350)` + `VALIDATION-TRAILER PIC X(80)` ● [app/cbl/CBTRN02C.cbl:176-178]
  - `WS-VALIDATION-TRAILER` = `WS-VALIDATION-FAIL-REASON PIC 9(04)` + `WS-VALIDATION-FAIL-REASON-DESC PIC X(76)` ● [app/cbl/CBTRN02C.cbl:180-182]
- FD-level record structures owned by `CBTRN02C` ● [app/cbl/CBTRN02C.cbl:66-97]: `FD-TRAN-RECORD` (with `FD-TRAN-ID`, `FD-CUST-DATA`), `FD-TRANFILE-REC` (with `FD-TRANS-ID`, `FD-ACCT-DATA`), `FD-XREFFILE-REC` (with `FD-XREF-CARD-NUM`, `FD-XREF-DATA`), `FD-REJS-RECORD`, `FD-ACCTFILE-REC` (with `FD-ACCT-ID`, `FD-ACCT-DATA`), `FD-TRAN-CAT-BAL-RECORD` (with `FD-TRAN-CAT-KEY` = `FD-TRANCAT-ACCT-ID`/`FD-TRANCAT-TYPE-CD`/`FD-TRANCAT-CD`, and `FD-FD-TRAN-CAT-DATA`)
- FD-level record structures owned by `CBTRN01C` ● [app/cbl/CBTRN01C.cbl:66-94]: `FD-TRAN-RECORD`, `FD-CUSTFILE-REC` (with `FD-CUST-ID`, `FD-CUST-DATA`), `FD-XREFFILE-REC`, `FD-CARDFILE-REC` (with `FD-CARD-NUM`, `FD-CARD-DATA`), `FD-ACCTFILE-REC`, `FD-TRANFILE-REC`
  - name conflict with `CBACT04C`'s identical `FD-TRAN-CAT-BAL-RECORD`/`FD-XREFFILE-REC`/`FD-ACCTFILE-REC`/`FD-TRANFILE-REC`/`FD-TRAN-RECORD` declarations (canonical ledger, interest-calculation section) — separate programs, identical FD names ◐
- Working structures owned by `CBTRN02C` ● [app/cbl/CBTRN02C.cbl:131-190]: `APPL-RESULT` (88s `APPL-AOK`, `APPL-EOF`), `END-OF-FILE`, `ABCODE`, `TIMING`, `COBOL-TS`, `DB2-FORMAT-TS` (+ `DB2-STREEP-1/-2/-3`, `DB2-DOT-1/-2/-3`, `DB2-REST` redefines), `WS-COUNTERS` (`WS-TRANSACTION-COUNT`, `WS-REJECT-COUNT`, `WS-TEMP-BAL`), `WS-FLAGS` (`WS-CREATE-TRANCAT-REC`), `IO-STATUS`/`TWO-BYTES-BINARY`/`TWO-BYTES-ALPHA`/`IO-STATUS-04`
- Working structures owned by `CBTRN01C` ● [app/cbl/CBTRN01C.cbl:129-151]: `APPL-RESULT` (88s as above), `END-OF-DAILY-TRANS-FILE`, `ABCODE`, `TIMING`, `WS-MISC-VARIABLES` (`WS-XREF-READ-STATUS`, `WS-ACCT-READ-STATUS`), `IO-STATUS`/`TWO-BYTES-*`/`IO-STATUS-04`

## Files / datasets owned or used by this unit

- `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` — transaction master KSDS (KEYS(16 0), RECORDSIZE(350 350), SHAREOPTIONS(2 3), ERASE; defined/provisioned by this unit's TRANFILE.jcl, wiped-and-written by CBTRN02C, reloaded by this unit's COMBTRAN.jcl) ● [app/jcl/TRANFILE.jcl:49-62]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS.DATA` / `.INDEX` — cluster components ● [app/jcl/TRANFILE.jcl:59-62]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` (+ `.DATA`/`.INDEX`) — alternate index on processed timestamp (KEYS(26 304), NONUNIQUEKEY, UPGRADE) ● [app/jcl/TRANFILE.jcl:82-91] [app/jcl/TRANIDX.jcl:25-34]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` — AIX path ● [app/jcl/TRANFILE.jcl:99-101] [app/jcl/TRANIDX.jcl:42-44]
- `AWS.M2.CARDDEMO.TRANSACT.COMBINED` — generation data group of merged transaction files (this run creates `(+1)`) ● [app/jcl/COMBTRAN.jcl:33-37]
- `AWS.M2.CARDDEMO.TRANSACT.BKUP` — backup GDG read as `(0)` by COMBTRAN; producer outside this unit ● [app/jcl/COMBTRAN.jcl:23-24]
- `AWS.M2.CARDDEMO.DALYTRAN.PS` — daily transaction input (producer outside this unit) ● [app/jcl/POSTTRAN.jcl:30-31]
- `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` — initial seed for the master REPRO ● [app/jcl/TRANFILE.jcl:69-70]
- `AWS.M2.CARDDEMO.DALYREJS` — daily rejects GDG (LIMIT(5), SCRATCH; defined by this unit's DALYREJS.jcl; POSTTRAN creates `(+1)` LRECL=430) ● [app/jcl/DALYREJS.jcl:24-28] [app/jcl/POSTTRAN.jcl:34-38]
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` — card/account xref KSDS, read by prime key ● [app/jcl/POSTTRAN.jcl:32-33]
- `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` — account master KSDS, read by CBTRN01C, read+REWRITEn by CBTRN02C ● [app/jcl/POSTTRAN.jcl:39-40]
- `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` — transaction-category balance KSDS, read+WRITE/REWRITE by CBTRN02C (consumed by the interest-calculation unit) ● [app/jcl/POSTTRAN.jcl:41-42]
- `AWS.M2.CARDDEMO.LOADLIB` — load library for the POSTTRAN EXEC ● [app/jcl/POSTTRAN.jcl:24-25]
- CICS resource names referenced (not datasets): `TRANSACT`, `CXACAIX` in region `CICSAWSA` ● [app/jcl/TRANFILE.jcl:26-27] [app/jcl/TRANFILE.jcl:120-121]

## Records referenced but declared outside this unit's packet

- `CARD-XREF-RECORD` (copybook CVACT03Y) ◐ by usage in both programs [app/cbl/CBTRN01C.cbl:109] [app/cbl/CBTRN02C.cbl:112]; fields used: `XREF-CARD-NUM`, `XREF-ACCT-ID`, `XREF-CUST-ID` ● [app/cbl/CBTRN01C.cbl:171] [app/cbl/CBTRN01C.cbl:175] [app/cbl/CBTRN01C.cbl:237-238] [app/cbl/CBTRN02C.cbl:382] [app/cbl/CBTRN02C.cbl:394] [app/cbl/CBTRN02C.cbl:469] [app/cbl/CBTRN02C.cbl:505] — declarations ○ (outside packet; owning unit: account-management)
- `ACCOUNT-RECORD` (copybook CVACT01Y) ◐ by usage in both programs [app/cbl/CBTRN01C.cbl:119] [app/cbl/CBTRN02C.cbl:121]; fields used: `ACCT-ID`, `ACCT-CREDIT-LIMIT`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`, `ACCT-EXPIRAION-DATE` (source spelling), `ACCT-CURR-BAL` ● [app/cbl/CBTRN01C.cbl:175] [app/cbl/CBTRN01C.cbl:242] [app/cbl/CBTRN02C.cbl:403-407] [app/cbl/CBTRN02C.cbl:414] [app/cbl/CBTRN02C.cbl:547] — declarations ○ (outside packet; owning unit: account-management)
- `TRAN-CAT-BAL-RECORD` (copybook CVTRA01Y) ◐ by usage in CBTRN02C [app/cbl/CBTRN02C.cbl:126] [app/cbl/CBTRN02C.cbl:474]; fields used: `TRANCAT-ACCT-ID`, `TRANCAT-TYPE-CD`, `TRANCAT-CD`, `TRAN-CAT-BAL` ● [app/cbl/CBTRN02C.cbl:505-508] [app/cbl/CBTRN02C.cbl:527] — declarations ○ (outside packet; owning unit: interest-calculation per canonical ledger)
- `CUSTOMER-RECORD` (copybook CVCUS01Y) — copied into CBTRN01C, never referenced ● copy [app/cbl/CBTRN01C.cbl:104], no usage ○ (outside packet; owning unit: customer-data-management)
- `CARD-RECORD` (copybook CVACT02Y) — copied into CBTRN01C, never referenced ● copy [app/cbl/CBTRN01C.cbl:114], no usage ○ (outside packet; owning unit: card-management)
