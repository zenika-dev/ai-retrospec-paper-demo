# transaction-posting — analysis

Recovery of daily transaction validation and posting logic (batch + online).

> STATUS: excavation complete (single packet; both critical .cbl read end-to-end, all 9 packet files covered).

## CBTRN01C — "Post the records from daily transaction file" (BATCH COBOL)

Source: [app/cbl/CBTRN01C.cbl:22-494], read fully (494 lines).

### Role
Header claims function "Post the records from daily transaction file" [app/cbl/CBTRN01C.cbl:5]. In practice the program reads the daily transaction file, resolves each record's card number to an account via the XREF file, and reads the account record — but it **opens every file it touches in INPUT mode and never writes or rewrites any record** (all six `OPEN INPUT` at [app/cbl/CBTRN01C.cbl:254], [app/cbl/CBTRN01C.cbl:273], [app/cbl/CBTRN01C.cbl:291], [app/cbl/CBTRN01C.cbl:309], [app/cbl/CBTRN01C.cbl:327], [app/cbl/CBTRN01C.cbl:345]). It performs **no posting, no validation, no amount arithmetic, no reject handling** — its per-record work is: read daily trans → xref lookup (card→acct) → account read. ▲ anomaly-candidate: header "Function" misstates the program; it is a read-only card/account verification pass (or dead/prototype code). [app/cbl/CBTRN01C.cbl:5]

### Algorithm (MAIN-PARA, [app/cbl/CBTRN01C.cbl:155-197])
1. `DISPLAY 'START OF EXECUTION OF PROGRAM CBTRN01C'` [app/cbl/CBTRN01C.cbl:156].
2. Open six files in order `0000-DALYTRAN-OPEN`, `0100-CUSTFILE-OPEN`, `0200-XREFFILE-OPEN`, `0300-CARDFILE-OPEN`, `0400-ACCTFILE-OPEN`, `0500-TRANFILE-OPEN` [app/cbl/CBTRN01C.cbl:157-162]. Each open paragraph follows one pattern: `MOVE 8 TO APPL-RESULT` → `OPEN INPUT <file>` → file status `'00'` ⇒ `APPL-RESULT=0`, else `APPL-RESULT=12` → on non-AOK `DISPLAY 'ERROR OPENING …'`, `MOVE <file>-STATUS TO IO-STATUS`, `PERFORM Z-DISPLAY-IO-STATUS`, `PERFORM Z-ABEND-PROGRAM` (`CALL 'CEE3ABD'` with `ABCODE=999`, `TIMING=0`) [app/cbl/CBTRN01C.cbl:252-268], [app/cbl/CBTRN01C.cbl:469-473].
3. Main loop `PERFORM UNTIL END-OF-DAILY-TRANS-FILE = 'Y'` [app/cbl/CBTRN01C.cbl:164-186]:
   - `1000-DALYTRAN-GET-NEXT`: `READ DALYTRAN-FILE INTO DALYTRAN-RECORD`; status `'00'` ⇒ `APPL-RESULT=0`; `'10'` ⇒ `APPL-RESULT=16` (level-88 `APPL-EOF`); any other status ⇒ `APPL-RESULT=12` [app/cbl/CBTRN01C.cbl:202-225]. On EOF set `END-OF-DAILY-TRANS-FILE='Y'`; on other error abend [app/cbl/CBTRN01C.cbl:213-224]. (`APPL-RESULT PIC S9(9) COMP`, `88 APPL-AOK VALUE 0`, `88 APPL-EOF VALUE 16` [app/cbl/CBTRN01C.cbl:142-144].)
   - If still processing: `DISPLAY DALYTRAN-RECORD` (dump of whole 350-byte record) [app/cbl/CBTRN01C.cbl:168].
   - `MOVE 0 TO WS-XREF-READ-STATUS`; `MOVE DALYTRAN-CARD-NUM TO XREF-CARD-NUM`; `PERFORM 2000-LOOKUP-XREF` [app/cbl/CBTRN01C.cbl:170-172].
   - If `WS-XREF-READ-STATUS = 0` (found): `MOVE XREF-ACCT-ID TO ACCT-ID`; `PERFORM 3000-READ-ACCOUNT`; if `WS-ACCT-READ-STATUS NOT = 0` display `'ACCOUNT ' ACCT-ID ' NOT FOUND'` [app/cbl/CBTRN01C.cbl:173-179].
   - If xref not found (status ≠ 0): display `'CARD NUMBER … COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID- …'` and **continue to the next record** — no counter, no reject record [app/cbl/CBTRN01C.cbl:180-184].
4. Close all six files (`9000…9500`) [app/cbl/CBTRN01C.cbl:188-193], `DISPLAY 'END OF EXECUTION OF PROGRAM CBTRN01C'`, `GOBACK` [app/cbl/CBTRN01C.cbl:195-197].

### `2000-LOOKUP-XREF` [app/cbl/CBTRN01C.cbl:227-239]
`MOVE XREF-CARD-NUM TO FD-XREF-CARD-NUM`; `READ XREF-FILE RECORD INTO CARD-XREF-RECORD KEY IS FD-XREF-CARD-NUM`:
- `INVALID KEY` → display `'INVALID CARD NUMBER FOR XREF'`, `MOVE 4 TO WS-XREF-READ-STATUS` [app/cbl/CBTRN01C.cbl:231-233].
- `NOT INVALID KEY` → display `'SUCCESSFUL READ OF XREF'` with `XREF-CARD-NUM`, `XREF-ACCT-ID`, `XREF-CUST-ID` [app/cbl/CBTRN01C.cbl:234-238]. Note status is NOT reset to 0 on the NOT-INVALID-KEY path (it was moved to 0 before the PERFORM [app/cbl/CBTRN01C.cbl:170]), so on success status 0 means "found".

### `3000-READ-ACCOUNT` [app/cbl/CBTRN01C.cbl:241-250]
`MOVE ACCT-ID TO FD-ACCT-ID`; `READ ACCOUNT-FILE RECORD INTO ACCOUNT-RECORD KEY IS FD-ACCT-ID`:
- `INVALID KEY` → display `'INVALID ACCOUNT NUMBER FOUND'`, `MOVE 4 TO WS-ACCT-READ-STATUS` [app/cbl/CBTRN01C.cbl:245-247].
- `NOT INVALID KEY` → display `'SUCCESSFUL READ OF ACCOUNT FILE'` [app/cbl/CBTRN01C.cbl:248-249].
The account record read here is never used further (no balance or limit check).

