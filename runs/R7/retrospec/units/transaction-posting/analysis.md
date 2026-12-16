# Analysis — transaction-posting

## CBTRN01C — Daily transaction validation driver (read-only pass)

**Role:** Batch COBOL program that reads the daily transaction feed
sequentially, looks up the card cross-reference and account master for each
record, and DISPLAYs the results. It performs no writes to any file — it is a
read-only verification/validation pass over the feed. ●
[app/cbl/CBTRN01C.cbl:5][app/cbl/CBTRN01C.cbl:155-197]

### Files opened

All six files are opened `INPUT` (read-only): `DALYTRAN-FILE`,
`CUSTOMER-FILE`, `XREF-FILE`, `CARD-FILE`, `ACCOUNT-FILE`, `TRANSACT-FILE`.
● [app/cbl/CBTRN01C.cbl:254, 273, 291, 309, 327, 345]

### Main algorithm (numbered steps)

1. **Open all six files** (paras `0000`–`0500`). On any open failure,
   display IO-STATUS and abend via `Z-ABEND-PROGRAM`. ●
   [app/cbl/CBTRN01C.cbl:157-162, 252-359]

2. **Read-loop** (`PERFORM UNTIL END-OF-DAILY-TRANS-FILE = 'Y'`):
   - Read next record from `DALYTRAN-FILE` into `DALYTRAN-RECORD` via
     `1000-DALYTRAN-GET-NEXT`. ● [app/cbl/CBTRN01C.cbl:166, 202-225]
   - If not EOF, DISPLAY the entire `DALYTRAN-RECORD`. ●
     [app/cbl/CBTRN01C.cbl:168]
   - Move `DALYTRAN-CARD-NUM` to `XREF-CARD-NUM` and call
     `2000-LOOKUP-XREF` which reads `XREF-FILE` by key
     `FD-XREF-CARD-NUM`. ● [app/cbl/CBTRN01C.cbl:171, 228-239]
   - If xref found (`WS-XREF-READ-STATUS = 0`): move `XREF-ACCT-ID` to
     `ACCT-ID` and call `3000-READ-ACCOUNT` which reads `ACCOUNT-FILE` by
     key `FD-ACCT-ID`. ● [app/cbl/CBTRN01C.cbl:173-176, 241-250]
   - If account not found, DISPLAY `'ACCOUNT ... NOT FOUND'`. ●
     [app/cbl/CBTRN01C.cbl:177-179]
   - If xref not found, DISPLAY `'CARD NUMBER ... COULD NOT BE VERIFIED.
     SKIPPING TRANSACTION ID-...'`. ● [app/cbl/CBTRN01C.cbl:180-184]

3. **Close all six files** (paras `9000`–`9500`). ●
   [app/cbl/CBTRN01C.cbl:188-193, 361-467]

### Error and edge handling

- **File-status mapping:** `'00'` → AOK (0), `'10'` → EOF (16), other →
  error (12) → abend. ● [app/cbl/CBTRN01C.cbl:204-224]
- **Abend routine** (`Z-ABEND-PROGRAM`): calls `CEE3ABD` with `ABCODE=999`,
  `TIMING=0`. ● [app/cbl/CBTRN01C.cbl:469-473]
- **IO-STATUS display** (`Z-DISPLAY-IO-STATUS`): formats a 4-digit file
  status, handling both numeric and non-numeric (class `9`) statuses. ●
  [app/cbl/CBTRN01C.cbl:476-489]
- **CUSTOMER-FILE and CARD-FILE** are opened but never read by the main
  loop — no `READ` statement references them. ●
  [app/cbl/CBTRN01C.cbl:273, 309] ◐ (the open is the only use)

### External calls

- `CEE3ABD` — abend routine [app/cbl/CBTRN01C.cbl:473]
- No `FUNCTION CURRENT-DATE` or timestamp computation in this program. ◐

### Anomaly candidates noticed in passing

- `▲ anomaly-candidate: CUSTOMER-FILE and CARD-FILE are opened INPUT but
  never read — dead opens that serve no purpose in this program.
  [app/cbl/CBTRN01C.cbl:273, 309]`
- `▲ anomaly-candidate: TRANSACT-FILE is opened INPUT but never read or
  written — the program opens the transaction master for reading but the
  main loop never references it. [app/cbl/CBTRN01C.cbl:345]`
- `▲ anomaly-candidate: 9000-DALYTRAN-CLOSE displays 'ERROR CLOSING CUSTOMER
  FILE' but checks DALYTRAN-STATUS — copy-paste error in the error message.
  [app/cbl/CBTRN01C.cbl:372]`

