# Rules - interest-calculation

Extracted from CBACT04C (batch monthly interest calculator) and its copybooks/seed/JCL. Rule ids BR-001..BR-027 reserved range BR-001..BR-049. Anchors are app-relative, verified against the unit's own files (`app/cbl/CBACT04C.cbl`, `app/cpy/CVTRA01Y.cpy`, `app/cpy/CVTRA02Y.cpy`, `app/data/ASCII/discgrp.txt`, `app/jcl/DISCGRP.jcl`, `app/jcl/INTCALC.jcl`).

## BR-001 - Monthly interest formula
- statement: For each balance row bearing a non-zero rate, monthly interest is computed as (category balance × annual rate percent) / 1200 — i.e. one month's interest = balance × rate / (100 × 12).
- anchors: app/cbl/CBACT04C.cbl:464-465, app/cpy/CVTRA01Y.cpy:9, app/cpy/CVTRA02Y.cpy:9
- units affected: interest-calculation
- confidence: ●
- evidence: `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200`; balance is `PIC S9(09)V99` dollars.cents, rate is `PIC S9(04)V99` percent. Worked: 1000.00 × 15.00 / 1200 = 12.50.

## BR-002 - Accrual gated on non-zero rate
- statement: Interest computation, accumulation, transaction write and the fee hook run only when `DIS-INT-RATE NOT = 0`; a zero-rate row (e.g. every `ZEROAPR` group combination) is skipped silently — no transaction, no fee call, no error.
- anchors: app/cbl/CBACT04C.cbl:214-217
- units affected: interest-calculation
- confidence: ●
- evidence: `IF DIS-INT-RATE NOT = 0` wraps `1300-COMPUTE-INTEREST` and `1400-COMPUTE-FEES`; `ZEROAPR` seed rows are all 0.00 (app/data/ASCII/discgrp.txt:35-51).

## BR-003 - Interest truncates, never rounds
- statement: The interest COMPUTE carries no ROUNDED clause; the result stored into `WS-MONTHLY-INT PIC S9(09)V99` loses fractional cents by truncation toward zero (e.g. 500.00 × 25.00 / 1200 = 10.4166… stores 10.41), biasing every accrual downward by up to one cent.
- anchors: app/cbl/CBACT04C.cbl:464-465, app/cbl/CBACT04C.cbl:168
- units affected: interest-calculation
- confidence: ◐
- evidence: clause absence and the V99 target are directly readable (●); the truncation effect follows from COBOL COMPUTE-without-ROUNDED semantics (◐ per excavation).

## BR-004 - Rate lookup key rebuilt per row
- statement: The interest rate for a balance row is read randomly from the disclosure-group file by the 16-byte key (account group id X(10), transaction type X(02), transaction category 9(04)); the group id comes from the account master record (`ACCT-GROUP-ID`), type and category from the balance row, and the key is rebuilt for every row — no stale-key carry-over.
- anchors: app/cbl/CBACT04C.cbl:210-213, app/cbl/CBACT04C.cbl:415-420, app/cpy/CVTRA02Y.cpy:5-8
- units affected: interest-calculation, account-management (owns `ACCOUNT-RECORD`/`CVACT01Y`, source of `ACCT-GROUP-ID`)
- confidence: ●
- evidence: `MOVE ACCT-GROUP-ID TO FD-DIS-ACCT-GROUP-ID` + type/category MOVEs inside the per-record loop, then `READ DISCGRP-FILE INTO DIS-GROUP-RECORD`; key length 10+2+4 = 16 matches `KEYS(16 0)` (app/jcl/DISCGRP.jcl:40).

## BR-005 - DEFAULT-group fallback on rate miss
- statement: When the disclosure-group read returns status 23 (record missing), the program retries exactly once with the same (type, category) under the literal group id `'DEFAULT'` (right-padded to the X(10) field); an unknown specific group is recoverable only if the `DEFAULT` group covers that (type, category).
- anchors: app/cbl/CBACT04C.cbl:436-439, app/cbl/CBACT04C.cbl:443-460
- units affected: interest-calculation
- confidence: ●
- evidence: `MOVE 'DEFAULT' TO FD-DIS-ACCT-GROUP-ID` then `PERFORM 1200-A-GET-DEFAULT-INT-RATE` re-reads with the rest of the key unchanged; `DEFAULT` seed rows exist (app/data/ASCII/discgrp.txt:18-34).

