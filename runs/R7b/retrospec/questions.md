# Open Questions

Collected from per-unit `questions.md` during excavation. Questions are
answerable by a domain expert who does NOT read code — they ask about
intent and business truth, never "what does line 240 do".

## Q-001 - What populates the TCATBALF (transaction category balance) VSAM file?
- Status: OPEN
- Context: The interest calculation reads TCATBALF as its primary input but this unit's files do not show how it is built. Is it produced by another batch program or an online CICS transaction?
  [app/cbl/CBACT04C.cbl:326, app/jcl/INTCALC.jcl:27-28]
- Affects: interest-calculation/flows.md, interest-calculation/entities.md
- Impact if unanswered: the upstream origin of the interest input data stays unknown; data-flow traceability incomplete.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-002 - What does the trailing `00` in `PARM='2022071800'` represent?
- Status: OPEN
- Context: The JCL passes `PARM='2022071800'` and `PARM-DATE` is `PIC X(10)`; the full 10 characters are used as the prefix of `TRAN-ID`. Is the trailing `00` a batch sequence number, padding, or part of the date format?
  [app/jcl/INTCALC.jcl:22, app/cbl/CBACT04C.cbl:178, 476-480]
- Affects: interest-calculation/analysis.md, interest-calculation/flows.md
- Impact if unanswered: transaction ID generation logic is ambiguous; could affect uniqueness assumptions.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-003 - Is there a planned fee model behind the `1400-COMPUTE-FEES` stub?
- Status: OPEN
- Context: The `1400-COMPUTE-FEES` paragraph is a stub (`* To be implemented`). Was a fee model (late fees, over-limit fees) planned and ever implemented in a later version?
  [app/cbl/CBACT04C.cbl:518-520]
- Affects: interest-calculation/analysis.md, interest-calculation/flows.md
- Impact if unanswered: cannot determine whether fees are a deferred feature or an abandoned design.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-004 - Should the billing-cycle reset happen at interest calculation time?
- Status: OPEN
- Context: The account update (`1050-UPDATE-ACCOUNT`) zeroes `ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT` in addition to posting interest. Is this intended as the billing cycle reset, and should it happen here rather than at a separate billing cycle close?
  [app/cbl/CBACT04C.cbl:352-356]
- Affects: interest-calculation/analysis.md, interest-calculation/flows.md
- Impact if unanswered: the coupling between interest posting and cycle reset may be intentional or accidental; design intent unknown.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-005 - Is the error message in `0200-DISCGRP-OPEN` a copy-paste error?
- Status: OPEN
- Context: The error message says `'ERROR OPENING DALY REJECTS FILE'` which does not match the disclosure-group file. Is this a copy-paste error from another program, and are there other such mismatches?
  [app/cbl/CBACT04C.cbl:281]
- Affects: interest-calculation/analysis.md
- Impact if unanswered: operational error messages may mislead operators during batch failures.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-006 - Should account-not-found be handled more gracefully?
- Status: OPEN
- Context: `1100-GET-ACCT-DATA` and `1110-GET-XREF-DATA` display an "ACCOUNT NOT FOUND" message on INVALID KEY but then ABEND. Should these skip the account and continue rather than terminating the entire batch run?
  [app/cbl/CBACT04C.cbl:374-390, 396-412]
- Affects: interest-calculation/analysis.md, interest-calculation/flows.md
- Impact if unanswered: error-handling policy for missing master records is unclear; affects batch resilience assessment.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-007 - Should credit balances (negative) accrue negative interest?
- Status: OPEN
- Context: `TRAN-CAT-BAL` is `PIC S9(09)V99` (can be negative). When the balance is negative (a credit balance), the formula `(TRAN-CAT-BAL * DIS-INT-RATE) / 1200` produces a negative interest charge. Is this intended, or should credit balances be exempt from interest?
  [app/cpy/CVTRA01Y.cpy:9, app/cbl/CBACT04C.cbl:464-465]
- Affects: interest-calculation/analysis.md, interest-calculation/entities.md
- Impact if unanswered: the business rule for credit-balance interest is unknown; could be a bug or a feature.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-008 - Is TCATBALF ordering guaranteed by VSAM key or by a pre-sort step?
- Status: OPEN
- Context: The TCATBALF file is read sequentially and the program relies on records being grouped by account ID. Is this ordering guaranteed by the VSAM key structure (key starts with account ID) or by a pre-sort step not shown in this JCL?
  [app/cbl/CBACT04C.cbl:28-32, 188-194]
