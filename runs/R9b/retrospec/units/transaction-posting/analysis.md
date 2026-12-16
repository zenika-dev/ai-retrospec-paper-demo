# transaction-posting — analysis

Unit: `transaction-posting` (packet `transaction-posting.p1`, single-packet unit — no merge step).
Unit charter: "Daily transaction validation and posting to accounts and the transaction master."

Coverage: all nine packet files read fully, end to end, including both critical paths
(`CBTRN01C.cbl` 494 lines, `CBTRN02C.cbl` 731 lines). No windowed reads, no partial reads.

Out-of-packet references used only as declared, not read: `CVCUS01Y`, `CVACT03Y`, `CVACT02Y`,
`CVACT01Y`, `CVTRA01Y` (COPY statements in the two programs; their declarations belong to
other units — canonical ledger marks `TRAN-RECORD`/`CVTRA05Y` as owned by this unit).
Nothing outside the packet file list was read.

---

## app/cbl/CBTRN01C.cbl — daily transaction verification program (critical path, read fully)

### Role

- Header: "Post the records from daily transaction file." ● [app/cbl/CBTRN01C.cbl:5]; `PROGRAM-ID. CBTRN01C.` ● [app/cbl/CBTRN01C.cbl:23]; type "BATCH COBOL Program" ● [app/cbl/CBTRN01C.cbl:4].
- What it ACTUALLY does: it opens six files, reads the daily transaction file sequentially, and for each record looks up the card→account xref and the account record, DISPLAYing the outcome. Whole program read: there is no `WRITE`, no `REWRITE`, no `DELETE` anywhere; all six files are opened `INPUT` ● [app/cbl/CBTRN01C.cbl:254] [app/cbl/CBTRN01C.cbl:273] [app/cbl/CBTRN01C.cbl:291] [app/cbl/CBTRN01C.cbl:309] [app/cbl/CBTRN01C.cbl:327] [app/cbl/CBTRN01C.cbl:345]. The promised posting does not exist in this program — the money path lives in `CBTRN02C`, which carries the identical function header ● [app/cbl/CBTRN02C.cbl:5].
  ▲ anomaly-candidate: program named and commented as "Post the records from daily transaction file." performs display-only lookups; no record is ever persisted — the posting body is absent (D3 stub on the stated money path) ● [app/cbl/CBTRN01C.cbl:5] [app/cbl/CBTRN01C.cbl:156-197].
- No JCL in this packet executes `CBTRN01C`: the five packet JCLs run PGM=SORT, IDCAMS, SDSF, IDCAMS/SDSF and `PGM=CBTRN02C` only ● [app/jcl/COMBTRAN.jcl:22] [app/jcl/COMBTRAN.jcl:41] [app/jcl/DALYREJS.jcl:21] [app/jcl/POSTTRAN.jcl:23] [app/jcl/TRANFILE.jcl:22] [app/jcl/TRANFILE.jcl:32] [app/jcl/TRANFILE.jcl:46] [app/jcl/TRANFILE.jcl:67] [app/jcl/TRANFILE.jcl:79] [app/jcl/TRANFILE.jcl:96] [app/jcl/TRANFILE.jcl:106] [app/jcl/TRANFILE.jcl:116] [app/jcl/TRANIDX.jcl:22] [app/jcl/TRANIDX.jcl:39] [app/jcl/TRANIDX.jcl:49]. A scheduler for it, if any, is outside the packet ○.

### Files opened (SELECT + DD name)

| File | Organization / key | Opened |
|---|---|---|
| `DALYTRAN-FILE` → DD `DALYTRAN` | SEQUENTIAL ● [app/cbl/CBTRN01C.cbl:29-32] | INPUT ● [app/cbl/CBTRN01C.cbl:254] |
| `CUSTOMER-FILE` → DD `CUSTFILE` | INDEXED, RANDOM, key `FD-CUST-ID` ● [app/cbl/CBTRN01C.cbl:34-38] | INPUT ● [app/cbl/CBTRN01C.cbl:273] |
| `XREF-FILE` → DD `XREFFILE` | INDEXED, RANDOM, key `FD-XREF-CARD-NUM` ● [app/cbl/CBTRN01C.cbl:40-44] | INPUT ● [app/cbl/CBTRN01C.cbl:291] |
| `CARD-FILE` → DD `CARDFILE` | INDEXED, RANDOM, key `FD-CARD-NUM` ● [app/cbl/CBTRN01C.cbl:46-50] | INPUT ● [app/cbl/CBTRN01C.cbl:309] |
| `ACCOUNT-FILE` → DD `ACCTFILE` | INDEXED, RANDOM, key `FD-ACCT-ID` ● [app/cbl/CBTRN01C.cbl:52-56] | INPUT ● [app/cbl/CBTRN01C.cbl:327] |
| `TRANSACT-FILE` → DD `TRANFILE` | INDEXED, RANDOM, key `FD-TRANS-ID` ● [app/cbl/CBTRN01C.cbl:58-62] | INPUT ● [app/cbl/CBTRN01C.cbl:345] |

- `CUSTOMER-FILE`, `CARD-FILE` and `TRANSACT-FILE` are opened but never read: whole program read, no `READ`/`DELETE` touches them; their copybooks `CVCUS01Y` (customer record) and `CVACT02Y` (card record) are copied ● [app/cbl/CBTRN01C.cbl:104] [app/cbl/CBTRN01C.cbl:114] but no field of either record is referenced in the procedure division ● [app/cbl/CBTRN01C.cbl:154-489].
  ▲ anomaly-candidate: dead resources — three of six files opened and never used, two copybooks copied and never referenced (D1) ● [app/cbl/CBTRN01C.cbl:104] [app/cbl/CBTRN01C.cbl:114] [app/cbl/CBTRN01C.cbl:273] [app/cbl/CBTRN01C.cbl:309] [app/cbl/CBTRN01C.cbl:345].

### Main algorithm (numbered steps)

1. DISPLAY start marker; open the six files in order; any open error → DISPLAY + status decode + abend ● [app/cbl/CBTRN01C.cbl:156-162] [app/cbl/CBTRN01C.cbl:252-359].
2. Loop `PERFORM UNTIL END-OF-DAILY-TRANS-FILE = 'Y'` ● [app/cbl/CBTRN01C.cbl:164]. The body is wrapped in `IF END-OF-DAILY-TRANS-FILE = 'N'` ● [app/cbl/CBTRN01C.cbl:165] — under test-before `PERFORM UNTIL` semantics the flag is always 'N' when the body is entered, so this guard is redundant ◐ [app/cbl/CBTRN01C.cbl:164-165].
3. `1000-DALYTRAN-GET-NEXT`: `READ DALYTRAN-FILE INTO DALYTRAN-RECORD`; status '00' → ok; '10' → `APPL-EOF` → `END-OF-DAILY-TRANS-FILE = 'Y'`; anything else → DISPLAY + decode + abend ● [app/cbl/CBTRN01C.cbl:202-225].
4. If not EOF: `DISPLAY DALYTRAN-RECORD` — every raw daily transaction (card number included) is echoed to SYSOUT ● [app/cbl/CBTRN01C.cbl:167-169].
   ▲ anomaly-candidate: full transaction records (16-byte PANs included) dumped per record to the job log ● [app/cbl/CBTRN01C.cbl:168].