---

## CBTRN02C — Daily transaction validation and posting (write pass)

**Role:** Batch COBOL program that reads the daily transaction feed
sequentially, validates each transaction, posts valid ones to the
transaction master and per-category balance ledger, updates the account
master with new balances, and writes rejected transactions to a rejects
file. ● [app/cbl/CBTRN02C.cbl:5][app/cbl/CBTRN02C.cbl:194-234]

### Files opened

| File | Open mode | Para |
|---|---|---|
| `DALYTRAN-FILE` | INPUT | `0000` ● [app/cbl/CBTRN02C.cbl:238] |
| `TRANSACT-FILE` | OUTPUT | `0100` ● [app/cbl/CBTRN02C.cbl:256] |
| `XREF-FILE` | INPUT | `0200` ● [app/cbl/CBTRN02C.cbl:275] |
| `DALYREJS-FILE` | OUTPUT | `0300` ● [app/cbl/CBTRN02C.cbl:293] |
| `ACCOUNT-FILE` | I-O | `0400` ● [app/cbl/CBTRN02C.cbl:311] |
| `TCATBAL-FILE` | I-O | `0500` ● [app/cbl/CBTRN02C.cbl:329] |

### Main algorithm (numbered steps)

1. **Open all six files** (paras `0000`–`0500`). On any open failure,
   display IO-STATUS and abend via `9999-ABEND-PROGRAM`. ●
   [app/cbl/CBTRN02C.cbl:195-200, 236-343]

2. **Read-loop** (`PERFORM UNTIL END-OF-FILE = 'Y'`):
   - Read next record from `DALYTRAN-FILE` into `DALYTRAN-RECORD` via
     `1000-DALYTRAN-GET-NEXT`. ● [app/cbl/CBTRN02C.cbl:202-204,
     345-369]
   - If not EOF: increment `WS-TRANSACTION-COUNT`, reset
     `WS-VALIDATION-FAIL-REASON` to 0 and
     `WS-VALIDATION-FAIL-REASON-DESC` to spaces. ●
     [app/cbl/CBTRN02C.cbl:206-209]
   - Call `1500-VALIDATE-TRAN`. ● [app/cbl/CBTRN02C.cbl:210]
   - If `WS-VALIDATION-FAIL-REASON = 0`: call `2000-POST-TRANSACTION`.
     ● [app/cbl/CBTRN02C.cbl:211-212]
   - Else: increment `WS-REJECT-COUNT`, call `2500-WRITE-REJECT-REC`. ●
     [app/cbl/CBTRN02C.cbl:213-216]

3. **Close all six files** (paras `9000`–`9500`). ●
   [app/cbl/CBTRN02C.cbl:221-226, 582-690]

4. **Final report:** DISPLAY `WS-TRANSACTION-COUNT` and
   `WS-REJECT-COUNT`. If `WS-REJECT-COUNT > 0`, set `RETURN-CODE` to 4
   (non-zero return code). ● [app/cbl/CBTRN02C.cbl:227-231]

### Validation logic — `1500-VALIDATE-TRAN` [app/cbl/CBTRN02C.cbl:370-378]

Validation is a two-step cascade; each step can set a failure reason code.
The comment `* ADD MORE VALIDATIONS HERE` [app/cbl/CBTRN02C.cbl:377]
indicates the validation suite is intentionally extensible.

#### Step A: `1500-A-LOOKUP-XREF` [app/cbl/CBTRN02C.cbl:380-392]

- Move `DALYTRAN-CARD-NUM` to `FD-XREF-CARD-NUM`, READ `XREF-FILE` into
  `CARD-XREF-RECORD`. ● [app/cbl/CBTRN02C.cbl:382-383]
- **INVALID KEY** → `WS-VALIDATION-FAIL-REASON = 100`, desc
  `'INVALID CARD NUMBER FOUND'`. ● [app/cbl/CBTRN02C.cbl:385-387]

#### Step B: `1500-B-LOOKUP-ACCT` [app/cbl/CBTRN02C.cbl:393-422]

Only reached if Step A passed (`WS-VALIDATION-FAIL-REASON = 0`). ●
[app/cbl/CBTRN02C.cbl:372-373]

- Move `XREF-ACCT-ID` to `FD-ACCT-ID`, READ `ACCOUNT-FILE` into
  `ACCOUNT-RECORD`. ● [app/cbl/CBTRN02C.cbl:394-395]
