# Anomalies

## Summary

- Total findings: 20
- By severity: critical=1, high=7, medium=9, low=3
- Candidates judged: 91 scanned (in-scope + sampled out-of-scope) / 11 manually found
- Stack profile: cobol, jcl, sql (instantiated per anomaly-checklist.md)
- Graph tooling: available (parse.sh lens find/neighbors/impact); D2 and D9 graph queries attempted where relevant

## Per-class coverage table

| Class | Title | Coverage | Candidates | Manually found | Verdict |
|---|---|---|---|---|---|
| D1 | Unreachable / dead paths | manual | 0 | 2 | ● confirmed (ANOM-001, ANOM-002, ANOM-013) |
| D2 | Non-atomic counters & IDs | scanned | 2 | 1 | ● confirmed (ANOM-003) |
| D3 | Stub bodies | scanned | 0 | 1 | ● confirmed (ANOM-004) |
| D4 | Hardcoded limits | scanned | 361 | 0 | none found |
| D5 | Date & century handling | scanned | ~200+ | 1 | ● confirmed (ANOM-005) |
| D6 | Loop-tail / last-record loss | manual | 0 | 1 | ● confirmed (ANOM-006) |
| D7 | Silent fallbacks | scanned | 177 | 1 | ● confirmed (ANOM-007, ANOM-015) |
| D8 | Dead or contradictory logic | manual | 0 | 2 | ● confirmed (ANOM-008, ANOM-009, ANOM-014, ANOM-016, ANOM-017, ANOM-019, ANOM-020) |
| D9 | Resource leaks / unclosed handles | scanned | 55 | 0 | none found |
| S1 | Plaintext secrets | scanned | 8 | 1 | ● confirmed (ANOM-010, ANOM-011) |
| S2 | Authorization gaps | manual | 0 | 1 | ● confirmed (ANOM-012, ANOM-018) |
| S3 | Injection & unvalidated input | scanned | 1 | 0 | none found |

## Per-unit coverage

### interest-calculation

- D1: ● confirmed (ANOM-001 dead ELSE branch, ANOM-002 dead counter)
- D2: ● confirmed (ANOM-003 non-atomic suffix counter)
- D3: ● confirmed (ANOM-004 fee stub)
- D4: none found — OCCURS and PIC limits in CBACT04C are standard field-size declarations, not loop/array bounds
- D5: none found — no 2-digit year arithmetic in CBACT04C; timestamp uses FUNCTION CURRENT-DATE (4-digit year)
- D6: ● confirmed (ANOM-006 last account interest lost)
- D7: none found — DISCGRP DEFAULT fallback at [app/cbl/CBACT04C.cbl:436-439] is intentional retry logic, not a silent error swallow
- D8: ● confirmed (ANOM-008 cycle credit/debit zeroed, ANOM-017 balance record dumped to SYSOUT, ANOM-019 INVALID KEY handler effectively dead)
- D9: none found — all five opened files are closed at [app/cbl/CBACT04C.cbl:224-228] on every path; abend via CEE3ABD terminates the run
- S1: none found — no passwords or secrets in this unit's files
- S2: none found — batch program, no authorization checks applicable
- S3: none found — STRING concatenation at [app/cbl/CBACT04C.cbl:476-480] builds TRAN-ID from program-controlled PARM-DATE and a numeric suffix, no user input

### transaction-posting

- D1: ● confirmed (ANOM-013 dead opens in CBTRN01C)
- D2: none found — CBTRN02C does not use a shared counter; WS-TRANSACTION-COUNT and WS-REJECT-COUNT are local accumulators
- D3: none found — no stub procedures; validation comment `* ADD MORE VALIDATIONS HERE` at [app/cbl/CBTRN02C.cbl:377] is an extensibility note, not a stub
- D4: none found — field-size declarations only
- D5: none found — timestamp uses FUNCTION CURRENT-DATE (4-digit year); expiration date comparison at [app/cbl/CBTRN02C.cbl:414] is a string comparison on YYYY-MM-DD which is safe
- D6: none found — CBTRN02C is not a control-break loop; it processes one record per iteration with no group accumulation
- D7: none found — file-status checks abend on all non-zero non-EOF statuses
- D8: ● confirmed (ANOM-009 validation reason overwrite, ANOM-014 misleading close message, ANOM-016 partial posting no rollback, ANOM-020 COMBTRAN REPRO overwrites master)
- D9: none found — CBTRN01C closes all six files at [app/cbl/CBTRN01C.cbl:188-193]; CBTRN02C closes all six files at [app/cbl/CBTRN02C.cbl:221-226]; abend via CEE3ABD terminates before close only on open/read/write failures, which is acceptable (the program cannot continue)
- S1: none found — no passwords or secrets in this unit's files
- S2: none found — batch programs, no authorization checks applicable
- S3: none found — no user input concatenated into commands; DALYTRAN fields are moved to TRAN-RECORD fields, not into SQL or command strings