## BR-006 - DEFAULT miss aborts the run
- statement: If the DEFAULT-group retry also fails, the batch abends with code 999 (`ERROR READING DEFAULT DISCLOSURE GROUP`); there is no third fallback — a (type, category) with no rate row anywhere kills the run.
- anchors: app/cbl/CBACT04C.cbl:443-459, app/cbl/CBACT04C.cbl:628-632
- units affected: interest-calculation
- confidence: ●
- evidence: only status `'00'` is accepted in `1200-A`; any other status routes to `9999-ABEND-PROGRAM` (`CEE3ABD` with `ABCODE` 999).

## BR-007 - Per-account interest accumulation
- statement: An account's interest is accumulated across all its (type, category) balance rows into `WS-TOTAL-INT`, which is reset to 0 at each account switch; only the accumulated total is ever posted.
- anchors: app/cbl/CBACT04C.cbl:200, app/cbl/CBACT04C.cbl:467
- units affected: interest-calculation
- confidence: ●
- evidence: `MOVE 0 TO WS-TOTAL-INT` on account change; `ADD WS-MONTHLY-INT TO WS-TOTAL-INT` per rate-bearing row.

## BR-008 - Posting on account switch zeroes cycle counters
- statement: When a new account id appears in TCATBALF, the previous account's master record is rewritten with `ACCT-CURR-BAL` increased by its accumulated interest and both `ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT` set to 0 — posting interest always resets the cycle counters, whatever their prior value.
- anchors: app/cbl/CBACT04C.cbl:194-196, app/cbl/CBACT04C.cbl:350-356
- units affected: interest-calculation, account-management (owns the account master layout `CVACT01Y` and its balance fields)
- confidence: ●
- evidence: `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`, `MOVE 0 TO ACCT-CURR-CYC-CREDIT` / `ACCT-CURR-CYC-DEBIT`, `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`.

## BR-009 - First account flush suppressed
- statement: No posting runs before the first account's rows are processed: `WS-FIRST-TIME` (initial value `'Y'`) suppresses `1050-UPDATE-ACCOUNT` at the first control break, so no empty/phantom account rewrite occurs at run start.
- anchors: app/cbl/CBACT04C.cbl:170, app/cbl/CBACT04C.cbl:195-199
- units affected: interest-calculation
- confidence: ●
- evidence: `IF WS-FIRST-TIME NOT = 'Y' PERFORM 1050-UPDATE-ACCOUNT ELSE MOVE 'N' TO WS-FIRST-TIME`.

## BR-010 - Last account never posted
- statement: The final account in TCATBALF never receives its posting: the EOF-flush `PERFORM 1050-UPDATE-ACCOUNT` sits in an `ELSE` branch made unreachable by the pre-test `PERFORM UNTIL`, so the last account's `ACCT-CURR-BAL` is not increased and its cycle debit/credit are not zeroed.
- anchors: app/cbl/CBACT04C.cbl:188-222
- units affected: interest-calculation, account-management (its master record is the one left unposted)
- confidence: ◐
- evidence: branch structure at 219-221 is directly readable (●); unreachability follows from COBOL `PERFORM UNTIL` pre-test semantics combined with the `IF END-OF-FILE = 'N'` guard at 189/191 (◐ per excavation).

