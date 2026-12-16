# Analysis — transaction-posting

## CBTRN01C — Daily Transaction File Read & Validation (Stage 1)

### Role

Batch COBOL program that reads the daily transaction file sequentially, and for each record looks up the card cross-reference (XREF) to obtain the account ID, then reads the account record. ● [app/cbl/CBTRN01C.cbl:5]

This program performs **no posting** — it reads the daily transaction file, validates the card number against XREF and the account against the account master, and displays the transaction record. It does not write any output file with posted data. ● [app/cbl/CBTRN01C.cbl:155-197]

### Files used

| DD name | File | Organization | Access | Mode | Anchor |
|---|---|---|---|---|---|
| DALYTRAN | DALYTRAN-FILE | SEQUENTIAL | SEQUENTIAL | INPUT | [app/cbl/CBTRN01C.cbl:29-32] |
| CUSTFILE | CUSTOMER-FILE | INDEXED | RANDOM | INPUT | [app/cbl/CBTRN01C.cbl:34-38] |
| XREFFILE | XREF-FILE | INDEXED | RANDOM | INPUT | [app/cbl/CBTRN01C.cbl:40-44] |
| CARDFILE | CARD-FILE | INDEXED | RANDOM | INPUT | [app/cbl/CBTRN01C.cbl:46-50] |
| ACCTFILE | ACCOUNT-FILE | INDEXED | RANDOM | INPUT | [app/cbl/CBTRN01C.cbl:52-56] |
| TRANFILE | TRANSACT-FILE | INDEXED | RANDOM | INPUT | [app/cbl/CBTRN01C.cbl:58-62] |

Note: CUSTOMER-FILE, CARD-FILE, and TRANSACT-FILE are opened but never read or written — they are opened and closed without use. ● [app/cbl/CBTRN01C.cbl:155-197]

### Main algorithm (numbered steps)

1. **Open all six files** (DALYTRAN, CUSTFILE, XREFFILE, CARDFILE, ACCTFILE, TRANFILE). Each open checks file status; on failure, displays the IO status and ABENDs via `CEE3ABD` with code 999. ● [app/cbl/CBTRN01C.cbl:155-162]
2. **Read loop**: Until `END-OF-DAILY-TRANS-FILE = 'Y'`, read the next record from DALYTRAN-FILE into `DALYTRAN-RECORD`. ● [app/cbl/CBTRN01C.cbl:164-186]
   - EOF (file status `'10'`) sets `END-OF-DAILY-TRANS-FILE = 'Y'` and ends the loop. ● [app/cbl/CBTRN01C.cbl:207-208, 216-217]
   - Any other error ABENDs. ● [app/cbl/CBTRN01C.cbl:219-223]
3. **Display the record** (DISPLAY DALYTRAN-RECORD) for every successfully read transaction. ● [app/cbl/CBTRN01C.cbl:168]
4. **XREF lookup**: Move `DALYTRAN-CARD-NUM` to `XREF-CARD-NUM`, then read XREF-FILE by key `FD-XREF-CARD-NUM`. ● [app/cbl/CBTRN01C.cbl:170-172]
   - On INVALID KEY: set `WS-XREF-READ-STATUS = 4`, display "INVALID CARD NUMBER FOR XREF". ● [app/cbl/CBTRN01C.cbl:231-233]
   - On success: display card number, account ID, customer ID. ● [app/cbl/CBTRN01C.cbl:234-238]
5. **Account lookup** (only if XREF succeeded): Move `XREF-ACCT-ID` to `ACCT-ID`, read ACCOUNT-FILE by key `FD-ACCT-ID`. ● [app/cbl/CBTRN01C.cbl:174-176]
   - On INVALID KEY: set `WS-ACCT-READ-STATUS = 4`, display "ACCOUNT ... NOT FOUND". ● [app/cbl/CBTRN01C.cbl:246-247]
   - On success: display "SUCCESSFUL READ OF ACCOUNT FILE". ● [app/cbl/CBTRN01C.cbl:249]
   - If account not found, display "ACCOUNT ... NOT FOUND" again from the main loop. ● [app/cbl/CBTRN01C.cbl:177-179]
   - If XREF failed, display "CARD NUMBER ... COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-..." ● [app/cbl/CBTRN01C.cbl:181-184]