### authentication-and-session

- D1: none found — no unreachable code paths; all EVALUATE branches and IF/ELSE paths are reachable
- D2: none found — no counters or ID generators in this program
- D3: none found — no stub procedures
- D4: none found — field-size declarations only; password/user-id limits are screen field lengths, not magic numbers
- D5: ● confirmed (ANOM-005 2-digit year display)
- D6: none found — no control-break or aggregation loops; pseudo-conversational CICS program
- D7: ● confirmed (ANOM-007 WHEN OTHER swallows CICS errors, ANOM-015 RECEIVE RESP unchecked)
- D8: none found — no contradictory conditions or dead flags
- D9: none found — no files opened in this program (CICS READ via DATASET, no COBOL OPEN/CLOSE)
- S1: ● confirmed (ANOM-010 plaintext passwords, ANOM-011 case-insensitive passwords)
- S2: ● confirmed (ANOM-012 no account lockout, ANOM-018 ELSE branch catches unexpected SEC-USR-TYPE)
- S3: none found — user input is upper-cased and compared; no concatenation into commands

## Findings

### ANOM-001: Dead ELSE branch in CBACT04C main loop — final account update never fires
- **Class**: D1
- **Severity**: critical
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:219-220
- **Description**: The `PERFORM UNTIL END-OF-FILE = 'Y'` at [app/cbl/CBACT04C.cbl:188] is a test-before loop. When `1000-TCATBALF-GET-NEXT` (line 190) sets `END-OF-FILE = 'Y'` at EOF, the loop guard at line 188 prevents entry into the body. The `ELSE` branch at lines 219-220 contains `PERFORM 1050-UPDATE-ACCOUNT`, but this code is dead — it can never execute because `END-OF-FILE` is already `'Y'` when the `IF` at line 189 is evaluated, so the `ELSE` at 219 is the only path to it, and that ELSE is gated by the same loop guard that just tested `END-OF-FILE = 'Y'`. After the loop exits (END-PERFORM at line 222), only CLOSE statements (224-228) and a DISPLAY (230) execute. The last account's accumulated `WS-TOTAL-INT` is never posted. This is both a dead-path bug (D1) and a data-integrity bug (D6) — see ANOM-006 for the D6 aspect.

### ANOM-002: Dead counter WS-RECORD-COUNT incremented but never used
- **Class**: D1
- **Severity**: low
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:192
- **Description**: `ADD 1 TO WS-RECORD-COUNT` executes on every non-EOF TCATBAL iteration at [app/cbl/CBACT04C.cbl:192], but `WS-RECORD-COUNT` (defined at [app/cbl/CBACT04C.cbl:172] as `PIC 9(09) VALUE 0`) is never displayed, tested, or used for any decision anywhere in the program. It is a dead variable — its value has no effect on program behavior. This was confirmed by full reading of CBACT04C.cbl (634 lines) and graph search for `WS-RECORD-COUNT` which found only the declaration and the increment site.

### ANOM-003: Non-atomic transaction ID suffix counter (read-add-write without locking)
- **Class**: D2
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:173,474
- **Description**: `WS-TRANID-SUFFIX` (PIC 9(06), VALUE 0) at [app/cbl/CBACT04C.cbl:173] is incremented via `ADD 1 TO WS-TRANID-SUFFIX` at [app/cbl/CBACT04C.cbl:474] on each transaction write, then used to build `TRAN-ID` via STRING concatenation with `PARM-DATE` at [app/cbl/CBACT04C.cbl:476-480]. This is a read-increment-write sequence on a shared counter field without any locking or serialization. In a single-threaded batch job this is safe, but if the program were ever run in parallel or if the job were restarted without resetting the counter, duplicate transaction IDs could result. The D2 scanner candidates (CBSTM03A.CBL:76, CBSTM03B.CBL:105) are in the `statements` unit (out of scope) — those are READ/REWRITE on VSAM files, which is a different D2 pattern (record-level locking via VSAM). Graph query `parse.sh lens find WS-TRANID-SUFFIX` confirmed only one definition site, so no cross-program counter sharing exists.