5. UNCONDITIONALLY after the read — these statements sit OUTSIDE the `IF END-OF-DAILY-TRANS-FILE = 'N'` display guard (lines 170-184 are inside the guard of 165 but outside the guard of 167): reset `WS-XREF-READ-STATUS`, `MOVE DALYTRAN-CARD-NUM TO XREF-CARD-NUM`, `PERFORM 2000-LOOKUP-XREF` ● [app/cbl/CBTRN01C.cbl:170-172].
6. If xref found (`WS-XREF-READ-STATUS = 0`): `MOVE XREF-ACCT-ID TO ACCT-ID`, `PERFORM 3000-READ-ACCOUNT`; account miss → DISPLAY 'ACCOUNT … NOT FOUND' ● [app/cbl/CBTRN01C.cbl:173-179]. Else: DISPLAY 'CARD NUMBER … COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-…' ● [app/cbl/CBTRN01C.cbl:180-184]. Either way nothing is persisted; "SKIPPING" is a display, not a reject file ● [app/cbl/CBTRN01C.cbl:180-184].
7. Steps 5-6 execute even on the iteration where step 3 hit EOF: the flag is 'Y' but lines 170-184 still run, re-processing the LAST record's card number (the `READ … INTO` at EOF leaves `DALYTRAN-RECORD` unchanged from the previous successful read ◐), or on an EMPTY input file running one spurious iteration over an undefined record. The loop exits only at the next test ● [app/cbl/CBTRN01C.cbl:164-186].
   ▲ anomaly-candidate: last daily record is looked up twice (xref + account + displays repeat), and an empty DALYTRAN file produces one garbage iteration (D6 loop-tail) ● control flow [app/cbl/CBTRN01C.cbl:164-186], ◐ for the unchanged-INTO-area runtime claim. Because this program writes nothing, the impact is duplicate validation displays, not money — the same header program `CBTRN02C` gets the guard right by wrapping the whole body ● [app/cbl/CBTRN02C.cbl:205].
8. Close the six files; close error → abend; DISPLAY end marker; `GOBACK` ● [app/cbl/CBTRN01C.cbl:188-197].

### Lookups

- `2000-LOOKUP-XREF`: `READ XREF-FILE RECORD INTO CARD-XREF-RECORD KEY IS FD-XREF-CARD-NUM`; INVALID KEY → DISPLAY 'INVALID CARD NUMBER FOR XREF', `WS-XREF-READ-STATUS = 4`; NOT INVALID → DISPLAY card number, account id, customer id ● [app/cbl/CBTRN01C.cbl:227-239].
- `3000-READ-ACCOUNT`: `READ ACCOUNT-FILE RECORD INTO ACCOUNT-RECORD KEY IS FD-ACCT-ID`; INVALID KEY → `WS-ACCT-READ-STATUS = 4` + DISPLAY 'INVALID ACCOUNT NUMBER FOUND'; NOT INVALID → DISPLAY 'SUCCESSFUL READ OF ACCOUNT FILE' ● [app/cbl/CBTRN01C.cbl:241-250].
- `CARD-XREF-RECORD` (CVACT03Y) and `ACCOUNT-RECORD` (CVACT01Y) are declared outside this packet ○ (usage anchored above).

### Error handling and observations

- Uniform open/close/read pattern with `APPL-RESULT` (88 `APPL-AOK` 0 / `APPL-EOF` 16) ● [app/cbl/CBTRN01C.cbl:142-144] [app/cbl/CBTRN01C.cbl:252-359].
- `Z-ABEND-PROGRAM`: `CALL 'CEE3ABD' USING ABCODE, TIMING` with `ABCODE = 999` — the only external call; a Language Environment forced abend ● [app/cbl/CBTRN01C.cbl:469-473].
- `Z-DISPLAY-IO-STATUS` decodes two-byte file statuses, binary-redefine trick for '9x' ● [app/cbl/CBTRN01C.cbl:476-489].
- `9000-DALYTRAN-CLOSE` tests `DALYTRAN-STATUS` but on failure DISPLAYs 'ERROR CLOSING CUSTOMER FILE' and moves `CUSTFILE-STATUS` (both the message and the moved status belong to a different file) ● [app/cbl/CBTRN01C.cbl:361-377].
  ▲ anomaly-candidate: close-error diagnostics for the daily transaction file report the customer file's status and message (D7 misleading diagnostics) ● [app/cbl/CBTRN01C.cbl:372-373].
- Identifier reuse across FD records: `FD-CUST-DATA` is `PIC X(334)` in `FD-TRAN-RECORD` and `PIC X(491)` in `FD-CUSTFILE-REC`; `FD-ACCT-DATA` is `PIC X(289)` in `FD-ACCTFILE-REC` and `PIC X(334)` in `FD-TRANFILE-REC` ● [app/cbl/CBTRN01C.cbl:69] [app/cbl/CBTRN01C.cbl:74] [app/cbl/CBTRN01C.cbl:89] [app/cbl/CBTRN01C.cbl:94].
  ▲ anomaly-candidate: same field name `FD-ACCT-DATA`/`FD-CUST-DATA` reused for different payloads and lengths across FD records ● [app/cbl/CBTRN01C.cbl:69] [app/cbl/CBTRN01C.cbl:74] [app/cbl/CBTRN01C.cbl:89] [app/cbl/CBTRN01C.cbl:94].
- Version stamp: 'CardDemo_v2.0-25-gdb72e6b-235 Date: 2025-04-29' ● [app/cbl/CBTRN01C.cbl:493] vs copybooks/JCL at 'CardDemo_v1.0-15-g27d6c6f-68 Date: 2022-07-19' ● [app/cpy/CVTRA05Y.cpy:20] [app/cpy/CVTRA06Y.cpy:20] [app/jcl/POSTTRAN.jcl:44] — the programs were touched ~3 years later than the rest ◐.

---

## app/cbl/CBTRN02C.cbl — daily transaction posting program (critical path, read fully)

### Role

- Header: "Post the records from daily transaction file." ● [app/cbl/CBTRN02C.cbl:5]; `PROGRAM-ID. CBTRN02C.` ● [app/cbl/CBTRN02C.cbl:23]. This is the unit's money path: it validates each daily transaction and updates the transaction master, the account master and the transaction-category balances ● [app/jcl/POSTTRAN.jcl:19-22].
- Executed by `//POSTTRAN JOB 'POSTTRAN'`, `STEP15 EXEC PGM=CBTRN02C` (no PARM) ● [app/jcl/POSTTRAN.jcl:1] [app/jcl/POSTTRAN.jcl:23].

### Files opened (SELECT + DD + dataset)

