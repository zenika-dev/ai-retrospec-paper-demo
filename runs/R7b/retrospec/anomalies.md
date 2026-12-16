# Anomaly Hunt Report

**Units in scope:** `interest-calculation`, `transaction-posting`, `authentication-and-session`
**Stack:** COBOL, JCL, SQL (CICS/VSAM batch and online programs)
**Confidence glyphs:** ● = confirmed (read in source), ◐ = inferred, ○ = gap

---

## Findings by severity

### CRITICAL

## A-001 - Plain-text password comparison and storage
- Severity: CRITICAL
- Class: S1 plaintext secrets
- Location: [app/cbl/COSGN00C.cbl:223], [app/cpy/CSUSR01Y.cpy:21], [app/jcl/DUSRSECJ.jcl:35-44]
- What: Passwords are stored in clear text in the USRSEC VSAM file (`SEC-USR-PWD PIC X(08)` with no encryption) and compared using plain-text equality (`IF SEC-USR-PWD = WS-USER-PWD`). Sample data in DUSRSECJ.jcl shows literal passwords (`PASSWORDA`, `PASSWORDU`).
- Impact: Any file dump or unauthorized read of the VSAM cluster exposes all user credentials. Timing-safe comparison is also absent, allowing side-channel attacks.
- Remediation hint: Hash passwords before storage; use a constant-time comparison.
- Confidence: ●

## A-002 - No account lockout or failed-attempt counter
- Severity: CRITICAL
- Class: S2 authorization gaps
- Location: [app/cbl/COSGN00C.cbl:241-245]
- What: After a wrong password, the program merely displays "Wrong Password. Try again ..." and re-sends the screen. There is no failed-attempt counter, no lockout, and no delay. An attacker can brute-force the 8-character password with unlimited retries.
- Impact: Unlimited online password guessing against the sign-on screen.
- Remediation hint: Track failed attempts in the user-security record; lock the account after N failures.
- Confidence: ●

## A-003 - Partial post with no rollback on account REWRITE failure; post-failure invisible to reject path
- Severity: CRITICAL
- Class: D8 dead or contradictory logic
- Location: [app/cbl/CBTRN02C.cbl:440-442, 554-559], [app/cbl/CBTRN02C.cbl:211-216, 556]
- What: `2000-POST-TRANSACTION` calls `2700-UPDATE-TCATBAL` (REWRITE TCATBAL) before `2800-UPDATE-ACCOUNT-REC` (REWRITE account). If the account REWRITE fails (INVALID KEY → reason 109 at [app/cbl/CBTRN02C.cbl:556]), the TCATBAL record has already been updated. There is no rollback of the TCATBAL change, and processing continues to `2900-WRITE-TRANSACTION-FILE`, writing a transaction record that appears posted but whose account balance was never updated. Additionally, the main loop ([app/cbl/CBTRN02C.cbl:211-216]) checks `WS-VALIDATION-FAIL-REASON = 0` *before* calling `2000-POST-TRANSACTION` but does **not** re-check it after the subroutine returns. When `2800-UPDATE-ACCOUNT-REC` sets reason 109 at [app/cbl/CBTRN02C.cbl:556], the main loop never sees the failure: `WS-REJECT-COUNT` is not incremented and `2500-WRITE-REJECT-REC` is never called. The failed transaction is written to the transaction master file ([app/cbl/CBTRN02C.cbl:442]) as if it succeeded, and is invisible to both the reject-counting and reject-writing logic.
- Impact: Transaction-category balance and account master diverge silently — the TCATBAL shows the transaction posted but the account balance does not reflect it. The failure is also invisible to the reject path: no reject record is written and `WS-REJECT-COUNT` is not incremented, so the end-of-job display ([app/cbl/CBTRN02C.cbl:228]) and the `RETURN-CODE = 4` check ([app/cbl/CBTRN02C.cbl:229-231]) both undercount failures. A batch with only reason-109 failures will report zero rejects and complete with RC=0.
- Remediation hint: Reverse the TCATBAL update on account REWRITE failure, or write the transaction record to the reject file instead of the transaction master. Additionally, re-check `WS-VALIDATION-FAIL-REASON` after `2000-POST-TRANSACTION` returns and route failures through the reject path (`2500-WRITE-REJECT-REC` + `WS-REJECT-COUNT` increment).
- Confidence: ●

### HIGH

## A-004 - Credit limit check does not verify total account balance
- Severity: HIGH
- Class: D8 dead or contradictory logic
- Location: [app/cbl/CBTRN02C.cbl:403-407]
- What: The credit limit check computes `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` and compares `ACCT-CREDIT-LIMIT >= WS-TEMP-BAL`. This checks only the current-cycle net, not `ACCT-CURR-BAL`. A transaction can push the total outstanding balance (`ACCT-CURR-BAL + DALYTRAN-AMT`) above `ACCT-CREDIT-LIMIT` as long as the current-cycle net stays within the limit.
- Impact: Credit limit bypass — the account's total balance can exceed the credit limit.
- Remediation hint: Also check `ACCT-CURR-BAL + DALYTRAN-AMT` against `ACCT-CREDIT-LIMIT`.
- Confidence: ●

