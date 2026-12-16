# interest-calculation — open questions (packet interest-calculation.p1)

- [Q] What do the account-master fields manipulated in `1050-UPDATE-ACCOUNT` —
  `ACCT-GROUP-ID`, `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`
  (defined in `CVACT01Y`, outside this packet) semantically represent, and is
  zeroing the cycle credit/debit counters on an interest posting the intended
  behaviour?  (context: [app/cbl/CBACT04C.cbl:350-354, 112])

- [Q] Who populates and sorts `TCATBALF` (the program reads it strictly
  sequentially and relies on one account's lines being consecutive), and is
  "sorted by account" an external contract?  (context:
  [app/cbl/CBACT04C.cbl:188-222, 194]; [app/jcl/INTCALC.jcl:27-28])

- [Q] What is the interest-period convention: does the `/1200` formula imply
  this batch runs once per month with an annual APR in `DIS-INT-RATE`, and is
  there a daily-accrual path elsewhere?  (context: [app/cbl/CBACT04C.cbl:464-465];
  [app/data/ASCII/discgrp.txt:1-4])

- [Q] Which downstream job consumes the generated `SYSTRAN(+1)` generation with
  `TRAN-TYPE-CD '01'` / `TRAN-CAT-CD '05'` (interest posting) records — is the
  write here the end of the life of the transaction?  (context:
  [app/cbl/CBACT04C.cbl:482-484]; [app/jcl/INTCALC.jcl:37-41])

- [Q] What is the role of the `ZEROAPR` disclosure-group in production — it is
  present in the seed data and the VSAM file but `CBACT04C` only ever falls
  back to `DEFAULT`; is it assigned to accounts by `ACCT-GROUP-ID`?  (context:
  [app/data/ASCII/discgrp.txt:35-51]; [app/cbl/CBACT04C.cbl:436-439])

- [Q] Is `app/data/ASCII/discgrp.txt` in fact the seed content loaded into PS
  `AWS.M2.CARDDEMO.DISCGRP.PS` (the build job copies the PS to VSAM; no step in
  this packet shows the ASCII→PS conversion)?  (context: [app/jcl/DISCGRP.jcl:54-61];
  [app/data/ASCII/discgrp.txt:1-51])

- [Q] Is the `XREFFIL1` DD (`AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH`) required
  for the alternate-key read on `FD-XREF-ACCT-ID` (path-qualified alternate
  index), or vestigial?  (context: [app/jcl/INTCALC.jcl:31-32];
  [app/cbl/CBACT04C.cbl:38, 393-398])

- [Q] Should `1400-COMPUTE-FEES` (stub "To be implemented") be considered a
  known gap in this release, and where is the fee logic expected to live?
  (context: [app/cbl/CBACT04C.cbl:518-520]; [app/jcl/INTCALC.jcl:20])

- [Q] Byte 22 of every `discgrp.txt` row (the last byte of `DIS-INT-RATE`,
  cols 17-22) is `{`, inside the rate field per [app/cpy/CVTRA02Y.cpy:9]. If
  `DISCGRP.jcl` REPRO [app/jcl/DISCGRP.jcl:61] loads the rows verbatim, how
  does the reference compiler/runtime treat a non-digit in a signed numeric
  field, and why is the `{` there — a load-conversion artifact (e.g. a
  fixed-format → ASCII conversion of a packed field), or genuine data? The
  "annual percentage 15.00 / 25.00" reading is unproven for the real data
  path until this is resolved. (context: [app/data/ASCII/discgrp.txt:1-51];
  [app/cbl/CBACT04C.cbl:214, 464-465])

- [Q] `IF DISCGRP-STATUS = '00' OR '23'` [app/cbl/CBACT04C.cbl:422] places a
  bare quoted literal on the right of `OR`, which is not a standard valid
  COBOL condition. Does the reference compiler (a) reject it, (b) parse it as
  `(STATUS = '00') OR '23'` with the second disjunct collapsing to a constant
  (making the test effectively `= '00'` only), or (c) accept it as
  non-standard and treat `'23'` as tolerated? Runtime behaviour is not
  resolvable from this packet. (context: [app/cbl/CBACT04C.cbl:422, 436-438])

- [Q] `1100-GET-ACCT-DATA` does `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` with
  no `KEY IS` phrase [app/cbl/CBACT04C.cbl:373-376] on a file declared
  `ACCESS MODE IS RANDOM` with `RECORD KEY IS FD-ACCT-ID`
  [app/cbl/CBACT04C.cbl:41-45], immediately after
  `MOVE TRANCAT-ACCT-ID TO FD-ACCT-ID` [app/cbl/CBACT04C.cbl:202]. Is the
  keyed lookup on `FD-ACCT-ID` the effective mechanism (keyed by file-level
  key with positional state), and is that the supported read pattern on this
  platform — as opposed to a latent defect that would read positionally?
  (context: [app/cbl/CBACT04C.cbl:202, 373-376, 41-45])

- [Q] `DB2-MIL` is `PIC 9(002)` while it is populated from `COB-MIL PIC X(02)`
  [app/cbl/CBACT04C.cbl:148, 164, 621], and the emitted value appends a
  separate 4-byte `DB2-REST = '0000'` [app/cbl/CBACT04C.cbl:165, 622]. What is
  the intended precision of `TRAN-ORIG-TS`/`TRAN-PROC-TS` for downstream
  consumers, and does the `YYYY-MM-DD-HH.MIN.SS.MM0000` shape (vs the
  `EEEE-MM-DD-UU.MM.SS.HH0000` comment at [app/cbl/CBACT04C.cbl:140]) match
  what the target DB2/`TIMESTAMP` column expects? (context:
  [app/cbl/CBACT04C.cbl:141-165, 613-624])
