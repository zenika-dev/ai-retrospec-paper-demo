# transaction-posting — analysis

Unit: `transaction-posting` (Protocol A comparative run). Single packet
`transaction-posting.p1`; the two CRITICAL money-movement programs were read
end to end. Anchors are relative to the repo root.

| Program | Role (stated) | Role (observed) |
|---|---|---|
| `CBTRN01C` [app/cbl/CBTRN01C.cbl:4] | "Post the records from daily transaction file" | read-only validation/lookup; opens 6 files but performs **no** WRITE/REWRITE of balances or the transaction file [app/cbl/CBTRN01C.cbl:155-197] ◐ |
| `CBTRN02C` [app/cbl/CBTRN02C.cbl:4] | "Post the records from daily transaction file" | full validate + post: updates account and category balances, writes transaction master, writes rejects [app/cbl/CBTRN02C.cbl:194-234] ● |

Both headers carry the identical `Function` line [app/cbl/CBTRN01C.cbl:5]
[app/cbl/CBTRN02C.cbl:5] despite markedly different behavior; the two are a
validation stub (01C) and the real poster (02C) for the same daily feed
◐.

---

## CBTRN01C.cbl

### Files handled (FILE-CONTROL)
- `DALYTRAN-FILE` → `DALYTRAN`, SEQUENTIAL, INPUT [app/cbl/CBTRN01C.cbl:29-32]
- `CUSTOMER-FILE` → `CUSTFILE`, INDEXED, key `FD-CUST-ID` [app/cbl/CBTRN01C.cbl:34-38]
- `XREF-FILE` → `XREFFILE`, INDEXED, key `FD-XREF-CARD-NUM` [app/cbl/CBTRN01C.cbl:40-44]
- `CARD-FILE` → `CARDFILE`, INDEXED, key `FD-CARD-NUM` [app/cbl/CBTRN01C.cbl:46-50]
- `ACCOUNT-FILE` → `ACCTFILE`, INDEXED, key `FD-ACCT-ID` [app/cbl/CBTRN01C.cbl:52-56]
- `TRANSACT-FILE` → `TRANFILE`, INDEXED, key `FD-TRANS-ID`, opened **INPUT** [app/cbl/CBTRN01C.cbl:58-62][app/cbl/CBTRN01C.cbl:345]

FD wrappers (coarse: id + opaque data): `FD-TRAN-RECORD`, `FD-CUSTFILE-REC`,
`FD-XREFFILE-REC`, `FD-CARDFILE-REC`, `FD-ACCTFILE-REC`, `FD-TRANFILE-REC`
[app/cbl/CBTRN01C.cbl:66-94].

### Algorithm (MAIN-PARA)
1. DISPLAY start banner [app/cbl/CBTRN01C.cbl:156].
2. Open all six files, in order 0000→0500; any non-`00` status abends [app/cbl/CBTRN01C.cbl:157-162][app/cbl/CBTRN01C.cbl:252-359].
3. Loop `PERFORM UNTIL END-OF-DAILY-TRANS-FILE = 'Y'` [app/cbl/CBTRN01C.cbl:164]:
   1. `1000-DALYTRAN-GET-NEXT` — READ the daily file; `00`→AOK, `10`→EOF, else abend [app/cbl/CBTRN01C.cbl:202-225].
   2. DISPLAY the record [app/cbl/CBTRN01C.cbl:168].
   3. `MOVE DALYTRAN-CARD-NUM TO XREF-CARD-NUM` then `2000-LOOKUP-XREF` [app/cbl/CBTRN01C.cbl:171-172].
   4. `2000-LOOKUP-XREF` — READ `XREF-FILE` into `CARD-XREF-RECORD` keyed by `FD-XREF-CARD-NUM`; INVALID KEY → `WS-XREF-READ-STATUS = 4` [app/cbl/CBTRN01C.cbl:227-239].
   5. If XREF found, `MOVE XREF-ACCT-ID TO ACCT-ID` then `3000-READ-ACCOUNT`; on miss DISPLAY "ACCOUNT … NOT FOUND" [app/cbl/CBTRN01C.cbl:173-179].
   6. `3000-READ-ACCOUNT` — READ `ACCOUNT-FILE` into `ACCOUNT-RECORD` keyed by `FD-ACCT-ID`; INVALID KEY → `WS-ACCT-READ-STATUS = 4` [app/cbl/CBTRN01C.cbl:241-250].
   7. If XREF not found, DISPLAY "CARD NUMBER … COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-…" [app/cbl/CBTRN01C.cbl:181-183].