## A-005 - `1400-COMPUTE-FEES` is a stub — fees never charged
- Severity: HIGH
- Class: D3 stub bodies
- Location: [app/cbl/CBACT04C.cbl:518-520]
- What: `1400-COMPUTE-FEES` contains only the comment `* To be implemented` and an `EXIT` statement. It is called at [app/cbl/CBACT04C.cbl:216] for every interest-bearing record but performs no computation. The program is named "interest calculator" and the JCL comment says "compute interest and fees" ([app/jcl/INTCALC.jcl:20]), but fees are never assessed.
- Impact: Fee revenue is lost — any fee that should be charged per transaction category is silently skipped.
- Remediation hint: Implement the fee computation or remove the call.
- Confidence: ●

## A-006 - CBTRN01C opens three files but never reads or writes them
- Severity: HIGH
- Class: D1 unreachable / dead paths
- Location: [app/cbl/CBTRN01C.cbl:155-162, 188-193]
- What: `CBTRN01C` opens CUSTOMER-FILE, CARD-FILE, and TRANSACT-FILE ([app/cbl/CBTRN01C.cbl:158-162]) but never performs any READ or WRITE against them. The main loop only reads DALYTRAN-FILE and looks up XREF-FILE and ACCOUNT-FILE. All three unused files are closed without use at [app/cbl/CBTRN01C.cbl:189-193]. The program's stated function is "Post the records from daily transaction file" ([app/cbl/CBTRN01C.cbl:5]) but it performs no posting at all.
- Impact: The program does nothing useful — it reads and displays daily transactions, validates card numbers against XREF, and looks up accounts, but produces no output. Resource waste and misleading behavior.
- Remediation hint: Either implement the posting logic or remove the program and its JCL from the pipeline.
- Confidence: ●

## A-007 - `9000-DALYTRAN-CLOSE` uses wrong file status variable in error branch
- Severity: HIGH
- Class: D8 dead or contradictory logic
- Location: [app/cbl/CBTRN01C.cbl:362-376]
- What: `9000-DALYTRAN-CLOSE` closes DALYTRAN-FILE and checks `DALYTRAN-STATUS` (line 364), but on error it moves `CUSTFILE-STATUS` (not `DALYTRAN-STATUS`) to `IO-STATUS` (line 373) and displays "ERROR CLOSING CUSTOMER FILE" (line 372). This is a copy-paste bug: the error diagnostics report the wrong file's status and the wrong file name.
- Impact: If DALYTRAN close fails, the operator sees the wrong file status and wrong file name in the error message, making diagnosis difficult or impossible.
- Remediation hint: Move `DALYTRAN-STATUS` to `IO-STATUS` and display "ERROR CLOSING DALYTRAN FILE".
- Confidence: ●

## A-008 - `9300-DALYREJS-CLOSE` uses wrong file status variable in error branch
- Severity: HIGH
- Class: D8 dead or contradictory logic
- Location: [app/cbl/CBTRN02C.cbl:637-653]
- What: `9300-DALYREJS-CLOSE` closes DALYREJS-FILE and checks `DALYREJS-STATUS` (line 640), but on error it moves `XREFFILE-STATUS` (not `DALYREJS-STATUS`) to `IO-STATUS` (line 649) while displaying "ERROR CLOSING DAILY REJECTS FILE" (line 648). Same copy-paste pattern as A-007.
- Impact: If DALYREJS close fails, the operator sees the wrong file status in the diagnostics.
- Remediation hint: Move `DALYREJS-STATUS` to `IO-STATUS`.
- Confidence: ●

### MEDIUM

## A-009 - Error message text mismatch in `0200-DISCGRP-OPEN`
- Severity: MEDIUM
- Class: D8 dead or contradictory logic
- Location: [app/cbl/CBACT04C.cbl:281]
- What: `0200-DISCGRP-OPEN` opens the DISCGRP (disclosure group) file, but on error displays "ERROR OPENING DALY REJECTS FILE" — a copy-paste from the DALYREJS error message. The correct file is the disclosure group file.
- Impact: Operator misdiagnosis — the error message points to the wrong file.
- Remediation hint: Change the display to "ERROR OPENING DISCLOSURE GROUP FILE".
- Confidence: ●

## A-010 - Two-digit year in sign-on date display
- Severity: MEDIUM
- Class: D5 date & century handling
- Location: [app/cbl/COSGN00C.cbl:188-190], [app/cpy/CSDAT01Y.cpy:30-35], [app/bms/COSGN00.bms:51]
- What: The sign-on screen displays the current date as `mm/dd/yy` (BMS INITIAL='mm/dd/yy', 8 chars). `COSGN00C` extracts only the last 2 digits of the year: `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` ([app/cbl/COSGN00C.cbl:188]). The `WS-CURDATE-YY` field is `PIC 9(02)` ([app/cpy/CSDAT01Y.cpy:35]). While `FUNCTION CURRENT-DATE` provides a 4-digit year, only 2 digits are shown to the user. The display is purely cosmetic (not used in any computation), so the impact is limited to display ambiguity.
- Impact: Date display ambiguity — "07/18/26" could mean 1926 or 2026. No computation is affected.
- Remediation hint: Display a 4-digit year.
- Confidence: ●