| File | DD | Dataset | Opened |
|---|---|---|---|
| `DALYTRAN-FILE` — SEQUENTIAL ● [app/cbl/CBTRN02C.cbl:29-32] | `DALYTRAN` | `AWS.M2.CARDDEMO.DALYTRAN.PS` ● [app/jcl/POSTTRAN.jcl:30-31] | INPUT ● [app/cbl/CBTRN02C.cbl:238] |
| `TRANSACT-FILE` — INDEXED, RANDOM, key `FD-TRANS-ID` ● [app/cbl/CBTRN02C.cbl:34-38] | `TRANFILE` | `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` ● [app/jcl/POSTTRAN.jcl:28-29] | **OUTPUT** ● [app/cbl/CBTRN02C.cbl:256] |
| `XREF-FILE` — INDEXED, RANDOM, key `FD-XREF-CARD-NUM` ● [app/cbl/CBTRN02C.cbl:40-44] | `XREFFILE` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` ● [app/jcl/POSTTRAN.jcl:32-33] | INPUT ● [app/cbl/CBTRN02C.cbl:275] |
| `DALYREJS-FILE` — SEQUENTIAL ● [app/cbl/CBTRN02C.cbl:46-49] | `DALYREJS` | `AWS.M2.CARDDEMO.DALYREJS(+1)`, `LRECL=430` ● [app/jcl/POSTTRAN.jcl:34-38] | OUTPUT ● [app/cbl/CBTRN02C.cbl:293] |
| `ACCOUNT-FILE` — INDEXED, RANDOM, key `FD-ACCT-ID` ● [app/cbl/CBTRN02C.cbl:51-55] | `ACCTFILE` | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` ● [app/jcl/POSTTRAN.jcl:39-40] | **I-O** ● [app/cbl/CBTRN02C.cbl:311] |
| `TCATBAL-FILE` — INDEXED, RANDOM, key `FD-TRAN-CAT-KEY` ● [app/cbl/CBTRN02C.cbl:57-61] | `TCATBALF` | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` ● [app/jcl/POSTTRAN.jcl:41-42] | **I-O** ● [app/cbl/CBTRN02C.cbl:329] |

- `OPEN OUTPUT TRANSACT-FILE` against the existing master KSDS (`DISP=SHR`): on z/OS VSAM semantics, opening a VSAM file for OUTPUT deletes all existing records in the cluster ◐ [app/cbl/CBTRN02C.cbl:256] [app/jcl/POSTTRAN.jcl:28-29] — each POSTTRAN run logically empties the transaction master and repopulates it with only the current run's valid daily transactions. The packet corroborates the destructive-rebuild cycle: `COMBTRAN.jcl` exists specifically to reload the master from `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` + `AWS.M2.CARDDEMO.SYSTRAN(0)` via SORT + REPRO ● [app/jcl/COMBTRAN.jcl:22-48].
  ▲ anomaly-candidate: posting opens the transaction master for OUTPUT, wiping existing history; history is only restored by the downstream COMBTRAN merge, whose BKUP input is produced outside this packet — an interrupted sequence loses the master (HIGH if confirmed) ◐ [app/cbl/CBTRN02C.cbl:256] [app/jcl/POSTTRAN.jcl:28-29] [app/jcl/COMBTRAN.jcl:23-26].

### Main algorithm (numbered steps)

1. Open the six files; any error → DISPLAY + decode + abend ● [app/cbl/CBTRN02C.cbl:194-200] [app/cbl/CBTRN02C.cbl:236-343].
2. Loop `PERFORM UNTIL END-OF-FILE = 'Y'` ● [app/cbl/CBTRN02C.cbl:202], body again wrapped in a redundant always-true `IF END-OF-FILE = 'N'` guard ◐ [app/cbl/CBTRN02C.cbl:203]. Unlike `CBTRN01C`, the post-read guard `IF END-OF-FILE = 'N'` wraps ALL processing ● [app/cbl/CBTRN02C.cbl:205-217], so EOF cleanly exits — no last-record double-processing here ● [app/cbl/CBTRN02C.cbl:202-219].
3. `1000-DALYTRAN-GET-NEXT` ● [app/cbl/CBTRN02C.cbl:345-369] (same pattern as CBTRN01C; EOF '10' → flag 'Y', other errors abend ● [app/cbl/CBTRN02C.cbl:360-366]).
4. Per record: `ADD 1 TO WS-TRANSACTION-COUNT`; reset `WS-VALIDATION-FAIL-REASON` to 0 and its description to SPACES; `PERFORM 1500-VALIDATE-TRAN` ● [app/cbl/CBTRN02C.cbl:206-210]. Reason 0 → `PERFORM 2000-POST-TRANSACTION`; else `ADD 1 TO WS-REJECT-COUNT` + `PERFORM 2500-WRITE-REJECT-REC` ● [app/cbl/CBTRN02C.cbl:211-216].
5. After the loop: close the six files ● [app/cbl/CBTRN02C.cbl:221-226]; DISPLAY 'TRANSACTIONS PROCESSED :' + 'TRANSACTIONS REJECTED :' ● [app/cbl/CBTRN02C.cbl:227-228]; `IF WS-REJECT-COUNT > 0 MOVE 4 TO RETURN-CODE` — rejects leave the job at RC 4, not an abend ● [app/cbl/CBTRN02C.cbl:229-231]; end marker; `GOBACK` ● [app/cbl/CBTRN02C.cbl:232-234].

### Validation — `1500-VALIDATE-TRAN` (reason codes)

- Sequence: `1500-A-LOOKUP-XREF`, then only if reason still 0, `1500-B-LOOKUP-ACCT`; trailing comment `* ADD MORE VALIDATIONS HERE` ● [app/cbl/CBTRN02C.cbl:370-378].
  ▲ anomaly-candidate: validation is explicitly incomplete — the placeholder comment marks where more checks were meant to go (D3) ● [app/cbl/CBTRN02C.cbl:377].
- `1500-A`: `MOVE DALYTRAN-CARD-NUM TO FD-XREF-CARD-NUM`; `READ XREF-FILE INTO CARD-XREF-RECORD`; INVALID KEY → reason **100** 'INVALID CARD NUMBER FOUND' ● [app/cbl/CBTRN02C.cbl:380-392].
- `1500-B`: `MOVE XREF-ACCT-ID TO FD-ACCT-ID`; `READ ACCOUNT-FILE INTO ACCOUNT-RECORD`; INVALID KEY → reason **101** 'ACCOUNT RECORD NOT FOUND' ● [app/cbl/CBTRN02C.cbl:393-399]. On success two more checks run sequentially:
  - Overlimit, verbatim: `COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` then `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL CONTINUE ELSE` reason **102** 'OVERLIMIT TRANSACTION' ● [app/cbl/CBTRN02C.cbl:403-413].
  - Expiration, verbatim: `IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10) CONTINUE ELSE` reason **103** 'TRANSACTION RECEIVED AFTER ACCT EXPIRATION' ● [app/cbl/CBTRN02C.cbl:414-420]. `ACCT-EXPIRAION-DATE` (source spelling preserved — 'EXPIRAION') is declared in CVACT01Y, outside this packet ○; the check is an alphanumeric string compare of the account expiration date against the first 10 bytes of the transaction's 26-byte orig timestamp, which this unit formats as 'YYYY-MM-DD-…' ● [app/cpy/CVTRA06Y.cpy:16] [app/cbl/CBTRN02C.cbl:160-174].
    ▲ anomaly-candidate: expiration decision is a raw string comparison whose correctness depends on both sides being 'YYYY-MM-DD' — the account-date format is owned by another unit; any format divergence silently mis-decides (D5) ◐ [app/cbl/CBTRN02C.cbl:414-420].
  - Both checks run even after 102 is set; if a transaction is BOTH overlimit and expired, reason 103 overwrites 102 — the reject trailer records only the last failure ● [app/cbl/CBTRN02C.cbl:407-420].
    ▲ anomaly-candidate: sequential reason-code assignment, last writer wins — reason 102 is masked by 103 (D7/D8) ● [app/cbl/CBTRN02C.cbl:407-420].
- The overlimit check compares the credit limit against net current-CYCLE activity plus the new amount; `ACCT-CURR-BAL` (the outstanding balance) is never checked against the limit — balance is only ADDED to at posting ● [app/cbl/CBTRN02C.cbl:403-413] [app/cbl/CBTRN02C.cbl:547]. Whether the limit is intended to cap cycle spend rather than balance is a business decision ○ (Q below).
- Equality passes both checks: a transaction that exactly exhausts the credit limit is accepted, and one received exactly on the expiration date is accepted ● [app/cbl/CBTRN02C.cbl:407] [app/cbl/CBTRN02C.cbl:414].

### Posting — `2000-POST-TRANSACTION` (money path)

1. Copy the daily record into the transaction record, verbatim MOVEs: `DALYTRAN-ID→TRAN-ID`, `DALYTRAN-TYPE-CD→TRAN-TYPE-CD`, `DALYTRAN-CAT-CD→TRAN-CAT-CD`, `DALYTRAN-SOURCE→TRAN-SOURCE`, `DALYTRAN-DESC→TRAN-DESC`, `DALYTRAN-AMT→TRAN-AMT`, `DALYTRAN-MERCHANT-ID→TRAN-MERCHANT-ID`, `DALYTRAN-MERCHANT-NAME→TRAN-MERCHANT-NAME`, `DALYTRAN-MERCHANT-CITY→TRAN-MERCHANT-CITY`, `DALYTRAN-MERCHANT-ZIP→TRAN-MERCHANT-ZIP`, `DALYTRAN-CARD-NUM→TRAN-CARD-NUM`, `DALYTRAN-ORIG-TS→TRAN-ORIG-TS` ● [app/cbl/CBTRN02C.cbl:425-436]. `TRAN-ID` is NOT generated — it is the input id verbatim ● [app/cbl/CBTRN02C.cbl:425].
2. `PERFORM Z-GET-DB2-FORMAT-TIMESTAMP`; `MOVE DB2-FORMAT-TS TO TRAN-PROC-TS` — processing timestamp = the run's current time, `YYYY-MM-DD-HH.MM.SS.mm0000` ● [app/cbl/CBTRN02C.cbl:437-438] [app/cbl/CBTRN02C.cbl:692-705].
3. `PERFORM 2700-UPDATE-TCATBAL` — transaction-category balance first ● [app/cbl/CBTRN02C.cbl:440].
4. `PERFORM 2800-UPDATE-ACCOUNT-REC` — then account master ● [app/cbl/CBTRN02C.cbl:441].
5. `PERFORM 2900-WRITE-TRANSACTION-FILE` — then the transaction master record ● [app/cbl/CBTRN02C.cbl:442].
   - Ordering: the transaction is written LAST, after both balances are already updated; a failure at step 5 abends the run with the two balance updates committed (VSAM writes are immediate, no rollback) ◐ [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:562-578] [app/cbl/CBTRN02C.cbl:707-711].
   ▲ anomaly-candidate: no atomicity across the three postings — an abend anywhere mid-file leaves earlier transactions fully posted and the failing record's balances updated without a master record; no checkpoint/restart ◐ [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:707-711].

### `2700-UPDATE-TCATBAL` — transaction-category balance (create-or-update)

- Build key: `XREF-ACCT-ID→FD-TRANCAT-ACCT-ID`, `DALYTRAN-TYPE-CD→FD-TRANCAT-TYPE-CD`, `DALYTRAN-CAT-CD→FD-TRANCAT-CD`; reset `WS-CREATE-TRANCAT-REC='N'` ● [app/cbl/CBTRN02C.cbl:469-473].
- `READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD`; INVALID KEY → DISPLAY 'TCATBAL record not found for key : … Creating.' + `WS-CREATE-TRANCAT-REC='Y'` ● [app/cbl/CBTRN02C.cbl:474-479]. Status accepted: `'00' OR '23'`; anything else abends ● [app/cbl/CBTRN02C.cbl:481-493].
- Create branch `2700-A`: `INITIALIZE TRAN-CAT-BAL-RECORD`, re-MOVE the three key fields, `ADD DALYTRAN-AMT TO TRAN-CAT-BAL` (so a new row starts at the transaction amount), `WRITE FD-TRAN-CAT-BAL-RECORD` ● [app/cbl/CBTRN02C.cbl:503-524].
- Update branch `2700-B`: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`; `REWRITE FD-TRAN-CAT-BAL-RECORD FROM TRAN-CAT-BAL-RECORD` ● [app/cbl/CBTRN02C.cbl:526-542].
- `TRAN-CAT-BAL-RECORD` (CVTRA01Y, 50-byte) is declared outside this packet ○; this program's own FD is `FD-TRAN-CAT-BAL-RECORD` (key 17 bytes + data 33) ● [app/cbl/CBTRN02C.cbl:91-97]. This is the same KSDS the interest-calculation unit reads sequentially to accrue interest ● (cross-unit: canonical ledger `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`).
- Neither `ADD` has `ON SIZE ERROR`; overflow past the signed 2-decimal balance field leaves the destination undefined and execution continues ● [app/cbl/CBTRN02C.cbl:508] [app/cbl/CBTRN02C.cbl:527]. The `TRAN-CAT-BAL` PIC lives in `CVTRA01Y`, declared outside this packet ○ (canonical ledger: `PIC S9(09)V99`).
  ▲ anomaly-candidate: money adds without `ON SIZE ERROR` (D4 overflow silently continues) ● [app/cbl/CBTRN02C.cbl:508] [app/cbl/CBTRN02C.cbl:527] [app/cbl/CBTRN02C.cbl:547-552].