4. Close all six files (9000→9500) [app/cbl/CBTRN01C.cbl:188-193].
5. GOBACK [app/cbl/CBTRN01C.cbl:197].

### Error / edge handling
- Every open failure, read failure (other than EOF), and close failure funnels to `Z-ABEND-PROGRAM` → `CALL 'CEE3ABD'` with `ABCODE=999`, `TIMING=0` [app/cbl/CBTRN01C.cbl:469-473].
- `Z-DISPLAY-IO-STATUS` pretty-prints numeric and non-numeric (SNA) file-status codes [app/cbl/CBTRN01C.cbl:476-489].

### Money / id / date computations
- **None.** CBTRN01C computes no balances, dates, or ids; it only validates that a card maps to an account. (No `COMPUTE`, no `ADD … TO` of monetary fields.) ●

### ▲ anomaly-candidate notes (for interpret)
- ▲ anomaly-candidate: program is titled a *poster* but never writes; `CUSTOMER-FILE`, `CARD-FILE` (opened [app/cbl/CBTRN01C.cbl:271-323]) and `TRANSACT-FILE` (opened INPUT [app/cbl/CBTRN01C.cbl:343-358]) are never read or written in the main loop — dead file opens (D3/D9) [app/cbl/CBTRN01C.cbl:164-186]. ◐
- ▲ anomaly-candidate: un-verifiable transactions are *displayed and skipped* with no reject record and no return-code (contrast 02C, which writes rejects and sets `RETURN-CODE=4`) (D7 silent fallback) [app/cbl/CBTRN01C.cbl:180-184]. ◐

---

## CBTRN02C.cbl

### Files handled (FILE-CONTROL)
- `DALYTRAN-FILE` → `DALYTRAN`, SEQUENTIAL INPUT [app/cbl/CBTRN02C.cbl:29-32]
- `TRANSACT-FILE` → `TRANFILE`, INDEXED, key `FD-TRANS-ID`, opened **OUTPUT** [app/cbl/CBTRN02C.cbl:34-38][app/cbl/CBTRN02C.cbl:256]
- `XREF-FILE` → `XREFFILE`, INDEXED, key `FD-XREF-CARD-NUM` [app/cbl/CBTRN02C.cbl:40-44]
- `DALYREJS-FILE` → `DALYREJS`, SEQUENTIAL, opened **OUTPUT** [app/cbl/CBTRN02C.cbl:46-49][app/cbl/CBTRN02C.cbl:293]
- `ACCOUNT-FILE` → `ACCTFILE`, INDEXED, key `FD-ACCT-ID`, opened **I-O** [app/cbl/CBTRN02C.cbl:51-55][app/cbl/CBTRN02C.cbl:311]
- `TCATBAL-FILE` → `TCATBALF`, INDEXED, key `FD-TRAN-CAT-KEY`, opened **I-O** [app/cbl/CBTRN02C.cbl:57-61][app/cbl/CBTRN02C.cbl:329]

FD wrappers: `FD-TRAN-RECORD` [app/cbl/CBTRN02C.cbl:66-69], `FD-TRANFILE-REC`
[app/cbl/CBTRN02C.cbl:71-74], `FD-XREFFILE-REC` [app/cbl/CBTRN02C.cbl:76-79],
`FD-REJS-RECORD` (350 + 80) [app/cbl/CBTRN02C.cbl:81-84], `FD-ACCTFILE-REC`
[app/cbl/CBTRN02C.cbl:86-89], `FD-TRAN-CAT-BAL-RECORD` [app/cbl/CBTRN02C.cbl:91-97].

