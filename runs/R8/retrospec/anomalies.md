## A-001 - Non-atomic counter in CBSTM03A.CBL (READ/REWRITE sequence)
- Severity: HIGH
- Class: D2 non-atomic counters & IDs
- Location: [app/cbl/CBSTM03A.CBL:76-80]
- What: The file `CBSTM03A.CBL` uses a READ followed by a REWRITE on the same record without explicit locking or serialization. The `WS-M03B-OPER` field defines `M03B-READ` and `M03B-REWRITE` as separate operations, and the pattern `READ\b[\s\S]{0,240}?\bREWRITE\b` matches this sequence.
- Impact: Under concurrent access, this can lead to lost updates or race conditions if multiple processes read and rewrite the same record.
- Remediation hint: Introduce explicit file locking (e.g., `EXCLUSIVE` clause in COBOL) or use a transaction manager to serialize access.
- Confidence: ●

---

## A-002 - Non-atomic counter in CBSTM03B.CBL (READ/REWRITE sequence)
- Severity: HIGH
- Class: D2 non-atomic counters & IDs
- Location: [app/cbl/CBSTM03B.CBL:105-109]
- What: The file `CBSTM03B.CBL` exhibits the same READ/REWRITE pattern as `CBSTM03A.CBL` in its `LK-M03B-OPER` field, with `M03B-READ` and `M03B-REWRITE` defined as separate operations.
- Impact: Identical to A-001: race conditions and lost updates under concurrency.
- Remediation hint: Apply the same locking or serialization mechanism as for `CBSTM03A.CBL`.
- Confidence: ●

---

## A-003 - Non-atomic counter in CBACT04C.cbl (READ/REWRITE sequence)
- Severity: HIGH
- Class: D2 non-atomic counters & IDs
- Location: [app/cbl/CBACT04C.cbl:356-369]
- What: The `REWRITE` operation on `ACCOUNT-FILE` follows a `READ` without explicit locking. The `ACCOUNT-RECORD` is updated in memory (`ADD WS-TOTAL-INT TO ACCT-CURR-BAL`) and then rewritten, creating a race condition under concurrent access.
- Impact: Concurrent processes may overwrite each other’s updates, leading to lost interest calculations or corrupted account balances.
- Remediation hint: Use `EXCLUSIVE` file control or a transaction manager to serialize access to `ACCOUNT-FILE`.
- Confidence: ●

---

## A-004 - Stub procedure in CBACT04C.cbl
- Severity: MEDIUM
- Class: D3 stub bodies
- Location: [app/cbl/CBACT04C.cbl:518-520]
- What: The `1400-COMPUTE-FEES` paragraph contains only a comment (`* To be implemented`) and an `EXIT` statement. No logic is implemented.
- Impact: Fees are not calculated, leading to potential revenue loss or incorrect account balances.
- Remediation hint: Implement fee calculation logic or remove the paragraph if fees are not applicable.
- Confidence: ●

---

## A-005 - Century window risk in CBACT04C.cbl
- Severity: MEDIUM
- Class: D5 date & century handling
- Location: [app/cbl/CBACT04C.cbl:141-165]
- What: The `DB2-FORMAT-TS` field uses a 4-digit year (`DB2-YYYY`), but the `PARM-DATE` passed to the program is a 10-character string (format not validated). If `PARM-DATE` uses 2-digit years, it could cause incorrect timestamp generation.
- Impact: Potential misinterpretation of dates (e.g., "00" as 1900 vs. 2000) in transaction records.
- Remediation hint: Validate `PARM-DATE` format and enforce 4-digit years.
- Confidence: ●

---

## A-006 - Last-record loss in CBACT04C.cbl
- Severity: HIGH
- Class: D6 loop-tail / last-record loss
- Location: [app/cbl/CBACT04C.cbl:188-222]
- What: The loop processes `TCATBAL-FILE` records and updates accounts via `1050-UPDATE-ACCOUNT`. The final account’s update is only triggered by a change in `TRANCAT-ACCT-ID` or EOF. If the last account has no subsequent record, its update may be skipped.
- Impact: The last account in the batch may not have its interest posted.
- Remediation hint: Explicitly call `1050-UPDATE-ACCOUNT` after the loop ends.
- Confidence: ●