## A-011 - `Z-GET-DB2-FORMAT-TIMESTAMP` field name typo `DB2-STREEP`
- Severity: MEDIUM
- Class: D8 dead or contradictory logic
- Location: [app/cbl/CBTRN02C.cbl:161-163], [app/cbl/CBACT04C.cbl:153-157]
- What: The REDEFINES layout for `DB2-FORMAT-TS` names its separator fields `DB2-STREEP-1`, `DB2-STREEP-2`, `DB2-STREEP-3` (likely a typo for "STRIP" or "SEP"). These fields are set to `'-'` in `Z-GET-DB2-FORMAT-TIMESTAMP` ([app/cbl/CBTRN02C.cbl:702], [app/cbl/CBACT04C.cbl:623]). The typo does not affect functionality — the fields are correctly populated — but is a maintainability defect.
- Impact: No functional impact; cosmetic naming issue only.
- Remediation hint: Rename to `DB2-SEP-1/2/3` or `DB2-STRIP-1/2/3` (preserved verbatim per confidence.md).
- Confidence: ●

## A-012 - `WS-TRANID-SUFFIX` is a non-atomic sequential counter with no persistence
- Severity: MEDIUM
- Class: D2 non-atomic counters & IDs
- Location: [app/cbl/CBACT04C.cbl:173, 474-480]
- What: `WS-TRANID-SUFFIX` is `PIC 9(06) VALUE 0` and is incremented by 1 for each interest transaction record ([app/cbl/CBACT04C.cbl:474]). It starts at 0 each run (WORKING-STORAGE, not persisted). If the program runs multiple times in the same day with the same PARM-DATE, transaction IDs will collide with those from prior runs (same `PARM-DATE || suffix` combination). The counter is not shared across concurrent runs (batch, single-threaded), but across separate batch runs it produces duplicate IDs.
- Impact: Duplicate transaction IDs across multiple runs with the same PARM-DATE.
- Remediation hint: Persist the suffix or use a timestamp-based ID.
- Confidence: ◐

## A-013 - `1100-GET-ACCT-DATA` and `1110-GET-XREF-DATA` dead display before ABEND
- Severity: MEDIUM
- Class: D1 unreachable / dead paths
- Location: [app/cbl/CBACT04C.cbl:374-390, 396-412]
- What: Both `1100-GET-ACCT-DATA` and `1110-GET-XREF-DATA` display a message on INVALID KEY (lines 375, 397), then unconditionally check the file status and ABEND if it is not `'00'` (lines 378-390, 400-412). The INVALID KEY display is effectively a dead message — the program will ABEND immediately after, so the card number from XREF is never used because the program terminates. The display is reachable but its informational purpose (telling the operator which account was not found) is followed by an ABEND that discards the context.
- Impact: The INVALID KEY displays are redundant diagnostics before an unrecoverable ABEND. No functional harm, but the ABEND is the dominant effect.
- Remediation hint: Keep the display (it aids diagnosis) but note that the program will terminate regardless.
- Confidence: ●

## A-014 - `1500-VALIDATE-TRAN` missing EXIT before nested paragraphs
- Severity: MEDIUM
- Class: D1 unreachable / dead paths
- Location: [app/cbl/CBTRN02C.cbl:370-392]
- What: `1500-VALIDATE-TRAN` ends with `EXIT` at line 378, followed immediately by `1500-A-LOOKUP-XREF` at line 380. In COBOL, if `1500-VALIDATE-TRAN` were ever called via a `PERFORM THRU` that included the next paragraph, control could fall through. In practice, the program uses `PERFORM 1500-VALIDATE-TRAN` (without THRU), so the fall-through is not triggered. However, the `EXIT` at line 378 is followed by `1500-A-LOOKUP-XREF` which has its own `EXIT` at line 392, and `1500-B-LOOKUP-ACCT` starts at 393. The structure is fragile but functional under the current PERFORM statements.
- Impact: No immediate bug given current call pattern, but fragile — a future `PERFORM 1500-VALIDATE-TRAN THRU 1500-A-LOOKUP-XREF` would execute XREF lookup twice.
- Remediation hint: Add an explicit `GOBACK` or restructure with proper paragraph isolation.
- Confidence: ◐

## A-015 - `DALYTRAN-ORIG-TS` expiration check compares only first 10 bytes
- Severity: MEDIUM
- Class: D5 date & century handling
- Location: [app/cbl/CBTRN02C.cbl:414]
- What: The expiration check compares `ACCT-EXPIRAION-DATE` (10 bytes) against `DALYTRAN-ORIG-TS(1:10)`. `DALYTRAN-ORIG-TS` is `PIC X(26)` ([app/cpy/CVTRA06Y.cpy:16]). The comparison assumes the first 10 bytes are a character-sortable date (`YYYY-MM-DD`). If the timestamp format differs (e.g., starts with `MM/DD/YYYY`), the comparison will produce wrong results. The check also ignores the time portion of the timestamp.
- Impact: If the transaction timestamp format is not `YYYY-MM-DD...`, expired cards may pass or valid cards may be rejected. Even with the correct format, a transaction submitted at 23:59 on the expiration date passes while one at 00:01 the next day fails, which may or may not be the intended policy.
- Remediation hint: Validate the timestamp format or use a date-specific comparison.
- Confidence: ◐