### `2800-UPDATE-ACCOUNT-REC` — account master update

- Verbatim: `ADD DALYTRAN-AMT TO ACCT-CURR-BAL`; `IF DALYTRAN-AMT >= 0 ADD DALYTRAN-AMT TO ACCT-CURR-CYC-CREDIT ELSE ADD DALYTRAN-AMT TO ACCT-CURR-CYC-DEBIT`; `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD` ● [app/cbl/CBTRN02C.cbl:545-554].
- Sign convention: positive amounts increase the balance and the cycle-CREDIT counter; negative amounts reduce the balance and make cycle-DEBIT more negative ◐ [app/cbl/CBTRN02C.cbl:547-552]. This is consistent with the overlimit formula `ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` (subtracting a negative debit adds the debited magnitude) ◐ [app/cbl/CBTRN02C.cbl:403-405].
- The `REWRITE` has an `INVALID KEY` branch that sets reason **109** 'ACCOUNT RECORD NOT FOUND' ● [app/cbl/CBTRN02C.cbl:554-559] — but no code ever reads reason 109: the post/reject decision was made before posting ● [app/cbl/CBTRN02C.cbl:211], the reason is reset at the next record ● [app/cbl/CBTRN02C.cbl:208], and `2000-POST-TRANSACTION` proceeds to `2900-WRITE-TRANSACTION-FILE` unconditionally ● [app/cbl/CBTRN02C.cbl:440-442]. Whole program read: `WS-VALIDATION-FAIL-REASON` is referenced only at [211] and inside 1500-A/1500-B.
  ▲ anomaly-candidate: failed account REWRITE is silently swallowed — the transaction-category balance is already updated, the transaction is still written to the master, no reject record and no abend (D7 silent fallback on the money path) ● [app/cbl/CBTRN02C.cbl:554-559] [app/cbl/CBTRN02C.cbl:440-442].
  ▲ anomaly-candidate: reason 109 is set but never read — flag dead on arrival (D8) ● [app/cbl/CBTRN02C.cbl:556].