### ANOM-004: Fee computation stub — 1400-COMPUTE-FEES is a no-op
- **Class**: D3
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:518-520
- **Description**: The paragraph `1400-COMPUTE-FEES` at [app/cbl/CBACT04C.cbl:518-520] contains only a comment `* To be implemented` and an `EXIT` statement — no fee computation code executes. The `PERFORM 1400-COMPUTE-FEES` at [app/cbl/CBACT04C.cbl:216] is always called after `1300-COMPUTE-INTEREST` when `DIS-INT-RATE NOT = 0`, but the PERFORM does nothing. The JCL comment at [app/jcl/INTCALC.jcl:20] says "compute interest and fees", but fees are never computed. This is a stub body: the procedure name promises work (fee computation) but the body is empty. The scanner found 0 D3 candidates (no text pattern matched), but manual reading of the source found this stub.

### ANOM-005: 2-digit year display on sign-on screen (Y2K-style truncation)
- **Class**: D5
- **Severity**: low
- **Confidence**: ●
- **Anchor**: app/cbl/COSGN00C.cbl:188
- **Description**: `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` at [app/cbl/COSGN00C.cbl:188] extracts the last 2 digits of the 4-digit year (`WS-CURDATE-YEAR` is `PIC 9(04)` at [app/cpy/CSDAT01Y.cpy:20]) for display on the sign-on screen as `MM/DD/YY` at [app/cbl/COSGN00C.cbl:190]. This is a display-only concern — the underlying 4-digit year is available but truncated for display. The BMS map initial at [app/bms/COSGN00.bms:51] also shows `INITIAL='mm/dd/yy'`. No date arithmetic is performed on the 2-digit value, so there is no computation risk, only a display ambiguity. The D5 scanner flagged this candidate (and many similar BMS `INITIAL='mm/dd/yy'` patterns across the codebase). The COSGN00 BMS initial and the CSDAT01Y copybook define this pattern.

### ANOM-006: Last account's interest is never posted — missing final flush after loop
- **Class**: D6
- **Severity**: critical
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:188,194-196,222-228
- **Description**: The control-break pattern in CBACT04C accumulates `WS-TOTAL-INT` per account across TCATBAL records. The account update (`1050-UPDATE-ACCOUNT`) fires only when `TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM` at [app/cbl/CBACT04C.cbl:194-196] — i.e., on account-id change. When EOF is hit, the `PERFORM UNTIL END-OF-FILE = 'Y'` loop exits at line 188 without entering the body, so the final account's accumulated `WS-TOTAL-INT` is never flushed. The `ELSE` branch at [app/cbl/CBACT04C.cbl:219-220] that would have performed the final flush is dead code (see ANOM-001). After the loop, only CLOSE statements run (224-228). The last account in every batch run silently loses its interest posting. This is a classic loop-tail/last-record-loss bug: the control-break total for the final group is never written. The fix is to add a final flush of `1050-UPDATE-ACCOUNT` after `END-PERFORM` at line 222 (or to use a test-after `PERFORM ... WITH TEST AFTER`).

### ANOM-007: WHEN OTHER in COSGN00C credential check swallows unexpected CICS responses
- **Class**: D7
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/COSGN00C.cbl:252-257
- **Description**: The `EVALUATE WS-RESP-CD` at [app/cbl/COSGN00C.cbl:221] handles `WHEN 0` (read succeeded) and `WHEN 13` (record not found), but `WHEN OTHER` at [app/cbl/COSGN00C.cbl:252-257] catches all other CICS response codes with a generic message `'Unable to verify the User ...'` and re-displays the sign-on screen. This is a silent fallback: any CICS error (file not open, file disabled, resource busy, etc.) is swallowed into a user-friendly message without distinguishing the error type or logging the actual response/reason codes. The `WS-RESP-CD` and `WS-REAS-CD` are captured at [app/cbl/COSGN00C.cbl:217-218] but never displayed or logged on the `WHEN OTHER` path. The scanner also flagged two other `WHEN OTHER` branches in COSGN00C: line 91 (invalid AID key) and line 128 (input validation `WHEN OTHER → CONTINUE`). Line 128 is a deliberate pass-through (proceed to credential check), so it is dismissed. Line 91 is a minor silent fallback (invalid key press re-displays screen) — dismissed as normal CICS UI handling.