6. **Close all six files** and GOBACK. ● [app/cbl/CBTRN01C.cbl:188-197]

### Error and edge handling

- File open errors: DISPLAY + `Z-DISPLAY-IO-STATUS` + `Z-ABEND-PROGRAM` (calls `CEE3ABD` with ABCODE=999). ● [app/cbl/CBTRN01C.cbl:262-267, 469-473]
- File read errors (non-EOF): DISPLAY + ABEND. ● [app/cbl/CBTRN01C.cbl:219-223]
- File close errors: DISPLAY + ABEND. Note the close error message in `9000-DALYTRAN-CLOSE` says "ERROR CLOSING CUSTOMER FILE" (copy-paste bug — it checks `DALYTRAN-STATUS` but displays `CUSTFILE-STATUS`). ● [app/cbl/CBTRN01C.cbl:362-376]
- No transaction data is written, no account balances updated, no transaction master records created.

### Anomaly candidates

- ▲ anomaly-candidate: `9000-DALYTRAN-CLOSE` checks `DALYTRAN-STATUS` but on error moves `CUSTFILE-STATUS` to `IO-STATUS` and displays "ERROR CLOSING CUSTOMER FILE" — wrong file status variable used in the error branch. ● [app/cbl/CBTRN01C.cbl:362-376]

#### Close paragraph audit — CBTRN01C (9000–9500)

All six close paragraphs in CBTRN01C follow the same template: CLOSE the file, check its file status for `'00'`, and on error DISPLAY + MOVE file-status TO IO-STATUS + ABEND. The table below records which file status variable each paragraph checks vs. which it moves to `IO-STATUS` in the error branch:

| Paragraph | File closed | Status checked | Status moved to IO-STATUS on error | Bug? | Anchor |
|---|---|---|---|---|---|
| `9000-DALYTRAN-CLOSE` | DALYTRAN-FILE | `DALYTRAN-STATUS` | `CUSTFILE-STATUS` | **Yes** — wrong status moved (already noted above) | [app/cbl/CBTRN01C.cbl:361-377] |
| `9100-CUSTFILE-CLOSE` | CUSTOMER-FILE | `CUSTFILE-STATUS` | `CUSTFILE-STATUS` | No — consistent | [app/cbl/CBTRN01C.cbl:379-395] |
| `9200-XREFFILE-CLOSE` | XREF-FILE | `XREFFILE-STATUS` | `XREFFILE-STATUS` | No — consistent | [app/cbl/CBTRN01C.cbl:397-413] |
| `9300-CARDFILE-CLOSE` | CARD-FILE | `CARDFILE-STATUS` | `CARDFILE-STATUS` | No — consistent | [app/cbl/CBTRN01C.cbl:415-431] |
| `9400-ACCTFILE-CLOSE` | ACCOUNT-FILE | `ACCTFILE-STATUS` | `ACCTFILE-STATUS` | No — consistent | [app/cbl/CBTRN01C.cbl:433-449] |
| `9500-TRANFILE-CLOSE` | TRANSACT-FILE | `TRANFILE-STATUS` | `TRANFILE-STATUS` | No — consistent | [app/cbl/CBTRN01C.cbl:451-467] |

Of the six close paragraphs in CBTRN01C, only `9000-DALYTRAN-CLOSE` has the copy-paste bug (moves `CUSTFILE-STATUS` instead of `DALYTRAN-STATUS` to `IO-STATUS` on error, and displays "ERROR CLOSING CUSTOMER FILE"). The other five are internally consistent — the status variable checked matches the status variable moved to `IO-STATUS`. ● [app/cbl/CBTRN01C.cbl:361-467]
- ▲ anomaly-candidate: CBTRN01C opens CUSTOMER-FILE, CARD-FILE, and TRANSACT-FILE but never reads or writes any of them — all three are opened INPUT and closed without use. ● [app/cbl/CBTRN01C.cbl:155-162, 188-193]
- ▲ anomaly-candidate: CBTRN01C opens TRANSACT-FILE in INPUT mode (line 345) even though its stated purpose is "Post the records from daily transaction file" — the program never writes to it. ● [app/cbl/CBTRN01C.cbl:58-62, 343-359]
- ▲ anomaly-candidate: `FD-CUST-DATA` is defined twice with different PICs in CBTRN01C — X(334) in `FD-TRAN-RECORD` at [app/cbl/CBTRN01C.cbl:69] and X(491) in `FD-CUSTFILE-REC` at [app/cbl/CBTRN01C.cbl:74]. Similarly, `FD-ACCT-DATA` is defined twice — X(289) in `FD-ACCTFILE-REC` at [app/cbl/CBTRN01C.cbl:89] and X(334) in `FD-TRANFILE-REC` at [app/cbl/CBTRN01C.cbl:94]. These are field name collisions across FD record structures: the same name is declared at the same level with incompatible lengths. While COBOL keeps each `01` record in separate storage, unqualified references to these names in the PROCEDURE DIVISION are ambiguous — the compiler resolves them by scope, but a reader cannot tell which physical record a reference binds to without checking the context. ● [app/cbl/CBTRN01C.cbl:69, 74, 89, 94]