## BR-011 - One interest transaction per rate-bearing row
- statement: Every balance row with a non-zero rate produces exactly one 350-byte interest transaction, written sequentially to a new generation `AWS.M2.CARDDEMO.SYSTRAN(+1)` (`RECFM=F`, `LRECL=350`, `DISP=(NEW,CATLG,DELETE)`); zero-rate rows produce none.
- anchors: app/cbl/CBACT04C.cbl:214-217, app/cbl/CBACT04C.cbl:468, app/cbl/CBACT04C.cbl:500, app/jcl/INTCALC.jcl:37-41
- units affected: interest-calculation, transaction-posting (owning the `SYSTRAN`/`TRAN-RECORD`/`CVTRA05Y` side; consumption of this stream is ◐, per flows.md no reader is in this unit's files)
- confidence: ●
- evidence: `1300-COMPUTE-INTEREST` performs `1300-B-WRITE-TX` per row; `WRITE FD-TRANFILE-REC FROM TRAN-RECORD`; record length 16+334 = 350 = JCL `LRECL=350`.

## BR-012 - Transaction id composition
- statement: Each generated transaction id is the 10-character run parameter (`PARM-DATE`, e.g. `'2022071800'`) concatenated with a 6-digit zero-padded run-local counter incremented by 1 per written transaction, filling `TRAN-ID PIC X(16)` exactly; e.g. `'2022071800000001'`.
- anchors: app/cbl/CBACT04C.cbl:474-480, app/cbl/CBACT04C.cbl:173, app/cbl/CBACT04C.cbl:91, app/jcl/INTCALC.jcl:22
- units affected: interest-calculation, transaction-posting (owns the transaction record layout `CVTRA05Y` into which the id is written)
- confidence: ●
- evidence: `STRING PARM-DATE, WS-TRANID-SUFFIX DELIMITED BY SIZE INTO TRAN-ID`; `WS-TRANID-SUFFIX PIC 9(06) VALUE 0`; 10+6 = 16 bytes.

## BR-013 - Transaction id uniqueness is run-local only
- statement: Transaction-id uniqueness is not enforced beyond one run: the counter starts at 0 every run and is never persisted, so two runs with the same PARM produce identical id sequences, and `ADD 1 TO WS-TRANID-SUFFIX` has no `ON SIZE ERROR`, so the 6-digit suffix wraps silently past 999999.
- anchors: app/cbl/CBACT04C.cbl:474, app/cbl/CBACT04C.cbl:173
- units affected: interest-calculation, transaction-posting (would be the unit detecting duplicate ids downstream)
- confidence: ◐
- evidence: counter declaration and unguarded ADD are readable (●); the collision/wrap consequences are deduced, not coded (◐).

## BR-014 - Fixed interest-transaction attributes
- statement: Every generated interest transaction carries values fixed independently of the source category: `TRAN-TYPE-CD = '01'`, `TRAN-CAT-CD = '05'`, `TRAN-SOURCE = 'System'`, description `'Int. for a/c <ACCT-ID>'`, amount = that row's monthly interest, merchant id 0, merchant name/city/zip spaces, and card number copied from the account's xref record.
- anchors: app/cbl/CBACT04C.cbl:482-495
- units affected: interest-calculation
- confidence: ●
- evidence: literal MOVEs `'01'`/`'05'`/`'System'` at 482-484; `MOVE WS-MONTHLY-INT TO TRAN-AMT` at 490; `MOVE XREF-CARD-NUM TO TRAN-CARD-NUM` at 495.

## BR-015 - Posted category has no rate row (round-trip fragility)
- statement: Generated interest transactions are typed (type `'01'`, category `'05'`), a combination with no rate row in any disclosure-group seed family (type 01 covers categories 0001-0004 only); if posted interest ever flows back into TCATBALF category balances, the rate lookup for (group, 01, 0005) misses and — the seed also lacks a DEFAULT row for it — the next run abends per BR-006.
- anchors: app/cbl/CBACT04C.cbl:482-483, app/data/ASCII/discgrp.txt:1-4
- units affected: interest-calculation, transaction-posting (owns the posting pipeline that would re-categorize these transactions)
- confidence: ◐
- evidence: fixed constants at 482-483 (●); seed coverage shows no (01, 0005) row; the re-flow into TCATBALF is hypothetical — no producer/consumer of that round trip is in this unit's files.

## BR-016 - Timestamps synthesized at posting time
- statement: Both `TRAN-ORIG-TS` and `TRAN-PROC-TS` of a generated transaction receive the same value: the wall clock at posting time, formatted DB2-style `YYYY-MM-DD-HH.MM.SS.nn0000` (4-digit year from `FUNCTION CURRENT-DATE`, hundredths of seconds, literal `'0000'` tail); no origination timestamp is carried from any earlier event.
- anchors: app/cbl/CBACT04C.cbl:496-498, app/cbl/CBACT04C.cbl:613-624
- units affected: interest-calculation, transaction-posting (owns the transaction timestamp fields' downstream use)
- confidence: ●
- evidence: `PERFORM Z-GET-DB2-FORMAT-TIMESTAMP` then `MOVE DB2-FORMAT-TS` to both fields; assembly moves at 615-624 with `'-'`/`'.'` separators and `'0000'` into `DB2-REST`.

## BR-017 - Unknown account or xref row aborts the batch
- statement: A TCATBALF row whose account id has no account-master record, or whose account has no xref entry, is fatal: after a `DISPLAY 'ACCOUNT NOT FOUND:'` the program abends with code 999 — a single orphan balance row kills the entire run, with no skip, count or quarantine.
- anchors: app/cbl/CBACT04C.cbl:372-390, app/cbl/CBACT04C.cbl:393-412
- units affected: interest-calculation, account-management (owns the account master and xref data being read)
- confidence: ●
- evidence: `READ ACCOUNT-FILE ... INVALID KEY DISPLAY` then status-≠00 path performs `9999-ABEND-PROGRAM`; same for `1110-GET-XREF-DATA` read by alternate key.

## BR-018 - Any file error aborts the run
- statement: Every file operation (open, read, write, rewrite, close) on all five datasets checks a 2-byte FILE STATUS; any status other than `'00'` — and other than `'10'` (EOF) on the TCATBALF sequential read — leads to a DISPLAY, the 4-digit status rendering, and an immediate batch abend (CEE3ABD code 999) without closing the remaining files.
- anchors: app/cbl/CBACT04C.cbl:234-323, app/cbl/CBACT04C.cbl:325-348, app/cbl/CBACT04C.cbl:350-370, app/cbl/CBACT04C.cbl:500-514, app/cbl/CBACT04C.cbl:522-611
- units affected: interest-calculation
- confidence: ●
- evidence: uniform pattern `IF status = '00' MOVE 0 TO APPL-RESULT ELSE ... PERFORM 9999-ABEND-PROGRAM` in every I/O paragraph; only `TCATBALF-STATUS = '10'` maps to `APPL-EOF` instead (330-340).

## BR-019 - Account grouping depends on key order
- statement: TCATBALF is read sequentially in ascending primary-key order (account id, transaction type, category) and the single-pass control break relies entirely on that order: an account's rows must be contiguous and each account posts exactly when a different account id appears; the program sorts nothing and checks no ordering.
- anchors: app/cbl/CBACT04C.cbl:28-32, app/cbl/CBACT04C.cbl:63-66, app/cbl/CBACT04C.cbl:194
- units affected: interest-calculation
- confidence: ●
- evidence: `ACCESS MODE IS SEQUENTIAL`, `RECORD KEY IS FD-TRAN-CAT-KEY` = (9(11), X(02), 9(04)); control break `IF TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM`; KSDS unique primary keys make rows of one account contiguous.

## BR-020 - Run parameter consumed unvalidated
- statement: The run's PARM string is used verbatim as the transaction-id prefix: `PARM-DATE PIC X(10)` is never checked for length, format or date validity anywhere in the program — any 10-character PARM is accepted and stamped into every generated transaction id.
- anchors: app/cbl/CBACT04C.cbl:176-178, app/cbl/CBACT04C.cbl:476-480, app/jcl/INTCALC.jcl:22
- units affected: interest-calculation, transaction-posting (ids land in its record layout)
- confidence: ●
- evidence: `PARM-DATE`'s only use is the `STRING` into `TRAN-ID`; INTCALC passes `PARM='2022071800'`; no validation code exists (program read end to end).

## BR-021 - Non-atomic account update window
- statement: An account's master record is read when its group starts and rewritten only when the next account appears; any concurrent change to that record in the window (ACCTFILE is allocated `DISP=SHR` while opened I-O) is silently overwritten by the rewrite, which carries no key or version check.
- anchors: app/cbl/CBACT04C.cbl:202-203, app/cbl/CBACT04C.cbl:350-356, app/jcl/INTCALC.jcl:33-34
- units affected: interest-calculation, account-management (its record is the one exposed to lost updates)
- confidence: ◐
- evidence: read at 202-203, rewrite at 356 deferred to the next account switch, `OPEN I-O` at 291, `DISP=SHR` in the JCL — sequencing ●; the lost-update consequence under concurrent access is deduced (◐).

## BR-022 - Fees are a no-op stub
- statement: The fee step performed for every rate-bearing row computes and posts nothing: `1400-COMPUTE-FEES` contains only the comment `* To be implemented` — no fee is ever charged by this run, despite the JCL contract promising to "compute interest and fees".
- anchors: app/cbl/CBACT04C.cbl:216, app/cbl/CBACT04C.cbl:518-520, app/jcl/INTCALC.jcl:20
- units affected: interest-calculation
- confidence: ●
- evidence: `PERFORM 1400-COMPUTE-FEES` at 216; paragraph body at 518-520 is the comment plus `EXIT`.

## BR-023 - Every balance record echoed to SYSOUT
- statement: Every balance record read — account ids and balances — is echoed verbatim to SYSOUT as a normal part of processing, between `START OF EXECUTION` and `END OF EXECUTION` banners; the job log receives the full input content each run.
- anchors: app/cbl/CBACT04C.cbl:192-193, app/cbl/CBACT04C.cbl:181, app/cbl/CBACT04C.cbl:230
- units affected: interest-calculation
- confidence: ●
- evidence: `ADD 1 TO WS-RECORD-COUNT` then `DISPLAY TRAN-CAT-BAL-RECORD` inside the main loop; banners at loop entry/exit.

## BR-024 - One run = one month's accrual, no idempotency guard
- statement: Each run applies exactly one month's interest to every rate-bearing row (annual rate / 1200); there is no per-account already-accrued marker, no run-date comparison against the balance data, and the run parameter is used only as an id prefix — running INTCALC twice in a month accrues two months' interest.
- anchors: app/cbl/CBACT04C.cbl:464-465, app/jcl/INTCALC.jcl:22
- units affected: interest-calculation
- confidence: ◐
- evidence: the /1200 constant and the absence of any accrual-date guard are readable (●, program read end to end); "twice in a month accrues twice" is the deduced operational consequence (◐).

## BR-025 - Inputs never modified
- statement: The run writes nothing to its input files: TCATBALF, XREFFILE and DISCGRP are opened INPUT only; persisted effects are limited to account-master rewrites and the new SYSTRAN(+1) generation.
- anchors: app/cbl/CBACT04C.cbl:236, app/cbl/CBACT04C.cbl:254, app/cbl/CBACT04C.cbl:272, app/cbl/CBACT04C.cbl:291, app/cbl/CBACT04C.cbl:309, app/jcl/INTCALC.jcl:37-41
- units affected: interest-calculation
- confidence: ●
- evidence: `OPEN INPUT` for the three lookups, `OPEN I-O` only for ACCTFILE, `OPEN OUTPUT` only for TRANSACT.

## BR-026 - Card number via xref alternate key
- statement: The card number stamped on each interest transaction is obtained by reading the xref file randomly by the alternate key account id (`FD-XREF-ACCT-ID`), not by the card-number primary key; the transaction carries whichever card the xref returns for that account.
- anchors: app/cbl/CBACT04C.cbl:38, app/cbl/CBACT04C.cbl:204-205, app/cbl/CBACT04C.cbl:393-398, app/cbl/CBACT04C.cbl:495
- units affected: interest-calculation, account-management (owns the xref record layout `CVACT03Y`); the xref dataset is provisioned by card-management's `XREFFILE` JCL
- confidence: ●
- evidence: `ALTERNATE RECORD KEY IS FD-XREF-ACCT-ID` in SELECT; `READ XREF-FILE ... KEY IS FD-XREF-ACCT-ID`; `MOVE XREF-CARD-NUM TO TRAN-CARD-NUM`.

## BR-027 - Rate table provisioning is an idempotent rebuild
- statement: The disclosure-group KSDS is provisioned by job DISCGRP as a full replace: any existing cluster is deleted first with `SET MAXCC = 0` (a delete-no-op never fails the job), the cluster is redefined (`KEYS(16 0)`, `RECORDSIZE(50 50)`), and the seed flat file `AWS.M2.CARDDEMO.DISCGRP.PS` is REPRO'd into it — re-running the job always yields exactly the seed's rate table.
- anchors: app/jcl/DISCGRP.jcl:22-27, app/jcl/DISCGRP.jcl:33-49, app/jcl/DISCGRP.jcl:54-61
- units affected: interest-calculation
- confidence: ●
- evidence: IDCAMS `DELETE ... CLUSTER` + `SET MAXCC = 0` in STEP05, `DEFINE CLUSTER` in STEP10, `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` in STEP15.
