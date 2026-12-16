# interest-calculation — entities (packet interest-calculation.p1)

- `TRAN-CAT-BAL-RECORD` — transaction-category balance record (account, type,
  category, signed balance), RECLN 50; the input work order for accrual —
  [app/cpy/CVTRA01Y.cpy:4]
- `DIS-GROUP-RECORD` — disclosure-group rate record (group id, type,
  category, annual rate `DIS-INT-RATE`), RECLN 50 — [app/cpy/CVTRA02Y.cpy:4]
- `FD-XREFFILE-REC` / `CARD-XREF-RECORD` — card cross-reference record
  (16-char card number, customer, account), used to fetch the card number for
  the written transaction — [app/cbl/CBACT04C.cbl:70], [app/cbl/CBACT04C.cbl:394]
- `FD-ACCTFILE-REC` / `ACCOUNT-RECORD` — account-master record, read and
  REWRITE-n to post the month's interest and reset cycle counters —
  [app/cbl/CBACT04C.cbl:85], [app/cbl/CBACT04C.cbl:373]
- `FD-TRANFILE-REC` / `TRAN-RECORD` — posted transaction record
  (type/cat/source/desc/amt/card/timestamps) written to SYSTRAN —
  [app/cbl/CBACT04C.cbl:90], [app/cbl/CBACT04C.cbl:500]
- `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` — VSAM KSDS holding the TCATBAL-F input
  [app/jcl/INTCALC.jcl:27-28]
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` (+ `.AIX.PATH`) — card cross-reference
  KSDS with alternate-index path [app/jcl/INTCALC.jcl:29-32]
- `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` — account master KSDS
  [app/jcl/INTCALC.jcl:33-34]
- `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` (+ `.DATA`, `.INDEX`) — disclosure-group
  rate KSDS [app/jcl/DISCGRP.jcl:36-49]
- `AWS.M2.CARDDEMO.DISCGRP.PS` — flat-file source for the REPRO build
  [app/jcl/DISCGRP.jcl:56-57]
- `AWS.M2.CARDDEMO.SYSTRAN(+1)` — sequential transaction output (new relative
  per run) [app/jcl/INTCALC.jcl:37-41]