### Files the FD section declares (record shapes at the physical level used by this program)
- `FD DALYTRAN-FILE` → `01 FD-TRAN-RECORD`: `FD-TRAN-ID PIC X(16)` + `FD-CUST-DATA PIC X(334)` (350 bytes, key `FD-TRAN-ID`) [app/cbl/CBTRN01C.cbl:66-69].
- `FD CUSTOMER-FILE` → `FD-CUSTFILE-REC`: `FD-CUST-ID PIC 9(09)` + `FD-CUST-DATA PIC X(491)` [app/cbl/CBTRN01C.cbl:71-74].
- `FD XREF-FILE` → `FD-XREFFILE-REC`: `FD-XREF-CARD-NUM PIC X(16)` + `FD-XREF-DATA PIC X(34)` [app/cbl/CBTRN01C.cbl:76-79].
- `FD CARD-FILE` → `FD-CARDFILE-REC`: `FD-CARD-NUM PIC X(16)` + `FD-CARD-DATA PIC X(134)` [app/cbl/CBTRN01C.cbl:81-84].
- `FD ACCOUNT-FILE` → `FD-ACCTFILE-REC`: `FD-ACCT-ID PIC 9(11)` + `FD-ACCT-DATA PIC X(289)` [app/cbl/CBTRN01C.cbl:86-89].
- `FD TRANSACT-FILE` → `FD-TRANFILE-REC`: `FD-TRANS-ID PIC X(16)` + `FD-ACCT-DATA PIC X(334)` [app/cbl/CBTRN01C.cbl:91-94].
Logical fields (`DALYTRAN-CARD-NUM`, `XREF-ACCT-ID`, `XREF-CUST-ID`, `ACCT-ID`…) come from COPYs not in this unit's packet (`CVTRA06Y`, `CVCUS01Y`, `CVACT03Y`, `CVACT02Y`, `CVACT01Y`, `CVTRA05Y` at [app/cbl/CBTRN01C.cbl:99], [app/cbl/CBTRN01C.cbl:104], [app/cbl/CBTRN01C.cbl:109], [app/cbl/CBTRN01C.cbl:114], [app/cbl/CBTRN01C.cbl:119], [app/cbl/CBTRN01C.cbl:124]).

### Error handling / exit codes
- `Z-ABEND-PROGRAM`: `MOVE 0 TO TIMING`, `MOVE 999 TO ABCODE`, `CALL 'CEE3ABD' USING ABCODE, TIMING` [app/cbl/CBTRN01C.cbl:469-473].
- `Z-DISPLAY-IO-STATUS`: two display formats — non-numeric or `IO-STAT1='9'` prefix branch, else `'0000'` + status [app/cbl/CBTRN01C.cbl:476-489].
- No RETURN-CODE ever set (unlike CBTRN02C).

### Observations
- CUSTOMER-FILE and CARD-FILE are opened and closed but **never read** in any paragraph [app/cbl/CBTRN01C.cbl:273-322], [app/cbl/CBTRN01C.cbl:380-431].
- TRANSACT-FILE (the transaction master) is opened INPUT and closed; never read or written [app/cbl/CBTRN01C.cbl:343-359].
- No amount, balance, sign, date, or fee logic exists anywhere in the program.
- Close-paragraph bug pattern: on CLOSE failure the DISPLAY message often names the wrong file (e.g. `9000-DALYTRAN-CLOSE` displays `'ERROR CLOSING CUSTOMER FILE'`) [app/cbl/CBTRN01C.cbl:371-375].

## CBTRN02C — "Post the records from daily transaction file" (BATCH COBOL) — the real posting program

Source: [app/cbl/CBTRN02C.cbl:22-731], read fully (731 lines).

### Role
Reads the daily transaction file record by record, validates each transaction (xref + account-lookup + credit-limit + expiry), and posts: updates the TCATBAL (transaction-category balance) file, updates the account-record balances, writes the posted transaction to the transaction-master file; rejected records go to the DALYREJS (daily rejects) file. [app/cbl/CBTRN02C.cbl:2-5], [app/cbl/CBTRN02C.cbl:194-234]

### Files and open modes (which is read, which is written)
FD section [app/cbl/CBTRN02C.cbl:66-97]:
- `DALYTRAN-FILE` (SEQUENTIAL, `FD-TRAN-RECORD` = `FD-TRAN-ID PIC X(16)` + `FD-CUST-DATA PIC X(334)`)
- `TRANSACT-FILE` (INDEXED, `FD-TRANFILE-REC` = `FD-TRANS-ID PIC X(16)` + `FD-ACCT-DATA PIC X(334)`)
- `XREF-FILE` (INDEXED, `FD-XREFFILE-REC` = `FD-XREF-CARD-NUM PIC X(16)` + `FD-XREF-DATA PIC X(34)`)
- `DALYREJS-FILE` (SEQUENTIAL, `FD-REJS-RECORD` = `FD-REJECT-RECORD PIC X(350)` + `FD-VALIDATION-TRAILER PIC X(80)`)
- `ACCOUNT-FILE` (INDEXED, `FD-ACCTFILE-REC` = `FD-ACCT-ID PIC 9(11)` + `FD-ACCT-DATA PIC X(289)`)
- `TCATBAL-FILE` (INDEXED, `FD-TRAN-CAT-BAL-RECORD` = `FD-TRAN-CAT-KEY`(`FD-TRANCAT-ACCT-ID PIC 9(11)` + `FD-TRANCAT-TYPE-CD PIC X(02)` + `FD-TRANCAT-CD PIC 9(04)`) + `FD-FD-TRAN-CAT-DATA PIC X(33)`)

Open mode per file [app/cbl/CBTRN02C.cbl:236-343]:
- `0000-DALYTRAN-OPEN`: `OPEN INPUT`
- `0100-TRANFILE-OPEN`: `OPEN OUTPUT` (the transaction master — opened for writing)
- `0200-XREFFILE-OPEN`: `OPEN INPUT`
- `0300-DALYREJS-OPEN`: `OPEN OUTPUT`
- `0400-ACCTFILE-OPEN`: `OPEN I-O` (read-then-rewrite)
- `0500-TCATBALF-OPEN`: `OPEN I-O`