Status items: `DALYTRAN-STATUS`, `TRANFILE-STATUS`, `XREFFILE-STATUS`,
`DALYREJS-STATUS`, `ACCTFILE-STATUS`, `TCATBALF-STATUS`
[app/cbl/CBTRN02C.cbl:102-129].

Control working-storage: `APPL-RESULT`/`APPL-AOK`(0)/`APPL-EOF`(16)
[app/cbl/CBTRN02C.cbl:142-144]; `END-OF-FILE` [app/cbl/CBTRN02C.cbl:146];
`COBOL-TS`/`DB2-FORMAT-TS` [app/cbl/CBTRN02C.cbl:150-174]; `REJECT-RECORD`
[app/cbl/CBTRN02C.cbl:176-178]; `WS-VALIDATION-TRAILER` (`WS-VALIDATION-FAIL-REASON`
9(04) + `WS-VALIDATION-FAIL-REASON-DESC` X(76)) [app/cbl/CBTRN02C.cbl:180-182];
`WS-COUNTERS` (`WS-TRANSACTION-COUNT`, `WS-REJECT-COUNT`, `WS-TEMP-BAL` S9(09)V99)
[app/cbl/CBTRN02C.cbl:184-187]; `WS-CREATE-TRANCAT-REC` [app/cbl/CBTRN02C.cbl:189-190].

### Algorithm (main, procedure-division top level)
1. Banner; open: DALYTRAN INPUT, TRANFILE **OUTPUT**, XREF INPUT, DALYREJS
   OUTPUT, ACCT **I-O**, TCATBALF **I-O**; each failure abends [app/cbl/CBTRN02C.cbl:194-200].
2. Loop `PERFORM UNTIL END-OF-FILE = 'Y'` [app/cbl/CBTRN02C.cbl:202]:
   1. `1000-DALYTRAN-GET-NEXT` — READ daily file; `00`/`10`/else → AOK/EOF/abend [app/cbl/CBTRN02C.cbl:345-369].
   2. On success: `ADD 1 TO WS-TRANSACTION-COUNT` [app/cbl/CBTRN02C.cbl:206].
   3. Reset `WS-VALIDATION-FAIL-REASON=0`, `…-DESC=SPACES` [app/cbl/CBTRN02C.cbl:208-209].
   4. `1500-VALIDATE-TRAN` [app/cbl/CBTRN02C.cbl:210].
   5. If reason `= 0`: `2000-POST-TRANSACTION` [app/cbl/CBTRN02C.cbl:212].
      else `ADD 1 TO WS-REJECT-COUNT` + `2500-WRITE-REJECT-REC` [app/cbl/CBTRN02C.cbl:214-215].
3. Close all six files (9000→9500) [app/cbl/CBTRN02C.cbl:221-226].
4. DISPLAY processed/rejected counts; `IF WS-REJECT-COUNT > 0 MOVE 4 TO RETURN-CODE` [app/cbl/CBTRN02C.cbl:227-231].
5. GOBACK [app/cbl/CBTRN02C.cbl:234].