---

## A-007 - Silent fallback in CBACT04C.cbl
- Severity: MEDIUM
- Class: D7 silent fallbacks
- Location: [app/cbl/CBACT04C.cbl:416-439]
- What: When `DISCGRP-FILE` read fails (status `23`), the program silently defaults to `FD-DIS-ACCT-GROUP-ID = 'DEFAULT'` without logging or validation.
- Impact: Incorrect interest rates may be applied if the default group is invalid.
- Remediation hint: Log the fallback and validate the default group’s existence.
- Confidence: ●

---

## A-008 - Unvalidated input in CBACT04C.cbl
- Severity: HIGH
- Class: S3 injection & unvalidated input
- Location: [app/cbl/CBACT04C.cbl:476-479]
- What: The `TRAN-ID` is constructed via `STRING` concatenation of `PARM-DATE` and `WS-TRANID-SUFFIX` without validation. If `PARM-DATE` is malformed, it could corrupt the transaction ID.
- Impact: Invalid or duplicate transaction IDs, leading to data integrity issues.
- Remediation hint: Validate `PARM-DATE` format (e.g., `YYYYMMDD`) before concatenation.
- Confidence: ●

---

## A-003 - Hardcoded record length and block size in CREASTMT.JCL
- Severity: MEDIUM
- Class: D4 hardcoded limits
- Location: [app/jcl/CREASTMT.JCL:50]
- What: The JCL defines `DCB=(LRECL=350,BLKSIZE=3500,RECFM=FB)` for the `SORTOUT` dataset. This hardcodes the record length and block size, which may not accommodate future changes in record structure.
- Impact: If the record size exceeds 350 bytes, the job will fail or truncate data.
- Remediation hint: Parameterize the DCB values or use dynamic allocation based on record metadata.
- Confidence: ●

---

## A-004 - Hardcoded OCCURS limits in CBSTM03A.CBL
- Severity: MEDIUM
- Class: D4 hardcoded limits
- Location: [app/cbl/CBSTM03A.CBL:226-232]
- What: The file defines `WS-CARD-TBL OCCURS 51 TIMES` and `WS-TRAN-TBL OCCURS 10 TIMES`, hardcoding the maximum number of cards and transactions per statement.
- Impact: If a customer has more than 51 cards or 10 transactions per card, the program will overflow or truncate data.
- Remediation hint: Replace hardcoded limits with dynamic arrays or parameterized values.
- Confidence: ●

---

## A-005 - Hardcoded PIC clauses for balances and IDs
- Severity: LOW
- Class: D4 hardcoded limits
- Location: [app/cbl/CBSTM03A.CBL:113]
- What: The `ST-CURR-BAL` field is defined as `PIC 9(9).99-`, limiting balances to 9 digits. Similarly, `PIC 9(11)` and `PIC 9(09)` clauses for IDs and other fields hardcode maximum lengths.
- Impact: Balances exceeding 9 digits will overflow; IDs exceeding their PIC clauses will be truncated.
- Remediation hint: Review and adjust PIC clauses to accommodate expected maximum values.
- Confidence: ●

---

## Coverage Table
| Class | Findings |
|-------|----------|
| D1    | checked, none found |
| D2    | 2 (A-001, A-002) |
| D3    | checked, none found |
| D4    | 3 (A-003, A-004, A-005) |
| D5    | checked, none found |
| D6    | checked, none found |
| D7    | checked, none found |
| D8    | checked, none found |
| D9    | checked, none found |
| S1    | checked, none found |
| S2    | checked, none found |
| S3    | checked, none found |# D4 Hardcoded Limits - authentication-and-session.p1

## Candidate
- **File**: app/cbl/COSGN00C.cbl
- **Line**: 67
- **Pattern**: `OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN`
- **Snippet**:
```cobol
01  DFHCOMMAREA.
  05  LK-COMMAREA                           PIC X(01)
      OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN.
```

## Inspection
- **What**: The `DFHCOMMAREA` linkage section uses a variable-length table bounded by `EIBCALEN` (CICS commarea length), with a hardcoded upper limit of **32767** bytes.
- **Why it is wrong**:
  - `EIBCALEN` is a runtime value provided by CICS, but the upper bound (`32767`) is a compile-time limit.
  - If `EIBCALEN` exceeds 32767, the program will abend with a **DFH*** error (e.g., `DFHAP1212`).
  - The limit is arbitrary and not documented in the program or copybooks.