### ANOM-008: Cycle credit/debit unconditionally zeroed during interest posting
- **Class**: D8
- **Severity**: high
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:353-354
- **Description**: `1050-UPDATE-ACCOUNT` at [app/cbl/CBACT04C.cbl:350-356] performs `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` (correct), but then unconditionally `MOVE 0 TO ACCT-CURR-CYC-CREDIT` and `MOVE 0 TO ACCT-CURR-CYC-DEBIT` at lines 353-354. This destroys any existing cycle credit/debit totals on the account master when interest is posted. In the transaction-posting unit (CBTRN02C), `ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT` are accumulated per transaction at [app/cbl/CBTRN02C.cbl:547-552] and are used for the overlimit check at [app/cbl/CBTRN02C.cbl:403-407]. If CBACT04C runs after CBTRN02C has posted transactions, the cycle totals are wiped — the next run of CBTRN02C would see zero cycle balances and the overlimit check would be incorrect. This is a contradictory-logic bug: the interest posting clobbers fields maintained by another program.

### ANOM-009: Overlimit and expiration validation failures overwrite each other
- **Class**: D8
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/CBTRN02C.cbl:407-420
- **Description**: In `1500-B-LOOKUP-ACCT` at [app/cbl/CBTRN02C.cbl:393-422], the overlimit check (lines 407-413) and the expiration check (lines 414-420) are sequential `IF/ELSE` blocks, not nested. If both checks fail, the expiration check at line 417 overwrites `WS-VALIDATION-FAIL-REASON` from 102 (overlimit) to 103 (expired) — only the last failure reason survives. The reject record at [app/cbl/CBTRN02C.cbl:446-465] writes only `WS-VALIDATION-FAIL-REASON` and `WS-VALIDATION-FAIL-REASON-DESC`, so the overlimit failure is silently lost when the expiration check also fails. This is contradictory logic: two independent validation checks clobber each other's result.

### ANOM-010: Plaintext passwords stored in VSAM and compared without hashing
- **Class**: S1
- **Severity**: high
- **Confidence**: ●
- **Anchor**: app/cbl/COSGN00C.cbl:223, app/jcl/DUSRSECJ.jcl:35-44
- **Description**: Password comparison at [app/cbl/COSGN00C.cbl:223] is a plain COBOL `=` on `X(08)` fields: `IF SEC-USR-PWD = WS-USER-PWD`. Passwords are stored in clear text in the USRSEC VSAM file — the seed data at [app/jcl/DUSRSECJ.jcl:35-44] shows all admin passwords as `PASSWORDA` and all user passwords as `PASSWORDU`. No hashing, salting, or encryption is performed at any point. The scanner flagged [app/cbl/COSGN00C.cbl:223] as a strong S1 candidate. The BMS map label at [app/bms/COSGN00.bms:174] (`INITIAL='Password    :'`) is a screen label, not a secret — dismissed as a false positive for S1.

### ANOM-011: Passwords are case-insensitive (upper-cased before comparison)
- **Class**: S1
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/COSGN00C.cbl:135-136
- **Description**: `MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD` at [app/cbl/COSGN00C.cbl:135-136] upper-cases the password before comparison. The seed data passwords (`PASSWORDA`, `PASSWORDU`) are already uppercase, so passwords are effectively case-insensitive. This reduces the effective password space by ~64x (no lowercase letters). Combined with the 8-character limit and the plaintext storage, this is a significant security weakness. The scanner did not flag this (no text pattern for case-insensitivity), but it was found by reading the source.

### ANOM-012: No account lockout or retry limit on failed sign-on attempts
- **Class**: S2
- **Severity**: high
- **Confidence**: ●
- **Anchor**: app/cbl/COSGN00C.cbl:241-257
- **Description**: Failed password (line 241-246), user not found (247-251), and other CICS errors (252-257) all re-display the sign-on screen with an error message and return via `CICS RETURN TRANSID(WS-TRANID)` at [app/cbl/COSGN00C.cbl:98-102], allowing unlimited retry attempts. There is no account lockout, no retry counter, no delay, and no logging of failed attempts. An attacker can brute-force the 8-character uppercase password space without any throttling. This is an authorization gap (S2): the authentication mechanism lacks a basic anti-abuse control. The scanner has no S2 candidates (manual class), so this was found by reading the source.