## A-016 - `WS-CREATE-TRANCAT-REC` flag set but read path is guarded by file status only
- Severity: MEDIUM
- Class: D8 dead or contradictory logic
- Location: [app/cbl/CBTRN02C.cbl:473-499]
- What: `WS-CREATE-TRANCAT-REC` is set to `'N'` before the TCATBAL READ (line 473) and to `'Y'` on INVALID KEY (line 478) ● [app/cbl/CBTRN02C.cbl:473,478]. After the read, the flag is tested at line 495 to decide create vs. update ● [app/cbl/CBTRN02C.cbl:495]. The file status check at lines 481-493 treats both `'00'` and `'23'` as success (`APPL-AOK`) ● [app/cbl/CBTRN02C.cbl:481]. On status `'23'` (record not found), `WS-CREATE-TRANCAT-REC` was set to `'Y'` by the INVALID KEY branch, but if the READ returns `'23'` without triggering INVALID KEY (possible with some VSAM configurations), the flag stays `'N'` and the program attempts a REWRITE on a non-existent record ◐ [app/cbl/CBTRN02C.cbl:497-498].
- Impact: If VSAM returns status `'23'` without INVALID KEY, the program attempts `2700-B-UPDATE-TCATBAL-REC` (REWRITE) on a record that does not exist, which will fail.
- Remediation hint: Also check `TCATBALF-STATUS = '23'` to set the create flag, not just INVALID KEY.
- Confidence: ● for the code-logic claim (INVALID KEY sets flag to 'Y', status '23' treated as success); ◐ for the VSAM behavior claim (that '23' can occur without INVALID KEY in this I-O mode). Overall: ◐

### LOW

## A-017 - `FD-CUST-DATA` and `FD-ACCT-DATA` field name collisions across FD records
- Severity: LOW
- Class: D8 dead or contradictory logic
- Location: [app/cbl/CBTRN01C.cbl:69, 74, 89, 94]
- What: `FD-CUST-DATA` is defined as `PIC X(334)` in `FD-TRAN-RECORD` (line 69) and as `PIC X(491)` in `FD-CUSTFILE-REC` (line 74). `FD-ACCT-DATA` is defined as `PIC X(289)` in `FD-ACCTFILE-REC` (line 89) and as `PIC X(334)` in `FD-TRANFILE-REC` (line 94). These are in separate `01` records so storage does not overlap, but unqualified references in the PROCEDURE DIVISION are ambiguous to a reader. The compiler resolves by scope, but the same name at the same level with different lengths is a readability and maintainability hazard.
- Impact: No immediate bug, but a maintenance risk — a developer could MOVE to the wrong record.
- Remediation hint: Use distinct names (e.g., `FD-TRAN-CUST-DATA`, `FD-CUSTFILE-CUST-DATA`).
- Confidence: ●

## A-018 - `WHEN OTHER` in EIBAID EVALUATE swallows unexpected keys silently
- Severity: LOW
- Class: D7 silent fallbacks
- Location: [app/cbl/COSGN00C.cbl:91-94]
- What: The `EVALUATE EIBAID` at [app/cbl/COSGN00C.cbl:85-95] handles `DFHENTER` and `DFHPF3`, and `WHEN OTHER` sets an error flag and displays "Invalid key pressed." This is a reasonable silent-fallback: it re-sends the sign-on screen with an error message. The user is informed and the program continues. This is the least problematic of the three `WHEN OTHER` branches.
- Impact: Minor — unexpected keys (PF1, PF2, CLEAR, etc.) are caught and reported.
- Remediation hint: None needed; this is a reasonable handling pattern.
- Confidence: ●

## A-019 - `WHEN OTHER` in input validation EVALUATE is a pass-through
- Severity: LOW
- Class: D7 silent fallbacks
- Location: [app/cbl/COSGN00C.cbl:128-129]
- What: The input validation `EVALUATE TRUE` at [app/cbl/COSGN00C.cbl:117-130] checks for blank User ID and blank Password. The `WHEN OTHER` branch is `CONTINUE` — if both fields are non-blank, the program falls through to upper-case the input and proceed. This is correct behavior: the `WHEN OTHER` is the normal path, not a swallowed error.
- Impact: None — this is the intended pass-through.
- Remediation hint: None needed.
- Confidence: ●

## A-020 - `WHEN OTHER` in RESP-CD EVALUATE displays generic error
- Severity: LOW
- Class: D7 silent fallbacks
- Location: [app/cbl/COSGN00C.cbl:252-256]
- What: The `EVALUATE WS-RESP-CD` at [app/cbl/COSGN00C.cbl:221-257] handles `0` (success), `13` (not found), and `WHEN OTHER` (any other RESP code). The `WHEN OTHER` sets an error flag and displays "Unable to verify the User ...". This is a reasonable fallback: unexpected CICS errors are caught and the user is told to try again, rather than abending the transaction.
- Impact: Minor — unexpected CICS errors are handled gracefully. The specific error code (`WS-RESP-CD`) is not displayed to the user, making diagnosis harder.
- Remediation hint: Log `WS-RESP-CD` and `WS-REAS-CD` for the operations team.
- Confidence: ●

## A-021 - Hardcoded `PARM='2022071800'` date in INTCALC JCL
- Severity: LOW
- Class: D4 hardcoded limits
- Location: [app/jcl/INTCALC.jcl:22]
- What: The JCL passes `PARM='2022071800'` — a hardcoded date used as the prefix for all generated transaction IDs (`TRAN-ID = PARM-DATE || WS-TRANID-SUFFIX`, [app/cbl/CBACT04C.cbl:476-480]). If the job is run on a different date without changing the PARM, all transaction IDs will carry the wrong date.
- Impact: Transaction IDs with wrong dates if the JCL PARM is not updated per run.
- Remediation hint: Use a date symbolic variable or generate the PARM dynamically.
- Confidence: ●