### Main algorithm (PROCEDURE DIVISION top) [app/cbl/CBTRN02C.cbl:193-234]
1. Display start, open the 6 files [app/cbl/CBTRN02C.cbl:194-200].
2. `PERFORM UNTIL END-OF-FILE = 'Y'` [app/cbl/CBTRN02C.cbl:202-219]:
   - `1000-DALYTRAN-GET-NEXT`; EOF ⇒ `END-OF-FILE='Y'` (status `'10'` ⇒ `APPL-RESULT=16`=`APPL-EOF`) [app/cbl/CBTRN02C.cbl:345-369].
   - On a real record: `ADD 1 TO WS-TRANSACTION-COUNT` [app/cbl/CBTRN02C.cbl:206].
   - Reset validation: `MOVE 0 TO WS-VALIDATION-FAIL-REASON`, `MOVE SPACES TO WS-VALIDATION-FAIL-REASON-DESC` [app/cbl/CBTRN02C.cbl:208-209].
   - `PERFORM 1500-VALIDATE-TRAN` [app/cbl/CBTRN02C.cbl:210].
   - If `WS-VALIDATION-FAIL-REASON = 0` → `PERFORM 2000-POST-TRANSACTION` [app/cbl/CBTRN02C.cbl:211-212].
   - Else → `ADD 1 TO WS-REJECT-COUNT`, `PERFORM 2500-WRITE-REJECT-REC` [app/cbl/CBTRN02C.cbl:213-215].
3. Close all 6 files [app/cbl/CBTRN02C.cbl:221-226].
4. `DISPLAY 'TRANSACTIONS PROCESSED :' WS-TRANSACTION-COUNT`, `DISPLAY 'TRANSACTIONS REJECTED  :' WS-REJECT-COUNT` [app/cbl/CBTRN02C.cbl:227-228].
5. **Exit code**: `IF WS-REJECT-COUNT > 0 → MOVE 4 TO RETURN-CODE` [app/cbl/CBTRN02C.cbl:229-231] (batch returns 4 when any reject occurred).
6. Display end, `GOBACK` [app/cbl/CBTRN02C.cbl:232-234].

### VALIDATION — 1500-VALIDATE-TRAN [app/cbl/CBTRN02C.cbl:370-378]
1. `PERFORM 1500-A-LOOKUP-XREF` [app/cbl/CBTRN02C.cbl:371].
2. If `WS-VALIDATION-FAIL-REASON = 0` → `PERFORM 1500-B-LOOKUP-ACCT`; else skip [app/cbl/CBTRN02C.cbl:372-376].
3. Comment `* ADD MORE VALIDATIONS HERE` marks an extension point [app/cbl/CBTRN02C.cbl:377].

#### 1500-A-LOOKUP-XREF [app/cbl/CBTRN02C.cbl:380-392]
- `MOVE DALYTRAN-CARD-NUM TO FD-XREF-CARD-NUM` [app/cbl/CBTRN02C.cbl:382].
- `READ XREF-FILE INTO CARD-XREF-RECORD` [app/cbl/CBTRN02C.cbl:383]:
  - `INVALID KEY` → `MOVE 100 TO WS-VALIDATION-FAIL-REASON`, `MOVE 'INVALID CARD NUMBER FOUND' TO WS-VALIDATION-FAIL-REASON-DESC` [app/cbl/CBTRN02C.cbl:384-387].
  - `NOT INVALID KEY` → `CONTINUE` (no reason code set) [app/cbl/CBTRN02C.cbl:388-390].