- **INVALID KEY** → `WS-VALIDATION-FAIL-REASON = 101`, desc
  `'ACCOUNT RECORD NOT FOUND'`. ● [app/cbl/CBTRN02C.cbl:396-399]
- **Overlimit check** (NOT INVALID KEY):
  ```
  COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT
                      - ACCT-CURR-CYC-DEBIT
                      + DALYTRAN-AMT
  IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL
    CONTINUE   (pass)
  ELSE
    WS-VALIDATION-FAIL-REASON = 102
    WS-VALIDATION-FAIL-REASON-DESC = 'OVERLIMIT TRANSACTION'
  ```
  ● [app/cbl/CBTRN02C.cbl:403-413]

  **Worked example:** Suppose `ACCT-CURR-CYC-CREDIT = 500.00`,
  `ACCT-CURR-CYC-DEBIT = 200.00`, `DALYTRAN-AMT = 400.00`,
  `ACCT-CREDIT-LIMIT = 1000.00`. Then
  `WS-TEMP-BAL = 500 - 200 + 400 = 700`. Since `1000 >= 700`, the
  transaction passes. If `DALYTRAN-AMT = 800.00` instead,
  `WS-TEMP-BAL = 500 - 200 + 800 = 1100`, and `1000 < 1100`, so reason
  102 is set. ● [app/cbl/CBTRN02C.cbl:403-413]

- **Expiration check:**
  ```
  IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)
    CONTINUE   (pass)
  ELSE
    WS-VALIDATION-FAIL-REASON = 103
    WS-VALIDATION-FAIL-REASON-DESC = 'TRANSACTION RECEIVED AFTER ACCT EXPIRATION'
  ```
  ● [app/cbl/CBTRN02C.cbl:414-420]

  This compares the first 10 characters of `DALYTRAN-ORIG-TS` (a
  `PIC X(26)` field — the date portion `YYYY-MM-DD`) against
  `ACCT-EXPIRAION-DATE` (`PIC X(10)`). ◐ The comparison is an
  alphanumeric (string) comparison, which works for `YYYY-MM-DD` format
  because lexicographic order matches chronological order. ●
  [app/cbl/CBTRN02C.cbl:414]

  **Worked example:** If `ACCT-EXPIRAION-DATE = '2025-12-31'` and
  `DALYTRAN-ORIG-TS = '2025-06-15...'`, then `'2025-12-31' >= '2025-06-15'`
  is true, so the transaction passes. If `DALYTRAN-ORIG-TS =
  '2026-01-05...'`, then `'2025-12-31' >= '2026-01-05'` is false, so
  reason 103 is set. ● [app/cbl/CBTRN02C.cbl:414-420]

  ▲ anomaly-candidate: Note the typo `EXPIRAION` (not `EXPIRATION`) in
  `ACCT-EXPIRAION-DATE` — preserved verbatim from
  [app/cpy/CVACT01Y.cpy:11]. This is a data-definition name typo, not a
  logic bug, but it propagates across the codebase.

  ▲ anomaly-candidate: If both the overlimit check (102) and expiration
  check (103) fail, the expiration check OVERWRITES reason 102 with 103
  — only the LAST failure reason survives. The `IF/ELSE` for 102 and the
  `IF/ELSE` for 103 are sequential, not nested; there is no
  short-circuit. [app/cbl/CBTRN02C.cbl:407-420]

### Posting logic — `2000-POST-TRANSACTION` [app/cbl/CBTRN02C.cbl:424-444]

1. **Map DALYTRAN fields to TRAN-RECORD** (field-by-field MOVE): ●
   [app/cbl/CBTRN02C.cbl:425-436]
   ```
   DALYTRAN-ID            → TRAN-ID
   DALYTRAN-TYPE-CD       → TRAN-TYPE-CD
   DALYTRAN-CAT-CD        → TRAN-CAT-CD
   DALYTRAN-SOURCE        → TRAN-SOURCE
   DALYTRAN-DESC          → TRAN-DESC
   DALYTRAN-AMT           → TRAN-AMT
   DALYTRAN-MERCHANT-ID   → TRAN-MERCHANT-ID
   DALYTRAN-MERCHANT-NAME → TRAN-MERCHANT-NAME
   DALYTRAN-MERCHANT-CITY → TRAN-MERCHANT-CITY
   DALYTRAN-MERCHANT-ZIP  → TRAN-MERCHANT-ZIP
   DALYTRAN-CARD-NUM      → TRAN-CARD-NUM
   DALYTRAN-ORIG-TS       → TRAN-ORIG-TS
   ```