---

## CBTRN02C — Daily Transaction Validation & Posting (Stage 2)

### Role

Batch COBOL program that reads the daily transaction file sequentially, validates each transaction (card number lookup, account lookup, credit limit check, expiration date check), posts valid transactions by updating the transaction category balance file, account record, and transaction master file, and writes rejected transactions to a reject file. ● [app/cbl/CBTRN02C.cbl:5]

### Files used

| DD name | File | Organization | Access | Mode | Anchor |
|---|---|---|---|---|---|
| DALYTRAN | DALYTRAN-FILE | SEQUENTIAL | SEQUENTIAL | INPUT | [app/cbl/CBTRN02C.cbl:29-32] |
| TRANFILE | TRANSACT-FILE | INDEXED | RANDOM | OUTPUT | [app/cbl/CBTRN02C.cbl:34-38] |
| XREFFILE | XREF-FILE | INDEXED | RANDOM | INPUT | [app/cbl/CBTRN02C.cbl:40-44] |
| DALYREJS | DALYREJS-FILE | SEQUENTIAL | SEQUENTIAL | OUTPUT | [app/cbl/CBTRN02C.cbl:46-49] |
| ACCTFILE | ACCOUNT-FILE | INDEXED | RANDOM | I-O | [app/cbl/CBTRN02C.cbl:51-55] |
| TCATBALF | TCATBAL-FILE | INDEXED | RANDOM | I-O | [app/cbl/CBTRN02C.cbl:57-61] |

### Main algorithm (numbered steps)

1. **Open all six files** (DALYTRAN, TRANFILE, XREFFILE, DALYREJS, ACCTFILE, TCATBALF). ● [app/cbl/CBTRN02C.cbl:194-200]
   - ACCOUNT-FILE and TCATBAL-FILE are opened in I-O mode (for READ + REWRITE). ● [app/cbl/CBTRN02C.cbl:311, 329]
   - TRANFILE is opened OUTPUT (for WRITE). ● [app/cbl/CBTRN02C.cbl:256]
2. **Read loop**: Until `END-OF-FILE = 'Y'`, read the next record from DALYTRAN-FILE into `DALYTRAN-RECORD`. ● [app/cbl/CBTRN02C.cbl:202-219]
   - Increment `WS-TRANSACTION-COUNT` for each record read. ● [app/cbl/CBTRN02C.cbl:206]
   - Initialize `WS-VALIDATION-FAIL-REASON = 0` and clear `WS-VALIDATION-FAIL-REASON-DESC`. ● [app/cbl/CBTRN02C.cbl:208-209]