- The failure message 'ACCOUNT RECORD NOT FOUND' is wrong for a REWRITE of a record validated earlier ● [app/cbl/CBTRN02C.cbl:557-558].

### `2900-WRITE-TRANSACTION-FILE` — transaction master

- `WRITE FD-TRANFILE-REC FROM TRAN-RECORD`; error (e.g. duplicate prime key `FD-TRANS-ID`, status 22) → DISPLAY 'ERROR WRITING TO TRANSACTION FILE' + abend ● [app/cbl/CBTRN02C.cbl:562-578].
  ▲ anomaly-candidate: `TRAN-ID` is taken verbatim from the input and is the master's prime key; one duplicate transaction id in the daily file aborts the whole run mid-file after balances for prior records were already updated — no per-record rejection (D2/D7) ● [app/cbl/CBTRN02C.cbl:425] [app/cbl/CBTRN02C.cbl:562-578].

### `2500-WRITE-REJECT-REC` — daily rejects

- `MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA`; `MOVE WS-VALIDATION-TRAILER TO VALIDATION-TRAILER`; `WRITE FD-REJS-RECORD FROM REJECT-RECORD`; write error → abend ● [app/cbl/CBTRN02C.cbl:446-465]. Reject = 350-byte original record + 80-byte trailer (4-byte reason + 76-byte description) ● [app/cbl/CBTRN02C.cbl:176-182]. Output: new generation `AWS.M2.CARDDEMO.DALYREJS(+1)`, `RECFM=F,LRECL=430` ● [app/jcl/POSTTRAN.jcl:34-38] — 350+80 = 430 ◐ arithmetic ● layout [app/cbl/CBTRN02C.cbl:82-84].

### `Z-GET-DB2-FORMAT-TIMESTAMP`

- `MOVE FUNCTION CURRENT-DATE TO COBOL-TS` (21-byte decomposition `COB-YYYY…COB-REST`) then reassembled into `DB2-FORMAT-TS PIC X(26)` as 'YYYY-MM-DD-HH.MM.SS.mm' + `DB2-REST = '0000'` ● [app/cbl/CBTRN02C.cbl:149-174] [app/cbl/CBTRN02C.cbl:692-705]. Redefine fields are named `DB2-STREEP-1/2/3` and `DB2-DOT-1/2/3` ● [app/cbl/CBTRN02C.cbl:160-174]. Despite the DB2 naming, no SQL/DB2 access exists in this program — the string feeds only `TRAN-PROC-TS` ◐ [app/cbl/CBTRN02C.cbl:438].

### Counters and exit codes

- `WS-TRANSACTION-COUNT` is incremented for every record read BEFORE validation, so the displayed 'TRANSACTIONS PROCESSED :' includes rejected records; `WS-REJECT-COUNT` counts rejects separately ● [app/cbl/CBTRN02C.cbl:206] [app/cbl/CBTRN02C.cbl:214] [app/cbl/CBTRN02C.cbl:227-228].
  ▲ anomaly-candidate: the 'processed' counter counts input records including rejects — display can mislead ops reconciliation (D8) ◐ [app/cbl/CBTRN02C.cbl:206] [app/cbl/CBTRN02C.cbl:227-228].
- `IF WS-REJECT-COUNT > 0 MOVE 4 TO RETURN-CODE` ● [app/cbl/CBTRN02C.cbl:229-231].

### Error handling

