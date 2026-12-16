# D4 Hardcoded Limits - authentication-and-session.p1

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