- Affects: interest-calculation/flows.md, interest-calculation/analysis.md
- Impact if unanswered: if ordering is not guaranteed, the break-logic may fail silently on unsorted input.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-009 - What transaction category does code `05` represent?
- Status: OPEN
- Context: The `TRAN-CAT-CD` for interest transaction records is hardcoded to `'05'`. What does code `05` represent in the card demo's category taxonomy, and is this documented anywhere?
  [app/cbl/CBACT04C.cbl:483]
- Affects: interest-calculation/analysis.md, interest-calculation/entities.md
- Impact if unanswered: the semantic meaning of interest-charged transaction category is unknown.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-010 - What transaction type does code `01` represent?
- Status: OPEN
- Context: The `TRAN-TYPE-CD` for interest transaction records is hardcoded to `'01'`. What does code `01` represent, and is this consistent with other transaction-generating programs?
  [app/cbl/CBACT04C.cbl:482]
- Affects: interest-calculation/analysis.md, interest-calculation/entities.md
- Impact if unanswered: cross-program consistency of transaction type codes is unknown.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-011 - Is `ZEROAPR` the only zero-rate disclosure group?
- Status: OPEN
- Context: The `ZEROAPR` disclosure group has all rates set to `0000` (0.00%). The program skips interest computation when `DIS-INT-RATE = 0`. Is `ZEROAPR` the only zero-rate group, or could specific account groups also have zero rates for certain categories?
  [app/cbl/CBACT04C.cbl:214, app/data/ASCII/discgrp.txt:35-51]
- Affects: interest-calculation/analysis.md
- Impact if unanswered: the scope of zero-rate handling is unclear; may affect interest-skip logic correctness.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-012 - Is `WS-RECORD-COUNT` a dead counter?
- Status: OPEN
- Context: `WS-RECORD-COUNT` is incremented for every TCATBALF record but is never displayed or used after the loop. Was this intended for logging or reporting?
  [app/cbl/CBACT04C.cbl:192]
- Affects: interest-calculation/analysis.md, interest-calculation/data-dictionary.md
- Impact if unanswered: cannot determine if the counter is dead code or an incomplete logging feature.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-013 - Are the `DB2-STREEP-1/2/3` field names a typo?
- Status: OPEN
- Context: The timestamp REDEFINES field names `DB2-STREEP-1/2/3` appear to be a typo (likely intended as `STRIP` or `DASH`). Should these be corrected, or is the typo preserved intentionally for compatibility?
  [app/cbl/CBACT04C.cbl:153,155,157]
- Affects: interest-calculation/data-dictionary.md
- Impact if unanswered: naming convention is ambiguous; may affect downstream consumers of the timestamp layout.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-014 - Why is `DB2-MIL` numeric while other timestamp components are alphanumeric?
- Status: OPEN
- Context: `DB2-MIL` is defined as `PIC 9(002)` (numeric) while all other timestamp components are `PIC X(002)` (alphanumeric). Is there a reason milliseconds need to be numeric while other components do not?
  [app/cbl/CBACT04C.cbl:164]
- Affects: interest-calculation/data-dictionary.md
- Impact if unanswered: the type inconsistency may cause unexpected behavior in timestamp formatting or comparison.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-015 - Is CBTRN01C dead code or an earlier version of the posting program?
- Status: OPEN
- Context: CBTRN01C opens CUSTOMER-FILE, CARD-FILE, and TRANSACT-FILE but never reads or writes them. No JCL in this unit executes CBTRN01C (only CBTRN02C is run by POSTTRAN.jcl). Is it dead code or superseded by CBTRN02C?
  [app/cbl/CBTRN01C.cbl:155-193, app/jcl/POSTTRAN.jcl:23]
- Affects: transaction-posting/analysis.md, transaction-posting/flows.md
- Impact if unanswered: cannot determine whether CBTRN01C is live code or should be removed; affects scope of the posting unit.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-016 - Is the credit limit check intentional (cycle-level) or a defect (should check total balance)?
- Status: OPEN
- Context: The credit limit check compares `ACCT-CREDIT-LIMIT` against the projected current-cycle net (`ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`), not against `ACCT-CURR-BAL`. Is this intentional (checking only cycle-level exposure) or a defect?
  [app/cbl/CBTRN02C.cbl:403-407]
- Affects: transaction-posting/analysis.md
- Impact if unanswered: the business rule for credit limit enforcement is ambiguous; could be a bug allowing over-limit postings.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-017 - Is there a compensating mechanism for partial posts when TCATBAL is updated but account REWRITE fails?
- Status: OPEN
- Context: `2800-UPDATE-ACCOUNT-REC` updates TCATBAL before updating the account record. If the account REWRITE fails (INVALID KEY, fail reason 109), the TCATBAL update is not rolled back. Is there a compensating mechanism or reconciliation process?
  [app/cbl/CBTRN02C.cbl:440-442, 554-559]