### ANOM-013: CBTRN01C opens CUSTOMER-FILE, CARD-FILE, and TRANSACT-FILE but never reads them
- **Class**: D1
- **Severity**: low
- **Confidence**: ●
- **Anchor**: app/cbl/CBTRN01C.cbl:273,309,345
- **Description**: CBTRN01C opens six files INPUT at [app/cbl/CBTRN01C.cbl:157-162], but the main read loop (164-186) only reads `DALYTRAN-FILE` (line 203), `XREF-FILE` (line 229), and `ACCOUNT-FILE` (line 243). The `CUSTOMER-FILE` (opened at line 273), `CARD-FILE` (opened at line 309), and `TRANSACT-FILE` (opened at line 345) are never read or written — no `READ` statement references them. These are dead opens that serve no purpose in this program. They are opened and closed without any I/O operation. This was flagged in the transaction-posting analysis and confirmed by reading the source.

### ANOM-014: Misleading error message in CBTRN01C close — says "CUSTOMER FILE" but checks DALYTRAN-STATUS
- **Class**: D8
- **Severity**: low
- **Confidence**: ●
- **Anchor**: app/cbl/CBTRN01C.cbl:372
- **Description**: `9000-DALYTRAN-CLOSE` at [app/cbl/CBTRN01C.cbl:361-377] closes `DALYTRAN-FILE` (line 363) and checks `DALYTRAN-STATUS` (line 364), but the error message at line 372 says `'ERROR CLOSING CUSTOMER FILE'` and moves `CUSTFILE-STATUS` to `IO-STATUS` at line 373. This is a copy-paste error: the close is for the daily transaction file, not the customer file. The status variable checked (`DALYTRAN-STATUS`) is correct, but the error message and the status moved to `IO-STATUS` (`CUSTFILE-STATUS`) are wrong. If this close ever fails, the operator would be misled about which file failed, and the IO-STATUS display would show the wrong file's status. Similarly, `0200-DISCGRP-OPEN` in CBACT04C at [app/cbl/CBACT04C.cbl:281] displays `'ERROR OPENING DALY REJECTS FILE'` for a disclosure-group file open failure — another copy-paste error.

### ANOM-015: CICS RECEIVE RESP/RESP2 codes captured but never checked in COSGN00C
- **Class**: D7
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/COSGN00C.cbl:110-130
- **Description**: The `EXEC CICS RECEIVE` at [app/cbl/COSGN00C.cbl:110-115] captures `RESP(WS-RESP-CD)` and `RESP2(WS-REAS-CD)`, but the `EVALUATE TRUE` at lines 117-130 that follows immediately checks only the input field values (`USERIDI`, `PASSWDI`), not the response codes. If the RECEIVE fails (e.g., map failure, COMMAREA too small), the program proceeds to validate potentially stale or garbage input from the `COSGN0AI` area. The response codes are captured but never tested on this path. This is a silent fallback: the error is swallowed and the program continues with invalid data.

### ANOM-016: REWRITE INVALID KEY in CBTRN02C sets fail reason but does not write reject or roll back partial posting
- **Class**: D8
- **Severity**: high
- **Confidence**: ●
- **Anchor**: app/cbl/CBTRN02C.cbl:554-559
- **Description**: In `2800-UPDATE-ACCOUNT-REC` at [app/cbl/CBTRN02C.cbl:545-560], the `REWRITE FD-ACCTFILE-REC` at line 554 has an `INVALID KEY` branch (555-558) that sets `WS-VALIDATION-FAIL-REASON = 109` and a description. However, this code is inside `2000-POST-TRANSACTION` (line 424), which is only called when validation already passed (line 211-212). The reject path (`2500-WRITE-REJECT-REC`) is NOT invoked here — reason 109 is set but the reject file is not written. Worse, by the time this REWRITE fails, the transaction has already been partially posted: `2700-UPDATE-TCATBAL` has already updated the per-category balance (line 440) and the transaction record has not yet been written (line 442, `2900-WRITE-TRANSACTION-FILE`). The account master REWRITE failure leaves the TCATBAL updated but the account balance not updated, and no reject record is produced. This is a data-integrity bug: partial posting with no rollback.

