# Rules

Merged, deduplicated business-rule catalog for the three in-scope units: 89 rules total — 28 from interest-calculation (BR-001..BR-028), 33 from transaction-posting (BR-050..BR-085, of which BR-081, BR-082 and BR-084 were cross-cutting restatements of BR-061, BR-060 and BR-052 and are merged into them), and 28 from authentication-and-session (BR-100..BR-127). 25 rules are cross-cutting (their "units affected" names more than one unit): 13 in the interest range, 5 in the transaction-posting range, 7 in the auth range. Rule ids keep their per-unit reserved ranges (BR-001..BR-049 interest-calculation, BR-050..BR-099 transaction-posting, BR-100..BR-149 authentication-and-session); nothing was renumbered, and each merged-away id is recorded in its surviving rule's evidence line. Completeness critic round 1 added three rules stated in the excavations but absent from the parts — BR-028, BR-126, BR-127, each continuing its unit's reserved range and marked "critic round 1" in its evidence line — and extended BR-008's and BR-014's units-affected lists to name transaction-posting.

## BR-001 - Monthly interest formula
- statement: For each balance row bearing a non-zero rate, monthly interest is computed as (category balance × annual rate percent) / 1200 — i.e. one month's interest = balance × rate / (100 × 12).
- anchors: `app/cbl/CBACT04C.cbl:464-465`, `app/cpy/CVTRA01Y.cpy:9`, `app/cpy/CVTRA02Y.cpy:9`
- units affected: interest-calculation
- confidence: ●
- evidence: `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200`; balance is `PIC S9(09)V99` dollars.cents, rate is `PIC S9(04)V99` percent. Worked: 1000.00 × 15.00 / 1200 = 12.50.

## BR-002 - Accrual gated on non-zero rate
- statement: Interest computation, accumulation, transaction write and the fee hook run only when `DIS-INT-RATE NOT = 0`; a zero-rate row (e.g. every `ZEROAPR` group combination) is skipped silently — no transaction, no fee call, no error.
- anchors: `app/cbl/CBACT04C.cbl:214-217`
- units affected: interest-calculation
- confidence: ●
- evidence: `IF DIS-INT-RATE NOT = 0` wraps `1300-COMPUTE-INTEREST` and `1400-COMPUTE-FEES`; `ZEROAPR` seed rows are all 0.00 (app/data/ASCII/discgrp.txt:35-51).

## BR-003 - Interest truncates, never rounds
- statement: The interest COMPUTE carries no ROUNDED clause; the result stored into `WS-MONTHLY-INT PIC S9(09)V99` loses fractional cents by truncation toward zero (e.g. 500.00 × 25.00 / 1200 = 10.4166… stores 10.41), biasing every accrual downward by up to one cent.
- anchors: `app/cbl/CBACT04C.cbl:464-465`, `app/cbl/CBACT04C.cbl:168`
- units affected: interest-calculation
- confidence: ◐
- evidence: clause absence and the V99 target are directly readable (●); the truncation effect follows from COBOL COMPUTE-without-ROUNDED semantics (◐ per excavation).

## BR-004 - Rate lookup key rebuilt per row
- statement: The interest rate for a balance row is read randomly from the disclosure-group file by the 16-byte key (account group id X(10), transaction type X(02), transaction category 9(04)); the group id comes from the account master record (`ACCT-GROUP-ID`), type and category from the balance row, and the key is rebuilt for every row — no stale-key carry-over.
- anchors: `app/cbl/CBACT04C.cbl:210-213`, `app/cbl/CBACT04C.cbl:415-420`, `app/cpy/CVTRA02Y.cpy:5-8`
- units affected: interest-calculation, account-management (owns `ACCOUNT-RECORD`/`CVACT01Y`, source of `ACCT-GROUP-ID`)
- confidence: ●
- evidence: `MOVE ACCT-GROUP-ID TO FD-DIS-ACCT-GROUP-ID` + type/category MOVEs inside the per-record loop, then `READ DISCGRP-FILE INTO DIS-GROUP-RECORD`; key length 10+2+4 = 16 matches `KEYS(16 0)` (app/jcl/DISCGRP.jcl:40).

## BR-005 - DEFAULT-group fallback on rate miss
- statement: When the disclosure-group read returns status 23 (record missing), the program retries exactly once with the same (type, category) under the literal group id `'DEFAULT'` (right-padded to the X(10) field); an unknown specific group is recoverable only if the `DEFAULT` group covers that (type, category).
- anchors: `app/cbl/CBACT04C.cbl:436-439`, `app/cbl/CBACT04C.cbl:443-460`
- units affected: interest-calculation
- confidence: ●
- evidence: `MOVE 'DEFAULT' TO FD-DIS-ACCT-GROUP-ID` then `PERFORM 1200-A-GET-DEFAULT-INT-RATE` re-reads with the rest of the key unchanged; `DEFAULT` seed rows exist (app/data/ASCII/discgrp.txt:18-34).

## BR-006 - DEFAULT miss aborts the run
- statement: If the DEFAULT-group retry also fails, the batch abends with code 999 (`ERROR READING DEFAULT DISCLOSURE GROUP`); there is no third fallback — a (type, category) with no rate row anywhere kills the run.
- anchors: `app/cbl/CBACT04C.cbl:443-459`, `app/cbl/CBACT04C.cbl:628-632`
- units affected: interest-calculation
- confidence: ●
- evidence: only status `'00'` is accepted in `1200-A`; any other status routes to `9999-ABEND-PROGRAM` (`CEE3ABD` with `ABCODE` 999).

## BR-007 - Per-account interest accumulation
- statement: An account's interest is accumulated across all its (type, category) balance rows into `WS-TOTAL-INT`, which is reset to 0 at each account switch; only the accumulated total is ever posted.
- anchors: `app/cbl/CBACT04C.cbl:200`, `app/cbl/CBACT04C.cbl:467`
- units affected: interest-calculation
- confidence: ●
- evidence: `MOVE 0 TO WS-TOTAL-INT` on account change; `ADD WS-MONTHLY-INT TO WS-TOTAL-INT` per rate-bearing row.

## BR-008 - Posting on account switch zeroes cycle counters
- statement: When a new account id appears in TCATBALF, the previous account's master record is rewritten with `ACCT-CURR-BAL` increased by its accumulated interest and both `ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT` set to 0 — posting interest always resets the cycle counters, whatever their prior value.
- anchors: `app/cbl/CBACT04C.cbl:194-196`, `app/cbl/CBACT04C.cbl:350-356`
- units affected: interest-calculation, account-management (owns the account master layout `CVACT01Y` and its balance fields), transaction-posting (its overlimit test BR-054 reads the `ACCT-CURR-CYC-CREDIT`/`ACCT-CURR-CYC-DEBIT` values this rule zeroes; units-affected extended by critic round 1)
- confidence: ●
- evidence: `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`, `MOVE 0 TO ACCT-CURR-CYC-CREDIT` / `ACCT-CURR-CYC-DEBIT`, `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`.

## BR-009 - First account flush suppressed
- statement: No posting runs before the first account's rows are processed: `WS-FIRST-TIME` (initial value `'Y'`) suppresses `1050-UPDATE-ACCOUNT` at the first control break, so no empty/phantom account rewrite occurs at run start.
- anchors: `app/cbl/CBACT04C.cbl:170`, `app/cbl/CBACT04C.cbl:195-199`
- units affected: interest-calculation
- confidence: ●
- evidence: `IF WS-FIRST-TIME NOT = 'Y' PERFORM 1050-UPDATE-ACCOUNT ELSE MOVE 'N' TO WS-FIRST-TIME`.

## BR-010 - Last account never posted
- statement: The final account in TCATBALF never receives its posting: the EOF-flush `PERFORM 1050-UPDATE-ACCOUNT` sits in an `ELSE` branch made unreachable by the pre-test `PERFORM UNTIL`, so the last account's `ACCT-CURR-BAL` is not increased and its cycle debit/credit are not zeroed.
- anchors: `app/cbl/CBACT04C.cbl:188-222`
- units affected: interest-calculation, account-management (its master record is the one left unposted)
- confidence: ◐
- evidence: branch structure at 219-221 is directly readable (●); unreachability follows from COBOL `PERFORM UNTIL` pre-test semantics combined with the `IF END-OF-FILE = 'N'` guard at 189/191 (◐ per excavation).