2. **Compute processing timestamp** via `Z-GET-DB2-FORMAT-TIMESTAMP`: ●
   [app/cbl/CBTRN02C.cbl:437-438, 692-705]
   - `FUNCTION CURRENT-DATE` → `COBOL-TS` (21-char: YYYYMMDDHHMMSSmmm +
     rest). ● [app/cbl/CBTRN02C.cbl:693]
   - Reassemble into `DB2-FORMAT-TS` (26-char) with literal separators:
     `YYYY-MM-DD-HH.MM.SS.mmmm0000`. ●
     [app/cbl/CBTRN02C.cbl:694-704]
   - The format is `DB2-YYYY`-`DB2-MM`-`DB2-DD`-`DB2-HH`.`DB2-MIN`.`DB2-SS`.`DB2-MIL``DB2-REST`
     where `DB2-REST = '0000'`. ● [app/cbl/CBTRN02C.cbl:701, 159-174]
   - `DB2-FORMAT-TS` is moved to `TRAN-PROC-TS`. ●
     [app/cbl/CBTRN02C.cbl:438]

   ▲ anomaly-candidate: `DB2-STREEP-1/2/3` is a misspelling of "STRIPE"
   or "SEP" — the field name is `DB2-STREEP` (not `DB2-STRIP` or
   `DB2-SEP`). Preserved verbatim. [app/cbl/CBTRN02C.cbl:162-166]

3. **Update per-category balance** (`2700-UPDATE-TCATBAL`): ●
   [app/cbl/CBTRN02C.cbl:440, 467-501]
   - Build key: `FD-TRANCAT-ACCT-ID = XREF-ACCT-ID`,
     `FD-TRANCAT-TYPE-CD = DALYTRAN-TYPE-CD`,
     `FD-TRANCAT-CD = DALYTRAN-CAT-CD`. ●
     [app/cbl/CBTRN02C.cbl:469-471]
   - READ `TCATBAL-FILE` into `TRAN-CAT-BAL-RECORD`. ●
     [app/cbl/CBTRN02C.cbl:474]
   - If INVALID KEY → set `WS-CREATE-TRANCAT-REC = 'Y'` (record doesn't
     exist, create it). ● [app/cbl/CBTRN02C.cbl:475-478]
   - File status `'00' OR '23'` → AOK. ● [app/cbl/CBTRN02C.cbl:481]
     (Status `'23'` = record not found / duplicate key, treated as
     acceptable here since the INVALID KEY path handles it.) ◐
   - If `WS-CREATE-TRANCAT-REC = 'Y'` → `2700-A-CREATE-TCATBAL-REC`:
     INITIALIZE `TRAN-CAT-BAL-RECORD`, set key fields,
     `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, WRITE. ●
     [app/cbl/CBTRN02C.cbl:503-524]
   - Else → `2700-B-UPDATE-TCATBAL-REC`:
     `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, REWRITE. ●
     [app/cbl/CBTRN02C.cbl:526-542]

   **Worked example:** Account `12345678901`, type `01`, cat `0001`,
   `DALYTRAN-AMT = 150.00`. If no existing `TRAN-CAT-BAL-RECORD`:
   `INITIALIZE` → `TRAN-CAT-BAL = 0`, then `ADD 150.00` → `TRAN-CAT-BAL
   = 150.00`, WRITE new record. If existing `TRAN-CAT-BAL = 500.00`:
   `ADD 150.00` → `TRAN-CAT-BAL = 650.00`, REWRITE. ●
   [app/cbl/CBTRN02C.cbl:504-528]