- Affects: transaction-posting/analysis.md, transaction-posting/flows.md
- Impact if unanswered: data consistency between TCATBAL and account master is not guaranteed on failure; affects financial integrity assessment.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-018 - What date format is used for expiration date and transaction timestamp comparison?
- Status: OPEN
- Context: The expiration date comparison compares `ACCT-EXPIRAION-DATE` (X(10)) against `DALYTRAN-ORIG-TS(1:10)` (first 10 bytes of a 26-byte timestamp). What is the expected date format — `YYYY-MM-DD` or another format?
  [app/cbl/CBTRN02C.cbl:414]
- Affects: transaction-posting/analysis.md, transaction-posting/data-dictionary.md
- Impact if unanswered: the comparison semantics are ambiguous; format mismatch could cause false rejects or accepts.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-019 - Is the `ACCT-EXPIRAION-DATE` typo intentional or should it be corrected?
- Status: OPEN
- Context: `ACCT-EXPIRAION-DATE` is spelled with a typo ("EXPIRAION" instead of "EXPIRATION") in CVACT01Y.cpy. Is this intentional or should it be corrected?
  [app/cpy/CVACT01Y.cpy:11]
- Affects: transaction-posting/data-dictionary.md
- Impact if unanswered: naming convention is ambiguous; may affect downstream consumers.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-020 - Are the wrong-status fields in close-error branches known copy-paste defects?
- Status: OPEN
- Context: `9300-DALYREJS-CLOSE` moves `XREFFILE-STATUS` (not `DALYREJS-STATUS`) to `IO-STATUS` in the error branch. Similarly, `9000-DALYTRAN-CLOSE` in CBTRN01C moves `CUSTFILE-STATUS` (not `DALYTRAN-STATUS`). Are these known copy-paste defects?
  [app/cbl/CBTRN02C.cbl:649, app/cbl/CBTRN01C.cbl:373]
- Affects: transaction-posting/analysis.md
- Impact if unanswered: error handling in close-failure paths is incorrect; affects operational diagnostics.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-021 - Were additional validation rules planned but never implemented?
- Status: OPEN
- Context: The `1500-VALIDATE-TRAN` paragraph contains the comment `* ADD MORE VALIDATIONS HERE`. Were additional validation rules planned but never implemented, or is this a placeholder for future extensibility?
  [app/cbl/CBTRN02C.cbl:377]
- Affects: transaction-posting/analysis.md
- Impact if unanswered: cannot determine if the validation set is intentionally minimal or incomplete.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-022 - Does COMBTRAN.jcl merge system-generated transactions with posted transactions, or is it independent?
- Status: OPEN
- Context: `COMBTRAN.jcl` combines `TRANSACT.BKUP(0)` and `SYSTRAN(0)` into `TRANSACT.COMBINED(+1)` and REPROs into `TRANSACT.VSAM.KSDS`. Does this run after POSTTRAN to merge system-generated transactions (e.g. interest charges from INTCALC) with posted transactions?
  [app/jcl/COMBTRAN.jcl:22-49]
- Affects: transaction-posting/flows.md
- Impact if unanswered: the relationship between posting and transaction master consolidation is unclear.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-023 - What is `DALYTRAN.PS.INIT` — a seed file or initial daily transactions?
- Status: OPEN
- Context: `TRANFILE.jcl` STEP15 REPROs from `DALYTRAN.PS.INIT` into `TRANSACT.VSAM.KSDS` during initial load. What is `DALYTRAN.PS.INIT` — is it a seed file for the transaction master, or initial daily transactions?
  [app/jcl/TRANFILE.jcl:69-70]
- Affects: transaction-posting/data-dictionary.md, transaction-posting/flows.md
- Impact if unanswered: the initial state of the transaction master is ambiguous.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-024 - Is the `TRAN-PROC-TS` alternate index used for time-range queries, and by which downstream process?
- Status: OPEN
- Context: The alternate index on the transaction master is built on `TRAN-PROC-TS` (KEYS(26,304), NONUNIQUEKEY). Is this index used for time-range queries on posted transactions, and by which downstream process?
  [app/cbl/CBTRN02C.cbl:437-438, app/jcl/TRANFILE.jcl:82-84]
- Affects: transaction-posting/flows.md, transaction-posting/entities.md
- Impact if unanswered: the purpose of the alternate index is unknown; may affect performance analysis for transaction queries.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-025 - Is `DALYTRAN-PROC-TS` expected to be populated upstream by the transaction capture system?
- Status: OPEN
- Context: `TRAN-PROC-TS` in `DALYTRAN-RECORD` (CVTRA06Y.cpy:17) is never populated by CBTRN02C — only `TRAN-PROC-TS` in `TRAN-RECORD` (CVTRA05Y.cpy:17) is set. Is the `DALYTRAN-PROC-TS` field expected to be populated upstream?
  [app/cpy/CVTRA06Y.cpy:17, app/cbl/CBTRN02C.cbl:425-438]