### 1500-VALIDATE-TRAN
1. `1500-A-LOOKUP-XREF` [app/cbl/CBTRN02C.cbl:371, 380-392]: `MOVE DALYTRAN-CARD-NUM TO FD-XREF-CARD-NUM`; READ `XREF-FILE` into `CARD-XREF-RECORD`. INVALID KEY → reason **100** "INVALID CARD NUMBER FOUND"; NOT INVALID → CONTINUE [app/cbl/CBTRN02C.cbl:383-391].
2. If still 0 → `1500-B-LOOKUP-ACCT` [app/cbl/CBTRN02C.cbl:372-376, 393-422]:
   - `MOVE XREF-ACCT-ID TO FD-ACCT-ID`; READ `ACCOUNT-FILE` into `ACCOUNT-RECORD` [app/cbl/CBTRN02C.cbl:394-395].
   - INVALID KEY → reason **101** "ACCOUNT RECORD NOT FOUND" [app/cbl/CBTRN02C.cbl:396-399].
   - NOT INVALID KEY branch (all money checks live here):
     - `COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` [app/cbl/CBTRN02C.cbl:403-405].
       - **Worked example:** `ACCT-CURR-CYC-CREDIT=1000.00`, `ACCT-CURR-CYC-DEBIT=-200.00` (debits stored signed-negative, see 2800), `DALYTRAN-AMT=+150.00` → `WS-TEMP-BAL = 1000.00 - (-200.00) + 150.00 = 1350.00`. ●
     - `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL` ok, else reason **102** "OVERLIMIT TRANSACTION" [app/cbl/CBTRN02C.cbl:407-413].
     - `IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` ok, else reason **103** "TRANSACTION RECEIVED AFTER ACCT EXPIRATION" [app/cbl/CBTRN02C.cbl:414-420].
   - Note: the 102-check and 103-check are two **independent** sequential IF/ELSEs; if both fail, the 103 branch writes last, so reason ends at **103** [app/cbl/CBTRN02C.cbl:407-420]. ◐
3. Comment `* ADD MORE VALIDATIONS HERE` marks the extension point [app/cbl/CBTRN02C.cbl:377].

### 2000-POST-TRANSACTION (builds `TRAN-RECORD` from CVTRA05Y)
1. Field-by-field MOVE of `DALYTRAN-*` → `TRAN-*`: `TRAN-ID`, `TRAN-TYPE-CD`, `TRAN-CAT-CD`, `TRAN-SOURCE`, `TRAN-DESC`, `TRAN-AMT`, `TRAN-MERCHANT-ID/NAME/CITY/ZIP`, `TRAN-CARD-NUM`, `TRAN-ORIG-TS` [app/cbl/CBTRN02C.cbl:425-436].
2. `Z-GET-DB2-FORMAT-TIMESTAMP`; `MOVE DB2-FORMAT-TS TO TRAN-PROC-TS` [app/cbl/CBTRN02C.cbl:437-438].
3. `2700-UPDATE-TCATBAL` [app/cbl/CBTRN02C.cbl:440].
4. `2800-UPDATE-ACCOUNT-REC` [app/cbl/CBTRN02C.cbl:441].
5. `2900-WRITE-TRANSACTION-FILE` [app/cbl/CBTRN02C.cbl:442].

### 2700-UPDATE-TCATBAL (category-balance ledger)
1. Build composite key: `FD-TRANCAT-ACCT-ID ← XREF-ACCT-ID`, `FD-TRANCAT-TYPE-CD ← DALYTRAN-TYPE-CD`, `FD-TRANCAT-CD ← DALYTRAN-CAT-CD` [app/cbl/CBTRN02C.cbl:469-471].
2. `MOVE 'N' TO WS-CREATE-TRANCAT-REC`; READ `TCATBAL-FILE` into `TRAN-CAT-BAL-RECORD`; INVALID KEY → DISPLAY + `MOVE 'Y' TO WS-CREATE-TRANCAT-REC` [app/cbl/CBTRN02C.cbl:473-479].
3. Status gate: accept `'00' OR '23'` (23 = record-not-found) as OK, else abend [app/cbl/CBTRN02C.cbl:481-493].
4. Branch: `'Y'` → `2700-A-CREATE-TCATBAL-REC` [app/cbl/CBTRN02C.cbl:496]; else `2700-B-UPDATE-TCATBAL-REC` [app/cbl/CBTRN02C.cbl:498].

- **2700-A-CREATE** [app/cbl/CBTRN02C.cbl:503-524]: `INITIALIZE TRAN-CAT-BAL-RECORD`; set the three key item fields; `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`; `WRITE FD-TRAN-CAT-BAL-RECORD FROM TRAN-CAT-BAL-RECORD` [app/cbl/CBTRN02C.cbl:504-510].
  - **Worked (create):** key absent, `DALYTRAN-AMT=+1234.56` → new `TRAN-CAT-BAL=1234.56`. ●