4. **Update account record** (`2800-UPDATE-ACCOUNT-REC`): ●
   [app/cbl/CBTRN02C.cbl:441, 545-560]
   ```
   ADD DALYTRAN-AMT TO ACCT-CURR-BAL
   IF DALYTRAN-AMT >= 0
     ADD DALYTRAN-AMT TO ACCT-CURR-CYC-CREDIT
   ELSE
     ADD DALYTRAN-AMT TO ACCT-CURR-CYC-DEBIT
   REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD
   ```
   ● [app/cbl/CBTRN02C.cbl:547-554]

   **Worked example:** `ACCT-CURR-BAL = 1000.00`,
   `ACCT-CURR-CYC-CREDIT = 300.00`, `ACCT-CURR-CYC-DEBIT = 100.00`,
   `DALYTRAN-AMT = 50.00`. Since `50.00 >= 0`:
   `ACCT-CURR-BAL = 1050.00`, `ACCT-CURR-CYC-CREDIT = 350.00`,
   `ACCT-CURR-CYC-DEBIT` unchanged. If `DALYTRAN-AMT = -50.00`:
   `ACCT-CURR-BAL = 950.00`, `ACCT-CURR-CYC-DEBIT = 50.00`,
   `ACCT-CURR-CYC-CREDIT` unchanged. ●
   [app/cbl/CBTRN02C.cbl:547-552]

   ▲ anomaly-candidate: The REWRITE has an `INVALID KEY` branch that sets
   `WS-VALIDATION-FAIL-REASON = 109`, but this code is INSIDE
   `2000-POST-TRANSACTION` which is only called when validation already
   passed — the reject path (`2500-WRITE-REJECT-REC`) is NOT invoked
   here. Reason 109 is set but the reject file is not written for it;
   the transaction may already be partially posted (TCATBAL already
   updated). [app/cbl/CBTRN02C.cbl:554-559]

5. **Write to transaction master** (`2900-WRITE-TRANSACTION-FILE`): ●
   [app/cbl/CBTRN02C.cbl:442, 562-579]
   ```
   WRITE FD-TRANFILE-REC FROM TRAN-RECORD
   ```
   ● [app/cbl/CBTRN02C.cbl:564]

### Reject logic — `2500-WRITE-REJECT-REC` [app/cbl/CBTRN02C.cbl:446-465]

- `MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA` (original 350-char feed
  record). ● [app/cbl/CBTRN02C.cbl:447]
- `MOVE WS-VALIDATION-TRAILER TO VALIDATION-TRAILER` (the 80-char
  trailer: `WS-VALIDATION-FAIL-REASON` PIC 9(04) +
  `WS-VALIDATION-FAIL-REASON-DESC` PIC X(76)). ●
  [app/cbl/CBTRN02C.cbl:448, 180-182]
- `WRITE FD-REJS-RECORD FROM REJECT-RECORD` (430 bytes = 350 + 80). ●
  [app/cbl/CBTRN02C.cbl:451, 82-84]

### Error and edge handling

- **File-status mapping** (same as CBTRN01C): `'00'` → AOK, `'10'` → EOF,
  other → error → abend. ● [app/cbl/CBTRN02C.cbl:347-368]
- **Abend routine** (`9999-ABEND-PROGRAM`): calls `CEE3ABD` with
  `ABCODE=999`, `TIMING=0`. ● [app/cbl/CBTRN02C.cbl:707-711]
- **IO-STATUS display** (`9910-DISPLAY-IO-STATUS`): identical logic to
  `Z-DISPLAY-IO-STATUS` in CBTRN01C. ● [app/cbl/CBTRN02C.cbl:714-727]
- **Return code:** `RETURN-CODE` set to 4 if any rejects occurred. ●
  [app/cbl/CBTRN02C.cbl:229-231]

### External calls

- `CEE3ABD` — abend routine [app/cbl/CBTRN02C.cbl:711]
- `FUNCTION CURRENT-DATE` — intrinsic for `TRAN-PROC-TS` ●
  [app/cbl/CBTRN02C.cbl:693]

---

## JCL: POSTTRAN — the posting job [app/jcl/POSTTRAN.jcl]

**Role:** JCL that executes `PGM=CBTRN02C` (STEP15) with the required DD
card bindings. ● [app/jcl/POSTTRAN.jcl:23]

### DD bindings

| DD name | DSN | Role |
|---|---|---|
| `STEPLIB` | `AWS.M2.CARDDEMO.LOADLIB` | load library ● [app/jcl/POSTTRAN.jcl:24-25] |
| `TRANFILE` | `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` | transaction master (OUTPUT) ● [app/jcl/POSTTRAN.jcl:28-29] |
| `DALYTRAN` | `AWS.M2.CARDDEMO.DALYTRAN.PS` | daily transaction feed (INPUT) ● [app/jcl/POSTTRAN.jcl:30-31] |
| `XREFFILE` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | card cross-reference (INPUT) ● [app/jcl/POSTTRAN.jcl:32-33] |
| `DALYREJS` | `AWS.M2.CARDDEMO.DALYREJS(+1)` | rejects output (NEW, GDG +1), LRECL=430 ● [app/jcl/POSTTRAN.jcl:34-38] |
| `ACCTFILE` | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | account master (I-O) ● [app/jcl/POSTTRAN.jcl:39-40] |
| `TCATBALF` | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | per-category balance (I-O) ● [app/jcl/POSTTRAN.jcl:41-42] |