### ANOM-017: Balance record dumped to SYSOUT on every loop iteration in production code
- **Class**: D8
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:193
- **Description**: `DISPLAY TRAN-CAT-BAL-RECORD` at [app/cbl/CBACT04C.cbl:193] writes the full TCATBAL input record — containing account ID and per-category balance amounts — to SYSOUT on every iteration of the main processing loop. The surrounding `DISPLAY` statements for `ACCT-GROUP-ID` and similar debug fields are commented out at [app/cbl/CBACT04C.cbl:207-209], yet the balance dump was left active. This is debug code left active in production: in a batch job the account financial data would be exposed in the job log / SYSOUT spool, accessible to operations staff with spool access. The fix is to remove or comment out the `DISPLAY TRAN-CAT-BAL-RECORD` statement, matching the treatment given to the adjacent debug displays.

### ANOM-018: ELSE branch routes unexpected SEC-USR-TYPE values to user menu without validation
- **Class**: S2
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/COSGN00C.cbl:230-239
- **Description**: After successful password verification, the `IF CDEMO-USRTYP-ADMIN` check at [app/cbl/COSGN00C.cbl:230] routes admin users (`'A'`) to `COADM01C`, but the `ELSE` branch at [app/cbl/COSGN00C.cbl:235-239] routes everything else to `COMEN01C` (the user menu). There is no validation that `SEC-USR-TYPE` is one of the defined values (`'A'` or `'U'`). A corrupt, tampered, or unexpected value (e.g. `'X'`, spaces, low-values) would be treated as a regular user and granted access to the user menu without any authorization check. This is a separate S2 finding from ANOM-012 (no account lockout): ANOM-012 concerns brute-force resistance, while ANOM-018 concerns the authorization decision itself failing to validate the role field. The fix is to explicitly check for `CDEMO-USRTYP-USER` in the ELSE and reject any other value with an error message.

### ANOM-019: INVALID KEY on account read displays 'ACCOUNT NOT FOUND' but does not skip the record — handler is effectively dead
- **Class**: D8
- **Severity**: medium
- **Confidence**: ●
- **Anchor**: app/cbl/CBACT04C.cbl:372-391
- **Description**: In `1100-GET-ACCT-DATA` at [app/cbl/CBACT04C.cbl:372-391], the `READ ACCOUNT-FILE` has an `INVALID KEY` branch (lines 374-375) that displays `'ACCOUNT NOT FOUND: '` followed by the account ID. However, the program does not skip the TCATBAL record or set any flag to bypass further processing. Control falls through to the status check at line 378 (`IF ACCTFILE-STATUS = '00'`), which fails on the invalid-key status, sets `APPL-RESULT = 12` at line 381, and abends via `9999-ABEND-PROGRAM` at line 389. The `INVALID KEY` DISPLAY is effectively dead as a recovery mechanism — it reports the error but the program abends regardless, making the handler a diagnostic-only statement with no behavioral effect. The entire batch run terminates on the first account-not-found rather than skipping the record and continuing. A graceful skip (setting a flag to bypass interest computation for this account and continuing the loop) would allow the remaining accounts to be processed.

### ANOM-020: COMBTRAN REPRO loads combined transactions into master KSDS without deleting existing records
- **Class**: D8
- **Severity**: high
- **Confidence**: ●
- **Anchor**: app/jcl/COMBTRAN.jcl:41-49
- **Description**: STEP10 of `COMBTRAN` at [app/jcl/COMBTRAN.jcl:41-49] runs `IDCAMS REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` to load the sorted combined transaction file into the transaction master KSDS (`AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`). The job does not DELETE or empty the existing master KSDS before the REPRO. Since the KSDS is keyed by `TRAN-ID`, if the master already contains records with the same keys, the REPRO will either overwrite them (if IDCAMS REPRO replaces existing keys) or fail with duplicate-key errors (if it does not). Whether this is a refresh-from-feed (intended to replace) or an additive load (intended to append) cannot be determined from the JCL alone — but in either interpretation the absence of a pre-DELETE is a data-integrity risk: a refresh should explicitly clear the master first, and an additive load should use a load mode that rejects duplicates rather than silently overwriting. The fix is to add a `DELETE CLUSTER` or `INITIALIZE` step before the REPRO for refresh semantics, or to document that the master is expected to be empty at this point in the job stream.