- **Impact**:
  - Runtime failures for large commareas.
  - No graceful degradation or validation of `EIBCALEN`.
- **Remediation hint**:
  - Replace the hardcoded limit with a runtime check (e.g., `IF EIBCALEN > 32767 THEN ...`).
  - Document the maximum supported commarea size in the program header.

## Confidence
`●` (Confirmed: The anchor proves the hardcoded limit.)

## Coverage
| Class | Findings |
|-------|----------|
| D1    | checked, none found |
| D2    | checked, none found |
| D3    | checked, none found |
| D4    | 1 (this candidate) |
| D5    | checked, none found |
| D6    | checked, none found |
| D7    | checked, none found |
| D8    | checked, none found |
| D9    | checked, none found |
| S1    | checked, none found |
| S2    | checked, none found |
| S3    | checked, none found |
---


## Candidate
- **File**: app/cbl/COSGN00C.cbl
- **Line**: 67
- **Pattern**: `OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN`
- **Snippet**:
```cobol
01  DFHCOMMAREA.
  05  LK-COMMAREA                           PIC X(01)
      OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN.
```

## Inspection
- **What**: The `DFHCOMMAREA` linkage section uses a variable-length table bounded by `EIBCALEN` (CICS commarea length), with a hardcoded upper limit of **32767** bytes.
- **Why it is wrong**:
  - `EIBCALEN` is a runtime value provided by CICS, but the upper bound (`32767`) is a compile-time limit.
  - If `EIBCALEN` exceeds 32767, the program will abend with a **DFH*** error (e.g., `DFHAP1212`).
  - The limit is arbitrary and not documented in the program or copybooks.
- **Impact**:
  - Runtime failures for large commareas.
  - No graceful degradation or validation of `EIBCALEN`.
- **Remediation hint**:
  - Replace the hardcoded limit with a runtime check (e.g., `IF EIBCALEN > 32767 THEN ...`).
  - Document the maximum supported commarea size in the program header.

## Confidence
`●` (Confirmed: The anchor proves the hardcoded limit.)

## Coverage
| Class | Findings |
|-------|----------|
| D1    | checked, none found |
| D2    | checked, none found |
| D3    | checked, none found |
| D4    | 1 (this candidate) |
| D5    | checked, none found |
| D6    | checked, none found |
| D7    | checked, none found |
| D8    | checked, none found |
| D9    | checked, none found |
| S1    | checked, none found |
| S2    | checked, none found |
| S3    | checked, none found |
## Coverage Table - authentication-and-session.p1

| Class | Findings |
|-------|----------|
| D1    | checked, none found |
| D2    | checked, none found |
| D3    | checked, none found |
| D4    | 1 ([app/cbl/COSGN00C.cbl:67]) |
| D5    | checked, none found |
| D6    | checked, none found |
| D7    | checked, none found |
| D8    | checked, none found |
| D9    | checked, none found |
| S1    | checked, none found |
| S2    | checked, none found |
| S3    | checked, none found |

---

## Unit: interest-calculation
### Packet: interest-calculation.p1
**Files:** `CBACT04C.cbl`, `CVTRA01Y.cpy`, `CVTRA02Y.cpy`, `DISCGRP.jcl`, `INTCALC.jcl`

---

## **D1 Unreachable / Dead Paths**
**Checked:** ✅
**Findings:** None found.
**Confidence:** `●`
**Rationale:** 
- All conditional branches (`IF`, `PERFORM`, `READ`) are reachable.
- No `WHEN`/`CASE` branches lack producers of matched values.
- No code follows unconditional jumps (`GOBACK`, `EXIT`).

---

## **D2 Non-Atomic Counters & IDs**
**Checked:** ✅
**Findings:** **1 (A-009)**
### **A-009 - Non-Atomic Counter in `CBACT04C.cbl` (READ/REWRITE Sequence)**
- **Severity:** HIGH
- **Location:** [app/cbl/CBACT04C.cbl:356-369]
- **What:** 
  The `1050-UPDATE-ACCOUNT` paragraph performs a `READ` on `ACCOUNT-FILE`, updates `ACCT-CURR-BAL` in memory (`ADD WS-TOTAL-INT TO ACCT-CURR-BAL`), and then issues a `REWRITE` without explicit locking or serialization.