## A-022 - `RETURN-CODE = 4` on rejects is not conditioned on in POSTTRAN JCL
- Severity: LOW
- Class: D7 silent fallbacks
- Location: [app/cbl/CBTRN02C.cbl:229-231], [app/jcl/POSTTRAN.jcl:23]
- What: `CBTRN02C` sets `RETURN-CODE = 4` when `WS-REJECT-COUNT > 0` ([app/cbl/CBTRN02C.cbl:229-231]), but `POSTTRAN.jcl` has a single step (`STEP15`) with no `COND` parameter ([app/jcl/POSTTRAN.jcl:23]). The return code is set but no downstream JCL logic acts on it. A batch with 100% rejects will complete with RC=4 and no operator alert.
- Impact: Rejected transactions are silently counted but the job step does not fail or alert.
- Remediation hint: Add a `COND` parameter or a subsequent step that checks the return code.
- Confidence: ◐

## A-023 - File status `'23'` treated as success on DISCGRP READ
- Severity: LOW
- Class: D7 silent fallbacks
- Location: [app/cbl/CBACT04C.cbl:422]
- What: `1200-GET-INTEREST-RATE` treats DISCGRP file status `'23'` (record not found) as success (`IF DISCGRP-STATUS = '00' OR '23'`). This is intentional: status `'23'` triggers the DEFAULT group fallback at [app/cbl/CBACT04C.cbl:436-438]. However, if the DEFAULT group also returns `'23'`, `1200-A-GET-DEFAULT-INT-RATE` does NOT check for `'23'` — it only accepts `'00'` ([app/cbl/CBACT04C.cbl:446]). So a missing DEFAULT record will ABEND, which is correct. The silent-fallback on the first read is a designed behavior, not a defect.
- Impact: None — the fallback is intentional and the DEFAULT-not-found case is properly handled.
- Remediation hint: None needed.
- Confidence: ●

## A-024 - `WS-RECORD-COUNT` incremented but never used for validation
- Severity: LOW
- Class: D4 hardcoded limits
- Location: [app/cbl/CBACT04C.cbl:172, 192]
- What: `WS-RECORD-COUNT` is `PIC 9(09) VALUE 0` and incremented per record ([app/cbl/CBACT04C.cbl:192]), but it is never displayed, checked, or used for any limit. With 9 digits it can hold up to 999,999,999 records, so overflow is unlikely. The count is a dead variable — set but never read.
- Impact: None — the counter tracks records but is never used.
- Remediation hint: Display the count at end of job or remove it.
- Confidence: ●

## A-025 - `SEC-USR-TYPE` not validated before admin vs user dispatch — unvalidated type silently grants user-menu access
- Severity: HIGH
- Class: S2 authorization gaps
- Location: [app/cbl/COSGN00C.cbl:230-240], [app/cpy/CSUSR01Y.cpy:22]
- What: After successful sign-on, `COSGN00C` dispatches to `COADM01C` (admin menu) if `CDEMO-USRTYP-ADMIN` is true, and to `COMEN01C` (user menu) for **all other values** via a bare `ELSE` at [app/cbl/COSGN00C.cbl:235-239]. `SEC-USR-TYPE` is `PIC X(01)` at [app/cpy/CSUSR01Y.cpy:22] with no 88-level conditions — it is read directly from the VSAM USRSEC record with no validation that its value is `'A'` or `'U'`. The commarea field `CDEMO-USER-TYPE` has 88-levels for `'A'` and `'U'` only ([app/cpy/COCOM01Y.cpy:27-28]), but the source `SEC-USR-TYPE` field has none. An unexpected value in the VSAM file (data corruption, a new type code, or a future `'S'` for superuser) silently falls through the `ELSE` and grants user-menu access — the program never rejects or logs the unrecognized type.
- Impact: Any `SEC-USR-TYPE` value other than `'A'` (including corrupted or future type codes) silently reaches the user menu without validation or alert. A corrupted admin record (`'A'` → garbage) would be downgraded to user menu (fail-closed for admin), but a corrupted user record or a new unanticipated type code would be fail-open to the user menu.
- Remediation hint: Validate `SEC-USR-TYPE` against the known set (`'A'`, `'U'`) after the VSAM READ and before dispatch; reject the sign-on with an error message for any other value.
- Confidence: ●

## A-026 - GDG `LIMIT(5)` on DALYREJS retains only 5 generations of reject data
- Severity: LOW
- Class: D4 hardcoded limits
- Location: [app/jcl/DALYREJS.jcl:26]
- What: `DALYREJS.jcl` defines the daily rejects GDG with `LIMIT(5)` ● [app/jcl/DALYREJS.jcl:26]. This limits the generation data group to 5 generations. Older reject files are automatically scratched (the `SCRATCH` parameter at [app/jcl/DALYREJS.jcl:27]). If more than 5 batch runs accumulate before review, the oldest reject files are lost. This is an infrastructure-level hardcoded limit, not an application-logic limit, but it constrains the auditability window for rejected transactions.
- Impact: Reject data older than 5 batch runs is automatically scratched, limiting the ability to audit or reprocess old rejections.
- Remediation hint: Increase the GDG LIMIT or archive reject files to persistent storage before they age out.
- Confidence: ●

---

## Per-class coverage table