- **2700-B-UPDATE** [app/cbl/CBTRN02C.cbl:526-542]: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`; `REWRITE FD-TRAN-CAT-BAL-RECORD FROM TRAN-CAT-BAL-RECORD` [app/cbl/CBTRN02C.cbl:527-528].
  - **Worked (update):** existing `TRAN-CAT-BAL=5000.00`, `DALYTRAN-AMT=-99.99` → new `TRAN-CAT-BAL=4900.01`. ●
  - `TRAN-CAT-BAL` is `PIC S9(09)V99` (signed) — the per-category running total can go negative [app/cpy/CVTRA01Y.cpy:9]. ●

### 2800-UPDATE-ACCOUNT-REC (money movement on the account master)
- `ADD DALYTRAN-AMT TO ACCT-CURR-BAL` [app/cbl/CBTRN02C.cbl:547].
- Sign-split of the cycle accumulators [app/cbl/CBTRN02C.cbl:548-552]:
  - `IF DALYTRAN-AMT >= 0 THEN ADD DALYTRAN-AMT TO ACCT-CURR-CYC-CREDIT`
    else `ADD DALYTRAN-AMT TO ACCT-CURR-CYC-DEBIT`.
  - **Worked (credit):** `DALYTRAN-AMT=+1234.56`, `ACCT-CURR-CYC-CREDIT=0.00` → `ACCT-CURR-BAL=1234.56`, `ACCT-CURR-CYC-CREDIT=1234.56`. ●
  - **Worked (debit):** `DALYTRAN-AMT=-99.99` → `ACCT-CURR-BAL` reduced by 99.99; `ACCT-CURR-CYC-DEBIT += -99.99` (debit accumulator holds a **signed negative** running sum). ●
- `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`; INVALID KEY → reason **109** "ACCOUNT RECORD NOT FOUND" [app/cbl/CBTRN02C.cbl:554-559].
- Field types: `ACCT-CURR-BAL`, `ACCT-CREDIT-LIMIT`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT` are all `PIC S9(10)V99` [app/cpy/CVACT01Y.cpy:7,8,13,14]; `ACCT-EXPIRAION-DATE` is `PIC X(10)` (verbatim, note the `EXPIRAION` typo) [app/cpy/CVACT01Y.cpy:11].

### 2900-WRITE-TRANSACTION-FILE
- `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` into `TRANSACT-FILE` (OPENED OUTPUT) [app/cbl/CBTRN02C.cbl:562-579]; any non-`00` status abends.

### 2500-WRITE-REJECT-REC
- `MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA`; `MOVE WS-VALIDATION-TRAILER TO VALIDATION-TRAILER`; `WRITE FD-REJS-RECORD FROM REJECT-RECORD` [app/cbl/CBTRN02C.cbl:446-451].
- `REJECT-RECORD` = `REJECT-TRAN-DATA` X(350) + `VALIDATION-TRAILER` X(80) = **430** bytes, matching the JCL output DD `LRECL=430` [app/cbl/CBTRN02C.cbl:176-178][app/jcl/POSTTRAN.jcl:36]. ●

### Z-GET-DB2-FORMAT-TIMESTAMP
- `MOVE FUNCTION CURRENT-DATE TO COBOL-TS`; assemble `DB2-FORMAT-TS` = `YYYY-MM-DD-HH.MM.SS.MIL0000` (strips `-`, dots `.`, `DB2-REST='0000'`) [app/cbl/CBTRN02C.cbl:692-705]; comment documents the target shape as `EEEE-MM-DD-UU.MM.SS.HH0000` [app/cbl/CBTRN02C.cbl:149].
- **Worked:** `CURRENT-DATE` = `2025042911.01.28…` → `DB2-FORMAT-TS` = `2025-04-29-11.01.28.<2-digit mil>0000` [app/cbl/CBTRN02C.cbl:693-703]. ●
- Note the DB2 layout uses `DB2-MIL PIC 9(002)` (2 digits) + `DB2-REST PIC X(04)` hardcoded `0000`, i.e. the millisecond slot is only 2 significant digits [app/cbl/CBTRN02C.cbl:173-174]. ◐