- Same uniform open/read/write/rewrite/close pattern as the interest unit: any non-tolerated file status → DISPLAY + `9910-DISPLAY-IO-STATUS` + `9999-ABEND-PROGRAM` (`CALL 'CEE3ABD'`, ABCODE 999 — the program's only external call) ● [app/cbl/CBTRN02C.cbl:707-711] [app/cbl/CBTRN02C.cbl:714-727].
- `9300-DALYREJS-CLOSE` tests `DALYREJS-STATUS` but on failure DISPLAYs 'ERROR CLOSING DAILY REJECTS FILE' and moves `XREFFILE-STATUS` — wrong variable in both message and decode ● [app/cbl/CBTRN02C.cbl:637-653].
  ▲ anomaly-candidate: close-error diagnostics for the rejects file report the xref file's status (D7 misleading diagnostics) ● [app/cbl/CBTRN02C.cbl:648-649].
- The record-echo DISPLAYs present in `CBTRN01C` are commented out here (`* DISPLAY DALYTRAN-RECORD` etc.) ● [app/cbl/CBTRN02C.cbl:207] [app/cbl/CBTRN02C.cbl:349] [app/cbl/CBTRN02C.cbl:381] [app/cbl/CBTRN02C.cbl:389] [app/cbl/CBTRN02C.cbl:401-402] [app/cbl/CBTRN02C.cbl:449] [app/cbl/CBTRN02C.cbl:704].
- Identifier reuse: `FD-CUST-DATA` X(334)/X(491) and `FD-ACCT-DATA` X(334)/X(289) duplicated across FD records exactly as in `CBTRN01C` ● [app/cbl/CBTRN02C.cbl:69] [app/cbl/CBTRN02C.cbl:74] [app/cbl/CBTRN02C.cbl:89].
- Version stamp 'CardDemo_v2.0-25-gdb72e6b-235 Date: 2025-04-29' ● [app/cbl/CBTRN02C.cbl:730].

### Worked example (money path, arithmetic derived ◐ from the anchored formulas)

Input record: `DALYTRAN-AMT = 000000025.00`, type '01', cat '0001', account (via xref) with `ACCT-CREDIT-LIMIT = 002000.00`, `ACCT-CURR-CYC-CREDIT = 000000100.00`, `ACCT-CURR-CYC-DEBIT = -000000050.00` (a 50.00 debit recorded as negative), `ACCT-CURR-BAL = 0000001500.00` (CVACT01Y field declarations outside packet ○):

- Overlimit: `WS-TEMP-BAL = 100.00 - (-50.00) + 25.00 = 175.00`; `2000.00 >= 175.00` → pass ● formula [app/cbl/CBTRN02C.cbl:403-407].
- TCATBAL row (acct, '01', '0001') exists with `TRAN-CAT-BAL = 000000500.00` → `500.00 + 25.00 = 525.00`, REWRITE ● [app/cbl/CBTRN02C.cbl:527-528]. If the row were missing: create with balance 25.00 ● [app/cbl/CBTRN02C.cbl:504-510].
- Account: `ACCT-CURR-BAL = 1500.00 + 25.00 = 1525.00`; amount ≥ 0 → `ACCT-CURR-CYC-CREDIT = 100.00 + 25.00 = 125.00`; REWRITE ● [app/cbl/CBTRN02C.cbl:547-554].
- Master: `TRAN-ID` ← input id, `TRAN-PROC-TS` ← run time, WRITE ● [app/cbl/CBTRN02C.cbl:425] [app/cbl/CBTRN02C.cbl:437-438] [app/cbl/CBTRN02C.cbl:564].
- Negative amount (e.g. -10.00 refund): balance `1500.00 - 10.00 = 1490.00`, `ACCT-CURR-CYC-DEBIT = -50.00 + (-10.00) = -60.00` ◐ [app/cbl/CBTRN02C.cbl:547-552].

---

## app/cpy/CVTRA05Y.cpy — transaction record

- Role: "Data-structure for TRANsaction record (RECLN = 350)" ● [app/cpy/CVTRA05Y.cpy:2]; COPY'd into both `CBTRN01C` ● [app/cbl/CBTRN01C.cbl:124] and `CBTRN02C` ● [app/cbl/CBTRN02C.cbl:107].
- Layout `TRAN-RECORD` (verbatim, 14 fields + filler = 350 bytes ◐ arithmetic): `TRAN-ID PIC X(16)`, `TRAN-TYPE-CD PIC X(02)`, `TRAN-CAT-CD PIC 9(04)`, `TRAN-SOURCE PIC X(10)`, `TRAN-DESC PIC X(100)`, `TRAN-AMT PIC S9(09)V99`, `TRAN-MERCHANT-ID PIC 9(09)`, `TRAN-MERCHANT-NAME PIC X(50)`, `TRAN-MERCHANT-CITY PIC X(50)`, `TRAN-MERCHANT-ZIP PIC X(10)`, `TRAN-CARD-NUM PIC X(16)`, `TRAN-ORIG-TS PIC X(26)`, `TRAN-PROC-TS PIC X(26)`, `FILLER PIC X(20)` ● [app/cpy/CVTRA05Y.cpy:4-18].
- Field offsets (1-based, ◐ arithmetic): `TRAN-PROC-TS` occupies bytes 305-330 — the master's alternate index is defined at `KEYS(26 304)` (0-based displacement 304, length 26) i.e. exactly on `TRAN-PROC-TS`, matching the JCL comment "CREATE ALTERNATE INDEX ON PROCESSED TIMESTAMP" ● [app/jcl/TRANFILE.jcl:77] [app/jcl/TRANFILE.jcl:84] [app/jcl/TRANIDX.jcl:20] [app/jcl/TRANIDX.jcl:27] [app/cpy/CVTRA05Y.cpy:4-18].

## app/cpy/CVTRA06Y.cpy — daily transaction record

- Role: "Data-structure for DALYTRANsaction record (RECLN = 350)" (source spelling preserved) ● [app/cpy/CVTRA06Y.cpy:2]; COPY'd into both programs ● [app/cbl/CBTRN01C.cbl:99] [app/cbl/CBTRN02C.cbl:102].
- Layout `DALYTRAN-RECORD`: identical field-by-field to `TRAN-RECORD` with `DALYTRAN-` prefixes (`DALYTRAN-ID PIC X(16)` … `DALYTRAN-PROC-TS PIC X(26)`, `FILLER PIC X(20)`), 350 bytes ● [app/cpy/CVTRA06Y.cpy:4-18].
- `DALYTRAN-PROC-TS` exists on the input layout but is never moved to `TRAN-PROC-TS` — the posting program overwrites the processing timestamp with run time; orig timestamp is the only one copied ● [app/cbl/CBTRN02C.cbl:436-438].

## app/jcl/COMBTRAN.jcl — combine transactions job

- Job `//COMBTRAN JOB 'COMBINE TRANSACTIONS'` ● [app/jcl/COMBTRAN.jcl:1]; purpose comment "Sort current transaction file and system generated transactions" ● [app/jcl/COMBTRAN.jcl:19-21].
- STEP05R `EXEC PGM=SORT`: SORTIN concatenates `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` and `AWS.M2.CARDDEMO.SYSTRAN(0)` (both DISP=SHR) ● [app/jcl/COMBTRAN.jcl:22-26]; SYMNAMES symbol `TRAN-ID,1,16,CH` ● [app/jcl/COMBTRAN.jcl:27-28]; `SORT FIELDS=(TRAN-ID,A)` ● [app/jcl/COMBTRAN.jcl:29-31]; SORTOUT → new generation `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)`, `DCB=(*.SORTIN)` ● [app/jcl/COMBTRAN.jcl:33-37].
- STEP10 `EXEC PGM=IDCAMS`: `REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` — copies COMBINED(+1) into `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` ● [app/jcl/COMBTRAN.jcl:41-48].
- The producer of `TRANSACT.BKUP(0)` is outside this packet ○; `SYSTRAN(0)` is the generation the interest-calculation unit writes (`INTCALC` creates `(+1)`) ◐ cross-unit [app/jcl/COMBTRAN.jcl:25-26].

## app/jcl/DALYREJS.jcl — rejects GDG definition job

- Job `//DALYREJS JOB 'DEF GDG FOR REJS'` ● [app/jcl/DALYREJS.jcl:1].
- Single step IDCAMS: `DEFINE GENERATIONDATAGROUP (NAME(AWS.M2.CARDDEMO.DALYREJS) LIMIT(5) SCRATCH)` ● [app/jcl/DALYREJS.jcl:21-28] — only 5 reject generations retained, older ones scratched (SPACE management) ◐.
- The comment above the step reads "DELETE TRANSACATION MASTER VSAM FILE IF ONE ALREADY EXISTS" — copy-paste from TRANFILE.jcl; it does not describe this job ● [app/jcl/DALYREJS.jcl:19-21].
  ▲ anomaly-candidate: misleading job comment (describes deleting the transaction master, actual content defines the rejects GDG) ● [app/jcl/DALYREJS.jcl:19-28].

## app/jcl/POSTTRAN.jcl — posting run job

- Job `//POSTTRAN JOB 'POSTTRAN'`; single step `STEP15 EXEC PGM=CBTRN02C` (no PARM) ● [app/jcl/POSTTRAN.jcl:1-2] [app/jcl/POSTTRAN.jcl:23]; comment "Process and load daily transaction file and create transaction category balance and update transaction master vsam" ● [app/jcl/POSTTRAN.jcl:19-22].
- `STEPLIB DD DISP=SHR, DSN=AWS.M2.CARDDEMO.LOADLIB`; SYSPRINT/SYSOUT to `SYSOUT=*` ● [app/jcl/POSTTRAN.jcl:24-27].
- DDs: `TRANFILE` → `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (DISP=SHR) ● [app/jcl/POSTTRAN.jcl:28-29]; `DALYTRAN` → `AWS.M2.CARDDEMO.DALYTRAN.PS` (DISP=SHR) ● [app/jcl/POSTTRAN.jcl:30-31]; `XREFFILE` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` ● [app/jcl/POSTTRAN.jcl:32-33]; `DALYREJS` → new generation `AWS.M2.CARDDEMO.DALYREJS(+1)`, `RECFM=F,LRECL=430,BLKSIZE=0` ● [app/jcl/POSTTRAN.jcl:34-38]; `ACCTFILE` → `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` ● [app/jcl/POSTTRAN.jcl:39-40]; `TCATBALF` → `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` ● [app/jcl/POSTTRAN.jcl:41-42].
- The producer of `AWS.M2.CARDDEMO.DALYTRAN.PS` (the daily transaction input) is outside this packet ○.

## app/jcl/TRANFILE.jcl — transaction master provisioning job

- Job `//TRANFILE JOB 'DEFINE TRANSACTION MASTER'` ● [app/jcl/TRANFILE.jcl:1].
- CLCIFIL step (`EXEC PGM=SDSF`): closes the files in CICS region CICSAWSA via `/F CICSAWSA,'CEMT SET FIL(TRANSACT ) CLO'` and `FIL(CXACAIX ) CLO` ● [app/jcl/TRANFILE.jcl:19-28] — the transaction master is shared with a CICS region ◐.
- STEP05 IDCAMS: `DELETE AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS CLUSTER` then `DELETE AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX ALTERNATEINDEX`, each followed by `IF MAXCC LE 08 THEN SET MAXCC = 0` (missing cluster is not fatal) ● [app/jcl/TRANFILE.jcl:32-41].
- STEP10 IDCAMS: `DEFINE CLUSTER (NAME(AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS) CYLINDERS(1 5) VOLUMES(AWSHJ1) KEYS(16 0) RECORDSIZE(350 350) SHAREOPTIONS(2 3) ERASE INDEXED)` with explicit DATA and INDEX components ● [app/jcl/TRANFILE.jcl:46-62]. Prime key 16 bytes at displacement 0 = `TRAN-ID` ◐ arithmetic ● [app/cpy/CVTRA05Y.cpy:5] [app/jcl/TRANFILE.jcl:53]. `SHAREOPTIONS(2 3)` = cross-region shareable, integrity not enforced across regions ◐ [app/jcl/TRANFILE.jcl:55].
  ▲ anomaly-candidate: posting (batch) and CICS share the master KSDS with SHAREOPTIONS(2 3) while `CBTRN02C` does read-then-REWRITE without any VSAM record locking — concurrent CICS updates between the validation read and the posting rewrite are not detected (D2) ◐ [app/jcl/TRANFILE.jcl:55] [app/cbl/CBTRN02C.cbl:395] [app/cbl/CBTRN02C.cbl:554].
- STEP15 IDCAMS: `REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` from `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` into the new KSDS ● [app/jcl/TRANFILE.jcl:67-75] — initial seed is a DIFFERENT dataset from the daily `DALYTRAN.PS` ● [app/jcl/POSTTRAN.jcl:30-31].
- STEP20 IDCAMS: `DEFINE ALTERNATEINDEX (NAME(AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX) RELATE(…KSDS) KEYS(26 304) NONUNIQUEKEY UPGRADE RECORDSIZE(350,350) …)` ● [app/jcl/TRANFILE.jcl:79-91] — alternate key = processed timestamp, non-unique, maintained on update (UPGRADE) ◐.
- STEP25 IDCAMS: `DEFINE PATH (NAME(AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH) PATHENTRY(AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX))` ● [app/jcl/TRANFILE.jcl:96-101].
- STEP30 IDCAMS: `BLDINDEX INDATASET(…KSDS) OUTDATASET(…AIX)` ● [app/jcl/TRANFILE.jcl:106-111].
- OPCIFIL step (SDSF): re-opens the CICS files (`CEMT SET FIL(TRANSACT ) OPE`, `FIL(CXACAIX ) OPE`) ● [app/jcl/TRANFILE.jcl:113-122]. Comment typo "Opem files in CICS region" preserved ● [app/jcl/TRANFILE.jcl:113-114].

## app/jcl/TRANIDX.jcl — standalone AIX rebuild job

- Job `//TRANIDX JOB 'Define AIX on Transaction Master'` ● [app/jcl/TRANIDX.jcl:1].
- Three IDCAMS steps identical in content to TRANFILE.jcl STEP20/25/30: DEFINE ALTERNATEINDEX (`KEYS(26 304) NONUNIQUEKEY UPGRADE RECORDSIZE(350,350)`) ● [app/jcl/TRANIDX.jcl:22-34], DEFINE PATH ● [app/jcl/TRANIDX.jcl:39-44], BLDINDEX ● [app/jcl/TRANIDX.jcl:49-54] — rebuilds the processed-timestamp AIX on an existing master cluster without deleting it ◐.

---

## Anomaly hunt — per-class verdicts (all 12 classes inspected)

Instantiation used: COBOL/mainframe column of `references/anomaly-checklist.md` (VSAM read-then-REWRITE counters, control-break EOF flush, WHEN OTHER/INVALID KEY swallows, JCL secrets, batch authorization boundaries), with `references/anomaly-patterns.json` patterns (D1, D6, D8, S2 = manual classes, found by reading — both critical programs read end to end).

| Class | Verdict |
|---|---|
| D1 unreachable/dead | FINDINGS: `CBTRN01C` is not executed by any JCL in the packet ● [app/jcl/POSTTRAN.jcl:23] [app/cbl/CBTRN01C.cbl:23]; three of its six opened files are never read ● [app/cbl/CBTRN01C.cbl:273] [app/cbl/CBTRN01C.cbl:309] [app/cbl/CBTRN01C.cbl:345]; redundant always-true `IF flag = 'N'` guards inside test-before `PERFORM UNTIL` loops in both programs ◐ [app/cbl/CBTRN01C.cbl:165] [app/cbl/CBTRN02C.cbl:203]; `DALYTRAN-PROC-TS` field never used ● [app/cpy/CVTRA06Y.cpy:17]. Confidence ● for the unused files (whole program read), ◐ for the scheduling claim (packet-scope only). |
| D2 non-atomic counters/IDs | FINDING: read-validate-then-REWRITE on shared VSAM (account master, TCATBALF) with no locking; master cluster `SHAREOPTIONS(2 3)` and a CICS co-user evidenced by the CEMT close/open steps — the overlimit check can be stale under concurrency ◐ [app/cbl/CBTRN02C.cbl:395-413] [app/cbl/CBTRN02C.cbl:547-554] [app/jcl/TRANFILE.jcl:55] [app/jcl/TRANFILE.jcl:26-27] [app/jcl/TRANFILE.jcl:120-121]. Duplicate `TRAN-ID` input abends the run rather than colliding silently ● [app/cbl/CBTRN02C.cbl:562-578]. |
| D3 stub bodies | FINDINGS: `CBTRN01C`'s stated posting function is absent — display-only, no WRITE/REWRITE (whole program read) ● [app/cbl/CBTRN01C.cbl:5] [app/cbl/CBTRN01C.cbl:156-197]; `* ADD MORE VALIDATIONS HERE` placeholder in `CBTRN02C` ● [app/cbl/CBTRN02C.cbl:377]. |
| D4 hardcoded limits | FINDINGS (documented limits): rejects GDG `LIMIT(5)` — generation 6 scratches the oldest reject set ● [app/jcl/DALYREJS.jcl:26]; daily-rejects output allocated `SPACE=(CYL,(1,1),RLSE)` — one primary cylinder (plus 1-cylinder secondary extents) for a full day's 430-byte rejects; exhausting it fails the reject `WRITE`, whose error path abends the posting run mid-file ● allocation [app/jcl/POSTTRAN.jcl:37], ● reject write performed per record in the posting loop with abend on write error [app/cbl/CBTRN02C.cbl:211-216] [app/cbl/CBTRN02C.cbl:446-465], ◐ for the space-exhaustion→WRITE-failure mechanism (z/OS space semantics); money `ADD`s without `ON SIZE ERROR` past `PIC S9(09)V99` caps (balance undefined, run continues) ● [app/cbl/CBTRN02C.cbl:508] [app/cbl/CBTRN02C.cbl:527] [app/cbl/CBTRN02C.cbl:547-552]; master cluster `CYLINDERS(1 5)` — space exhaustion beyond that abends the posting ● [app/jcl/TRANFILE.jcl:50]; merged-history SORTOUT allocated `SPACE=(CYL,(1,1),RLSE)` — same one-primary-cylinder class for the sorted merge of the full `BKUP(0)`+`SYSTRAN(0)` history ● [app/jcl/COMBTRAN.jcl:36] [app/jcl/COMBTRAN.jcl:23-26]; alternate-index allocation `CYLINDERS(5,1)` — primary/secondary quantities inverted relative to the base cluster's `(1 5)` ● [app/jcl/TRANFILE.jcl:89] [app/jcl/TRANIDX.jcl:32] [app/jcl/TRANFILE.jcl:50]. No loop/array limits. |
| D5 date & century | FINDING: expiration decided by alphanumeric compare `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` — correctness hangs on an undocumented cross-copybook format contract ('YYYY-MM-DD' both sides) ◐ [app/cbl/CBTRN02C.cbl:414-420]; timestamps built from 4-digit-year `CURRENT-DATE` with no century window ● [app/cbl/CBTRN02C.cbl:692-705]. No 2-digit year arithmetic anywhere in the unit ● (whole files read). |
| D6 loop-tail / last-record loss | FINDING: `CBTRN01C` processes the last record a second time (or one garbage iteration on empty input) — post-read guard covers only the DISPLAY, not the lookups ● [app/cbl/CBTRN01C.cbl:164-186]. `CBTRN02C`: checked, the guard wraps all processing, clean EOF ● [app/cbl/CBTRN02C.cbl:205-217]. No control-break aggregation in this unit. |
| D7 silent fallbacks | FINDINGS: failed account `REWRITE` sets reason 109 which nothing reads — posting continues to the master WRITE, balances already updated, no reject, no abend ● [app/cbl/CBTRN02C.cbl:554-559] [app/cbl/CBTRN02C.cbl:440-442]; reason 102 overwritten by 103 when both fail ● [app/cbl/CBTRN02C.cbl:407-420]; 'TRANSACTIONS PROCESSED' counter includes rejects ◐ [app/cbl/CBTRN02C.cbl:206] [app/cbl/CBTRN02C.cbl:227-228]; wrong-variable close diagnostics in both programs ● [app/cbl/CBTRN01C.cbl:372-373] [app/cbl/CBTRN02C.cbl:648-649]. No `WHEN OTHER` swallowers found ● (whole files read). |
| D8 dead/contradictory logic | FINDINGS: reason 109 set but never read ● [app/cbl/CBTRN02C.cbl:556]; always-true inner guards (duplicate condition, no effect) ◐ [app/cbl/CBTRN01C.cbl:165] [app/cbl/CBTRN02C.cbl:203]; `WS-ACCT-READ-STATUS`/`WS-XREF-READ-STATUS` are read and used, no orphan flags in `CBTRN01C` ● (whole program read); `CBTRN02C` has no set-but-never-read flag besides 109 ● (whole program read). |
| D9 resource leaks | Checked, none found on normal paths: every OPEN has a matching CLOSE performed in sequence in both programs ● [app/cbl/CBTRN01C.cbl:157-162] [app/cbl/CBTRN01C.cbl:188-193] [app/cbl/CBTRN02C.cbl:195-200] [app/cbl/CBTRN02C.cbl:221-226]; the abend path (`CEE3ABD`) terminates without close, which is process teardown, not a leak ◐ [app/cbl/CBTRN02C.cbl:707-711]. |
| S1 plaintext secrets | Checked, none found: no passwords/keys/tokens in any of the nine packet files ● (whole files read); SDSF CICS commands carry no credentials ● [app/jcl/TRANFILE.jcl:26-27] [app/jcl/TRANFILE.jcl:120-121]. |
| S2 authorization gaps | No authorization or role check exists anywhere in the unit's programs or JCL — posting to account masters is guarded only by z/OS dataset/job security, which is not visible in the packet ○ [app/cbl/CBTRN02C.cbl:193-234] [app/jcl/POSTTRAN.jcl:1-42]. Batch jobs have no in-code auth by design ◐; recorded as a rewrite-scope question rather than an in-packet gap finding. |
| S3 injection / unvalidated input | FINDING: the daily transaction record is trusted — no format/length/numeric validation before `DALYTRAN-AMT` (PIC S9(09)V99) feeds `ADD`/`COMPUTE` ● [app/cpy/CVTRA06Y.cpy:10] [app/cbl/CBTRN02C.cbl:403-405] [app/cbl/CBTRN02C.cbl:508] [app/cbl/CBTRN02C.cbl:527] [app/cbl/CBTRN02C.cbl:547]; a malformed input record can raise a data exception on the money path ◐. No EXEC SQL, no command string building, SORT symbols are fixed literals ● [app/jcl/COMBTRAN.jcl:27-30]. |