3. **Validate** (`1500-VALIDATE-TRAN`): ● [app/cbl/CBTRN02C.cbl:210, 370-378]
   - **3a. XREF lookup** (`1500-A-LOOKUP-XREF`): Move `DALYTRAN-CARD-NUM` to `FD-XREF-CARD-NUM`, read XREF-FILE. On INVALID KEY: set fail reason `100` / "INVALID CARD NUMBER FOUND". ● [app/cbl/CBTRN02C.cbl:380-392]
   - **3b. Account lookup** (`1500-B-LOOKUP-ACCT`, only if XREF succeeded): Move `XREF-ACCT-ID` to `FD-ACCT-ID`, read ACCOUNT-FILE. ● [app/cbl/CBTRN02C.cbl:393-422]
     - On INVALID KEY: set fail reason `101` / "ACCOUNT RECORD NOT FOUND". ● [app/cbl/CBTRN02C.cbl:396-399]
     - **Credit limit check**: Compute `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`. If `ACCT-CREDIT-LIMIT >= WS-TEMP-BAL`, pass; else set fail reason `102` / "OVERLIMIT TRANSACTION". ● [app/cbl/CBTRN02C.cbl:403-413]
     - **Expiration check**: If `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS(1:10)`, pass; else set fail reason `103` / "TRANSACTION RECEIVED AFTER ACCT EXPIRATION". ● [app/cbl/CBTRN02C.cbl:414-420]
4. **Branch on validation result**: ● [app/cbl/CBTRN02C.cbl:211-216]
   - If `WS-VALIDATION-FAIL-REASON = 0`: perform `2000-POST-TRANSACTION`.
   - Else: increment `WS-REJECT-COUNT`, perform `2500-WRITE-REJECT-REC`.
5. **Post transaction** (`2000-POST-TRANSACTION`): ● [app/cbl/CBTRN02C.cbl:424-444]
   - Move all fields from `DALYTRAN-RECORD` to `TRAN-RECORD` (ID, TYPE-CD, CAT-CD, SOURCE, DESC, AMT, MERCHANT-ID, MERCHANT-NAME, MERCHANT-CITY, MERCHANT-ZIP, CARD-NUM, ORIG-TS). ● [app/cbl/CBTRN02C.cbl:425-436]
   - Generate processing timestamp via `Z-GET-DB2-FORMAT-TIMESTAMP` (uses `FUNCTION CURRENT-DATE`, reformats to DB2 timestamp `YYYY-MM-DD-HH.MM.SS.mmmm0000`). ● [app/cbl/CBTRN02C.cbl:437-438, 692-705]
   - **5a. Update TCATBAL** (`2700-UPDATE-TCATBAL`): Build key from `XREF-ACCT-ID`, `DALYTRAN-TYPE-CD`, `DALYTRAN-CAT-CD`. READ TCATBAL-FILE. ● [app/cbl/CBTRN02C.cbl:467-501]
     - If record not found (INVALID KEY): create new record (`2700-A-CREATE-TCATBAL-REC`): INITIALIZE, set key fields, `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, WRITE. ● [app/cbl/CBTRN02C.cbl:503-524]
     - If record found: update (`2700-B-UPDATE-TCATBAL-REC`): `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, REWRITE. ● [app/cbl/CBTRN02C.cbl:526-542]
   - **5b. Update account record** (`2800-UPDATE-ACCOUNT-REC`): ● [app/cbl/CBTRN02C.cbl:545-561]
     - `ADD DALYTRAN-AMT TO ACCT-CURR-BAL` (always). ● [app/cbl/CBTRN02C.cbl:547]
     - If `DALYTRAN-AMT >= 0`: `ADD DALYTRAN-AMT TO ACCT-CURR-CYC-CREDIT`. ● [app/cbl/CBTRN02C.cbl:548-549]
     - Else: `ADD DALYTRAN-AMT TO ACCT-CURR-CYC-DEBIT`. ● [app/cbl/CBTRN02C.cbl:550-551]
     - REWRITE the account record. On INVALID KEY: set fail reason `109` / "ACCOUNT RECORD NOT FOUND". ● [app/cbl/CBTRN02C.cbl:554-559]
   - **5c. Write transaction master** (`2900-WRITE-TRANSACTION-FILE`): WRITE `FD-TRANFILE-REC FROM TRAN-RECORD`. ● [app/cbl/CBTRN02C.cbl:562-579]
6. **Write reject record** (`2500-WRITE-REJECT-REC`): Move `DALYTRAN-RECORD` to `REJECT-TRAN-DATA`, move validation trailer (reason code + description) to `VALIDATION-TRAILER`, WRITE to DALYREJS-FILE. ● [app/cbl/CBTRN02C.cbl:446-465]
7. **Close all files**, display transaction/reject counts. ● [app/cbl/CBTRN02C.cbl:221-234]
   - If `WS-REJECT-COUNT > 0`: set `RETURN-CODE = 4`. ● [app/cbl/CBTRN02C.cbl:229-231]