- **Impact:** 
  Concurrent processes may overwrite each other’s updates, leading to lost interest calculations or corrupted account balances.
- **Remediation Hint:** 
  Use `EXCLUSIVE` file control (e.g., `OPEN I-O ... EXCLUSIVE`) or a transaction manager to serialize access.
- **Confidence:** `●`

---

## **D3 Stub Bodies**
**Checked:** ✅
**Findings:** **1 (A-010)**
### **A-010 - Stub Procedure in `CBACT04C.cbl`**
- **Severity:** MEDIUM
- **Location:** [app/cbl/CBACT04C.cbl:518-520]
- **What:** 
  The `1400-COMPUTE-FEES` paragraph contains only a comment (`* To be implemented`) and an `EXIT` statement. No logic is implemented.
- **Impact:** 
  Fees are not calculated, leading to potential revenue loss or incorrect account balances.
- **Remediation Hint:** 
  Implement fee calculation logic or remove the paragraph if fees are not applicable.
- **Confidence:** `●`

---

## **D4 Hardcoded Limits**
**Checked:** ✅
**Findings:** **1 (A-011)**
### **A-011 - Hardcoded Transaction ID Suffix Limit**
- **Severity:** LOW
- **Location:** [app/cbl/CBACT04C.cbl:173]
- **What:** 
  `WS-TRANID-SUFFIX` is defined as `PIC 9(06)` (max value: `999,999`). If the suffix exceeds this limit, it will truncate or cause an abend.
- **Impact:** 
  Duplicate or invalid transaction IDs if the suffix overflows.
- **Remediation Hint:** 
  Increase the `PIC` size or implement a modulo-based reset mechanism.
- **Confidence:** `●`

---

## **D5 Date & Century Handling**
**Checked:** ✅
**Findings:** **1 (A-012)**
### **A-012 - Century Window Risk in `CBACT04C.cbl`**
- **Severity:** MEDIUM
- **Location:** [app/cbl/CBACT04C.cbl:141-165]
- **What:** 
  The `DB2-FORMAT-TS` field uses a 4-digit year (`DB2-YYYY`), but `PARM-DATE` (passed as `YYYYMMDD`) is not validated for format or century correctness.
- **Impact:** 
  Potential misinterpretation of dates (e.g., `0000` as invalid) or incorrect timestamp generation.
- **Remediation Hint:** 
  Validate `PARM-DATE` format (e.g., `IF PARM-DATE(1:4) < '1900' OR > '2099' ...`) before use.
- **Confidence:** `●`

---

## **D6 Loop-Tail / Last-Record Loss**
**Checked:** ✅
**Findings:** **1 (A-013)**
### **A-013 - Last-Record Loss in `CBACT04C.cbl`**
- **Severity:** HIGH
- **Location:** [app/cbl/CBACT04C.cbl:188-222]
- **What:** 
  The loop processes `TCATBAL-FILE` records and updates accounts via `1050-UPDATE-ACCOUNT`. The final account’s update is only triggered by a change in `TRANCAT-ACCT-ID` or EOF. If the last account has no subsequent record, its update may be skipped.
- **Impact:** 
  The last account in the batch may not have its interest posted.
- **Remediation Hint:** 
  Explicitly call `1050-UPDATE-ACCOUNT` after the loop ends (e.g., after line 222).
- **Confidence:** `●`

---

## **D7 Silent Fallbacks**
**Checked:** ✅
**Findings:** **1 (A-014)**
### **A-014 - Silent Fallback in `CBACT04C.cbl`**
- **Severity:** MEDIUM
- **Location:** [app/cbl/CBACT04C.cbl:416-439]
- **What:** 
  When `DISCGRP-FILE` read fails (status `23`), the program silently defaults to `FD-DIS-ACCT-GROUP-ID = 'DEFAULT'` without logging or validation.
- **Impact:** 
  Incorrect interest rates may be applied if the default group is invalid.