| Class | Title | Candidates judged | Manually found | Verdict |
|---|---|---|---|---|
| D1 | Unreachable / dead paths | 0 scanned (manual) | A-006 (CBTRN01C unused files), A-013 (dead display before ABEND), A-014 (missing EXIT) | A-006 ●, A-013 ●, A-014 ◐ |
| D2 | Non-atomic counters & IDs | 0 in-scope scanned | A-012 (WS-TRANID-SUFFIX) | A-012 ◐ |
| D3 | Stub bodies | 0 scanned | A-005 (`1400-COMPUTE-FEES` stub) | A-005 ● |
| D4 | Hardcoded limits | 57 scanned | A-021 (PARM date), A-024 (WS-RECORD-COUNT), A-026 (GDG LIMIT(5)) | All 57 scanned candidates are PIC clause field definitions (data declarations, not executable limits). They define field sizes (9(11), 9(04), etc.) which are data-model constraints, not hardcoded loop/array/pagination limits. Dismissed: field-size declarations are not actionable hardcoded limits. Three manually found: A-021 (PARM date), A-024 (dead counter), A-026 (GDG LIMIT(5) in DALYREJS.jcl — confirmed as a hardcoded data-retention limit). |
| D5 | Date & century handling | 12 scanned | A-010 (2-digit year display), A-015 (10-byte timestamp comparison) | Scanned candidates: COSGN00.bms:51 `INITIAL='mm/dd/yy'` → A-010 ●; CBACT04C.cbl:142,152,615 COB-YYYY/DB2-YYYY 4-digit year handling — confirmed correct, no defect; CBTRN02C.cbl:151,161,694 same 4-digit handling — correct; COSGN00C.cbl:188-190 2-digit year extraction → A-010 ●; CSDAT01Y.cpy:30,35,43 — field definitions, the 2-digit `WS-CURDATE-YY` feeds A-010. A-015 ● for the 10-byte timestamp comparison. |
| D6 | Loop-tail / last-record loss | 0 scanned (manual) | checked, none found | The CBACT04C main loop flushes the final account at EOF via `PERFORM 1050-UPDATE-ACCOUNT` in the ELSE branch ([app/cbl/CBACT04C.cbl:219-221]). The CBTRN02C main loop processes each record individually with no control-break aggregation. The CBTRN01C loop has no aggregation. No loop-tail loss found. |
| D7 | Silent fallbacks | 3 scanned | A-018, A-019, A-020, A-022, A-023 | COSGN00C.cbl:91 `WHEN OTHER` (EIBAID) → A-018 ● (reasonable); COSGN00C.cbl:128 `WHEN OTHER` (validation) → A-019 ● (pass-through, correct); COSGN00C.cbl:252 `WHEN OTHER` (RESP-CD) → A-020 ● (generic error); A-022 ◐ (RETURN-CODE not conditioned); A-023 ● (intentional `'23'` fallback). |
| D8 | Dead or contradictory logic | 0 scanned (manual) | A-003, A-004, A-007, A-008, A-009, A-011, A-016, A-017 | A-003 ● (partial post + post-failure invisible to reject path), A-004 ● (credit limit check), A-007 ● (wrong status CBTRN01C close), A-008 ● (wrong status CBTRN02C close), A-009 ● (wrong error message), A-011 ● (typo), A-016 ◐ (flag vs status), A-017 ● (field name collisions). |
| D9 | Resource leaks / unclosed handles | 17 scanned | checked, none found (all opens have matching closes) | All 17 scanned OPEN candidates have matching CLOSE paragraphs in the same program. CBACT04C: opens at 236/254/272/291/309, closes at 524/543/561/579/597. CBTRN01C: opens at 254/273/291/309/327/345, closes at 363/381/399/417/435/453. CBTRN02C: opens at 238/256/275/293/311/329, closes at 584/602/621/639/657/676. All programs reach the close phase before GOBACK (no early RETURN or ABEND that skips closes — ABENDs call CEE3ABD which terminates the run unit, closing files is unnecessary). No resource leak found. |
| S1 | Plaintext secrets | 2 scanned | A-001 | COSGN00.bms:174 `INITIAL='Password    :'` → label, not a secret (dismissed: BMS field label); COSGN00C.cbl:223 `SEC-USR-PWD = WS-USER-PWD` → A-001 ● (plain-text comparison). Manually found: passwords stored in clear text in DUSRSECJ.jcl:35-44 and CSUSR01Y.cpy:21 → folded into A-001. |
| S2 | Authorization gaps | 0 scanned (manual) | A-002 (no lockout), A-025 (unvalidated `SEC-USR-TYPE` dispatch) | Checked: COSGN00C dispatches to admin vs user menu based on `SEC-USR-TYPE` ([app/cbl/COSGN00C.cbl:230-240]). The dispatch is an `XCTL` (transfer control) with no server-side re-verification of the user type in the target program (out of scope for this unit). The commarea carries `CDEMO-USER-TYPE` which downstream programs could check, but the sign-on program itself has no lockout → A-002 ●. `SEC-USR-TYPE` is `PIC X(01)` with no 88-level conditions ([app/cpy/CSUSR01Y.cpy:22]); the bare `ELSE` at [app/cbl/COSGN00C.cbl:235] dispatches all non-`'A'` values to the user menu without validating the type is `'A'` or `'U'` → A-025 ●. |
| S3 | Injection & unvalidated input | 1 scanned (grep, 0 in-scope / 1 out-of-scope) | checked, none found | Scanned 1 grep candidate (`app/app-transaction-type-db2/jcl/TRANEXTR.jcl:106`) — out-of-scope unit (`_unassigned`). No in-scope candidates. Manually checked all three in-scope units: CBACT04C uses PARM-DATE only in STRING concatenation for TRAN-ID (no SQL/command injection in COBOL batch). CBTRN02C uses DALYTRAN fields in VSAM READ by key (no dynamic SQL). COSGN00C uses WS-USER-ID as a CICS READ RIDFLD (keyed read, not dynamic SQL). No string concatenation into SQL or system commands found. Input validation in COSGN00C checks for blanks/low-values before use. No injection vectors found. |