### Validation rules (summary)

| Code | Condition | Description | Anchor |
|---|---|---|---|
| 100 | Card number not in XREF | INVALID CARD NUMBER FOUND | [app/cbl/CBTRN02C.cbl:385-387] |
| 101 | Account not in account master | ACCOUNT RECORD NOT FOUND | [app/cbl/CBTRN02C.cbl:397-399] |
| 102 | Credit limit exceeded | OVERLIMIT TRANSACTION | [app/cbl/CBTRN02C.cbl:410-412] |
| 103 | Transaction after account expiration | TRANSACTION RECEIVED AFTER ACCT EXPIRATION | [app/cbl/CBTRN02C.cbl:417-419] |
| 109 | Account REWRITE failed (INVALID KEY on REWRITE) | ACCOUNT RECORD NOT FOUND | [app/cbl/CBTRN02C.cbl:556-558] |

### Posting algorithm — worked example

Given a daily transaction with:
- `DALYTRAN-AMT = 100.00` (credit)
- `DALYTRAN-TYPE-CD = '01'`, `DALYTRAN-CAT-CD = 0001`
- `XREF-ACCT-ID = 12345678901`

And an account record with:
- `ACCT-CURR-BAL = 500.00`
- `ACCT-CURR-CYC-CREDIT = 200.00`, `ACCT-CURR-CYC-DEBIT = 50.00`
- `ACCT-CREDIT-LIMIT = 1000.00`

Credit limit check: `WS-TEMP-BAL = 200.00 - 50.00 + 100.00 = 250.00`. Since `1000.00 >= 250.00`, the transaction passes. ● [app/cbl/CBTRN02C.cbl:403-407]

After posting:
- `TRAN-CAT-BAL` for key `(12345678901, 01, 0001)` is incremented by 100.00. ● [app/cbl/CBTRN02C.cbl:508, 527]
- `ACCT-CURR-BAL = 500.00 + 100.00 = 600.00`. ● [app/cbl/CBTRN02C.cbl:547]
- `ACCT-CURR-CYC-CREDIT = 200.00 + 100.00 = 300.00` (since `DALYTRAN-AMT >= 0`). ● [app/cbl/CBTRN02C.cbl:548-549]
- A new `TRAN-RECORD` is written to the transaction master with `TRAN-PROC-TS` set to the current DB2-format timestamp. ● [app/cbl/CBTRN02C.cbl:437-438, 564]

### Error and edge handling

- File open/read/write/close errors: DISPLAY + `9910-DISPLAY-IO-STATUS` + `9999-ABEND-PROGRAM` (calls `CEE3ABD` with ABCODE=999). ● [app/cbl/CBTRN02C.cbl:707-711]
- TCATBAL read with file status `'23'` (record not found but no INVALID KEY) is treated as success (`TCATBALF-STATUS = '00' OR '23'`). ● [app/cbl/CBTRN02C.cbl:481]
- Account REWRITE INVALID KEY sets fail reason 109 but does NOT ABEND — the program continues processing. ● [app/cbl/CBTRN02C.cbl:554-559]
- Non-zero reject count sets `RETURN-CODE = 4` ● [app/cbl/CBTRN02C.cbl:229-231]. No JCL in this unit conditions on this return code — POSTTRAN.jcl has a single step (STEP15) with no COND parameter ◐ [app/jcl/POSTTRAN.jcl:23]; it may be checked by a downstream job outside this unit.
- `1500-VALIDATE-TRAN` contains the comment `* ADD MORE VALIDATIONS HERE` at line 377, indicating validation is intentionally extensible. ● [app/cbl/CBTRN02C.cbl:377]

### Anomaly candidates