#### 1500-B-LOOKUP-ACCT [app/cbl/CBTRN02C.cbl:393-422]
- `MOVE XREF-ACCT-ID TO FD-ACCT-ID` [app/cbl/CBTRN02C.cbl:394].
- `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` [app/cbl/CBTRN02C.cbl:395]:
  - `INVALID KEY` → `MOVE 101 TO WS-VALIDATION-FAIL-REASON`, `MOVE 'ACCOUNT RECORD NOT FOUND' TO WS-VALIDATION-FAIL-REASON-DESC` [app/cbl/CBTRN02C.cbl:396-399].
  - `NOT INVALID KEY` → two checks [app/cbl/CBTRN02C.cbl:400-420]:
    - **Credit-limit / balance check (amount arithmetic)** [app/cbl/CBTRN02C.cbl:403-413]:
      ```
      COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT
      ```
      then `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL → CONTINUE` else `MOVE 102 TO WS-VALIDATION-FAIL-REASON` / `'OVERLIMIT TRANSACTION'`.
      - `WS-TEMP-BAL` is `PIC S9(09)V99` (signed, 2 decimals) [app/cbl/CBTRN02C.cbl:187].
      - Logic: if the running balance after adding this transaction's amount (`current-cycle credit − current-cycle debit + this amount`) is within the credit limit, pass; otherwise reject as OVERLIMIT (reason 102). ▲ note: for a negative (debit) `DALYTRAN-AMT` the expression decreases the balance, so a debit can never breach the credit-limit test in this formula — the credit limit bounds net credit outflow only. [app/cbl/CBTRN02C.cbl:403-413]
    - **Expiry check** [app/cbl/CBTRN02C.cbl:414-420]:
      `IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10) → CONTINUE` else `MOVE 103 TO WS-VALIDATION-FAIL-REASON` / `'TRANSACTION RECEIVED AFTER ACCT EXPIRATION'`.
      - `ACCT-EXPIRAION-DATE` (note the source's misspelling) is compared as a string against the first 10 digits (YYYY-MM-DD) of the transaction's `DALYTRAN-ORIG-TS` (DB2-format timestamp) [app/cbl/CBTRN02C.cbl:414].

**Validation fail-reason codes (this program's reject codes):**
| code | desc (verbatim) | anchor |
|---|---|---|
| `100` | `INVALID CARD NUMBER FOUND` | [app/cbl/CBTRN02C.cbl:385-387] |
| `101` | `ACCOUNT RECORD NOT FOUND` | [app/cbl/CBTRN02C.cbl:397-399] |
| `102` | `OVERLIMIT TRANSACTION` | [app/cbl/CBTRN02C.cbl:410-412] |
| `103` | `TRANSACTION RECEIVED AFTER ACCT EXPIRATION` | [app/cbl/CBTRN02C.cbl:417-419] |
| `109` | `ACCOUNT RECORD NOT FOUND` (set in 2800-UPDATE-ACCOUNT-REC INVALID KEY) | [app/cbl/CBTRN02C.cbl:556-558] |

### POSTING — 2000-POST-TRANSACTION [app/cbl/CBTRN02C.cbl:424-444]
1. Field-by-field MOVE from the daily-trans record into the posted transaction record — `DALYTRAN-ID→TRAN-ID`, `DALYTRAN-TYPE-CD→TRAN-TYPE-CD`, `DALYTRAN-CAT-CD→TRAN-CAT-CD`, `DALYTRAN-SOURCE→TRAN-SOURCE`, `DALYTRAN-DESC→TRAN-DESC`, `DALYTRAN-AMT→TRAN-AMT`, `DALYTRAN-MERCHANT-ID→TRAN-MERCHANT-ID`, `DALYTRAN-MERCHANT-NAME→TRAN-MERCHANT-NAME`, `DALYTRAN-MERCHANT-CITY→TRAN-MERCHANT-CITY`, `DALYTRAN-MERCHANT-ZIP→TRAN-MERCHANT-ZIP`, `DALYTRAN-CARD-NUM→TRAN-CARD-NUM`, `DALYTRAN-ORIG-TS→TRAN-ORIG-TS` [app/cbl/CBTRN02C.cbl:425-436].
2. `PERFORM Z-GET-DB2-FORMAT-TIMESTAMP`; `MOVE DB2-FORMAT-TS TO TRAN-PROC-TS` [app/cbl/CBTRN02C.cbl:437-438].
3. `PERFORM 2700-UPDATE-TCATBAL` [app/cbl/CBTRN02C.cbl:440].
4. `PERFORM 2800-UPDATE-ACCOUNT-REC` [app/cbl/CBTRN02C.cbl:441].
5. `PERFORM 2900-WRITE-TRANSACTION-FILE` [app/cbl/CBTRN02C.cbl:442].
(The order is TCATBAL → ACCOUNT → TRANSACTION master.)

#### 2700-UPDATE-TCATBAL [app/cbl/CBTRN02C.cbl:467-501]
- Build the key: `XREF-ACCT-ID→FD-TRANCAT-ACCT-ID`, `DALYTRAN-TYPE-CD→FD-TRANCAT-TYPE-CD`, `DALYTRAN-CAT-CD→FD-TRANCAT-CD` [app/cbl/CBTRN02C.cbl:469-471].
- `MOVE 'N' TO WS-CREATE-TRANCAT-REC`; `READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD`: `INVALID KEY` → display "not found ... Creating." and `MOVE 'Y' TO WS-CREATE-TRANCAT-REC` [app/cbl/CBTRN02C.cbl:473-479].
- Treat `'00'` OR `'23'` status as AOK (i.e. not-found/acceptable) [app/cbl/CBTRN02C.cbl:481-493].
- If CREATE=Y → `2700-A-CREATE-TCATBAL-REC` else → `2700-B-UPDATE-TCATBAL-REC` [app/cbl/CBTRN02C.cbl:495-499].

**2700-A-CREATE-TCATBAL-REC [app/cbl/CBTRN02C.cbl:503-524]:**
- `INITIALIZE TRAN-CAT-BAL-RECORD` [app/cbl/CBTRN02C.cbl:504].
- `MOVE XREF-ACCT-ID TO TRANCAT-ACCT-ID`, `MOVE DALYTRAN-TYPE-CD TO TRANCAT-TYPE-CD`, `MOVE DALYTRAN-CAT-CD TO TRANCAT-CD` [app/cbl/CBTRN02C.cbl:505-507].
- **`ADD DALYTRAN-AMT TO TRAN-CAT-BAL`** [app/cbl/CBTRN02C.cbl:508] (after INITIALIZE, `TRAN-CAT-BAL` was zeroed, so the category balance starts at this transaction's amount; ○ the exact PIC of `TRAN-CAT-BAL` is not visible in this unit's 9 packet files, since the layout lives in `CVTRA01Y` which is outside this unit — see questions.md).
- `WRITE FD-TRAN-CAT-BAL-RECORD FROM TRAN-CAT-BAL-RECORD` [app/cbl/CBTRN02C.cbl:510]; status `'00'` ⇒ AOK else abend [app/cbl/CBTRN02C.cbl:512-524].

**2700-B-UPDATE-TCATBAL-REC [app/cbl/CBTRN02C.cbl:526-542]:**
- **`ADD DALYTRAN-AMT TO TRAN-CAT-BAL`** [app/cbl/CBTRN02C.cbl:527].
- `REWRITE FD-TRAN-CAT-BAL-RECORD FROM TRAN-CAT-BAL-RECORD` [app/cbl/CBTRN02C.cbl:528]; `'00'` ⇒ AOK else abend [app/cbl/CBTRN02C.cbl:530-542].

#### 2800-UPDATE-ACCOUNT-REC [app/cbl/CBTRN02C.cbl:545-560]
- **`ADD DALYTRAN-AMT TO ACCT-CURR-BAL`** [app/cbl/CBTRN02C.cbl:547] (current balance moves by the transaction amount).
- **Sign-based split into credit/debt accumulators** [app/cbl/CBTRN02C.cbl:548-552]:
  ```
  IF DALYTRAN-AMT >= 0
     ADD DALYTRAN-AMT TO ACCT-CURR-CYC-CREDIT
  ELSE
     ADD DALYTRAN-AMT TO ACCT-CURR-CYC-DEBIT
  END-IF
  ```
  → Non-negative amounts add to `ACCT-CURR-CYC-CREDIT`; negative amounts add to `ACCT-CURR-CYC-DEBIT`. This is the authoritative convention for the amount sign in this system: **positive = credit, negative = debit** [app/cbl/CBTRN02C.cbl:548-552].
- `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`: `INVALID KEY` → set reason 109 / `'ACCOUNT RECORD NOT FOUND'` (note: no abend here; the code just sets a reason and exits) [app/cbl/CBTRN02C.cbl:554-559].

#### 2900-WRITE-TRANSACTION-FILE [app/cbl/CBTRN02C.cbl:562-579]
- `WRITE FD-TRANFILE-REC FROM TRAN-RECORD`; `'00'` ⇒ AOK else abend [app/cbl/CBTRN02C.cbl:564-579]. This writes the posted transaction into the transaction master.

### REJECT — 2500-WRITE-REJECT-REC [app/cbl/CBTRN02C.cbl:446-465]
- `MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA`, `MOVE WS-VALIDATION-TRAILER TO VALIDATION-TRAILER` [app/cbl/CBTRN02C.cbl:447-448].
- `WRITE FD-REJS-RECORD FROM REJECT-RECORD`; `'00'` ⇒ AOK else abend [app/cbl/CBTRN02C.cbl:450-465].
- Reject record fields: `REJECT-TRAN-DATA PIC X(350)` + `VALIDATION-TRAILER PIC X(80)` [app/cbl/CBTRN02C.cbl:176-178].
- Validation trailer work-structure `WS-VALIDATION-TRAILER`: `WS-VALIDATION-FAIL-REASON PIC 9(04)` + `WS-VALIDATION-FAIL-REASON-DESC PIC X(76)` [app/cbl/CBTRN02C.cbl:180-182].

### Timestamps
- `Z-GET-DB2-FORMAT-TIMESTAMP` [app/cbl/CBTRN02C.cbl:692-705]: `MOVE FUNCTION CURRENT-DATE TO COBOL-TS`; assemble `DB2-FORMAT-TS PIC X(26)` as `YYYY-MM-DD.UU.MM.SS` with `'0000'` in the 4-char `DB2-REST` (milliseconds placeholder) and explicit `'-'`/`'.'` separators (separators are stored in the DB2 image even though the comment at [app/cbl/CBTRN02C.cbl:149] documents the DB2 native `EEEE-MM-DD-UU.MM.SS.HH0000` layout) [app/cbl/CBTRN02C.cbl:149-174], [app/cbl/CBTRN02C.cbl:701-703].
- Written into `TRAN-PROC-TS` (processing timestamp) [app/cbl/CBTRN02C.cbl:438].

### Counters & flags (WORKING-STORAGE)
- `WS-COUNTERS`: `WS-TRANSACTION-COUNT PIC 9(09) VALUE 0`, `WS-REJECT-COUNT PIC 9(09) VALUE 0`, `WS-TEMP-BAL PIC S9(09)V99` [app/cbl/CBTRN02C.cbl:184-188].
- `WS-FLAGS`: `WS-CREATE-TRANCAT-REC PIC X(01) VALUE 'N'` [app/cbl/CBTRN02C.cbl:189-191].
- `END-OF-FILE PIC X(01) VALUE 'N'` [app/cbl/CBTRN02C.cbl:146].

### Error handling / exit codes
- `9999-ABEND-PROGRAM`: `MOVE 0 TO TIMING`, `MOVE 999 TO ABCODE`, `CALL 'CEE3ABD' USING ABCODE, TIMING` [app/cbl/CBTRN02C.cbl:707-711].
- `9910-DISPLAY-IO-STATUS`: same two-format display as CBTRN01C [app/cbl/CBTRN02C.cbl:714-727].
- RETURN-CODE set to 4 when any reject [app/cbl/CBTRN02C.cbl:229-231].

### Observations / potential anomalies
- **Non-atomic posting**: three separate writes (TCATBAL then ACCOUNT then TRANSACTION master) with no back-out; if `2900-WRITE-TRANSACTION-FILE` abends after TCATBAL and ACCOUNT were already committed, the two balance files are updated but the transaction master is not, and there is no recovery path in this program. [app/cbl/CBTRN02C.cbl:440-442]
- **OPEN OUTPUT on a pre-existing KSDS**: `0100-TRANFILE-OPEN` uses `OPEN OUTPUT TRANSACT-FILE` [app/cbl/CBTRN02C.cbl:256] against `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` with JCL `DISP=SHR` [app/jcl/POSTTRAN.jcl:28-29]. In VSAM, `OPEN OUTPUT` on an indexed file with existing data is an abnormal termination on most implementations (DLM/record-allocation conflict); the program would need the cluster to be empty, contradicting `DISP=SHR` against a live data set. ○ — the intended behavior (truncation vs append vs abend) is not resolvable from these sources alone.
- **2800 INVALID KEY after 2700 succeeded**: if the account REWRITE hits INVALID KEY (reason 109), the TCATBAL write at 2700 has already been committed and the program does not abend — it falls through to 2900, writing the transaction master from a partially-posted state. [app/cbl/CBTRN02C.cbl:554-560], [app/cbl/CBTRN02C.cbl:441-442]
- **No idempotency guard**: nothing tests whether `TRAN-ID` already exists in the transaction master before writing; re-running the batch on the same daily file would re-add amounts to TCATBAL and ACCOUNT and rewrite the master record (REWRITE/WRITE semantics). [app/cbl/CBTRN02C.cbl:440-442], [app/cbl/CBTRN02C.cbl:508], [app/cbl/CBTRN02C.cbl:527], [app/cbl/CBTRN02C.cbl:547-552]
- **Credit-limit formula assumes signed amount**: `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` only bounds the net-credit side; a debit (negative) transaction reduces the balance and therefore cannot itself fail the OVERLIMIT test. [app/cbl/CBTRN02C.cbl:403-413]
- `TRAN-CAT-BAL` is the running category balance; its PIC/type is declared in `CVTRA01Y` which is outside this unit's packet, so within the 9 packet files it appears only through the FD-level opaque half `FD-FD-TRAN-CAT-DATA PIC X(33)` [app/cbl/CBTRN02C.cbl:97]. Arithmetic: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL` [app/cbl/CBTRN02C.cbl:508] (create path) and [app/cbl/CBTRN02C.cbl:527] (update path); ○ the debit-sign convention for that ADD is open (see questions.md).
- The daily-trans input field `DALYTRAN-CARD-NUM` is used as the XREF key in 1500-A but its position within the 350-byte `FD-CUST-DATA` blob is defined in `CVTRA06Y` (in-packet copybook) — see data-dictionary. [app/cbl/CBTRN02C.cbl:382]


## Copybooks (CVTRA05Y / CVTRA06Y)

### CVTRA05Y — `TRAN-RECORD`, "Data-structure for TRANsaction record (RECLN = 350)" [app/cpy/CVTRA05Y.cpy:1-21]
`01 TRAN-RECORD` [app/cpy/CVTRA05Y.cpy:4], field-by-field (offsets 1-based, cumulative):

| field | type | bytes (start-end) | cumulative |
|---|---|---|---|
| `TRAN-ID` | `PIC X(16)` | 1–16 | 16 |
| `TRAN-TYPE-CD` | `PIC X(02)` | 17–18 | 18 |
| `TRAN-CAT-CD` | `PIC 9(04)` | 19–22 | 22 |
| `TRAN-SOURCE` | `PIC X(10)` | 23–32 | 32 |
| `TRAN-DESC` | `PIC X(100)` | 33–132 | 132 |
| `TRAN-AMT` | `PIC S9(09)V99` | 133–143 | 143 |
| `TRAN-MERCHANT-ID` | `PIC 9(09)` | 144–152 | 152 |
| `TRAN-MERCHANT-NAME` | `PIC X(50)` | 153–202 | 202 |
| `TRAN-MERCHANT-CITY` | `PIC X(50)` | 203–252 | 252 |
| `TRAN-MERCHANT-ZIP` | `PIC X(10)` | 253–262 | 262 |
| `TRAN-CARD-NUM` | `PIC X(16)` | 263–278 | 278 |
| `TRAN-ORIG-TS` | `PIC X(26)` | 279–304 | 304 |
| `TRAN-PROC-TS` | `PIC X(26)` | 305–330 | 330 |
| `FILLER` | `PIC X(20)` | 331–350 | 350 |

All fields shown at [app/cpy/CVTRA05Y.cpy:5-18]. Total length = 350, matching the RECLN note [app/cpy/CVTRA05Y.cpy:2] and the VSAM `RECORDSIZE(350 350)` in TRANFILE/TRANIDX [app/jcl/TRANFILE.jcl:54].
**Signed amount confirmed: `TRAN-AMT PIC S9(09)V99`** (sign, 9 integer digits, 2 decimals) [app/cpy/CVTRA05Y.cpy:10] — the transaction-master amount is a signed decimal, consistent with the credit/debit sign convention in CBTRN02C [app/cbl/CBTRN02C.cbl:548-552].

### CVTRA06Y — `DALYTRAN-RECORD`, "Data-structure for DALYTRANsaction record (RECLN = 350)" [app/cpy/CVTRA06Y.cpy:1-21]
`01 DALYTRAN-RECORD` [app/cpy/CVTRA06Y.cpy:4], same shape, same offsets as TRAN-RECORD:

| field | type | bytes (start-end) |
|---|---|---|
| `DALYTRAN-ID` | `PIC X(16)` | 1–16 |
| `DALYTRAN-TYPE-CD` | `PIC X(02)` | 17–18 |
| `DALYTRAN-CAT-CD` | `PIC 9(04)` | 19–22 |
| `DALYTRAN-SOURCE` | `PIC X(10)` | 23–32 |
| `DALYTRAN-DESC` | `PIC X(100)` | 33–132 |
| `DALYTRAN-AMT` | `PIC S9(09)V99` | 133–143 |
| `DALYTRAN-MERCHANT-ID` | `PIC 9(09)` | 144–152 |
| `DALYTRAN-MERCHANT-NAME` | `PIC X(50)` | 153–202 |
| `DALYTRAN-MERCHANT-CITY` | `PIC X(50)` | 203–252 |
| `DALYTRAN-MERCHANT-ZIP` | `PIC X(10)` | 253–262 |
| `DALYTRAN-CARD-NUM` | `PIC X(16)` | 263–278 |
| `DALYTRAN-ORIG-TS` | `PIC X(26)` | 279–304 |
| `DALYTRAN-PROC-TS` | `PIC X(26)` | 305–330 |
| `FILLER` | `PIC X(20)` | 331–350 |

All fields at [app/cpy/CVTRA06Y.cpy:5-18]; `DALYTRAN-AMT` signed `S9(09)V99` [app/cpy/CVTRA06Y.cpy:10].
This is the daily-transaction input record that CBTRN02C reads via `READ DALYTRAN-FILE INTO DALYTRAN-RECORD` [app/cbl/CBTRN02C.cbl:346]; the logical fields `DALYTRAN-CARD-NUM` [app/cbl/CBTRN02C.cbl:382], `DALYTRAN-AMT` [app/cbl/CBTRN02C.cbl:405], `DALYTRAN-ORIG-TS` [app/cbl/CBTRN02C.cbl:414], `DALYTRAN-TYPE-CD`/`DALYTRAN-CAT-CD` [app/cbl/CBTRN02C.cbl:469-471] and the MOVE list in 2000-POST [app/cbl/CBTRN02C.cbl:425-436] all resolve to this layout.
▲ note: in the reject record, `REJECT-TRAN-DATA PIC X(350)` [app/cbl/CBTRN02C.cbl:177] is byte-for-byte compatible with `DALYTRAN-RECORD` (350 bytes), so the whole daily-trans record is copied verbatim into the reject file [app/cbl/CBTRN02C.cbl:447].

## JCL (COMBTRAN / DALYREJS / POSTTRAN / TRANFILE / TRANIDX)

### POSTTRAN.jcl — the production posting job [app/jcl/POSTTRAN.jcl:1-45]
Header comment: "Process and load daily transaction file and create transaction category balance and update transaction master vsam" [app/jcl/POSTTRAN.jcl:20-22].
- `STEP15 EXEC PGM=CBTRN02C` [app/jcl/POSTTRAN.jcl:23] with `STEPLIB DSN=AWS.M2.CARDDEMO.LOADLIB` [app/jcl/POSTTRAN.jcl:24-25].
- DD map (COBOL file → DSN) and disposition [app/jcl/POSTTRAN.jcl:28-42]:
  - `TRANFILE` → `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` DISP=SHR [app/jcl/POSTTRAN.jcl:28-29] (transaction master, opened OUTPUT by CBTRN02C)
  - `DALYTRAN` → `AWS.M2.CARDDEMO.DALYTRAN.PS` DISP=SHR [app/jcl/POSTTRAN.jcl:30-31] (daily-trans flat input)
  - `XREFFILE` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` DISP=SHR [app/jcl/POSTTRAN.jcl:32-33]
  - `DALYREJS` → `AWS.M2.CARDDEMO.DALYREJS(+1)` DISP=(NEW,CATLG,DELETE) `DCB=(RECFM=F,LRECL=430,BLKSIZE=0)` [app/jcl/POSTTRAN.jcl:34-38] — the rejects DD record length 430 = 350 (`REJECT-TRAN-DATA`) + 80 (`VALIDATION-TRAILER`) [app/cbl/CBTRN02C.cbl:176-178].
  - `ACCTFILE` → `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` DISP=SHR [app/jcl/POSTTRAN.jcl:39-40]
  - `TCATBALF` → `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` DISP=SHR [app/jcl/POSTTRAN.jcl:41-42]
- **No CBTRN01C step exists in any JCL in this unit's packet** — CBTRN01C is not invoked by POSTTRAN, TRANFILE, TRANIDX, COMBTRAN or DALYREJS. ○ Its operational role is not established from the sources present.

### TRANFILE.jcl — define & seed the transaction master [app/jcl/TRANFILE.jcl:1-125]
Sequential steps:
1. `CLCIFIL EXEC PGM=SDSF` — CICS close: `CEMT SET FIL(TRANSACT ) CLO` and `CEMT SET FIL(CXACAIX ) CLO` [app/jcl/TRANFILE.jcl:22-28]. (Two CICS file names: `TRANSACT` and `CXACAIX`.)
2. `STEP05` IDCAMS — `DELETE AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS CLUSTER` (tolerate MAXCC≤08) and `DELETE AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX ALTERNATEINDEX` [app/jcl/TRANFILE.jcl:32-41].
3. `STEP10` IDCAMS — `DEFINE CLUSTER (NAME(AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS) CYLINDERS(1 5) VOLUMES(AWSHJ1) KEYS(16 0) RECORDSIZE(350 350) SHAREOPTIONS(2 3) ERASE INDEXED)` with `.DATA` and `.INDEX` members [app/jcl/TRANFILE.jcl:46-62].
   - **Primary key = 16 bytes, no leading zeros** (`KEYS(16 0)`) → matches `TRAN-ID PIC X(16)` [app/cpy/CVTRA05Y.cpy:5] and COBOL `FD-TRANS-ID PIC X(16)` [app/cbl/CBTRN02C.cbl:73].
   - `RECORDSIZE(350 350)` matches the 350-byte `TRAN-RECORD` [app/cpy/CVTRA05Y.cpy:2].
4. `STEP15` IDCAMS — `REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` seeding from `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` [app/jcl/TRANFILE.jcl:67-75] (transaction master pre-loaded from the initial daily-trans flat file).
5. `STEP20` — `DEFINE ALTERNATEINDEX (NAME(AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX) RELATE(KSDS) KEYS(26 304) NONUNIQUEKEY UPGRADE RECORDSIZE(350,350))` [app/jcl/TRANFILE.jcl:79-92].
   - **AIX key = 26 bytes at relative position 304** → in the 350-byte record this is exactly `TRAN-PROC-TS PIC X(26)` at bytes 305–330 (1-based) [app/cpy/CVTRA05Y.cpy:17] — the AIX indexes on the PROCESSED timestamp, as the comment says [app/jcl/TRANFILE.jcl:77].
6. `STEP25` — `DEFINE PATH (NAME(AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH) PATHENTRY(AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX))` [app/jcl/TRANFILE.jcl:96-102].
7. `STEP30` — `BLDINDEX INDATASET(KSDS) OUTDATASET(AIX)` [app/jcl/TRANFILE.jcl:106-112].
8. `OPCIFIL EXEC PGM=SDSF` — CICS re-open: `CEMT SET FIL(TRANSACT ) OPE` and `CEMT SET FIL(CXACAIX ) OPE` [app/jcl/TRANFILE.jcl:116-122].

### TRANIDX.jcl — alternate-index build only [app/jcl/TRANIDX.jcl:1-58]
Job 'Define AIX on Transaction Master' [app/jcl/TRANIDX.jcl:1]. Contains the same `DEFINE ALTERNATEINDEX` [app/jcl/TRANIDX.jcl:22-35], `DEFINE PATH` [app/jcl/TRANIDX.jcl:39-45] and `BLDINDEX` [app/jcl/TRANIDX.jcl:49-55] as TRANFILE STEP20/25/30, keyed `KEYS(26 304)` NONUNIQUEKEY [app/jcl/TRANIDX.jcl:27]. No CICS close/open — TRANIDX is the standalone AIX rebuild.

### COMBTRAN.jcl — combine backup + system transactions, load master [app/jcl/COMBTRAN.jcl:1-52]
1. `STEP05R EXEC PGM=SORT` [app/jcl/COMBTRAN.jcl:22] — comment "Sort current transaction file and system generated transactions" [app/jcl/COMBTRAN.jcl:19-21].
   - `SORTIN` is malformed: two separate `DD` statements both intended as SORTIN [app/jcl/COMBTRAN.jcl:23-26]:
     - `DSN=AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` DISP=SHR [app/jcl/COMBTRAN.jcl:23-24]
     - `DSN=AWS.M2.CARDDEMO.SYSTRAN(0)` DISP=SHR [app/jcl/COMBTRAN.jcl:25-26]
   - `SYMNAMES`: `TRAN-ID,1,16,CH` [app/jcl/COMBTRAN.jcl:27-28].
   - `SYSIN`: `SORT FIELDS=(TRAN-ID,A)` [app/jcl/COMBTRAN.jcl:29-31] (ascending sort on the 16-byte TRAN-ID).
   - `SORTOUT` → `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` DISP=(NEW,CATLG,DELETE) [app/jcl/COMBTRAN.jcl:33-37].
   - ▲ anomaly-candidate: the two SORTIN DDs are two distinct DD statements; a standard IBM SORT expects either a single multi-volume SORTIN or a concatenation. As written, the second `SORTIN` line may override the first rather than concatenate [app/jcl/COMBTRAN.jcl:23-26].
2. `STEP10 EXEC PGM=IDCAMS` — comment "Load combined file to transaction master" [app/jcl/COMBTRAN.jcl:38-40]: `REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` with `TRANSACT`=`AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` and `TRANVSAM`=`AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` [app/jcl/COMBTRAN.jcl:41-49].

### DALYREJS.jcl — defines the rejects GDG [app/jcl/DALYREJS.jcl:1-32]
- Job 'DEF GDG FOR REJS' [app/jcl/DALYREJS.jcl:1].
- `STEP05` IDCAMS `DEFINE GENERATIONDATAGROUP (NAME(AWS.M2.CARDDEMO.DALYREJS) LIMIT(5) SCRATCH)` [app/jcl/DALYREJS.jcl:21-29] — 5-generation data group with SCRATCH (auto-purge). Comment at [app/jcl/DALYREJS.jcl:19-20] says "DELETE TRANSACATION MASTER VSAM FILE IF ONE ALREADY EXISTS" — ○ this comment is misleading; the step actually defines a DALYREJS GDG (for the rejects file created at [app/jcl/POSTTRAN.jcl:38]), not a transaction-master delete.
- `AWS.M2.CARDDEMO.DALYREJS(+1)` referenced in POSTTRAN [app/jcl/POSTTRAN.jcl:38] resolves to this GDG.

## Batch vs online; date handling; idempotency / ordering

- **Batch-only in this unit's sources.** No CICS COBOL, no online entry point appears in any of the 9 packet files. The transaction master is defined by batch (TRANFILE) and written to by batch (POSTTRAN → CBTRN02C `OPEN OUTPUT TRANSACT-FILE` [app/cbl/CBTRN02C.cbl:256]) and reloaded via batch (COMBTRAN, TRANFILE STEP15). CICS is only touched by the `CEMT SET FIL ... CLO/OPE` commands in TRANFILE [app/jcl/TRANFILE.jcl:26-27], [app/jcl/TRANFILE.jcl:120-121] — those close/re-open the CICS file names `TRANSACT` and `CXACAIX` around the master rebuild.
- **Date handling**:
  - `TRAN-ORIG-TS` / `DALYTRAN-ORIG-TS` are 26-byte DB2-format timestamp fields [app/cpy/CVTRA05Y.cpy:16], [app/cpy/CVTRA06Y.cpy:16]. CBTRN02C compares `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` — i.e. only the first 10 bytes (YYYY-MM-DD) of the ORIG-TS participate in the expiry test [app/cbl/CBTRN02C.cbl:414].
  - `TRAN-PROC-TS` / `DALYTRAN-PROC-TS` (26 bytes) are the processing timestamps [app/cpy/CVTRA05Y.cpy:17], [app/cpy/CVTRA06Y.cpy:17]. CBTRN02C overwrites `TRAN-PROC-TS` with a CURRENT-DATE-based DB2 timestamp `Z-GET-DB2-FORMAT-TIMESTAMP` [app/cbl/CBTRN02C.cbl:437-438], [app/cbl/CBTRN02C.cbl:692-705] at post-time.
  - The AIX on the transaction master is keyed on `TRAN-PROC-TS` (position 304, 26 bytes) [app/jcl/TRANFILE.jcl:83-85], [app/jcl/TRANIDX.jcl:27], so the master is secondarily sorted/indexable by post-time, non-unique.
- **Idempotency / ordering**:
  - No explicit `TRAN-ID` uniqueness check before the master write — CBTRN02C 2900 unconditionally `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` [app/cbl/CBTRN02C.cbl:562-579]; the VSAM KSDS primary key `KEYS(16 0)` on `TRAN-ID` [app/jcl/TRANFILE.jcl:53] would make an existing `TRAN-ID` a duplicate-key condition, but CBTRN02C does not inspect TRANFILE-STATUS for a duplicate (only `'00'` is accepted; other statuses abend [app/cbl/CBTRN02C.cbl:566-578]).
  - The daily-trans input is SEQUENTIAL and processed in file order [app/cbl/CBTRN02C.cbl:30-32], [app/cbl/CBTRN02C.cbl:346]; there is no re-ordering step in CBTRN02C itself. COMBTRAN sorts the output by TRAN-ID for the master (ASCENDING) [app/jcl/COMBTRAN.jcl:30].
  - No "skip if already posted" logic exists in CBTRN02C; re-running POSTTRAN on the same DALYTRAN.PS would add amounts to TCATBAL and ACCOUNT again.
- **Interest / fee interaction**: none in this unit. Neither CBTRN01C nor CBTRN02C reads a rate, computes interest, or applies a fee. CBTRN02C only moves `DALYTRAN-AMT` into `ACCT-CURR-BAL` / `ACCT-CURR-CYC-CREDIT` / `ACCT-CURR-CYC-DEBIT` / `TRAN-CAT-BAL`. ○ The actual interest-calculation unit (CBACT04C per canonical.md) is out of scope. [app/cbl/CBTRN02C.cbl:508], [app/cbl/CBTRN02C.cbl:527], [app/cbl/CBTRN02C.cbl:547-552]

## Cross-cutting observations

- **Two COBOL programs, one works, the other doesn't.** CBTRN02C performs the real posting (validate → TCATBAL → ACCOUNT → master write → reject write). [app/cbl/CBTRN02C.cbl:210-216]. CBTRN01C opens the same six files in INPUT mode and does card→account resolution with no write; it is not called by any JCL in the packet. [app/cbl/CBTRN01C.cbl:254-359], [app/jcl/POSTTRAN.jcl:23].
- **DALYREJS record = 350 + 80 = 430**, matching the POSTTRAN DD `LRECL=430` [app/cbl/CBTRN02C.cbl:176-178], [app/jcl/POSTTRAN.jcl:36].
- **TCATBAL key = (ACCT-ID, TYPE-CD, CAT-CD)** — 11 + 2 + 4 = 17 bytes. CBTRN02C builds it by moving `XREF-ACCT-ID`, `DALYTRAN-TYPE-CD`, `DALYTRAN-CAT-CD` into `FD-TRANCAT-ACCT-ID`, `FD-TRANCAT-TYPE-CD`, `FD-TRANCAT-CD` [app/cbl/CBTRN02C.cbl:469-471], [app/cbl/CBTRN02C.cbl:92-97]. This is the composite key for the per-category per-type running balance.
- **The credit-limit formula uses `XREF-ACCT-ID`** (the resolved account from the xref) rather than an account explicitly on the transaction; CBTRN02C does not verify the card belongs to the account beyond the xref mapping. [app/cbl/CBTRN02C.cbl:382], [app/cbl/CBTRN02C.cbl:394], [app/cbl/CBTRN02C.cbl:469].
- **CBTRN02C RETURN-CODE = 4 on any reject** [app/cbl/CBTRN02C.cbl:229-231] — a JCL `IF (MAXCC > 3)` / `<=3` test around POSTTRAN's STEP15 would distinguish clean vs partial runs; no such test is present in POSTTRAN.jcl [app/jcl/POSTTRAN.jcl:23-43].