### Error / edge handling
- Every open/read/write/rewrite/close failure funnels to `9999-ABEND-PROGRAM` → `CALL 'CEE3ABD'`, `ABCODE=999`, `TIMING=0` [app/cbl/CBTRN02C.cbl:707-711]; status is first pretty-printed by `9910-DISPLAY-IO-STATUS` [app/cbl/CBTRN02C.cbl:714-727].
- Business rejections (100/101/102/103) do **not** abend — they are written to the rejects file and counted; the job returns `RETURN-CODE=4` if any rejects exist [app/cbl/CBTRN02C.cbl:229-231]. ●
- `RETURN-CODE` is used at [app/cbl/CBTRN02C.cbl:230] but never declared in a WORKING-STORAGE `01` — it relies on the compiler-provided return-code item ◐.

### ▲ anomaly-candidate notes (for interpret)
- ▲ anomaly-candidate (D8 contradictory logic): debit cycle accumulator `ACCT-CURR-CYC-DEBIT` is incremented with a *negative* `DALYTRAN-AMT` [app/cbl/CBTRN02C.cbl:551], but the limit check *subtracts* it (`CYC-CREDIT - CYC-DEBIT + AMT`) [app/cbl/CBTRN02C.cbl:403] — with debits stored negative, subtraction adds their magnitude, inflating `WS-TEMP-BAL`. Semantics need a human to confirm intent. [app/cbl/CBTRN02C.cbl:403-405, 547-552]. ◐
- ▲ anomaly-candidate (D2 non-atomic / partial update): post order is TCATBAL → ACCOUNT → TRANFILE-OUTPUT [app/cbl/CBTRN02C.cbl:440-442]; if `2800` (account REWRITE) or `2900` later fails, the TCATBAL record is already written and not rolled back — no compensating write before the abend. [app/cbl/CBTRN02C.cbl:503-542]. ◐
- ▲ anomaly-candidate (reason masking, D1-like unreachable first check): in `1500-B` the 102 and 103 checks are independent; a transaction that is both over-limit and post-expiration reports only **103** (last write wins) [app/cbl/CBTRN02C.cbl:407-420]. ◐
- ▲ anomaly-candidate (D8 / dead branch): `WS-VALIDATION-FAIL-REASON=109` "ACCOUNT RECORD NOT FOUND" is set on the account REWRITE path [app/cbl/CBTRN02C.cbl:555-558] but is set *after* the TCATBAL write and *after* the balance ADDs in 2800, and is never read again once inside `2000-POST-TRANSACTION` — a write that already mutated state. [app/cbl/CBTRN02C.cbl:440-559]. ◐

---

## CBTRN01C vs CBTRN02C — shared conventions
- Both use the identical `APPL-RESULT`/`APPL-AOK`/`APPL-EOF` open-read idiom
  and the same `CEE3ABD` 999 abend + `NNNN` file-status pretty-printer
  [app/cbl/CBTRN01C.cbl:142-144, 476-489][app/cbl/CBTRN02C.cbl:142-144, 714-727]. ●
- Both COPY the same record copybooks for shared shapes: `CVTRA05Y`
  (`TRAN-RECORD`), `CVTRA06Y` (`DALYTRAN-RECORD`), `CVACT03Y`
  (`CARD-XREF-RECORD`), `CVACT01Y` (`ACCOUNT-RECORD`), and 02C additionally
  `CVTRA01Y` (`TRAN-CAT-BAL-RECORD`) [app/cbl/CBTRN01C.cbl:99-124]
  [app/cbl/CBTRN02C.cbl:102-126]. ●