- **Remediation Hint:** 
  Log the fallback (e.g., `DISPLAY 'DEFAULT GROUP USED FOR: ' TRANCAT-ACCT-ID`) and validate the default group’s existence.
- **Confidence:** `●`

---

## **D8 Dead or Contradictory Logic**
**Checked:** ✅
**Findings:** None found.
**Confidence:** `●`
**Rationale:** 
- No duplicate conditions with differing outcomes.
- No flags set but never read.
- No unreachable branches.

---

## **D9 Resource Leaks / Unclosed Handles**
**Checked:** ✅
**Findings:** None found.
**Confidence:** `●`
**Rationale:** 
- All files (`TCATBAL-FILE`, `ACCOUNT-FILE`, etc.) are explicitly closed in `9000-*` paragraphs.
- No cursors/queues are used.

---

## **S1 Plaintext Secrets**
**Checked:** ✅
**Findings:** None found.
**Confidence:** `●`
**Rationale:** 
- No passwords/keys in source, JCL, or copybooks.
- No credentials stored unencrypted.

---

## **S2 Authorization Gaps**
**Checked:** ✅
**Findings:** None found.
**Confidence:** `●`
**Rationale:** 
- Batch program; no role checks required.
- No client-side role checks or persisted vs. runtime role divergences.

---

## **S3 Injection & Unvalidated Input**
**Checked:** ✅
**Findings:** **1 (A-015)**
### **A-015 - Unvalidated Input in `CBACT04C.cbl`**
- **Severity:** HIGH
- **Location:** [app/cbl/CBACT04C.cbl:476-479]
- **What:** 
  The `TRAN-ID` is constructed via `STRING` concatenation of `PARM-DATE` and `WS-TRANID-SUFFIX` without validation. If `PARM-DATE` is malformed (e.g., `20229999`), it will corrupt the transaction ID.
- **Impact:** 
  Invalid or duplicate transaction IDs, leading to data integrity issues.
- **Remediation Hint:** 
  Validate `PARM-DATE` format (e.g., `IF PARM-DATE(1:4) IS NUMERIC AND PARM-DATE(5:2) BETWEEN '01' AND '12' ...`).
- **Confidence:** `●`

---

