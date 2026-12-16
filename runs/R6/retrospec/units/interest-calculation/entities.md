# Entities — interest-calculation

Verbatim names of the records / files / tables the packet's files introduce,
with one-line role and defining anchor. (Do not edit
`retrospec/ledger/canonical.md`; the orchestrator merges.)

## VSAM / files (SELECT + JCL)

- `TCATBAL-FILE` (ASSIGN `TCATBALF`, DSN `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`) —
  input: per-category balances that carry the interest base.
  [app/cbl/CBACT04C.cbl:28][app/jcl/INTCALC.jcl:28]
- `XREF-FILE` (ASSIGN `XREFFILE`, DSN `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`) —
  input: card↔account↔customer cross-reference; reverse key `FD-XREF-ACCT-ID`
  used to fetch `XREF-CARD-NUM` [app/cbl/CBACT04C.cbl:34][app/jcl/INTCALC.jcl:30]
- `ACCOUNT-FILE` (ASSIGN `ACCTFILE`, DSN `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`) —
  the account master; opened `I-O` and REWRITTEN with the accrued interest.
  [app/cbl/CBACT04C.cbl:41][app/jcl/INTCALC.jcl:34]
- `DISCGRP-FILE` (ASSIGN `DISCGRP`, DSN `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS`) —
  the disclosure-group rate table. [app/cbl/CBACT04C.cbl:47][app/jcl/INTCALC.jcl:36]
- `TRANSACT-FILE` (ASSIGN `TRANSACT`, DSN `AWS.M2.CARDDEMO.SYSTRAN(+1)`) —
  the produced settlement-transaction file (new output).
  [app/cbl/CBACT04C.cbl:53][app/jcl/INTCALC.jcl:41]
- `AWS.M2.CARDDEMO.DISCGRP.PS` — the flat rate-table source (flat) fed into
  the VSAM by IDCAMS `REPRO` [app/jcl/DISCGRP.jcl:57, 61] (rows also in
  [app/data/ASCII/discgrp.txt:1-51]).

## COBOL records (level-01)

- `TRAN-CAT-BAL-RECORD` — input interest base, RECLN 50.
  [app/cpy/CVTRA01Y.cpy:4]
- `DIS-GROUP-RECORD` — rate table, RECLN 50, key
  (`DIS-ACCT-GROUP-ID`,`DIS-TRAN-TYPE-CD`,`DIS-TRAN-CAT-CD`) → `DIS-INT-RATE`.
  [app/cpy/CVTRA02Y.cpy:4-9]
- `FD-TRAN-CAT-BAL-RECORD` — program-local FD decl for TCATBAL.
  [app/cbl/CBACT04C.cbl:62]
- `FD-XREFFILE-REC` — program-local FD decl for XREF (contains `FD-XREF-CARD-NUM`,
  `FD-XREF-ACCT-ID`). [app/cbl/CBACT04C.cbl:70-74]
- `FD-DISCGRP-REC` — program-local FD decl for DISCGRP. [app/cbl/CBACT04C.cbl:77]
- `FD-ACCTFILE-REC` — program-local FD decl for ACCOUNT. [app/cbl/CBACT04C.cbl:85]
- `FD-TRANFILE-REC` — program-local FD decl for TRANSACT
  (`FD-TRANS-ID` + `FD-ACCT-DATA`). [app/cbl/CBACT04C.cbl:90-92]
- `TRAN-RECORD` — the settlement record written each category (defined in
  non-packet copybook `CVTRA05Y`, `COPY CVTRA05Y`
  [app/cbl/CBACT04C.cbl:117]); fields `TRAN-ID`,`TRAN-TYPE-CD`,`TRAN-CAT-CD`,
  `TRAN-SOURCE`,`TRAN-DESC`,`TRAN-AMT`,`TRAN-MERCHANT-{ID,NAME,CITY,ZIP}`,
  `TRAN-CARD-NUM`,`TRAN-ORIG-TS`,`TRAN-PROC-TS` are set by the program
  [app/cbl/CBACT04C.cbl:482-498]; full layout ○.
- `ACCOUNT-RECORD` — the account-master record read + rewritten (defined in
  non-packet copybook `CVACT01Y`, `COPY CVACT01Y`
  [app/cbl/CBACT04C.cbl:112]); fields `ACCT-GROUP-ID`,`ACCT-CURR-BAL`,
  `ACCT-CURR-CYC-CREDIT`,`ACCT-CURR-CYC-DEBIT`,`ACCT-ID` are touched by the
  program [app/cbl/CBACT04C.cbl:202, 211, 352-356]; full layout ○.
- `CARD-XREF-RECORD` — the xref record read (defined in non-packet copybook
  `CVACT03Y`, `COPY CVACT03Y` [app/cbl/CBACT04C.cbl:102]); field
  `XREF-CARD-NUM` is used [app/cbl/CBACT04C.cbl:394, 495]; full layout ○.

## Keys

- `FD-TRAN-CAT-KEY` (`FD-TRANCAT-ACCT-ID`+`FD-TRANCAT-TYPE-CD`+`FD-TRANCAT-CD`)
  [app/cbl/CBACT04C.cbl:63-66]
- `FD-XREF-CARD-NUM` (primary) [app/cbl/CBACT04C.cbl:71]
- `FD-XREF-ACCT-ID` (alternate, used by `1110`) [app/cbl/CBACT04C.cbl:73, 38]
- `FD-ACCT-ID` [app/cbl/CBACT04C.cbl:86]
- `FD-DISCGRP-KEY` (`FD-DIS-ACCT-GROUP-ID`+`FD-DIS-TRAN-TYPE-CD`+`FD-DIS-TRAN-CAT-CD`)
  [app/cbl/CBACT04C.cbl:78-81]; same composite as `DIS-GROUP-KEY`
  [app/cpy/CVTRA02Y.cpy:5-8], IDCAMS `KEYS(16 0)` [app/jcl/DISCGRP.jcl:40].

## Values / group ids that act like domain entities

- `'DEFAULT'` — literal disclosure-group id used as the fallback key
  [app/cbl/CBACT04C.cbl:437]; present in the data
  [app/data/ASCII/discgrp.txt:18-34].
- `'ZEROAPR'` — group id present only in the data (all rates `00000`)
  [app/data/ASCII/discgrp.txt:35-51]; never built by code (○).
- `A000000000` — the **single** `DIS-ACCT-GROUP-ID` value carried in
  positions 1-10 of every row in [app/data/ASCII/discgrp.txt:1-17] (the group
  id is constant across those rows); it is **not** one of a run of seven ids
  as `A000000000`…`A000000007`. ●
- `01`…`07` — the varying `DIS-TRAN-TYPE-CD` values (positions 11-12) across
  the same rows [app/data/ASCII/discgrp.txt:1-17] — these, not the group id,
  are what changes row to row. ●

## External calls

- `CEE3ABD` — abend routine invoked from `9999-ABEND-PROGRAM`
  [app/cbl/CBACT04C.cbl:632] (called with `ABCODE` = 999, `TIMING` = 0).
- `FUNCTION CURRENT-DATE` — intrinsic used to build the DB2-format
  timestamp [app/cbl/CBACT04C.cbl:614, 141-165].