- ▲ anomaly-candidate: The credit limit check at [app/cbl/CBTRN02C.cbl:403-407] compares `ACCT-CREDIT-LIMIT >= WS-TEMP-BAL` where `WS-TEMP-BAL` is the projected current-cycle net balance — but it does not check `ACCT-CURR-BAL` against the credit limit. A transaction could push the total account balance over the credit limit as long as the current-cycle net stays within the limit.
- ▲ anomaly-candidate: `2800-UPDATE-ACCOUNT-REC` sets `WS-VALIDATION-FAIL-REASON = 109` on REWRITE INVALID KEY [app/cbl/CBTRN02C.cbl:556-558], but at that point the transaction has already passed validation and the TCATBAL record has already been updated (2700 runs before 2800). A failed account REWRITE leaves the TCATBAL updated but the account record not updated — a partial post with no rollback. ● [app/cbl/CBTRN02C.cbl:440-442]
- ▲ anomaly-candidate: The `DALYTRAN-ORIG-TS` field is 26 bytes, and the expiration check compares only the first 10 bytes (`DALYTRAN-ORIG-TS(1:10)`) against `ACCT-EXPIRAION-DATE` (10 bytes). The comparison semantics depend on the date format being character-sortable (YYYY-MM-DD). ● [app/cbl/CBTRN02C.cbl:414]
- ▲ anomaly-candidate: The `Z-GET-DB2-FORMAT-TIMESTAMP` routine at [app/cbl/CBTRN02C.cbl:692-705] has a REDEFINES structure with field name `DB2-STREEP-1/2/3` (likely a typo for "STRIP" or "SEP" — preserved verbatim per confidence.md). ● [app/cbl/CBTRN02C.cbl:161-163]
- ▲ anomaly-candidate: `9300-DALYREJS-CLOSE` at [app/cbl/CBTRN02C.cbl:649] moves `XREFFILE-STATUS` (not `DALYREJS-STATUS`) to `IO-STATUS` in the error branch — wrong file status variable, same class of copy-paste bug as in CBTRN01C's `9000-DALYTRAN-CLOSE`.

#### Close paragraph audit — CBTRN02C (9000–9500)

All six close paragraphs in CBTRN02C follow the same template: CLOSE the file, check its file status for `'00'`, and on error DISPLAY + MOVE file-status TO IO-STATUS + ABEND. The table below records which file status variable each paragraph checks vs. which it moves to `IO-STATUS` in the error branch:

| Paragraph | File closed | Status checked | Status moved to IO-STATUS on error | Bug? | Anchor |
|---|---|---|---|---|---|
| `9000-DALYTRAN-CLOSE` | DALYTRAN-FILE | `DALYTRAN-STATUS` | `DALYTRAN-STATUS` | No — consistent | [app/cbl/CBTRN02C.cbl:582-598] |
| `9100-TRANFILE-CLOSE` | TRANSACT-FILE | `TRANFILE-STATUS` | `TRANFILE-STATUS` | No — consistent | [app/cbl/CBTRN02C.cbl:600-616] |
| `9200-XREFFILE-CLOSE` | XREF-FILE | `XREFFILE-STATUS` | `XREFFILE-STATUS` | No — consistent | [app/cbl/CBTRN02C.cbl:619-635] |
| `9300-DALYREJS-CLOSE` | DALYREJS-FILE | `DALYREJS-STATUS` | `XREFFILE-STATUS` | **Yes** — wrong status moved (already noted above) | [app/cbl/CBTRN02C.cbl:637-653] |
| `9400-ACCTFILE-CLOSE` | ACCOUNT-FILE | `ACCTFILE-STATUS` | `ACCTFILE-STATUS` | No — consistent | [app/cbl/CBTRN02C.cbl:655-671] |
| `9500-TCATBALF-CLOSE` | TCATBAL-FILE | `TCATBALF-STATUS` | `TCATBALF-STATUS` | No — consistent | [app/cbl/CBTRN02C.cbl:674-690] |

Of the six close paragraphs in CBTRN02C, only `9300-DALYREJS-CLOSE` has the copy-paste bug (moves `XREFFILE-STATUS` instead of `DALYREJS-STATUS` to `IO-STATUS` on error). The other five are internally consistent — the status variable checked matches the status variable moved to `IO-STATUS`. ● [app/cbl/CBTRN02C.cbl:582-690]
- ▲ anomaly-candidate: The `1500-VALIDATE-TRAN` paragraph has a missing `EXIT` before the nested paragraphs `1500-A-LOOKUP-XREF` and `1500-B-LOOKUP-ACCT` — flow could fall through if called elsewhere, though in practice the `PERFORM` structure prevents it. ● [app/cbl/CBTRN02C.cbl:370-378]