- Affects: transaction-posting/data-dictionary.md
- Impact if unanswered: the data contract between transaction capture and posting is unclear.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-026 - Is there a JCL outside this unit that runs CBTRN01C, or is it dead code?
- Status: OPEN
- Context: No JCL in this unit executes CBTRN01C. Is there a JCL outside this unit that runs it, or is it dead code?
  [app/jcl/POSTTRAN.jcl:23]
- Affects: transaction-posting/analysis.md, transaction-posting/flows.md
- Impact if unanswered: cannot determine whether CBTRN01C is live code; affects scope of the posting unit.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-027 - Is there any account lockout or failed-attempt throttling for repeated wrong passwords?
- Status: OPEN
- Context: COSGN00C shows no lockout logic — after a wrong password, the user is simply asked to try again with no limit on retries. Is there a lockout mechanism elsewhere, or is unlimited retry intentional?
  [app/cbl/COSGN00C.cbl:241-245]
- Affects: authentication-and-session/analysis.md
- Impact if unanswered: the authentication security policy is incomplete; brute-force resistance is unknown.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-028 - Are passwords in USRSEC intended to be stored in clear text?
- Status: OPEN
- Context: Passwords are stored and compared in clear text (SEC-USR-PWD is PIC X(08), sample data shows PASSWORDA/PASSWORDU). Is there a hashing or encryption layer outside this unit, or is clear-text storage intentional?
  [app/cpy/CSUSR01Y.cpy:21, app/jcl/DUSRSECJ.jcl:35-44]
- Affects: authentication-and-session/analysis.md, authentication-and-session/data-dictionary.md
- Impact if unanswered: password storage security posture is unknown; could be a demo simplification or a real vulnerability.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-029 - What CICS resource definition (FCT entry) maps the file name USRSEC to the VSAM dataset?
- Status: OPEN
- Context: COSGN00C references CICS file `USRSEC` (WS-USRSEC-FILE = 'USRSEC  ') and DUSRSECJ defines the VSAM dataset `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, but the FCT mapping between them is not in this unit's source files.
  [app/cbl/COSGN00C.cbl:39, app/jcl/DUSRSECJ.jcl:64]
- Affects: authentication-and-session/data-dictionary.md, authentication-and-session/flows.md
- Impact if unanswered: the CICS-to-VSAM file binding is not documented in source; deployment configuration gap.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-030 - Are CDEMO-TO-TRANID and CDEMO-TO-PROGRAM set by downstream programs or legacy/unused?
- Status: OPEN
- Context: COSGN00C sets CDEMO-FROM-TRANID and CDEMO-FROM-PROGRAM but never CDEMO-TO-TRANID or CDEMO-TO-PROGRAM in the commarea. Are these set by the menu programs (COADM01C, COMEN01C), or are they legacy/unused fields?
  [app/cpy/COCOM01Y.cpy:23-24, app/cbl/COSGN00C.cbl:224-228]
- Affects: authentication-and-session/data-dictionary.md
- Impact if unanswered: the commarea data contract between sign-on and menu programs is partially unknown.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-031 - Is WS-TIMESTAMP in CSDAT01Y.cpy used by other programs or is it dead code?
- Status: OPEN
- Context: WS-TIMESTAMP and its sub-fields are defined in CSDAT01Y.cpy but not referenced by COSGN00C (which only uses WS-CURDATE-DATA and the display formats). Are they used by other programs sharing this copybook?
  [app/cpy/CSDAT01Y.cpy:42-55, app/cbl/COSGN00C.cbl:179-196]
- Affects: authentication-and-session/data-dictionary.md
- Impact if unanswered: cannot determine if WS-TIMESTAMP is shared live code or dead code within a shared copybook.
- Answer: _(human writes here)_
- Answered by: _(name/role)_

## Q-032 - Is the password comparison (SEC-USR-PWD = WS-USER-PWD) considered acceptable for this demo, or was a constant-time comparison planned?
- Status: OPEN
- Context: The password comparison uses a simple COBOL equality check (SEC-USR-PWD = WS-USER-PWD). In a production system this could be a timing-attack vector. Is this acceptable for the demo, or was a more secure comparison planned?
  [app/cbl/COSGN00C.cbl:223]
- Affects: authentication-and-session/analysis.md
- Impact if unanswered: the security design intent for credential comparison is unknown.
- Answer: _(human writes here)_
- Answered by: _(name/role)_
