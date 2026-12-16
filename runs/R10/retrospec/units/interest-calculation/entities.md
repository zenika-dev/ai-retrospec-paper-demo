# interest-calculation — entities

Verbatim entity/record/dataset names introduced or used by this packet (name + one-line role + defining anchor). `retrospec/ledger/canonical.md` has no entities recorded yet, so no name conflicts to report; the orchestrator merges this list.

## Owned by this unit (defined in packet files)

- `TRAN-CAT-BAL-RECORD` — transaction category balance: balance per (account, transaction type, transaction category) for the cycle; interest base. ● [app/cpy/CVTRA01Y.cpy:4-10]
- `TRAN-CAT-KEY` — key of the above: `TRANCAT-ACCT-ID` + `TRANCAT-TYPE-CD` + `TRANCAT-CD`. ● [app/cpy/CVTRA01Y.cpy:5-8]
- `DIS-GROUP-RECORD` — disclosure group rate: annual interest rate per (account group, transaction type, transaction category). ● [app/cpy/CVTRA02Y.cpy:4-10]
- `DIS-GROUP-KEY` — key of the above: `DIS-ACCT-GROUP-ID` + `DIS-TRAN-TYPE-CD` + `DIS-TRAN-CAT-CD`. ● [app/cpy/CVTRA02Y.cpy:5-8]
- `DEFAULT` (value of `DIS-ACCT-GROUP-ID`) — fallback disclosure group used when an account's group has no row for the type/category. ● [app/cbl/CBACT04C.cbl:437] [app/data/ASCII/discgrp.txt:18-34]
- `ZEROAPR`, `A000000000` (values of `DIS-ACCT-GROUP-ID` in sample data) — zero-rate group and a sample priced group. ◐ decoded from [app/data/ASCII/discgrp.txt:1-17,35-51]
- `CBACT04C` — batch interest calculator program. ● [app/cbl/CBACT04C.cbl:23]
- `INTCALC` — job running CBACT04C. ● [app/jcl/INTCALC.jcl:1,22]
- `DISCGRP` (job) — IDCAMS delete/define/REPRO of the disclosure group KSDS. ● [app/jcl/DISCGRP.jcl:1,22-61]

## Datasets named in the packet

- `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` — transaction category balance file (DD `TCATBALF`). ● [app/jcl/INTCALC.jcl:27-28]
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` — card cross-reference base cluster (DD `XREFFILE`). ● [app/jcl/INTCALC.jcl:29-30]
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` — alternate index path on account id (DD `XREFFIL1`). ● [app/jcl/INTCALC.jcl:31-32]
- `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` — account master (DD `ACCTFILE`, updated). ● [app/jcl/INTCALC.jcl:33-34]
- `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` (+ `.DATA`, `.INDEX`) — disclosure group rates (DD `DISCGRP`). ● [app/jcl/INTCALC.jcl:35-36] [app/jcl/DISCGRP.jcl:36,46,48]
- `AWS.M2.CARDDEMO.DISCGRP.PS` — flat source of the rate table (REPRO input). ● [app/jcl/DISCGRP.jcl:56-57]
- `AWS.M2.CARDDEMO.SYSTRAN(+1)` — GDG of system-generated (interest) transactions, LRECL 350 (DD `TRANSACT`). ● [app/jcl/INTCALC.jcl:37-41]
- `AWS.M2.CARDDEMO.LOADLIB` — STEPLIB. ● [app/jcl/INTCALC.jcl:23-24]

## Referenced, owned by other units (fields read/written here)

- `ACCOUNT-RECORD` — account entity (RECLN 300); `ACCT-GROUP-ID` read, `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT` written. ● [app/cpy/CVACT01Y.cpy:4-17] [app/cbl/CBACT04C.cbl:210,352-354]
- `CARD-XREF-RECORD` — card cross-reference (RECLN 50); `XREF-CARD-NUM` read via alternate key `XREF-ACCT-ID`. ● [app/cpy/CVACT03Y.cpy:4-8] [app/cbl/CBACT04C.cbl:394-395,495]
- `TRAN-RECORD` — transaction record (RECLN 350); written in full for each interest posting. ● [app/cpy/CVTRA05Y.cpy:4-18] [app/cbl/CBACT04C.cbl:500]
- Interest transaction classification values: `TRAN-TYPE-CD = '01'`, `TRAN-CAT-CD = '05'`, `TRAN-SOURCE = 'System'`. ● [app/cbl/CBACT04C.cbl:482-484]