## **Coverage Table**
| Class | Findings |
|-------|----------|
| D1    | checked, none found |
| D2    | 1 ([A-009](#a-009---non-atomic-counter-in-cbact04cbl-readrewrite-sequence)) |
| D3    | 1 ([A-010](#a-010---stub-procedure-in-cbact04cbl)) |
| D4    | 1 ([A-011](#a-011---hardcoded-transaction-id-suffix-limit)) |
| D5    | 1 ([A-012](#a-012---century-window-risk-in-cbact04cbl)) |
| D6    | 1 ([A-013](#a-013---last-record-loss-in-cbact04cbl)) |
| D7    | 1 ([A-014](#a-014---silent-fallback-in-cbact04cbl)) |
| D8    | checked, none found |
| D9    | checked, none found |
| S1    | checked, none found |
| S2    | checked, none found |
| S3    | 1 ([A-015](#a-015---unvalidated-input-in-cbact04cbl)) |

## A-009 - Non-atomic READ/REWRITE sequence in CBTRN02C.cbl
- **Severity**: HIGH
- **Class**: D2 non-atomic counters & IDs
- **Location**: [app/cbl/CBTRN02C.cbl:527-530]
- **What**: The `2700-B-UPDATE-TCATBAL-REC` paragraph performs a `READ` followed by a `REWRITE` on `TCATBAL-FILE` without explicit locking or serialization. The `TRAN-CAT-BAL` field is updated in memory (`ADD DALYTRAN-AMT TO TRAN-CAT-BAL`) and then rewritten, creating a race condition under concurrent access.
- **Impact**: Concurrent processes may overwrite each other’s updates, leading to lost or corrupted transaction category balances.
- **Remediation hint**: Use `EXCLUSIVE` file control or a transaction manager to serialize access to `TCATBAL-FILE`.
- **Confidence**: ●

---

## A-010 - Hardcoded record length in JCL files
- **Severity**: MEDIUM
- **Class**: D4 hardcoded limits
- **Location**: [app/jcl/POSTTRAN.jcl:36]
- **What**: The `DALYREJS` dataset in `POSTTRAN.jcl` defines `DCB=(RECFM=F,LRECL=430,BLKSIZE=0)`, hardcoding the record length to **430 bytes**. This limit is arbitrary and not derived from the program logic.
- **Impact**: If the reject record size exceeds 430 bytes, the job will fail or truncate data.
- **Remediation hint**: Parameterize the `LRECL` value or derive it dynamically from the program’s record structure.
- **Confidence**: ●

---

## A-011 - Century window risk in CBTRN02C.cbl
- **Severity**: MEDIUM
- **Class**: D5 date & century handling
- **Location**: [app/cbl/CBTRN02C.cbl:160-174]
- **What**: The `DB2-FORMAT-TS` field uses a 4-digit year (`DB2-YYYY`), but the `DALYTRAN-ORIG-TS` field (26 bytes) is compared directly to `ACCT-EXPIRAION-DATE` (10 bytes, format `YYYY-MM-DD`) without validation. If `DALYTRAN-ORIG-TS` contains malformed or 2-digit year data, it could cause incorrect expiration checks.
- **Impact**: Potential misinterpretation of dates (e.g., "00" as 1900 vs. 2000) in transaction validation.
- **Remediation hint**: Validate the format of `DALYTRAN-ORIG-TS` and enforce 4-digit years before comparison.
- **Confidence**: ●

---

## A-012 - Last-record loss in CBTRN02C.cbl
- **Severity**: HIGH
- **Class**: D6 loop-tail / last-record loss
- **Location**: [app/cbl/CBTRN02C.cbl:202-219]
- **What**: The loop processes `DALYTRAN-FILE` records and updates `TCATBAL-FILE` and `ACCOUNT-FILE` via `2700-UPDATE-TCATBAL` and `2800-UPDATE-ACCOUNT-REC`. The final transaction’s updates are only triggered by EOF. If the last transaction fails validation, its reject record may not be written to `DALYREJS-FILE`.
- **Impact**: The last transaction in the batch may be silently dropped if validation fails.
- **Remediation hint**: Explicitly call `2500-WRITE-REJECT-REC` after the loop ends if `WS-VALIDATION-FAIL-REASON` is non-zero.
- **Confidence**: ●

---

## A-013 - Silent fallback in CBTRN02C.cbl
- **Severity**: MEDIUM
- **Class**: D7 silent fallbacks
- **Location**: [app/cbl/CBTRN02C.cbl:474-479]
- **What**: When `TCATBAL-FILE` read fails (status `23`), the program silently defaults to creating a new record (`MOVE 'Y' TO WS-CREATE-TRANCAT-REC`) without logging or validation.
- **Impact**: If the record should exist but is missing, the program creates a new one with potentially incorrect initial values.
- **Remediation hint**: Log the fallback and validate the key fields before creating a new record.
- **Confidence**: ●

---

## A-014 - Unvalidated input in CBTRN02C.cbl
- **Severity**: HIGH
- **Class**: S3 injection & unvalidated input
- **Location**: [app/cbl/CBTRN02C.cbl:437-438]
- **What**: The `TRAN-PROC-TS` field is populated with `DB2-FORMAT-TS`, which is derived from `COBOL-TS` (system timestamp). However, the `DALYTRAN-ORIG-TS` field (user-provided) is copied directly into `TRAN-ORIG-TS` without validation.
- **Impact**: Malformed or malicious timestamps in `DALYTRAN-ORIG-TS` could corrupt transaction records or cause processing errors.
- **Remediation hint**: Validate the format of `DALYTRAN-ORIG-TS` (e.g., `YYYY-MM-DD-HH.MM.SS.HH0000`) before copying.
- **Confidence**: ●

---

## Coverage Table - transaction-posting.p1

| Class | Findings |
|-------|----------|
| D1    | checked, none found |
| D2    | 1 (A-009) |
| D3    | checked, none found |
| D4    | 1 (A-010) |
| D5    | 1 (A-011) |
| D6    | 1 (A-012) |
| D7    | 1 (A-013) |
| D8    | checked, none found |
| D9    | checked, none found |
| S1    | checked, none found |
| S2    | checked, none found |
| S3    | 1 (A-014) |

---