## BR-011 - One interest transaction per rate-bearing row
- statement: Every balance row with a non-zero rate produces exactly one 350-byte interest transaction, written sequentially to a new generation `AWS.M2.CARDDEMO.SYSTRAN(+1)` (`RECFM=F`, `LRECL=350`, `DISP=(NEW,CATLG,DELETE)`); zero-rate rows produce none.
- anchors: `app/cbl/CBACT04C.cbl:214-217`, `app/cbl/CBACT04C.cbl:468`, `app/cbl/CBACT04C.cbl:500`, `app/jcl/INTCALC.jcl:37-41`
- units affected: interest-calculation, transaction-posting (owning the `SYSTRAN`/`TRAN-RECORD`/`CVTRA05Y` side; consumption of this stream is ◐, per flows.md no reader is in this unit's files)
- confidence: ●
- evidence: `1300-COMPUTE-INTEREST` performs `1300-B-WRITE-TX` per row; `WRITE FD-TRANFILE-REC FROM TRAN-RECORD`; record length 16+334 = 350 = JCL `LRECL=350`.

## BR-012 - Transaction id composition
- statement: Each generated transaction id is the 10-character run parameter (`PARM-DATE`, e.g. `'2022071800'`) concatenated with a 6-digit zero-padded run-local counter incremented by 1 per written transaction, filling `TRAN-ID PIC X(16)` exactly; e.g. `'2022071800000001'`.
- anchors: `app/cbl/CBACT04C.cbl:474-480`, `app/cbl/CBACT04C.cbl:173`, `app/cbl/CBACT04C.cbl:91`, `app/jcl/INTCALC.jcl:22`
- units affected: interest-calculation, transaction-posting (owns the transaction record layout `CVTRA05Y` into which the id is written)
- confidence: ●
- evidence: `STRING PARM-DATE, WS-TRANID-SUFFIX DELIMITED BY SIZE INTO TRAN-ID`; `WS-TRANID-SUFFIX PIC 9(06) VALUE 0`; 10+6 = 16 bytes.

## BR-013 - Transaction id uniqueness is run-local only
- statement: Transaction-id uniqueness is not enforced beyond one run: the counter starts at 0 every run and is never persisted, so two runs with the same PARM produce identical id sequences, and `ADD 1 TO WS-TRANID-SUFFIX` has no `ON SIZE ERROR`, so the 6-digit suffix wraps silently past 999999.
- anchors: `app/cbl/CBACT04C.cbl:474`, `app/cbl/CBACT04C.cbl:173`
- units affected: interest-calculation, transaction-posting (would be the unit detecting duplicate ids downstream)
- confidence: ◐
- evidence: counter declaration and unguarded ADD are readable (●); the collision/wrap consequences are deduced, not coded (◐).

## BR-014 - Fixed interest-transaction attributes
- statement: Every generated interest transaction carries values fixed independently of the source category: `TRAN-TYPE-CD = '01'`, `TRAN-CAT-CD = '05'`, `TRAN-SOURCE = 'System'`, description `'Int. for a/c <ACCT-ID>'`, amount = that row's monthly interest, merchant id 0, merchant name/city/zip spaces, and card number copied from the account's xref record.
- anchors: `app/cbl/CBACT04C.cbl:482-495`
- units affected: interest-calculation, transaction-posting (owns the `CVTRA05Y` record these fixed attributes fill; the fixed type/category codes determine how its pipeline keys and re-categorizes the rows, cf. BR-015; units-affected extended by critic round 1)
- confidence: ●
- evidence: literal MOVEs `'01'`/`'05'`/`'System'` at 482-484; `MOVE WS-MONTHLY-INT TO TRAN-AMT` at 490; `MOVE XREF-CARD-NUM TO TRAN-CARD-NUM` at 495.

## BR-015 - Posted category has no rate row (round-trip fragility)
- statement: Generated interest transactions are typed (type `'01'`, category `'05'`), a combination with no rate row in any disclosure-group seed family (type 01 covers categories 0001-0004 only); if posted interest ever flows back into TCATBALF category balances, the rate lookup for (group, 01, 0005) misses and — the seed also lacks a DEFAULT row for it — the next run abends per BR-006.
- anchors: `app/cbl/CBACT04C.cbl:482-483`, `app/data/ASCII/discgrp.txt:1-4`
- units affected: interest-calculation, transaction-posting (owns the posting pipeline that would re-categorize these transactions)
- confidence: ◐
- evidence: fixed constants at 482-483 (●); seed coverage shows no (01, 0005) row; the re-flow into TCATBALF is hypothetical — no producer/consumer of that round trip is in this unit's files.

## BR-016 - Timestamps synthesized at posting time
- statement: Both `TRAN-ORIG-TS` and `TRAN-PROC-TS` of a generated transaction receive the same value: the wall clock at posting time, formatted DB2-style `YYYY-MM-DD-HH.MM.SS.nn0000` (4-digit year from `FUNCTION CURRENT-DATE`, hundredths of seconds, literal `'0000'` tail); no origination timestamp is carried from any earlier event.
- anchors: `app/cbl/CBACT04C.cbl:496-498`, `app/cbl/CBACT04C.cbl:613-624`
- units affected: interest-calculation, transaction-posting (owns the transaction timestamp fields' downstream use)
- confidence: ●
- evidence: `PERFORM Z-GET-DB2-FORMAT-TIMESTAMP` then `MOVE DB2-FORMAT-TS` to both fields; assembly moves at 615-624 with `'-'`/`'.'` separators and `'0000'` into `DB2-REST`.

## BR-017 - Unknown account or xref row aborts the batch
- statement: A TCATBALF row whose account id has no account-master record, or whose account has no xref entry, is fatal: after a `DISPLAY 'ACCOUNT NOT FOUND:'` the program abends with code 999 — a single orphan balance row kills the entire run, with no skip, count or quarantine.
- anchors: `app/cbl/CBACT04C.cbl:372-390`, `app/cbl/CBACT04C.cbl:393-412`
- units affected: interest-calculation, account-management (owns the account master and xref data being read)
- confidence: ●
- evidence: `READ ACCOUNT-FILE ... INVALID KEY DISPLAY` then status-≠00 path performs `9999-ABEND-PROGRAM`; same for `1110-GET-XREF-DATA` read by alternate key.

## BR-018 - Any file error aborts the run
- statement: Every file operation (open, read, write, rewrite, close) on all five datasets checks a 2-byte FILE STATUS; any status other than `'00'` — and other than `'10'` (EOF) on the TCATBALF sequential read — leads to a DISPLAY, the 4-digit status rendering, and an immediate batch abend (CEE3ABD code 999) without closing the remaining files.
- anchors: `app/cbl/CBACT04C.cbl:234-323`, `app/cbl/CBACT04C.cbl:325-348`, `app/cbl/CBACT04C.cbl:350-370`, `app/cbl/CBACT04C.cbl:500-514`, `app/cbl/CBACT04C.cbl:522-611`
- units affected: interest-calculation
- confidence: ●
- evidence: uniform pattern `IF status = '00' MOVE 0 TO APPL-RESULT ELSE ... PERFORM 9999-ABEND-PROGRAM` in every I/O paragraph; only `TCATBALF-STATUS = '10'` maps to `APPL-EOF` instead (330-340).

## BR-019 - Account grouping depends on key order
- statement: TCATBALF is read sequentially in ascending primary-key order (account id, transaction type, category) and the single-pass control break relies entirely on that order: an account's rows must be contiguous and each account posts exactly when a different account id appears; the program sorts nothing and checks no ordering.
- anchors: `app/cbl/CBACT04C.cbl:28-32`, `app/cbl/CBACT04C.cbl:63-66`, `app/cbl/CBACT04C.cbl:194`
- units affected: interest-calculation
- confidence: ●
- evidence: `ACCESS MODE IS SEQUENTIAL`, `RECORD KEY IS FD-TRAN-CAT-KEY` = (9(11), X(02), 9(04)); control break `IF TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM`; KSDS unique primary keys make rows of one account contiguous.

## BR-020 - Run parameter consumed unvalidated
- statement: The run's PARM string is used verbatim as the transaction-id prefix: `PARM-DATE PIC X(10)` is never checked for length, format or date validity anywhere in the program — any 10-character PARM is accepted and stamped into every generated transaction id.
- anchors: `app/cbl/CBACT04C.cbl:176-178`, `app/cbl/CBACT04C.cbl:476-480`, `app/jcl/INTCALC.jcl:22`
- units affected: interest-calculation, transaction-posting (ids land in its record layout)
- confidence: ●
- evidence: `PARM-DATE`'s only use is the `STRING` into `TRAN-ID`; INTCALC passes `PARM='2022071800'`; no validation code exists (program read end to end).

## BR-021 - Non-atomic account update window
- statement: An account's master record is read when its group starts and rewritten only when the next account appears; any concurrent change to that record in the window (ACCTFILE is allocated `DISP=SHR` while opened I-O) is silently overwritten by the rewrite, which carries no key or version check.
- anchors: `app/cbl/CBACT04C.cbl:202-203`, `app/cbl/CBACT04C.cbl:350-356`, `app/jcl/INTCALC.jcl:33-34`
- units affected: interest-calculation, account-management (its record is the one exposed to lost updates)
- confidence: ◐
- evidence: read at 202-203, rewrite at 356 deferred to the next account switch, `OPEN I-O` at 291, `DISP=SHR` in the JCL — sequencing ●; the lost-update consequence under concurrent access is deduced (◐).

## BR-022 - Fees are a no-op stub
- statement: The fee step performed for every rate-bearing row computes and posts nothing: `1400-COMPUTE-FEES` contains only the comment `* To be implemented` — no fee is ever charged by this run, despite the JCL contract promising to "compute interest and fees".
- anchors: `app/cbl/CBACT04C.cbl:216`, `app/cbl/CBACT04C.cbl:518-520`, `app/jcl/INTCALC.jcl:20`
- units affected: interest-calculation
- confidence: ●
- evidence: `PERFORM 1400-COMPUTE-FEES` at 216; paragraph body at 518-520 is the comment plus `EXIT`.

## BR-023 - Every balance record echoed to SYSOUT
- statement: Every balance record read — account ids and balances — is echoed verbatim to SYSOUT as a normal part of processing, between `START OF EXECUTION` and `END OF EXECUTION` banners; the job log receives the full input content each run.
- anchors: `app/cbl/CBACT04C.cbl:192-193`, `app/cbl/CBACT04C.cbl:181`, `app/cbl/CBACT04C.cbl:230`
- units affected: interest-calculation
- confidence: ●
- evidence: `ADD 1 TO WS-RECORD-COUNT` then `DISPLAY TRAN-CAT-BAL-RECORD` inside the main loop; banners at loop entry/exit.

## BR-024 - One run = one month's accrual, no idempotency guard
- statement: Each run applies exactly one month's interest to every rate-bearing row (annual rate / 1200); there is no per-account already-accrued marker, no run-date comparison against the balance data, and the run parameter is used only as an id prefix — running INTCALC twice in a month accrues two months' interest.
- anchors: `app/cbl/CBACT04C.cbl:464-465`, `app/jcl/INTCALC.jcl:22`
- units affected: interest-calculation
- confidence: ◐
- evidence: the /1200 constant and the absence of any accrual-date guard are readable (●, program read end to end); "twice in a month accrues twice" is the deduced operational consequence (◐).

## BR-025 - Inputs never modified
- statement: The run writes nothing to its input files: TCATBALF, XREFFILE and DISCGRP are opened INPUT only; persisted effects are limited to account-master rewrites and the new SYSTRAN(+1) generation.
- anchors: `app/cbl/CBACT04C.cbl:236`, `app/cbl/CBACT04C.cbl:254`, `app/cbl/CBACT04C.cbl:272`, `app/cbl/CBACT04C.cbl:291`, `app/cbl/CBACT04C.cbl:309`, `app/jcl/INTCALC.jcl:37-41`
- units affected: interest-calculation
- confidence: ●
- evidence: `OPEN INPUT` for the three lookups, `OPEN I-O` only for ACCTFILE, `OPEN OUTPUT` only for TRANSACT.

## BR-026 - Card number via xref alternate key
- statement: The card number stamped on each interest transaction is obtained by reading the xref file randomly by the alternate key account id (`FD-XREF-ACCT-ID`), not by the card-number primary key; the transaction carries whichever card the xref returns for that account.
- anchors: `app/cbl/CBACT04C.cbl:38`, `app/cbl/CBACT04C.cbl:204-205`, `app/cbl/CBACT04C.cbl:393-398`, `app/cbl/CBACT04C.cbl:495`
- units affected: interest-calculation, account-management (owns the xref record layout `CVACT03Y`); the xref dataset is provisioned by card-management's `XREFFILE` JCL
- confidence: ●
- evidence: `ALTERNATE RECORD KEY IS FD-XREF-ACCT-ID` in SELECT; `READ XREF-FILE ... KEY IS FD-XREF-ACCT-ID`; `MOVE XREF-CARD-NUM TO TRAN-CARD-NUM`.

## BR-027 - Rate table provisioning is an idempotent rebuild
- statement: The disclosure-group KSDS is provisioned by job DISCGRP as a full replace: any existing cluster is deleted first with `SET MAXCC = 0` (a delete-no-op never fails the job), the cluster is redefined (`KEYS(16 0)`, `RECORDSIZE(50 50)`), and the seed flat file `AWS.M2.CARDDEMO.DISCGRP.PS` is REPRO'd into it — re-running the job always yields exactly the seed's rate table.
- anchors: `app/jcl/DISCGRP.jcl:22-27`, `app/jcl/DISCGRP.jcl:33-49`, `app/jcl/DISCGRP.jcl:54-61`
- units affected: interest-calculation
- confidence: ●
- evidence: IDCAMS `DELETE ... CLUSTER` + `SET MAXCC = 0` in STEP05, `DEFINE CLUSTER` in STEP10, `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` in STEP15.

## BR-028 - disclosure-group open failure reported with another dataset's message
- statement: A disclosure-group file open failure is reported with the wrong dataset's message: `0200-DISCGRP-OPEN` displays `ERROR OPENING DALY REJECTS FILE` although the step opens `DISCGRP-FILE` — the SYSOUT diagnostic points the operator at the daily-rejects dataset, while the correctly-decoded `DISCGRP-STATUS` and the abend (per BR-018) reflect the rate-table file.
- anchors: `app/cbl/CBACT04C.cbl:281`, `app/cbl/CBACT04C.cbl:272-284`
- units affected: interest-calculation
- confidence: ●
- evidence: `DISPLAY 'ERROR OPENING DALY REJECTS FILE'` at 281 inside `0200-DISCGRP-OPEN` (`OPEN INPUT DISCGRP-FILE` at 272); `MOVE DISCGRP-STATUS TO IO-STATUS` at 282 decodes the correct status — only the message text is misattributed, the same error-path pattern as BR-074 in the posting engine. Added by critic round 1 from the excavation's error-handling notes (analysis.md, `0200-DISCGRP-OPEN`).

## BR-050 - post-or-reject dispatch
- statement: Every successfully read daily transaction is either posted in full (all three file updates) or written to the reject file - never both, never neither; the only third outcome is an abend on a file error.
- anchors: `app/cbl/CBTRN02C.cbl:205-216`, `app/cbl/CBTRN02C.cbl:211-216`
- units affected: transaction-posting
- confidence: ●
- evidence: Reason 0 after `1500-VALIDATE-TRAN` → `2000-POST-TRANSACTION`; any other reason → reject count + `2500-WRITE-REJECT-REC`; no third branch exists.

## BR-051 - per-record counting and reason reset
- statement: For each record read, the validation reason is reset to 0 / SPACES before validation, and `WS-TRANSACTION-COUNT` is incremented for every record read - posted or rejected - so the end-of-run "TRANSACTIONS PROCESSED" count reports total records, not posted records; "TRANSACTIONS REJECTED" counts rejects only.
- anchors: `app/cbl/CBTRN02C.cbl:205-209`, `app/cbl/CBTRN02C.cbl:206`, `app/cbl/CBTRN02C.cbl:214`, `app/cbl/CBTRN02C.cbl:227-228`
- units affected: transaction-posting
- confidence: ●
- evidence: `ADD 1 TO WS-TRANSACTION-COUNT` at 206 runs before validation and unconditionally for each read record; rejects additionally increment `WS-REJECT-COUNT` at 214.

## BR-052 - card resolution through cross-reference
- statement: A transaction's card number must resolve to an account through the card cross-reference (`AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`, read by the 16-byte card number; key `FD-XREF-CARD-NUM` = `DALYTRAN-CARD-NUM`) - the same cross-reference dataset the interest unit reads, so xref content changes ripple into both units' behavior; an unresolved card rejects the transaction with reason 100 `INVALID CARD NUMBER FOUND` and no further validation runs.
- anchors: `app/cbl/CBTRN02C.cbl:380-392`, `app/cbl/CBTRN02C.cbl:370-376`, `app/cbl/CBTRN02C.cbl:40-44`, `app/jcl/POSTTRAN.jcl:32-33`
- units affected: transaction-posting, interest-calculation
- confidence: ●
- evidence: `1500-A-LOOKUP-XREF` reads `XREF-FILE` (INDEXED/RANDOM keyed `FD-XREF-CARD-NUM`) by card number; `INVALID KEY` sets reason 100; the account lookup runs only if the reason is still 0; the sharing with the interest unit is recorded in `retrospec/ledger/canonical.md`. Merged from BR-084.

## BR-053 - account existence
- statement: The account id resolved by the cross-reference must exist in the account master; a missing account rejects the transaction with reason 101 `ACCOUNT RECORD NOT FOUND` before any limit or expiry test.
- anchors: `app/cbl/CBTRN02C.cbl:393-399`, `app/cbl/CBTRN02C.cbl:394-395`
- units affected: transaction-posting
- confidence: ●
- evidence: `1500-B-LOOKUP-ACCT` reads `ACCOUNT-FILE` by `FD-ACCT-ID` moved from `XREF-ACCT-ID`; `INVALID KEY` → reason 101; overlimit/expiry tests sit in the `NOT INVALID KEY` branch.

## BR-054 - overlimit test
- statement: A transaction passes the limit test iff `ACCT-CREDIT-LIMIT >= ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`; otherwise it is rejected with reason 102 `OVERLIMIT TRANSACTION` - the projected balance, not the current balance, is compared against the credit limit.
- anchors: `app/cbl/CBTRN02C.cbl:403-413`, `app/cbl/CBTRN02C.cbl:407`
- units affected: transaction-posting
- confidence: ●
- evidence: `COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` then `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL` pass else reason 102.

## BR-055 - account expiry test
- statement: A transaction passes the expiry test iff `ACCT-EXPIRAION-DATE` (verbatim field name) is >= the first 10 bytes of `DALYTRAN-ORIG-TS`; otherwise it is rejected with reason 103 `TRANSACTION RECEIVED AFTER ACCT EXPIRATION`; the decision is a byte-string comparison, so its correctness requires both operands to be same-format sortable date strings.
- anchors: `app/cbl/CBTRN02C.cbl:414-420`, `app/cbl/CBTRN02C.cbl:414`
- units affected: transaction-posting
- confidence: ●
- evidence: `IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` - an alphanumeric COBOL compare; the format of `ACCT-EXPIRAION-DATE` (owned by `CVACT01Y`, out of packet) and of the 26-char original timestamp's first 10 bytes is not defined in this unit's files.

## BR-056 - last-failure-wins reject reason
- statement: The overlimit and expiry tests run sequentially, not ELSE-chained: a transaction failing both is rejected with reason 103 (the later test's code overwrites 102), so the reject trailer records only the last failing check.
- anchors: `app/cbl/CBTRN02C.cbl:407-420`, `app/cbl/CBTRN02C.cbl:410-418`
- units affected: transaction-posting
- confidence: ●
- evidence: Two independent `IF`s inside the `NOT INVALID KEY` branch; each failure `MOVE`s its own reason over any previously set one.

## BR-057 - closed validation set
- statement: Posting validation consists of exactly four checks (card in xref, account exists, limit, expiry); any transaction passing all four posts, no matter what else is wrong with it - the source marks the set explicitly incomplete with `* ADD MORE VALIDATIONS HERE`.
- anchors: `app/cbl/CBTRN02C.cbl:370-378`, `app/cbl/CBTRN02C.cbl:377`
- units affected: transaction-posting
- confidence: ●
- evidence: `1500-VALIDATE-TRAN` performs only `1500-A-LOOKUP-XREF` and (conditionally) `1500-B-LOOKUP-ACCT`; the stub comment sits at the paragraph's end.

## BR-058 - posted record copies business fields and regenerates the processing timestamp
- statement: Posting copies the 12 business fields of the daily record verbatim into the master record (`DALYTRAN-ID`..`DALYTRAN-ORIG-TS` → `TRAN-*`), never copies the input's `DALYTRAN-PROC-TS`, and stamps `TRAN-PROC-TS` from the current time - a re-posted transaction always carries a fresh processing timestamp.
- anchors: `app/cbl/CBTRN02C.cbl:425-438`, `app/cbl/CBTRN02C.cbl:437-438`
- units affected: transaction-posting
- confidence: ●
- evidence: `2000-POST-TRANSACTION` MOVEs id, type, category, source, desc, amount, merchant id/name/city/zip, card number, orig ts; `Z-GET-DB2-FORMAT-TIMESTAMP` output is moved to `TRAN-PROC-TS`; no move touches `DALYTRAN-PROC-TS`.

## BR-059 - processing timestamp format
- statement: `TRAN-PROC-TS` is a 26-character string of the form `YYYY-MM-DD-HH.MIN.SS.hh0000` built from `FUNCTION CURRENT-DATE` with separators `-`/`.` moved explicitly and a literal `'0000'` as the trailing 4 bytes.
- anchors: `app/cbl/CBTRN02C.cbl:692-705`, `app/cbl/CBTRN02C.cbl:149-174`, `app/cbl/CBTRN02C.cbl:701`
- units affected: transaction-posting
- confidence: ●
- evidence: `Z-GET-DB2-FORMAT-TIMESTAMP` re-assembles `COBOL-TS` into `DB2-FORMAT-TS` X(26); `MOVE '0000' TO DB2-REST` and separator moves at 701-703; same construction pattern as the interest unit's `CBACT04C` per `retrospec/ledger/canonical.md`.

## BR-060 - category balance upsert
- statement: For every posted transaction, the category-balance row keyed by (`FD-TRANCAT-ACCT-ID` = `XREF-ACCT-ID`, `FD-TRANCAT-TYPE-CD` = `DALYTRAN-TYPE-CD`, `FD-TRANCAT-CD` = `DALYTRAN-CAT-CD`) in `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` - the same file and composite key the interest unit seeds and reads - is updated by adding `DALYTRAN-AMT` to `TRAN-CAT-BAL`; if no row exists (status '23'), a new initialized row is created with `TRAN-CAT-BAL` = the amount; any TCATBAL read/write/rewrite status other than '00'/'23' abends the run; both units' arithmetic must agree on the 50-byte record layout and the sign convention of `TRAN-CAT-BAL`.
- anchors: `app/cbl/CBTRN02C.cbl:467-528`, `app/cbl/CBTRN02C.cbl:526-542`, `app/cbl/CBTRN02C.cbl:57-61`, `app/cbl/CBTRN02C.cbl:91-97`, `app/jcl/POSTTRAN.jcl:41-42`
- units affected: transaction-posting, interest-calculation
- confidence: ●
- evidence: `2700-UPDATE-TCATBAL` reads by the composite key (`FD-TRAN-CAT-KEY` = `FD-TRANCAT-ACCT-ID` 9(11) + `FD-TRANCAT-TYPE-CD` X(02) + `FD-TRANCAT-CD` 9(04)); create path `INITIALIZE`s, re-moves the key, `ADD`s, `WRITE`s; update path `ADD`s and `REWRITE`s; the `TCATBALF` KSDS is shared with the interest unit's `CBACT04C` per `retrospec/ledger/canonical.md`, both units reading/adding/REWRITEing without coordination. Merged from BR-082.

## BR-061 - account balance arithmetic
- statement: Every posted transaction adds `DALYTRAN-AMT` to `ACCT-CURR-BAL`; if the amount is >= 0 it also adds it to `ACCT-CURR-CYC-CREDIT`, otherwise to `ACCT-CURR-CYC-DEBIT` - the debit bucket accumulates negative sums - and the account record is rewritten on the same `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` the interest pipeline consumes, so any account-level invariant the interest unit assumes must hold after a posting run, not just before it.
- anchors: `app/cbl/CBTRN02C.cbl:545-554`, `app/cbl/CBTRN02C.cbl:51-55`, `app/jcl/POSTTRAN.jcl:39-40`
- units affected: transaction-posting, interest-calculation
- confidence: ●
- evidence: `2800-UPDATE-ACCOUNT-REC`: `ADD DALYTRAN-AMT TO ACCT-CURR-BAL`; `IF DALYTRAN-AMT >= 0` credit else debit; `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD` with `ACCOUNT-FILE` opened I-O; the dataset is shared with the interest unit per `retrospec/ledger/canonical.md`; the cycle buckets updated here are the same ones BR-054 reads for the limit test. Merged from BR-081.

## BR-062 - posting order is fixed and non-atomic
- statement: Posting updates the three files in the fixed order category-balance → account master → transaction master, with no rollback: an error or abend at the transaction-master write leaves both balances already updated and no transaction record, so a rerun re-applies the balance updates for every record up to the failure point.
- anchors: `app/cbl/CBTRN02C.cbl:440-442`, `app/cbl/CBTRN02C.cbl:562-578`
- units affected: transaction-posting
- confidence: ●
- evidence: `PERFORM 2700-UPDATE-TCATBAL` / `2800-UPDATE-ACCOUNT-REC` / `2900-WRITE-TRANSACTION-FILE` in sequence; a non-'00' write status at 566-577 displays and abends after 440-441 have committed; no checkpoint or backout exists in the program.

## BR-063 - transaction master append
- statement: A posted transaction is appended to the transaction master by `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` under key `FD-TRANS-ID` (= `TRAN-ID`); any write status other than '00' (e.g. duplicate transaction id, status '22') displays the status and abends the run with code 999.
- anchors: `app/cbl/CBTRN02C.cbl:562-578`, `app/cbl/CBTRN02C.cbl:564`, `app/cbl/CBTRN02C.cbl:34-38`
- units affected: transaction-posting
- confidence: ●
- evidence: `2900-WRITE-TRANSACTION-FILE` writes the 350-byte record; `TRANSACT-FILE` is INDEXED/RANDOM keyed `FD-TRANS-ID`; error path calls `9999-ABEND-PROGRAM`.

## BR-064 - account rewrite failure is silent
- statement: If the account-master `REWRITE` fails (`INVALID KEY`), posting does not stop, flag, or reject: reason 109 `ACCOUNT RECORD NOT FOUND` is set but nothing consumes it, the transaction write proceeds, and the next record's reset wipes it - the balance update is lost without any message.
- anchors: `app/cbl/CBTRN02C.cbl:554-559`, `app/cbl/CBTRN02C.cbl:208`, `app/cbl/CBTRN02C.cbl:442`
- units affected: transaction-posting
- confidence: ●
- evidence: The `INVALID KEY` branch of the `REWRITE` at 554-559 only MOVEs reason 109; the reason-zero test at 211 runs before posting, never after it, so 109 never reaches the reject branch; `MOVE 0 TO WS-VALIDATION-FAIL-REASON` at 208 clears it on the next record.

## BR-065 - reject record contract
- statement: Every rejected transaction is written to a new rejects generation as a 430-byte record: the original 350-byte daily record verbatim, followed by an 80-byte trailer of reason `PIC 9(04)` plus description `X(76)`; a write failure abends the run.
- anchors: `app/cbl/CBTRN02C.cbl:446-465`, `app/cbl/CBTRN02C.cbl:176-182`, `app/cbl/CBTRN02C.cbl:81-84`, `app/jcl/POSTTRAN.jcl:34-38`
- units affected: transaction-posting
- confidence: ●
- evidence: `2500-WRITE-REJECT-REC` moves `DALYTRAN-RECORD` and `WS-VALIDATION-TRAILER` into `REJECT-RECORD` and `WRITE`s it; JCL allocates `AWS.M2.CARDDEMO.DALYREJS(+1)` with `DCB=(RECFM=F,LRECL=430,BLKSIZE=0)` matching 350+80.

## BR-066 - job exit code reflects rejects
- statement: The posting job ends normally with `RETURN-CODE = 4` if and only if at least one transaction was rejected; with zero rejects the return code is 0; the processed/rejected counts are displayed to SYSOUT in either case.
- anchors: `app/cbl/CBTRN02C.cbl:221-231`, `app/cbl/CBTRN02C.cbl:229-231`
- units affected: transaction-posting
- confidence: ●
- evidence: `IF WS-REJECT-COUNT > 0 MOVE 4 TO RETURN-CODE` before `GOBACK` - the scheduler-visible condition for the daily cycle.

## BR-067 - file errors abend, business failures never do
- statement: Any open/read/write/close failure on any of the six files (except the tolerated TCATBAL '23') displays an error message, decodes the two-byte VSAM status, and abends via `CEE3ABD` code 999; business validation failures (bad card, missing account, overlimit, expired) never abend - they produce a reject record and the run continues.
- anchors: `app/cbl/CBTRN02C.cbl:236-343`, `app/cbl/CBTRN02C.cbl:707-711`, `app/cbl/CBTRN02C.cbl:211-216`, `app/cbl/CBTRN02C.cbl:714-727`
- units affected: transaction-posting
- confidence: ●
- evidence: Every error branch follows DISPLAY → `9910-DISPLAY-IO-STATUS` → `9999-ABEND-PROGRAM` (`CALL 'CEE3ABD' USING ABCODE, TIMING`, ABCODE 999); the reject path has no abend on the business reasons.

## BR-068 - daily input record contract
- statement: The daily transaction file is read sequentially as 350-byte records laid out by `CVTRA06Y` (`DALYTRAN-ID` X(16) ... `FILLER` X(20)), until a read returns status '10' (end of file); any other read failure abends.
- anchors: `app/cpy/CVTRA06Y.cpy:2-18`, `app/cbl/CBTRN02C.cbl:29-32`, `app/cbl/CBTRN02C.cbl:345-369`, `app/cbl/CBTRN02C.cbl:66-69`
- units affected: transaction-posting
- confidence: ●
- evidence: `READ DALYTRAN-FILE INTO DALYTRAN-RECORD` with status '00'/'10'/'other' branches; the FD record is 16+334 = 350 bytes matching the copybook.

## BR-069 - end-of-file guards the whole posting body
- statement: In the posting engine, the end-of-file condition terminates the record loop before any processing: the read that returns status '10' triggers no count, validation, posting, or reject for that attempt.
- anchors: `app/cbl/CBTRN02C.cbl:202-217`, `app/cbl/CBTRN02C.cbl:345-369`
- units affected: transaction-posting
- confidence: ●
- evidence: `1000-DALYTRAN-GET-NEXT` sets `END-OF-FILE 'Y'` at EOF; `IF END-OF-FILE = 'N'` at 205 wraps the entire body - the correct guard, in contrast to the verification pass (BR-073).

## BR-070 - verification pass never modifies data
- statement: The verification program `CBTRN01C` performs no posting and no file update of any kind: it contains no `WRITE` or `REWRITE`; every outcome (record echo, xref hit, account hit, skip) is a `DISPLAY` to SYSOUT only.
- anchors: `app/cbl/CBTRN01C.cbl:154-494`, `app/cbl/CBTRN01C.cbl:167-169`
- units affected: transaction-posting
- confidence: ●
- evidence: Whole procedure division read: the only outputs are `DISPLAY`s and the `CEE3ABD` call on file errors; all six files are opened INPUT - despite the header comment `Post the records from daily transaction file.` at `app/cbl/CBTRN01C.cbl:5`.

## BR-071 - unverified card skips the transaction
- statement: In the verification pass, a card number absent from the cross-reference is not an error: the program displays `CARD NUMBER <n> COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-<id>` and continues with the next record; nothing is persisted.
- anchors: `app/cbl/CBTRN01C.cbl:180-184`, `app/cbl/CBTRN01C.cbl:227-239`
- units affected: transaction-posting
- confidence: ●
- evidence: The `ELSE` of `WS-XREF-READ-STATUS = 0` displays the skip message; `2000-LOOKUP-XREF` sets status 4 on `INVALID KEY` and continues.

## BR-072 - verification resolves the account on every xref hit
- statement: In the verification pass, whenever the card resolves in the cross-reference, the account is read by `XREF-ACCT-ID`; a miss displays `ACCOUNT <id> NOT FOUND`, a hit displays `SUCCESSFUL READ OF ACCOUNT FILE`; in both cases the run continues.
- anchors: `app/cbl/CBTRN01C.cbl:173-179`, `app/cbl/CBTRN01C.cbl:241-250`
- units affected: transaction-posting
- confidence: ●
- evidence: `3000-READ-ACCOUNT` reads `ACCOUNT-FILE` by `FD-ACCT-ID`; the caller only `DISPLAY`s on a non-zero `WS-ACCT-READ-STATUS`.

## BR-073 - verification processes the last record's card twice after EOF
- statement: In the verification pass, after the read that sets the EOF flag, the xref and account lookups still execute once more using the previous record's stale `DALYTRAN-RECORD` contents - only the record echo is guarded - so the last transaction's card/account resolution is evaluated a second time before the loop exits.
- anchors: `app/cbl/CBTRN01C.cbl:164-186`, `app/cbl/CBTRN01C.cbl:167-169`
- units affected: transaction-posting
- confidence: ●
- evidence: The `IF END-OF-DAILY-TRANS-FILE = 'N'` guard at 167 protects only the `DISPLAY` at 168; the lookup block at 170-184 sits outside that guard (contrast `CBTRN02C` BR-069).

## BR-074 - close-failure status is misattributed
- statement: A close failure is reported with the wrong file's message and status: in the verification pass a `DALYTRAN` close failure displays `ERROR CLOSING CUSTOMER FILE` and decodes `CUSTFILE-STATUS`; in the posting engine a `DALYREJS` close failure decodes `XREFFILE-STATUS`.
- anchors: `app/cbl/CBTRN01C.cbl:361-377`, `app/cbl/CBTRN02C.cbl:637-653`, `app/cbl/CBTRN02C.cbl:648-649`
- units affected: transaction-posting
- confidence: ●
- evidence: `9000-DALYTRAN-CLOSE` tests `DALYTRAN-STATUS` for control flow but displays/decodes the customer-file message and status; `9300-DALYREJS-CLOSE` displays the right message but `MOVE XREFFILE-STATUS TO IO-STATUS`.

## BR-075 - verification requires allocated files it never reads
- statement: A verification run requires the customer, card and transaction-master datasets to be allocated and openable: `CBTRN01C` opens `CUSTFILE`, `CARDFILE` and `TRANFILE` and abends on any open failure, although no `READ` ever targets them.
- anchors: `app/cbl/CBTRN01C.cbl:157-162`, `app/cbl/CBTRN01C.cbl:271-289`, `app/cbl/CBTRN01C.cbl:202-250`
- units affected: transaction-posting
- confidence: ●
- evidence: `PERFORM 0100-CUSTFILE-OPEN` etc. at 158/160/162 with `OPEN INPUT` at 273/309/345 and abend on non-'00' status; the only `READ`s are `DALYTRAN-FILE`, `XREF-FILE`, `ACCOUNT-FILE`.

## BR-076 - transaction master record and key contract
- statement: The transaction master stores fixed 350-byte records laid out by `CVTRA05Y` with the 16-byte `TRAN-ID` at offset 0 as the unique key - the cluster is defined `KEYS(16 0)`, `RECORDSIZE(350 350)`, so a second record with the same `TRAN-ID` cannot coexist (write fails with status '22' and abends the posting run per BR-063).
- anchors: `app/cpy/CVTRA05Y.cpy:2-18`, `app/cbl/CBTRN02C.cbl:71-74`, `app/jcl/TRANFILE.jcl:49-62`, `app/jcl/TRANFILE.jcl:53-54`
- units affected: transaction-posting
- confidence: ●
- evidence: Copybook RECLN 350; FD `FD-TRANFILE-REC` = `FD-TRANS-ID` X(16) + `FD-ACCT-DATA` X(334); IDCAMS `DEFINE CLUSTER` with matching KEYS/RECORDSIZE.

## BR-077 - non-unique alternate index on the processing timestamp
- statement: The transaction master carries an alternate index keyed on the 26-byte processed timestamp at 0-based displacement 304, declared `NONUNIQUEKEY` (several transactions may share one processing timestamp) with `UPGRADE` (maintained on future writes); a standalone job rebuilds it identically when it is damaged.
- anchors: `app/jcl/TRANFILE.jcl:79-92`, `app/jcl/TRANIDX.jcl:22-35`, `app/jcl/TRANIDX.jcl:20`
- units affected: transaction-posting
- confidence: ●
- evidence: `DEFINE ALTERNATEINDEX ... KEYS(26 304) NONUNIQUEKEY UPGRADE`; the job comment reads `CREATE ALTERNATE INDEX ON PROCESSED TIMESTAMP`; 304 = the byte offset of `TRAN-PROC-TS` derived by summing the preceding `TRAN-RECORD` field lengths (16+2+4+10+100+11+9+50+50+10+16+26).

## BR-078 - master re-provisioning procedure
- statement: Re-provisioning the transaction master is a fixed eight-stage sequence: close the CICS files (`CEMT SET FIL(TRANSACT/CXACAIX) CLO`), delete the cluster and AIX idempotently (any `MAXCC LE 08` reset to 0), define the KSDS, seed it by `REPRO` from `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT`, define the AIX and its path, `BLDINDEX`, then reopen the CICS files (`CEMT ... OPE`).
- anchors: `app/jcl/TRANFILE.jcl:22-28`, `app/jcl/TRANFILE.jcl:32-41`, `app/jcl/TRANFILE.jcl:49-62`, `app/jcl/TRANFILE.jcl:67-75`, `app/jcl/TRANFILE.jcl:79-92`, `app/jcl/TRANFILE.jcl:96-112`, `app/jcl/TRANFILE.jcl:116-122`
- units affected: transaction-posting
- confidence: ●
- evidence: Steps `CLCIFIL` (26-27), `STEP05` (35-40), `STEP10` (49), `STEP15` (70), `STEP20` (82), `STEP25` (99), `STEP30` (109), `OPCIFIL` (120-121) in job `TRANFILE`.

## BR-079 - merge ingestion bypasses validation
- statement: Transactions can enter the master through a second, validation-free path: `COMBTRAN` sorts `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` concatenated with `AWS.M2.CARDDEMO.SYSTRAN(0)` ascending by the 16-byte `TRAN-ID` into a new `TRANSACT.COMBINED(+1)` generation and `REPRO`s it into the master - no card, account, limit or expiry check runs on this path.
- anchors: `app/jcl/COMBTRAN.jcl:22-48`, `app/jcl/COMBTRAN.jcl:28`, `app/jcl/COMBTRAN.jcl:30`, `app/jcl/COMBTRAN.jcl:48`
- units affected: transaction-posting
- confidence: ●
- evidence: Job steps are only `PGM=SORT` (SYMNAMES `TRAN-ID,1,16,CH`, `SORT FIELDS=(TRAN-ID,A)`) and `PGM=IDCAMS` (`REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)`); no COBOL validation program is executed.

## BR-080 - rejects retention limit and per-run generation
- statement: Reject files are generation data sets: every posting run allocates a new `AWS.M2.CARDDEMO.DALYREJS(+1)` generation (created at file-open time, even if no reject is ever written), and the GDG is defined `LIMIT(5)` with `SCRATCH` - only five reject generations are retained, older ones are scratched.
- anchors: `app/jcl/DALYREJS.jcl:24-28`, `app/jcl/DALYREJS.jcl:26`, `app/jcl/POSTTRAN.jcl:34-38`, `app/cbl/CBTRN02C.cbl:198`
- units affected: transaction-posting
- confidence: ●
- evidence: `DEFINE GENERATIONDATAGROUP (NAME(AWS.M2.CARDDEMO.DALYREJS) LIMIT(5) SCRATCH)`; `POSTTRAN` allocates `DSN=AWS.M2.CARDDEMO.DALYREJS(+1)` `DISP=(NEW,CATLG,DELETE)` and `CBTRN02C` opens it OUTPUT before the read loop.

## BR-083 - interest transactions re-enter the master through the merge
- statement: The transaction master ingests the interest unit's output through `COMBTRAN`: the generation `AWS.M2.CARDDEMO.SYSTRAN(0)` (written by the interest calculation job) is concatenated with the master backup and REPRO'd into the master - so a complete transaction history requires the COMBTRAN merge to run after the interest run.
- anchors: `app/jcl/COMBTRAN.jcl:24-26`, `app/jcl/COMBTRAN.jcl:41-48`
- units affected: transaction-posting, interest-calculation
- confidence: ◐
- evidence: `SORTIN` concatenates `TRANSACT.BKUP(0)` and `SYSTRAN(0)`; the `(+1)` producer of `SYSTRAN` is outside this unit's files - attributed to the interest unit (`INTCALC`/`CBACT04C`) via `retrospec/ledger/canonical.md`, not by an anchor in this unit's sources.

## BR-085 - batch posting is unserialized against the online region
- statement: The posting run updates the account and category-balance masters via read-`ADD`-`REWRITE` with the datasets allocated `DISP=SHR` and `SHAREOPTIONS(2 3)` while the CICS region holds the same files open - no enqueue or locking exists in the code, so a concurrent online update landing between the batch `READ` and `REWRITE` of the same record is lost.
- anchors: `app/jcl/POSTTRAN.jcl:39-42`, `app/jcl/TRANFILE.jcl:55`, `app/jcl/TRANFILE.jcl:116-122`, `app/cbl/CBTRN02C.cbl:474-528`, `app/cbl/CBTRN02C.cbl:547-554`
- units affected: transaction-posting, interest-calculation
- confidence: ◐
- evidence: The JCL allocates `ACCTFILE`/`TCATBALF` `DISP=SHR` during I-O REWRITEs, and `TRANFILE.jcl` reopens the same resources in CICS (`CEMT SET FIL(...) OPE`); the lost-update consequence is deduced from the absence of any serialization in both programs (same pattern flagged for the interest unit's `INTCALC` per the canonical notes).

## BR-100 - user id required
- statement: Sign-on rejects a blank User ID (spaces or low-values) with the message 'Please enter User ID ...' and repositions the cursor on the User ID field; no credential lookup is performed.
- anchors: `app/cbl/COSGN00C.cbl:117-122`, `app/cbl/COSGN00C.cbl:138-140`
- units affected: authentication-and-session
- confidence: ●
- evidence: `EVALUATE TRUE` sets `WS-ERR-FLG 'Y'` and re-sends; the `READ-USER-SEC-FILE` is gated by `IF NOT ERR-FLG-ON` [app/cbl/COSGN00C.cbl:138-140].

## BR-101 - password required
- statement: Sign-on rejects a blank Password (spaces or low-values) with the message 'Please enter Password ...' and repositions the cursor on the Password field; no credential lookup is performed.
- anchors: `app/cbl/COSGN00C.cbl:123-127`, `app/cbl/COSGN00C.cbl:138-140`
- units affected: authentication-and-session
- confidence: ●
- evidence: Second `EVALUATE TRUE` branch mirrors BR-100; the same `IF NOT ERR-FLG-ON` gate skips the read.

## BR-102 - credentials case-folded
- statement: Both the User ID and the Password are folded to upper case before verification, making credentials case-insensitive (e.g. 'password' authenticates as 'PASSWORD').
- anchors: `app/cbl/COSGN00C.cbl:132-136`
- units affected: authentication-and-session
- confidence: ●
- evidence: `MOVE FUNCTION UPPER-CASE(...)` applied to `USERIDI` (into `WS-USER-ID`/`CDEMO-USER-ID`) and to `PASSWDI` (into `WS-USER-PWD`).

## BR-103 - identity lookup by exact 8-byte key
- statement: A user is resolved by a single keyed read of CICS file `USRSEC` with `RIDFLD` = the upper-cased user id and `KEYLENGTH` 8; no partial, wildcard or secondary lookup exists.
- anchors: `app/cbl/COSGN00C.cbl:211-219`, `app/cbl/COSGN00C.cbl:39`
- units affected: authentication-and-session
- confidence: ●
- evidence: `EXEC CICS READ DATASET (WS-USRSEC-FILE) RIDFLD (WS-USER-ID) KEYLENGTH (LENGTH OF WS-USER-ID)`; `WS-USRSEC-FILE PIC X(08) VALUE 'USRSEC  '`; the program's only file access is this one read.

## BR-104 - unknown user rejected
- statement: A user id with no `USRSEC` record (read RESP 13, `NOTFND`) is rejected with the message 'User not found. Try again ...' and the cursor repositioned on the User ID field.
- anchors: `app/cbl/COSGN00C.cbl:247-251`
- units affected: authentication-and-session
- confidence: ●
- evidence: `WHEN 13` branch of `EVALUATE WS-RESP-CD` sets the flag, message and cursor, then re-sends the screen.

## BR-105 - cleartext password equality
- statement: Authentication compares the stored password against the entered password by direct string equality of cleartext values; no hashing, salting or encoding is applied on either side.
- anchors: `app/cbl/COSGN00C.cbl:222-223`, `app/cpy/CSUSR01Y.cpy:21`
- units affected: authentication-and-session
- confidence: ●
- evidence: `IF SEC-USR-PWD = WS-USER-PWD` over `SEC-USR-PWD PIC X(08)` stored as cleartext in the 80-byte record.

## BR-106 - wrong password rejected
- statement: A known user whose stored `SEC-USR-PWD` differs from the entered password is rejected with the message 'Wrong Password. Try again ...' and the cursor repositioned on the Password field.
- anchors: `app/cbl/COSGN00C.cbl:241-246`
- units affected: authentication-and-session
- confidence: ●
- evidence: `ELSE` of the password comparison sets the message and `MOVE -1 TO PASSWDL OF COSGN0AI`, then re-sends.

## BR-107 - unreadable registry rejected
- statement: Any `USRSEC` read failure other than not-found (RESP other than 0 or 13) is rejected with the message 'Unable to verify the User ...' and the cursor repositioned on the User ID field.
- anchors: `app/cbl/COSGN00C.cbl:252-256`
- units affected: authentication-and-session
- confidence: ●
- evidence: `WHEN OTHER` branch of `EVALUATE WS-RESP-CD`; `RESP2` is captured but never tested.

## BR-108 - unlimited sign-on retries, no lockout
- statement: The system imposes no limit, delay or lockout on failed sign-on attempts: after every failure the sign-on screen is re-presented and any number of consecutive retries is accepted.
- anchors: `app/cbl/COSGN00C.cbl:241-256`, `app/cbl/COSGN00C.cbl:98-102`
- units affected: authentication-and-session
- confidence: ●
- evidence: Every failure branch only sets a message and re-sends; all then fall through to the plain commarea `RETURN`, and no counter/delay/lockout statement exists anywhere in the fully read program.

## BR-109 - credential length bounded to 8 characters
- statement: User ID and Password entry is bounded to 8 characters each (BMS field `LENGTH=8`); longer input cannot reach the program.
- anchors: `app/bms/COSGN00.bms:156-160`, `app/bms/COSGN00.bms:175-180`
- units affected: authentication-and-session
- confidence: ●
- evidence: `USERID` and `PASSWD` map fields both declare `LENGTH=8`, matching `WS-USER-ID`/`WS-USER-PWD PIC X(08)`.

## BR-110 - password masked on entry
- statement: The Password field is displayed dark (`DRK`) so typed characters are not echoed to the screen; the field renders as '________' initially.
- anchors: `app/bms/COSGN00.bms:175-180`
- units affected: authentication-and-session
- confidence: ●
- evidence: `PASSWD DFHMDF ATTRB=(DRK,FSET,UNPROT) ... INITIAL='________'`.

## BR-111 - session context built on success
- statement: On successful authentication the program builds the session commarea as `CDEMO-FROM-TRANID='CC00'`, `CDEMO-FROM-PROGRAM='COSGN00C'`, `CDEMO-USER-ID` = the upper-cased entered id, `CDEMO-USER-TYPE` = the record's `SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT = 0` (enter state), then hands it to the menu.
- anchors: `app/cbl/COSGN00C.cbl:224-228`, `app/cpy/COCOM01Y.cpy:20-31`
- units affected: authentication-and-session
- confidence: ●
- evidence: Five `MOVE`s into `CDEMO-GENERAL-INFO`; `CDEMO-PGM-ENTER VALUE 0` per [app/cpy/COCOM01Y.cpy:30].

## BR-112 - admin/user routing by type byte
- statement: An authenticated user with type 'A' is transferred (`XCTL`, same CICS task) to the admin menu program `COADM01C`; any other type value goes to the user menu program `COMEN01C` — the single-byte user type is the sole authorization decision at sign-on.
- anchors: `app/cbl/COSGN00C.cbl:230-240`, `app/cpy/COCOM01Y.cpy:27-28`
- units affected: authentication-and-session, user-administration, menu-navigation
- confidence: ●
- evidence: `IF CDEMO-USRTYP-ADMIN` (88 on `'A'`) selects the `XCTL PROGRAM`; `COADM01C` is owned by user-administration and `COMEN01C` by menu-navigation — both receive `CARDDEMO-COMMAREA` as their session token. Cross-cutting.

## BR-113 - user types are 'A' and 'U' only
- statement: User classification is a single byte (`SEC-USR-TYPE`/`CDEMO-USER-TYPE`) with exactly two recognized values: 'A' (admin) and 'U' (user).
- anchors: `app/cpy/COCOM01Y.cpy:26-28`, `app/jcl/DUSRSECJ.jcl:35-44`
- units affected: authentication-and-session, user-administration, menu-navigation
- confidence: ●
- evidence: 88-levels `CDEMO-USRTYP-ADMIN VALUE 'A'` / `CDEMO-USRTYP-USER VALUE 'U'`; all ten seed records carry 'A' or 'U'. Note: `CSUSR01Y` itself declares no 88 on `SEC-USR-TYPE` [app/cpy/CSUSR01Y.cpy:22]. Cross-cutting (downstream menus branch on the same byte).

## BR-114 - pseudo-conversational park on CC00
- statement: Every sign-on path that neither `XCTL`s nor ends the conversation re-parks the terminal on transaction `CC00` carrying the full `CARDDEMO-COMMAREA` as retained CICS session state until the next keypress.
- anchors: `app/cbl/COSGN00C.cbl:98-102`, `app/cpy/COCOM01Y.cpy:19`
- units affected: authentication-and-session
- confidence: ●
- evidence: `EXEC CICS RETURN TRANSID (WS-TRANID) COMMAREA (CARDDEMO-COMMAREA) LENGTH(LENGTH OF CARDDEMO-COMMAREA)`; `WS-TRANID PIC X(04) VALUE 'CC00'` [app/cbl/COSGN00C.cbl:37].

## BR-115 - incoming commarea contents ignored
- statement: The sign-on program never reads the incoming commarea's contents; only its length distinguishes invocations — `EIBCALEN = 0` shows a fresh sign-on screen with the cursor on User ID, any non-zero length dispatches on the attention key (`EIBAID`).
- anchors: `app/cbl/COSGN00C.cbl:80-96`, `app/cbl/COSGN00C.cbl:64-67`
- units affected: authentication-and-session
- confidence: ●
- evidence: The linkage `DFHCOMMAREA`/`LK-COMMAREA` is declared but no statement references it; only `EIBCALEN` and `EIBAID` are tested.

## BR-116 - PF3 exits the session
- statement: Pressing PF3 at the sign-on screen ends the pseudo-conversation: the terminal receives the plain text 'Thank you for using CardDemo application...' and is released (the bare `RETURN` names no next transaction).
- anchors: `app/cbl/COSGN00C.cbl:88-90`, `app/cbl/COSGN00C.cbl:162-172`, `app/bms/COSGN00.bms:201-205`
- units affected: authentication-and-session
- confidence: ●
- evidence: `SEND-PLAIN-TEXT` does `SEND TEXT ... ERASE FREEKB` then `EXEC CICS RETURN` with no operands; the map legend advertises `F3=Exit`.

## BR-117 - invalid attention key rejected
- statement: Any attention key other than ENTER or PF3 (e.g. CLEAR, PA, other PF keys) is rejected with the message 'Invalid key pressed. Please see below...' and the sign-on screen redisplayed; the session stays parked on `CC00`.
- anchors: `app/cbl/COSGN00C.cbl:91-94`, `app/cpy/CSMSG01Y.cpy:20-21`
- units affected: authentication-and-session
- confidence: ●
- evidence: `WHEN OTHER` of `EVALUATE EIBAID` moves `CCDA-MSG-INVALID-KEY` and re-sends, then falls through to the commarea `RETURN`.

## BR-118 - failed RECEIVE MAP undetected
- statement: A failed `RECEIVE MAP` is never detected (`RESP`/`RESP2` are captured but untested), so validation proceeds on stale or low-value input and a receive failure surfaces as a blank-field message ('Please enter User ID ...') rather than as a receive error.
- anchors: `app/cbl/COSGN00C.cbl:110-115`, `app/cbl/COSGN00C.cbl:117-130`
- units affected: authentication-and-session
- confidence: ●
- evidence: `RESP(WS-RESP-CD) RESP2(WS-REAS-CD)` captured at 113-114 with no test before the `EVALUATE TRUE` at 117; `WS-RESP-CD` is next written by the `READ` at 217.

## BR-119 - attempted id stamped into commarea before verification
- statement: The upper-cased entered User ID is written into the session commarea (`CDEMO-USER-ID`) before verification runs, so the commarea retained across a failed sign-on carries the attempted id; nothing in this unit reads it back.
- anchors: `app/cbl/COSGN00C.cbl:132-134`, `app/cbl/COSGN00C.cbl:138-140`, `app/cbl/COSGN00C.cbl:98-102`
- units affected: authentication-and-session
- confidence: ●
- evidence: The `MOVE` at 132-134 executes unconditionally after the presence checks (error branches fall through), before the `IF NOT ERR-FLG-ON` gate; per BR-115 the incoming commarea is never read.

## BR-120 - user-security record layout invariant
- statement: A user-security record is exactly 80 bytes keyed by the 8-byte `SEC-USR-ID`: first name `X(20)`, last name `X(20)`, cleartext password `X(08)`, type `X(01)`, filler `X(23)`; the VSAM cluster is defined with `KEYS(8,0)` and `RECORDSIZE(80,80)`.
- anchors: `app/cpy/CSUSR01Y.cpy:17-23`, `app/jcl/DUSRSECJ.jcl:65-66`
- units affected: authentication-and-session, user-administration
- confidence: ●
- evidence: PIC clauses sum to 80 bytes (positions in the data dictionary are derived ◐); the JCL cluster definition matches; `COADM01C` (user-administration) manages the same records. Cross-cutting.

## BR-121 - provisioning replaces the registry
- statement: Running job `DUSRSECJ` replaces the entire user registry: it pre-deletes the old `AWS.M2.CARDDEMO.USRSEC.PS`, deletes and redefines `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (tolerating absence with `SET MAXCC = 0`), then `REPRO`s the seed records — any users registered since the last run are lost.
- anchors: `app/jcl/DUSRSECJ.jcl:23-26`, `app/jcl/DUSRSECJ.jcl:58-74`, `app/jcl/DUSRSECJ.jcl:80-88`
- units affected: authentication-and-session, user-administration
- confidence: ●
- evidence: `PREDEL` (IEFBR14) deletes the PS; `STEP02` (IDCAMS) `DELETE` + `DEFINE CLUSTER` with `REUSE`; `STEP03` `REPRO` copies PS into the KSDS. Cross-cutting: the registry consumed by user-administration is reset.

## BR-122 - fixed seed accounts, shared password
- statement: The provisioned registry contains exactly ten accounts — `ADMIN001`..`ADMIN005` (type 'A') and `USER0001`..`USER0005` (type 'U') — all sharing the same cleartext password 'PASSWORD'.
- anchors: `app/jcl/DUSRSECJ.jcl:35-44`
- units affected: authentication-and-session, user-administration
- confidence: ●
- evidence: Ten in-stream 80-byte records; every record's password bytes are the literal `PASSWORD` with the type byte appended. Cross-cutting: these are the bootstrap credentials for every downstream function.

## BR-123 - header date and time display
- statement: Every sign-on screen shows the current date as mm/dd/yy — the year being the last two digits of the 4-digit `CURRENT-DATE` year — and the time as hh:mm:ss, recomputed at each send.
- anchors: `app/cbl/COSGN00C.cbl:179-196`, `app/cpy/CSDAT01Y.cpy:30-41`
- units affected: authentication-and-session
- confidence: ●
- evidence: `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY`; the display-only 2-digit year does not feed any date arithmetic.

## BR-124 - single error line presentation
- statement: All sign-on errors are rendered one at a time on the map's 78-character bright red `ERRMSG` line at row 23, and the screen is re-sent with `ERASE`.
- anchors: `app/cbl/COSGN00C.cbl:145-157`, `app/bms/COSGN00.bms:197-200`
- units affected: authentication-and-session
- confidence: ●
- evidence: `MOVE WS-MESSAGE TO ERRMSGO OF COSGN0AO` then `SEND MAP('COSGN0A') ... ERASE CURSOR`; `ERRMSG DFHMDF ATTRB=(ASKIP,BRT,FSET) COLOR=RED LENGTH=78 POS=(23,1)`.

## BR-125 - session identity handed downstream without re-validation
- statement: The authenticated identity (`CDEMO-USER-ID`, `CDEMO-USER-TYPE`) is passed to the menu programs as trusted commarea state with no re-validation anywhere in this unit; downstream programs receive identity purely on the sign-on program's word.
- anchors: `app/cbl/COSGN00C.cbl:224-239`, `app/cpy/COCOM01Y.cpy:19-31`
- units affected: authentication-and-session, user-administration, menu-navigation
- confidence: ●
- evidence: The commarea built at 224-228 is `XCTL`ed at 230-239 with no signature, token or re-check in the fully read source; whether the menus re-validate is outside this unit's files (open question Q2 in the excavation). Cross-cutting trust boundary.

## BR-126 - session commarea initialized only in its general-info block
- statement: On the success path the sign-on program assigns exactly five fields of the 160-byte session commarea — `CDEMO-FROM-TRANID`, `CDEMO-FROM-PROGRAM`, `CDEMO-USER-ID` (also pre-stamped per BR-119), `CDEMO-USER-TYPE` and `CDEMO-PGM-CONTEXT`; no statement anywhere in the program assigns `CDEMO-TO-TRANID`, `CDEMO-TO-PROGRAM`, or any field of the `CDEMO-CUSTOMER-INFO`, `CDEMO-ACCOUNT-INFO`, `CDEMO-CARD-INFO` or `CDEMO-MORE-INFO` subgroups — only the general-info block is sign-on-written state in the commarea handed to the menu programs.
- anchors: `app/cbl/COSGN00C.cbl:224-239`, `app/cpy/COCOM01Y.cpy:19-44`
- units affected: authentication-and-session, user-administration, menu-navigation (the `XCTL` recipients; whether they read the never-assigned subgroups is outside this unit's files — open question Q6 in the excavation)
- confidence: ●
- evidence: The five MOVEs at 224-228 are the program's only writes into `CARDDEMO-COMMAREA` (plus the `CDEMO-USER-ID` pre-stamp at 132-134, BR-119); a full read of the program finds no reference to `CDEMO-TO-TRANID`, `CDEMO-TO-PROGRAM`, `CDEMO-CUST-*`, `CDEMO-ACCT-*`, `CDEMO-CARD-NUM` or `CDEMO-LAST-*` — the subgroups declared at `COCOM01Y` 32-44 reach the `XCTL` in task-initial working-storage state (◐ consequence of COBOL storage semantics). Added by critic round 1 from the excavation's edge-handling notes and data-dictionary §2 ("never" written column).

## BR-127 - sign-on decision consumes only password and type from the registry record
- statement: The sign-on decision consumes exactly two fields of the 80-byte user-security record: `SEC-USR-PWD` (cleartext equality, BR-105) and `SEC-USR-TYPE` (copied into the session commarea, BR-111/BR-112); `SEC-USR-FNAME` and `SEC-USR-LNAME` are read into the record area by the `USRSEC` read but never referenced by any statement — the registry's name fields play no part in authentication or routing.
- anchors: `app/cbl/COSGN00C.cbl:223`, `app/cbl/COSGN00C.cbl:227`, `app/cpy/CSUSR01Y.cpy:19-20`
- units affected: authentication-and-session
- confidence: ●
- evidence: The program's only `SEC-USR-*` references are `IF SEC-USR-PWD = WS-USER-PWD` at 223 and `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` at 227; `SEC-USR-FNAME`/`SEC-USR-LNAME` (declared at `CSUSR01Y` 19-20) have no other occurrence in the fully read source. Added by critic round 1 from the excavation's CSUSR01Y section ("only `SEC-USR-PWD` and `SEC-USR-TYPE` participate in the sign-on decision").
