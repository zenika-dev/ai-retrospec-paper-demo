# interest-calculation — entities

Verbatim names introduced or owned by this unit's files. `retrospec/ledger/canonical.md` does not
exist yet (first unit excavated this run); names recorded verbatim from source.

## Programs

- `CBACT04C` — batch interest calculator program ● [app/cbl/CBACT04C.cbl:23]

## Records / structures owned by this unit

- `TRAN-CAT-BAL-RECORD` — transaction-category balance record (RECLN = 50) ● [app/cpy/CVTRA01Y.cpy:2-4]
  - `TRAN-CAT-KEY` — key group ● [app/cpy/CVTRA01Y.cpy:5]
  - `TRANCAT-ACCT-ID` — account id `PIC 9(11)` ● [app/cpy/CVTRA01Y.cpy:6]
  - `TRANCAT-TYPE-CD` — transaction type code `PIC X(02)` ● [app/cpy/CVTRA01Y.cpy:7]
  - `TRANCAT-CD` — transaction category code `PIC 9(04)` ● [app/cpy/CVTRA01Y.cpy:8]
  - `TRAN-CAT-BAL` — balance `PIC S9(09)V99` ● [app/cpy/CVTRA01Y.cpy:9]
- `DIS-GROUP-RECORD` — disclosure group record (RECLN = 50) ● [app/cpy/CVTRA02Y.cpy:2-4]
  - `DIS-GROUP-KEY` — key group ● [app/cpy/CVTRA02Y.cpy:5]
  - `DIS-ACCT-GROUP-ID` — account group id `PIC X(10)` (values 'A000000000', 'DEFAULT', 'ZEROAPR') ● [app/cpy/CVTRA02Y.cpy:6, app/data/ASCII/discgrp.txt:1-51]
  - `DIS-TRAN-TYPE-CD` — transaction type code `PIC X(02)` ● [app/cpy/CVTRA02Y.cpy:7]
  - `DIS-TRAN-CAT-CD` — transaction category code `PIC 9(04)` ● [app/cpy/CVTRA02Y.cpy:8]
  - `DIS-INT-RATE` — annual interest rate `PIC S9(04)V99` ● [app/cpy/CVTRA02Y.cpy:9]
- FD-level record structures owned by `CBACT04C` ● [app/cbl/CBACT04C.cbl:61-92]: `FD-TRAN-CAT-BAL-RECORD` (with `FD-TRAN-CAT-KEY`), `FD-XREFFILE-REC` (with `FD-XREF-CARD-NUM`, `FD-XREF-CUST-NUM`, `FD-XREF-ACCT-ID`), `FD-DISCGRP-REC` (with `FD-DISCGRP-KEY`), `FD-ACCTFILE-REC` (with `FD-ACCT-ID`), `FD-TRANFILE-REC` (with `FD-TRANS-ID`)

## Working structures owned by `CBACT04C`

- `APPL-RESULT` (88s `APPL-AOK`, `APPL-EOF`) — file-op outcome holder ● [app/cbl/CBACT04C.cbl:133-135]
- `END-OF-FILE` — EOF flag 'N'/'Y' ● [app/cbl/CBACT04C.cbl:137]
- `ABCODE`, `TIMING` — CEE3ABD abend arguments ● [app/cbl/CBACT04C.cbl:138-139, 631-632]
- `COBOL-TS` — CURRENT-DATE decomposition ● [app/cbl/CBACT04C.cbl:141-149]
- `DB2-FORMAT-TS` — 26-char timestamp string ● [app/cbl/CBACT04C.cbl:150]
- `WS-MISC-VARS` — `WS-LAST-ACCT-NUM`, `WS-MONTHLY-INT`, `WS-TOTAL-INT`, `WS-FIRST-TIME` ● [app/cbl/CBACT04C.cbl:166-170]
- `WS-COUNTERS` — `WS-RECORD-COUNT`, `WS-TRANID-SUFFIX` ● [app/cbl/CBACT04C.cbl:171-173]
- `IO-STATUS`, `TWO-BYTES-BINARY`/`TWO-BYTES-ALPHA`, `IO-STATUS-04` — file-status decode helpers ● [app/cbl/CBACT04C.cbl:122-131]
- `EXTERNAL-PARMS` (linkage) — `PARM-LENGTH`, `PARM-DATE` ● [app/cbl/CBACT04C.cbl:176-178]

## Files / datasets owned or used by this unit

- `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` — disclosure-group VSAM KSDS (defined and loaded by this unit's DISCGRP.jcl; KEYS(16 0), RECORDSIZE(50 50)) ● [app/jcl/DISCGRP.jcl:36-41]
- `AWS.M2.CARDDEMO.DISCGRP.PS` — disclosure-group flat source file for REPRO ● [app/jcl/DISCGRP.jcl:56-57]
- `AWS.M2.CARDDEMO.SYSTRAN` — system transaction generation data group; this run creates `(+1)` (LRECL=350) ● [app/jcl/INTCALC.jcl:37-41]
- `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` — transaction-category balance KSDS, read sequentially ● [app/jcl/INTCALC.jcl:27-28]
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` — card/account cross-reference KSDS, read by alternate key ● [app/jcl/INTCALC.jcl:29-30]
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` — alternate-index path for the above (DD XREFFIL1) ● [app/jcl/INTCALC.jcl:31-32]
- `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` — account master KSDS, read and rewritten (balance posting) ● [app/jcl/INTCALC.jcl:33-34]
- `AWS.M2.CARDDEMO.LOADLIB` — load library for the EXEC ● [app/jcl/INTCALC.jcl:23-24]

## Records referenced but declared outside this unit's packet

- `ACCOUNT-RECORD` (copybook CVACT03Y is the xref record; `ACCOUNT-RECORD` is CVACT01Y) ◐ by usage [app/cbl/CBACT04C.cbl:112, 373, 356]; fields used here: `ACCT-GROUP-ID`, `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`, `ACCT-ID` ● [app/cbl/CBACT04C.cbl:210, 352-354, 486] — declarations ○ (outside packet)
- `CARD-XREF-RECORD` (copybook CVACT03Y) ◐ by usage [app/cbl/CBACT04C.cbl:102, 394]; field used here: `XREF-CARD-NUM` ● [app/cbl/CBACT04C.cbl:495] — declaration ○ (outside packet)
- `TRAN-RECORD` (copybook CVTRA05Y) ◐ by usage [app/cbl/CBACT04C.cbl:117, 500]; fields written: `TRAN-ID`, `TRAN-TYPE-CD`, `TRAN-CAT-CD`, `TRAN-SOURCE`, `TRAN-DESC`, `TRAN-AMT`, `TRAN-MERCHANT-ID`, `TRAN-MERCHANT-NAME`, `TRAN-MERCHANT-CITY`, `TRAN-MERCHANT-ZIP`, `TRAN-CARD-NUM`, `TRAN-ORIG-TS`, `TRAN-PROC-TS` ● [app/cbl/CBACT04C.cbl:476-498] — declarations ○ (outside packet)
