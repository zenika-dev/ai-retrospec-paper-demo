# Data dictionary — interest-calculation

All types in native COBOL `PIC` notation, verbatim. Only fields provable in this
unit's six files are listed; fields that live in non-packet copybooks are flagged
`○` for their layout.

## Files this unit reads / writes (SELECT clauses, `app/cbl/CBACT04C.cbl`)

| SELECT name | ASSIGN | ORGANIZATION | ACCESS | RECORD KEY | OPEN | JCL DSN |
|---|---|---|---|---|---|---|
| `TCATBAL-FILE` | `TCATBALF` | INDEXED | SEQUENTIAL | `FD-TRAN-CAT-KEY` | INPUT | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` [app/jcl/INTCALC.jcl:27-28] |
| `XREF-FILE` | `XREFFILE` | INDEXED | RANDOM | `FD-XREF-CARD-NUM` (alt `FD-XREF-ACCT-ID`) | INPUT | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` [app/jcl/INTCALC.jcl:29-30] |
| `ACCOUNT-FILE` | `ACCTFILE` | INDEXED | RANDOM | `FD-ACCT-ID` | **I-O** (rewritten) | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` [app/jcl/INTCALC.jcl:33-34] |
| `DISCGRP-FILE` | `DISCGRP` | INDEXED | RANDOM | `FD-DISCGRP-KEY` | INPUT | `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` [app/jcl/INTCALC.jcl:35-36] |
| `TRANSACT-FILE` | `TRANSACT` | SEQUENTIAL | SEQUENTIAL | (none) | OUTPUT | `AWS.M2.CARDDEMO.SYSTRAN(+1)`, RECFM=F, LRECL=350 [app/jcl/INTCALC.jcl:37-41] |

[app/cbl/CBACT04C.cbl:28-32, 34-39, 41-45, 47-51, 53-56]

> The table lists the **five** `ASSIGN`ed data sets the program's `SELECT`
> names bind to. The `INTCALC` step actually carries **nine** DD statements
> [app/jcl/INTCALC.jcl:22-41]: those five, **plus** a sixth data set `XREFFIL1`
> (`…CARDXREF.VSAM.AIX.PATH`) — the VSAM alternate-index path that pairs with
> `XREFFILE` [app/jcl/INTCALC.jcl:31-32] — and the three **environment** DDs
> `STEPLIB` [app/jcl/INTCALC.jcl:23-24], `SYSPRINT`
> [app/jcl/INTCALC.jcl:25], `SYSOUT` [app/jcl/INTCALC.jcl:26], which are
> run-environment and not program files. ●

## `TRAN-CAT-BAL-RECORD` (input interest base; defined in `CVTRA01Y`)

RECLN 50 (comment [app/cpy/CVTRA01Y.cpy:2]).

| Field | PIC | Len | Role / anchor |
|---|---|---|---|
| `TRAN-CAT-KEY` (group) | — | 17 | key group [app/cpy/CVTRA01Y.cpy:5] |
| `TRANCAT-ACCT-ID` | `PIC 9(11)` | 11 | account id; drives account grouping [app/cpy/CVTRA01Y.cpy:6][app/cbl/CBACT04C.cbl:194] |
| `TRANCAT-TYPE-CD` | `PIC X(02)` | 2 | transaction type code; part of DG key [app/cpy/CVTRA01Y.cpy:7][app/cbl/CBACT04C.cbl:212] |
| `TRANCAT-CD` | `PIC 9(04)` | 4 | transaction category code; part of DG key [app/cpy/CVTRA01Y.cpy:8][app/cbl/CBACT04C.cbl:211] |
| `TRAN-CAT-BAL` | `PIC S9(09)V99` | 11 | **interest base**; the balance multiplied in the formula [app/cpy/CVTRA01Y.cpy:9][app/cbl/CBACT04C.cbl:464-465] |
| `FILLER` | `PIC X(22)` | 22 | padding [app/cpy/CVTRA01Y.cpy:10] |

> The program's own `FD TCATBAL-FILE` declaration is narrower/different
> (`FD-TRAN-CAT-KEY` = `9(11)`+`X(02)`+`9(04)`, data `PIC X(33)`)
> [app/cbl/CBACT04C.cbl:61-67]; the program reads **into** `TRAN-CAT-BAL-RECORD`
> [app/cbl/CBACT04C.cbl:326]. Both are in-packet.

## `DIS-GROUP-RECORD` (rate table; defined in `CVTRA02Y`)

RECLN 50 (comment [app/cpy/CVTRA02Y.cpy:3]).

| Field | PIC | Len | Role / anchor |
|---|---|---|---|
| `DIS-GROUP-KEY` (group) | — | 16 | key group [app/cpy/CVTRA02Y.cpy:5] |
| `DIS-ACCT-GROUP-ID` | `PIC X(10)` | 10 | disclosure group id; compared against `ACCT-GROUP-ID` / `'DEFAULT'` [app/cpy/CVTRA02Y.cpy:6][app/cbl/CBACT04C.cbl:437] |
| `DIS-TRAN-TYPE-CD` | `PIC X(02)` | 2 | transaction type; key component [app/cpy/CVTRA02Y.cpy:7] |
| `DIS-TRAN-CAT-CD` | `PIC 9(04)` | 4 | transaction category; key component [app/cpy/CVTRA02Y.cpy:8] |
| `DIS-INT-RATE` | `PIC S9(04)V99` | 6 | **annual % rate** used in `(bal×rate)/1200` [app/cpy/CVTRA02Y.cpy:9][app/cbl/CBACT04C.cbl:416-465] |
| `FILLER` | `PIC X(28)` | 28 | padding [app/cpy/CVTRA02Y.cpy:10] |

Data (flat table loaded → VSAM): [app/data/ASCII/discgrp.txt:1-51]. Key length
16 confirmed by IDCAMS `KEYS(16 0)` [app/jcl/DISCGRP.jcl:40]. Record size 50 by
`RECORDSIZE(50 50)` [app/jcl/DISCGRP.jcl:41].

## `DISCGRP-FILE` `FD` decl (program-local)

| Field | PIC | Len | anchor |
|---|---|---|---|
| `FD-DISCGRP-KEY` | — | 16 | [app/cbl/CBACT04C.cbl:76-81] |
| `FD-DIS-ACCT-GROUP-ID` | `PIC X(10)` | 10 | [app/cbl/CBACT04C.cbl:79] |
| `FD-DIS-TRAN-TYPE-CD` | `PIC X(02)` | 2 | [app/cbl/CBACT04C.cbl:80] |
| `FD-DIS-TRAN-CAT-CD` | `PIC 9(04)` | 4 | [app/cbl/CBACT04C.cbl:81] |
| `FD-DISCGRP-DATA` | `PIC X(34)` | 34 | [app/cbl/CBACT04C.cbl:82] |

## `XREF-FILE` `FD` decl (card ↔ account reverse index)

| Field | PIC | Len | anchor |
|---|---|---|---|
| `FD-XREF-CARD-NUM` | `PIC X(16)` | 16 | primary key [app/cbl/CBACT04C.cbl:71] |
| `FD-XREF-CUST-NUM` | `PIC 9(09)` | 9 | [app/cbl/CBACT04C.cbl:72] |
| `FD-XREF-ACCT-ID` | `PIC 9(11)` | 11 | **alternate key** used to fetch by account [app/cbl/CBACT04C.cbl:73, 38, 395] |
| `FD-XREF-FILLER` | `PIC X(14)` | 14 | [app/cbl/CBACT04C.cbl:74] |

The program reads into `CARD-XREF-RECORD` and copies out `XREF-CARD-NUM`
[app/cbl/CBACT04C.cbl:394-395, 495]; the layout of `CARD-XREF-RECORD` /
`XREF-CARD-NUM` lives in the non-packet copybook `CVACT03Y` (`COPY CVACT03Y`
[app/cbl/CBACT04C.cbl:102]) → ○ for that record's own definition.

## `ACCOUNT-FILE` `FD` decl (written back)

| Field | PIC | Len | anchor |
|---|---|---|---|
| `FD-ACCT-ID` | `PIC 9(11)` | 11 | key [app/cbl/CBACT04C.cbl:86] |
| `FD-ACCT-DATA` | `PIC X(289)` | 289 | [app/cbl/CBACT04C.cbl:87] |

Program reads INTO `ACCOUNT-RECORD` and REWRITES from it [app/cbl/CBACT04C.cbl:373, 356].
Fields touched are `ACCT-GROUP-ID`, `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`,
`ACCT-CURR-CYC-DEBIT` [app/cbl/CBACT04C.cbl:210, 352-354] — all defined in the
non-packet copybook `CVACT01Y` (`COPY CVACT01Y` [app/cbl/CBACT04C.cbl:112]) →
○ for their PIC/offset/type.

## `TRANSACT-FILE` `FD` decl (output settlement records)

| Field | PIC | Len | anchor |
|---|---|---|---|
| `FD-TRANS-ID` | `PIC X(16)` | 16 | [app/cbl/CBACT04C.cbl:91] |
| `FD-ACCT-DATA` | `PIC X(334)` | 334 | [app/cbl/CBACT04C.cbl:92] |

`FD-TRANFILE-REC` = `FD-TRANS-ID` + `FD-ACCT-DATA` (16+334 = 350 = LRECL in JCL
[app/jcl/INTCALC.jcl:39]). Written via `WRITE FD-TRANFILE-REC FROM TRAN-RECORD`
[app/cbl/CBACT04C.cbl:500]. `TRAN-RECORD` (and its fields `TRAN-ID`,
`TRAN-TYPE-CD`, `TRAN-CAT-CD`, `TRAN-SOURCE`, `TRAN-DESC`, `TRAN-AMT`,
`TRAN-MERCHANT-ID/NAME/CITY/ZIP`, `TRAN-CARD-NUM`, `TRAN-ORIG-TS`,
`TRAN-PROC-TS`) are defined in the non-packet copybook `CVTRA05Y`
(`COPY CVTRA05Y` [app/cbl/CBACT04C.cbl:117]); the *values* set are provable in
[app/cbl/CBACT04C.cbl:476-498] but the field **layout/type** is ○.

## Working-storage money/counter items

| Field | PIC | Value | anchor |
|---|---|---|---|
| `WS-LAST-ACCT-NUM` | `PIC X(11)` | spaces | [app/cbl/CBACT04C.cbl:167] |
| `WS-MONTHLY-INT` | `PIC S9(09)V99` | — | [app/cbl/CBACT04C.cbl:168] |
| `WS-TOTAL-INT` | `PIC S9(09)V99` | — | [app/cbl/CBACT04C.cbl:169] |
| `WS-FIRST-TIME` | `PIC X(01)` | `'Y'` | [app/cbl/CBACT04C.cbl:170] |
| `WS-RECORD-COUNT` | `PIC 9(09)` | 0 | [app/cbl/CBACT04C.cbl:172] |
| `WS-TRANID-SUFFIX` | `PIC 9(06)` | 0 | [app/cbl/CBACT04C.cbl:173] |
| `APPL-RESULT` | `PIC S9(9) COMP` | `APPL-AOK`=0, `APPL-EOF`=16 | [app/cbl/CBACT04C.cbl:133-135] |
| `END-OF-FILE` | `PIC X(01)` | `'N'` | [app/cbl/CBACT04C.cbl:137] |

## Linkage (external) parameter

| Field | PIC | anchor |
|---|---|---|
| `PARM-LENGTH` | `PIC S9(04) COMP` | [app/cbl/CBACT04C.cbl:177] |
| `PARM-DATE` | `PIC X(10)` | run date from JCL [app/cbl/CBACT04C.cbl:178][app/jcl/INTCALC.jcl:22] |

## Constants / level-88 / enum-like values

- Interest transaction type `TRAN-TYPE-CD` hard-coded `'01'` [app/cbl/CBACT04C.cbl:482].
- Interest transaction category `TRAN-CAT-CD` hard-coded `'05'` [app/cbl/CBACT04C.cbl:483].
- `TRAN-SOURCE` hard-coded `'System'` [app/cbl/CBACT04C.cbl:484].
- Default disclosure-group id literal `'DEFAULT'` [app/cbl/CBACT04C.cbl:437];
  present as real rows in the data [app/data/ASCII/discgrp.txt:18-34].
- `'ZEROAPR   '` group id appears only in data (all rates `00000`)
  [app/data/ASCII/discgrp.txt:35-51]; not referenced by code. ○
- `FILE STATUS` '00' = success, '10' = end-of-file on sequential, '23' = record
  not found on random [app/cbl/CBACT04C.cbl:237, 330, 422, 436].
- ABEND abend code `999` → `CEE3ABD` [app/cbl/CBACT04C.cbl:631-632].