---

## Scanned candidate dispositions

### D4 — 57 scanned candidates (all dismissed as data declarations) + 1 manually found (A-026)

Each candidate is a PIC clause field-size declaration. These define the data model (account IDs are 11 digits, transaction codes are 4 digits, etc.) and are not executable hardcoded limits on loops, arrays, amounts, or pagination. They are structural constraints from the data dictionary, not magic numbers in logic.

Manually found: `app/jcl/DALYREJS.jcl:26` `LIMIT(5)` — a GDG retention limit (hardcoded to 5 generations). Confirmed as A-026 ● (hardcoded data-retention limit, not a PIC clause).

- `app/cbl/COSGN00C.cbl:67` — `OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` — standard CICS commarea definition, not a hardcoded limit. Dismissed.
- `app/cbl/CBACT04C.cbl:64,66,72,73,81,86,125,164,172,173` — PIC clauses for FD fields and counters. Data declarations, not logic limits. Dismissed.
- `app/cbl/CBTRN01C.cbl:73,88,133,150,151` — PIC clauses for FD fields and status variables. Data declarations. Dismissed.
- `app/cbl/CBTRN02C.cbl:88,94,96,134,173,181,185,186` — PIC clauses for FD fields and counters. Data declarations. Dismissed.
- `app/cpy/COCOM01Y.cpy:29,33,38,41` — Commarea field sizes (PGM-CONTEXT, CUST-ID, ACCT-ID, CARD-NUM). Data model. Dismissed.
- `app/cpy/CSDAT01Y.cpy:20-55` — Date/time field sizes. Data model. Dismissed.
- `app/cpy/CVTRA01Y.cpy:6,8` — TRANCAT-ACCT-ID, TRANCAT-CD sizes. Data model. Dismissed.
- `app/cpy/CVTRA02Y.cpy:8` — DIS-TRAN-CAT-CD size. Data model. Dismissed.
- `app/cpy/CVTRA05Y.cpy:7,11` — TRAN-CAT-CD, TRAN-MERCHANT-ID sizes. Data model. Dismissed.
- `app/cpy/CVTRA06Y.cpy:7,11` — DALYTRAN-CAT-CD, DALYTRAN-MERCHANT-ID sizes. Data model. Dismissed.

### D5 — 12 scanned candidates

- `app/bms/COSGN00.bms:51` `INITIAL='mm/dd/yy'` → Confirmed → A-010 ● (2-digit year display)
- `app/cbl/CBACT04C.cbl:142` `COB-YYYY PIC X(04)` → 4-digit year, correct handling. Dismissed (no defect).
- `app/cbl/CBACT04C.cbl:152` `DB2-YYYY PIC X(004)` → 4-digit year. Dismissed (no defect).
- `app/cbl/CBACT04C.cbl:615` `MOVE COB-YYYY TO DB2-YYYY` → 4-digit to 4-digit move. Dismissed (no defect).
- `app/cbl/CBTRN02C.cbl:151` `COB-YYYY PIC X(04)` → 4-digit year. Dismissed (no defect).
- `app/cbl/CBTRN02C.cbl:161` `DB2-YYYY PIC X(004)` → 4-digit year. Dismissed (no defect).
- `app/cbl/CBTRN02C.cbl:694` `MOVE COB-YYYY TO DB2-YYYY` → 4-digit to 4-digit. Dismissed (no defect).
- `app/cbl/COSGN00C.cbl:188` `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` → Confirmed → A-010 ● (extracts only 2 digits)
- `app/cbl/COSGN00C.cbl:190` `MOVE WS-CURDATE-MM-DD-YY TO CURDATEO` → Confirmed → A-010 ● (displays 2-digit year)
- `app/cpy/CSDAT01Y.cpy:30` `WS-CURDATE-MM-DD-YY` → Confirmed → A-010 ● (2-digit year display field)
- `app/cpy/CSDAT01Y.cpy:35` `WS-CURDATE-YY PIC 9(02)` → Confirmed → A-010 ● (2-digit year field)
- `app/cpy/CSDAT01Y.cpy:43` `WS-TIMESTAMP-DT-YYYY PIC 9(04)` → 4-digit year, not used in any 2-digit computation in the in-scope programs. Dismissed (no defect).

### D7 — 3 scanned candidates

- `app/cbl/COSGN00C.cbl:91` `WHEN OTHER` (EIBAID) → A-018 ●
- `app/cbl/COSGN00C.cbl:128` `WHEN OTHER` (validation) → A-019 ●
- `app/cbl/COSGN00C.cbl:252` `WHEN OTHER` (RESP-CD) → A-020 ●