Note: POSTTRAN runs `CBTRN02C` only, not `CBTRN01C`. CBTRN01C has no JCL
in this unit that invokes it. ◐ [app/jcl/POSTTRAN.jcl:23]

---

## JCL: DALYREJS — GDG base for rejects [app/jcl/DALYREJS.jcl]

**Role:** Defines the GDG base `AWS.M2.CARDDEMO.DALYREJS` with
`LIMIT(5)` and `SCRATCH`. ● [app/jcl/DALYREJS.jcl:24-28]

---

## JCL: TRANFILE — Transaction master VSAM definition and load
[app/jcl/TRANFILE.jcl]

**Role:** Multi-step IDCAMS job that: (1) closes CICS files, (2) deletes
existing VSAM clusters, (3) defines the base KSDS cluster, (4) REPROs
seed data from a flat file, (5) defines an alternate index on
`TRAN-PROC-TS`, (6) defines a path, (7) builds the AIX, (8) reopens CICS
files. ● [app/jcl/TRANFILE.jcl:22-122]

### Key definitions

- Base cluster `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`: `KEYS(16 0)`,
  `RECORDSIZE(350 350)`, `INDEXED`. ● [app/jcl/TRANFILE.jcl:49-62]
  The 16-byte key corresponds to `TRAN-ID` (PIC X(16)) in
  `TRAN-RECORD`. ● [app/cpy/CVTRA05Y.cpy:5]
- Seed data: `REPRO` from `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` into the new
  KSDS. ● [app/jcl/TRANFILE.jcl:69-74]
- Alternate index `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX`:
  `KEYS(26 304)`, `NONUNIQUEKEY`, `UPGRADE`, `RELATE` to base cluster.
  ● [app/jcl/TRANFILE.jcl:82-91]
  The 26-byte key corresponds to `TRAN-PROC-TS` (PIC X(26)) in
  `TRAN-RECORD`. ● [app/cpy/CVTRA05Y.cpy:17]
- AIX path `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH`. ●
  [app/jcl/TRANFILE.jcl:99-101]

---

## JCL: TRANIDX — Alternate index rebuild [app/jcl/TRANIDX.jcl]

**Role:** Re-defines the alternate index, path, and builds the AIX on the
transaction master — a subset of TRANFILE's steps, for index maintenance
without recreating the base cluster. ● [app/jcl/TRANIDX.jcl:22-54]

Same AIX definition as TRANFILE: `KEYS(26 304)`, `NONUNIQUEKEY`,
`UPGRADE`. ● [app/jcl/TRANIDX.jcl:25-34]

---

## JCL: COMBTRAN — Combine backup and system transactions
[app/jcl/COMBTRAN.jcl]

**Role:** Two-step job: (1) SORT merges the backup transaction feed and
system-generated transaction feed by `TRAN-ID` into a combined GDG
generation; (2) IDCAMS REPRO loads the combined file into the transaction
master VSAM. ● [app/jcl/COMBTRAN.jcl:22-49]

### STEP05R — SORT

- `SORTIN`: two DDs concatenated — `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)`
  and `AWS.M2.CARDDEMO.SYSTRAN(0)`. ● [app/jcl/COMBTRAN.jcl:23-26]
- Sort field: `TRAN-ID,1,16,CH` (16-byte character key, ascending). ●
  [app/jcl/COMBTRAN.jcl:28, 30]
- `SORTOUT`: `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` (new GDG
  generation). ● [app/jcl/COMBTRAN.jcl:33-37]

### STEP10 — IDCAMS REPRO

- `TRANSACT` DD: `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` (the sort
  output). ● [app/jcl/COMBTRAN.jcl:43-44]
- `TRANVSAM` DD: `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (the transaction
  master). ● [app/jcl/COMBTRAN.jcl:45-46]
- `REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` — loads combined data into
  the master. ● [app/jcl/COMBTRAN.jcl:48]

▲ anomaly-candidate: COMBTRAN's REPRO loads the combined file INTO the
transaction master KSDS, which would OVERWRITE or duplicate records if
the master already has entries with the same `TRAN-ID` keys. The job has
no DELETE of the existing master before REPRO. Whether this is a
refresh-from-feed or an additive load is not clear from the JCL alone.
[app/jcl/COMBTRAN.jcl:41-49]
