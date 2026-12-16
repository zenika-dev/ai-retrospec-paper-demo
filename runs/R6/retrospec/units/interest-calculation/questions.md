# Open questions — interest-calculation

Every item below is a `○` GAP that a human or the verify phase must resolve;
none is resolvable from this unit's six files alone.

- [Q] What are the exact PIC / offsets of `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`,
  `ACCT-CURR-CYC-DEBIT`, `ACCT-GROUP-ID`? They live in copybook `CVACT01Y`
  (referenced by `COPY CVACT01Y` [app/cbl/CBACT04C.cbl:112]) which is not
  in this packet, so the write-back
  `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` [app/cbl/CBACT04C.cbl:352] and the two
  zeroings [app/cbl/CBACT04C.cbl:353-354] cannot be type-checked here.
  (context: [app/cbl/CBACT04C.cbl:352-356], ○)

- [Q] What does the program write into `ACCT-CURR-CYC-CREDIT` and
  `ACCT-CURR-CYC-DEBIT` — what are these "current cycle" fields, and why does
  an *interest* program reset both to zero? (context:
  [app/cbl/CBACT04C.cbl:353-354], ○)

- [Q] What is the full layout/type of `TRAN-RECORD` and of the settlement-file
  `FD-TRANFILE-REC` (16 + 334 = 350 bytes, LRECL=350
  [app/jcl/INTCALC.jcl:39])? The program sets `TRAN-ID`,`TRAN-TYPE-CD`,
  `TRAN-CAT-CD`,`TRAN-SOURCE`,`TRAN-DESC`,`TRAN-AMT`, `TRAN-CARD-NUM`,
  `TRAN-ORIG-TS`,`TRAN-PROC-TS` and merchant fields
  [app/cbl/CBACT04C.cbl:482-495] but the definitions are in non-packet copybook
  `CVTRA05Y` (`COPY CVTRA05Y` [app/cbl/CBACT04C.cbl:117]).
  (context: [app/cbl/CBACT04C.cbl:473-515], ○)

- [Q] Does the interest formula `(TRAN-CAT-BAL * DIS-INT-RATE) / 1200`
  [app/cbl/CBACT04C.cbl:464-465] intend `DIS-INT-RATE` as an annual % (APR)
  with a flat 1/12 month accrual (÷1200 = ÷100÷12)? Confirm the business
  basis — is there no day-count (actual/360, actual/365) or grace-day
  adjustment anywhere? (context: [app/cbl/CBACT04C.cbl:464-465], ◐)

- [Q] Is the missing `1400-COMPUTE-FEES` (body is only
  `* To be implemented` / `EXIT` [app/cbl/CBACT04C.cbl:518-520]) an acceptable
  known gap, or is fee posting expected elsewhere? The JCL header advertises
  "compute interest **and fees**" [app/jcl/INTCALC.jcl:20].
  (context: [app/cbl/CBACT04C.cbl:518-520], ○)

- [Q] `'ZEROAPR'` appears only in the data table
  [app/data/ASCII/discgrp.txt:35-51] with every rate `00000`, but the program
  never builds a `'ZEROAPR'` key — is it a live group assigned to accounts
  (via `ACCT-GROUP-ID`) and therefore a zero-interest tier, or legacy/unused?
  (context: [app/data/ASCII/discgrp.txt:35-51], ○)

- [Q] The `DEFAULT` fallback re-read at `1200-A` reads the DISCGRP file with NO
  explicit `KEY IS`, on a random file [app/cbl/CBACT04C.cbl:444-459]. For a
  random file a READ without a key reads by the last key; confirm the intent
  here is to re-read using the (now `'DEFAULT'`) key left in
  `FD-DIS-ACCT-GROUP-ID`, as opposed to a sequential next-record read.
  (context: [app/cbl/CBACT04C.cbl:436-459], ○)

- [Q] Interest write-back uses `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`
  [app/cbl/CBACT04C.cbl:352] and there is no reversal/compensation in this unit;
  is re-running with the same `PARM` (and the same `WS-TRANID-SUFFIX` reset to 0
  [app/cbl/CBACT04C.cbl:173] producing the same `TRAN-ID` prefix
  [app/cbl/CBACT04C.cbl:476-480]) expected to double-accrue, or is a
  compensating post / balance reset expected to exist in another unit?
  (context: [app/cbl/CBACT04C.cbl:352, 476-480], ◐)

- [Q] The per-group accumulation assumes the TCATBAL input is sorted by
  `TRANCAT-ACCT-ID` in input order
  [app/cbl/CBACT04C.cbl:194-220]; is that sort guaranteed upstream, and what
  happens (double post? missed post?) if it is not?
  (context: [app/cbl/CBACT04C.cbl:194], ◐)

- [Q] `TRAN-AMT` is set to the per-category `WS-MONTHLY-INT`
  [app/cbl/CBACT04C.cbl:490] while the account master receives the per-account
  sum `WS-TOTAL-INT` [app/cbl/CBACT04C.cbl:352] — confirm the reconciliation
  contract between the settlement file (per-category) and the account master
  (per-account sum).    (context: [app/cbl/CBACT04C.cbl:352, 490], ◐)

- [Q] `1200-GET-INTEREST-RATE` gates with the literally malformed predicate
  `IF DISCGRP-STATUS = '00' OR '23'` [app/cbl/CBACT04C.cbl:422], which
  syntactically tests only `= '00'` (the `OR '23'` is a bare string, not a
  second comparison). Was the intent "OK on status `00` **or** `23`, else
  abend" [app/cbl/CBACT04C.cbl:422-435], and should this be corrected to
  `IF DISCGRP-STATUS = '00' OR DISCGRP-STATUS = '23'`? Under the language
  rules the bare `'23'` may make the condition always true, making the abend
  branch unreachable — is that the live behavior? (context:
  [app/cbl/CBACT04C.cbl:422-438], ◐)

- [Q] Across [app/data/ASCII/discgrp.txt:1-17] the `DIS-ACCT-GROUP-ID`
  (positions 1-10, `PIC X(10)` [app/cpy/CVTRA02Y.cpy:6]) is the **single**
  constant value `A000000000`, while `DIS-TRAN-TYPE-CD` (positions 11-12)
  varies `01`…`07`. Is `A000000000` a real, meaningful disclosure-group id,
  or a shared placeholder — and, given only one group id is present, how is
   the per-account `ACCT-GROUP-ID` [app/cbl/CBACT04C.cbl:210] expected to map
  onto these rows (or the `'DEFAULT'` fallback)? (context:
  [app/data/ASCII/discgrp.txt:1-17], [app/cpy/CVTRA02Y.cpy:6], ○)

- [Q] If the **first** `READ` on TCATBAL returns EOF, the loop's `ELSE` runs
  `1050-UPDATE-ACCOUNT` unconditionally [app/cbl/CBACT04C.cbl:219-221],
  `REWRITE`ing `ACCOUNT-RECORD` [app/cbl/CBACT04C.cbl:356] that was never
  READ [app/cbl/CBACT04C.cbl:203]. Was an **empty** TCATBALF input intended to
  be possible/safe, and should a "did we read any row?" guard precede the EOF
  flush? (context: [app/cbl/CBACT04C.cbl:188-221, 330-356], ○)