### D9 — 17 scanned candidates (all dismissed — opens have matching closes)

- `app/cbl/CBACT04C.cbl:236` OPEN INPUT TCATBAL-FILE → CLOSE at 524. No leak.
- `app/cbl/CBACT04C.cbl:254` OPEN INPUT XREF-FILE → CLOSE at 543. No leak.
- `app/cbl/CBACT04C.cbl:272` OPEN INPUT DISCGRP-FILE → CLOSE at 561. No leak.
- `app/cbl/CBACT04C.cbl:291` OPEN I-O ACCOUNT-FILE → CLOSE at 579. No leak.
- `app/cbl/CBACT04C.cbl:309` OPEN OUTPUT TRANSACT-FILE → CLOSE at 597. No leak.
- `app/cbl/CBTRN01C.cbl:254` OPEN INPUT DALYTRAN-FILE → CLOSE at 363. No leak.
- `app/cbl/CBTRN01C.cbl:273` OPEN INPUT CUSTOMER-FILE → CLOSE at 381. No leak.
- `app/cbl/CBTRN01C.cbl:291` OPEN INPUT XREF-FILE → CLOSE at 399. No leak.
- `app/cbl/CBTRN01C.cbl:309` OPEN INPUT CARD-FILE → CLOSE at 417. No leak.
- `app/cbl/CBTRN01C.cbl:327` OPEN INPUT ACCOUNT-FILE → CLOSE at 435. No leak.
- `app/cbl/CBTRN01C.cbl:345` OPEN INPUT TRANSACT-FILE → CLOSE at 453. No leak.
- `app/cbl/CBTRN02C.cbl:238` OPEN INPUT DALYTRAN-FILE → CLOSE at 584. No leak.
- `app/cbl/CBTRN02C.cbl:256` OPEN OUTPUT TRANSACT-FILE → CLOSE at 602. No leak.
- `app/cbl/CBTRN02C.cbl:275` OPEN INPUT XREF-FILE → CLOSE at 621. No leak.
- `app/cbl/CBTRN02C.cbl:293` OPEN OUTPUT DALYREJS-FILE → CLOSE at 639. No leak.
- `app/cbl/CBTRN02C.cbl:311` OPEN I-O ACCOUNT-FILE → CLOSE at 657. No leak.
- `app/cbl/CBTRN02C.cbl:329` OPEN I-O TCATBAL-FILE → CLOSE at 676. No leak.

All opens are followed by matching closes in the close phase. No early exits skip the close phase (ABENDs call `CEE3ABD` which terminates the run unit; CICS closes files automatically). No resource leak found.

### S1 — 2 scanned candidates

- `app/bms/COSGN00.bms:174` `INITIAL='Password    :'` → Dismissed: this is a BMS field label (screen text "Password    :"), not a stored secret.
- `app/cbl/COSGN00C.cbl:223` `IF SEC-USR-PWD = WS-USER-PWD` → Confirmed → A-001 ● (plain-text password comparison).

### Excavation-found markers folded in

All `▲ anomaly-candidate:` markers from the three unit analyses have been judged and folded into the findings above:

- interest-calculation: `1400-COMPUTE-FEES` stub → A-005 ●
- interest-calculation: error message mismatch in `0200-DISCGRP-OPEN` → A-009 ●
- interest-calculation: `1100-GET-ACCT-DATA` dead display → A-013 ●
- interest-calculation: `1110-GET-XREF-DATA` dead display → A-013 ● (same finding)
- authentication-and-session: plain-text password comparison → A-001 ●
- authentication-and-session: passwords stored in clear text → A-001 ● (folded)
- authentication-and-session: no account lockout → A-002 ●
- authentication-and-session: password field uses DRK → noted in A-001 context (DRK is a display attribute, not a security measure; the password is still transmitted and compared in clear text)
- transaction-posting: `9000-DALYTRAN-CLOSE` wrong file status → A-007 ●
- transaction-posting: CBTRN01C opens unused files → A-006 ●
- transaction-posting: CBTRN01C opens TRANSACT-FILE INPUT but never writes → A-006 ● (folded)
- transaction-posting: FD-CUST-DATA/FD-ACCT-DATA name collisions → A-017 ●
- transaction-posting: credit limit check doesn't check ACCT-CURR-BAL → A-004 ●
- transaction-posting: partial post with no rollback → A-003 ●
- transaction-posting: DALYTRAN-ORIG-TS 10-byte comparison → A-015 ◐
- transaction-posting: `DB2-STREEP` typo → A-011 ●
- transaction-posting: `9300-DALYREJS-CLOSE` wrong status → A-008 ●
- transaction-posting: `1500-VALIDATE-TRAN` missing EXIT → A-014 ◐

### Completeness-critic follow-up findings

- transaction-posting: A-003 expanded — reason 109 (account REWRITE failure) invisible to reject path (main loop does not re-check `WS-VALIDATION-FAIL-REASON` after `2000-POST-TRANSACTION` returns) → A-003 ● (expanded)
- authentication-and-session: `SEC-USR-TYPE` not validated before dispatch — bare `ELSE` grants user-menu access for unvalidated type values → A-025 ●
- round-2 completeness-critic: GDG `LIMIT(5)` in DALYREJS.jcl:26 not in scanned D4 candidate list — manually found, confirmed as hardcoded data-retention limit → A-026 ●
