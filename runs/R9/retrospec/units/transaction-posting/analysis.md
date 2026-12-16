# transaction-posting — analysis

Single-packet unit (transaction-posting.p1): all nine packet files read end to end — `app/cbl/CBTRN01C.cbl`, `app/cbl/CBTRN02C.cbl`, `app/cpy/CVTRA05Y.cpy`, `app/cpy/CVTRA06Y.cpy`, `app/jcl/COMBTRAN.jcl`, `app/jcl/DALYREJS.jcl`, `app/jcl/POSTTRAN.jcl`, `app/jcl/TRANFILE.jcl`, `app/jcl/TRANIDX.jcl`. No windowed or partial reads.

## CBTRN01C — daily transaction verification pass (no posting performed)

Batch COBOL, `PROGRAM-ID. CBTRN01C` ● [app/cbl/CBTRN01C.cbl:22-23]. Header comment: `Post the records from daily transaction file.` ● [app/cbl/CBTRN01C.cbl:5]. Despite that comment, the program contains **no `WRITE` or `REWRITE` anywhere** — it reads each daily transaction, looks up the card in the cross-reference and the account in the account master, and echoes the outcome to `SYSOUT` ● [app/cbl/CBTRN01C.cbl:154-494] (whole procedure division read; no write statement exists).

▲ anomaly-candidate: D3 stub body — the program's stated function is posting, but its body only validates and `DISPLAY`s; the actual posting lives in `CBTRN02C` (same header comment, different behavior) [app/cbl/CBTRN01C.cbl:5] [app/cbl/CBTRN02C.cbl:5] (◐ precursor/diagnostic version superseded by `CBTRN02C`; ● for the absence of writes).

▲ anomaly-candidate: ◐ no invoker — a corpus-wide search (rg over `app/` and the whole workspace) finds `CBTRN01C` referenced only by its own source file; `POSTTRAN.jcl` runs `CBTRN02C` instead ● [app/jcl/POSTTRAN.jcl:23]. The program is dead code or a manually-run diagnostic (○ Q1).

### Files in use

Six files, all opened `INPUT`, each with its own two-byte status field; any open/read/close failure displays the status and abends via `CEE3ABD` code 999 ● [app/cbl/CBTRN01C.cbl:29-62] [app/cbl/CBTRN01C.cbl:469-473]:

| Connector | DD | Org / access | Key | Anchor |
|---|---|---|---|---|
| `DALYTRAN-FILE` | `DALYTRAN` | SEQUENTIAL / SEQUENTIAL | — | ● [app/cbl/CBTRN01C.cbl:29-32] |
| `CUSTOMER-FILE` | `CUSTFILE` | INDEXED / RANDOM | `FD-CUST-ID` | ● [app/cbl/CBTRN01C.cbl:34-38] |
| `XREF-FILE` | `XREFFILE` | INDEXED / RANDOM | `FD-XREF-CARD-NUM` | ● [app/cbl/CBTRN01C.cbl:40-44] |
| `CARD-FILE` | `CARDFILE` | INDEXED / RANDOM | `FD-CARD-NUM` | ● [app/cbl/CBTRN01C.cbl:46-50] |
| `ACCOUNT-FILE` | `ACCTFILE` | INDEXED / RANDOM | `FD-ACCT-ID` | ● [app/cbl/CBTRN01C.cbl:52-56] |
| `TRANSACT-FILE` | `TRANFILE` | INDEXED / RANDOM | `FD-TRANS-ID` | ● [app/cbl/CBTRN01C.cbl:58-62] |

▲ anomaly-candidate: D1 dead paths — `CUSTOMER-FILE`, `CARD-FILE` and `TRANSACT-FILE` are opened and closed but never read: the only `READ` statements target `DALYTRAN-FILE`, `XREF-FILE` and `ACCOUNT-FILE` ● [app/cbl/CBTRN01C.cbl:157-162] [app/cbl/CBTRN01C.cbl:202-250] (opens/closes at [app/cbl/CBTRN01C.cbl:271-359] [app/cbl/CBTRN01C.cbl:379-467]).

### Main algorithm (numbered)

1. ● Display `START OF EXECUTION OF PROGRAM CBTRN01C`; open the six files in order `DALYTRAN`, `CUSTFILE`, `XREFFILE`, `CARDFILE`, `ACCTFILE`, `TRANFILE` (all `INPUT`) [app/cbl/CBTRN01C.cbl:155-162] [app/cbl/CBTRN01C.cbl:252-359].
2. ● Loop `PERFORM UNTIL END-OF-DAILY-TRANS-FILE = 'Y'` [app/cbl/CBTRN01C.cbl:164]:
   1. ● `1000-DALYTRAN-GET-NEXT`: `READ DALYTRAN-FILE INTO DALYTRAN-RECORD`; status `'00'` → ok, `'10'` → `APPL-RESULT 16` (EOF, sets `END-OF-DAILY-TRANS-FILE 'Y'`), anything else → display + `Z-DISPLAY-IO-STATUS` + `Z-ABEND-PROGRAM` [app/cbl/CBTRN01C.cbl:202-225].
   2. ● If not EOF, `DISPLAY DALYTRAN-RECORD` (echo to `SYSOUT`) [app/cbl/CBTRN01C.cbl:167-169].
   3. ● `MOVE DALYTRAN-CARD-NUM TO XREF-CARD-NUM`, then `2000-LOOKUP-XREF`: `READ XREF-FILE RECORD INTO CARD-XREF-RECORD KEY IS FD-XREF-CARD-NUM`; `INVALID KEY` → display `INVALID CARD NUMBER FOR XREF` and set `WS-XREF-READ-STATUS 4`; `NOT INVALID KEY` → display card number, account id, customer id [app/cbl/CBTRN01C.cbl:170-172] [app/cbl/CBTRN01C.cbl:227-239].
   4. ● On xref hit: `MOVE XREF-ACCT-ID TO ACCT-ID`, then `3000-READ-ACCOUNT`: `READ ACCOUNT-FILE RECORD INTO ACCOUNT-RECORD KEY IS FD-ACCT-ID`; `INVALID KEY` → display `INVALID ACCOUNT NUMBER FOUND`, `WS-ACCT-READ-STATUS 4`; the caller displays `ACCOUNT <id> NOT FOUND` [app/cbl/CBTRN01C.cbl:173-179] [app/cbl/CBTRN01C.cbl:241-250].
   5. ● On xref miss: display `CARD NUMBER <n> COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-<id>` — no persisted effect [app/cbl/CBTRN01C.cbl:180-184].
3. ● Close the six files, display end banner, `GOBACK` [app/cbl/CBTRN01C.cbl:188-197].

▲ anomaly-candidate: D6 loop-tail — the EOF guard at step 2.2 protects only the `DISPLAY`: after `1000-DALYTRAN-GET-NEXT` sets the EOF flag, steps 2.3–2.5 still run, re-looking-up the **last** record's card/account with stale `DALYTRAN-RECORD` contents one extra time before the loop re-tests the `UNTIL` condition ● [app/cbl/CBTRN01C.cbl:164-186] (contrast `CBTRN02C`, which guards the whole body ● [app/cbl/CBTRN02C.cbl:205-217]).

▲ anomaly-candidate: D1 redundant condition — the inner `IF END-OF-DAILY-TRANS-FILE = 'N'` at [app/cbl/CBTRN01C.cbl:165] is always true when reached (`PERFORM UNTIL ... = 'Y'` is test-before by default; same pattern in `CBTRN02C` [app/cbl/CBTRN02C.cbl:203]) ● — harmless, but it is the missing guard at 167 that turns the D6 stale tail into a real defect.

### Worked example (no money computed; card→account resolution)

Record `DALYTRAN-ID = '20260919TRN000001'`, `DALYTRAN-CARD-NUM = '4000000000000002'`: (1) record echoed to `SYSOUT`; (2) xref read by key `4000000000000002` → displays e.g. `CARD NUMBER: 4000000000000002`, `ACCOUNT ID : 10000000010`, `CUSTOMER ID: 1000000002`; (3) account read by `FD-ACCT-ID = 10000000010` → `SUCCESSFUL READ OF ACCOUNT FILE` ● [app/cbl/CBTRN01C.cbl:227-250]. If the card is absent from xref → `CARD NUMBER 4000000000000002 COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-20260919TRN000001` ● [app/cbl/CBTRN01C.cbl:180-184]. No file is modified in either case ●.

### Error and edge handling

- ● Every file error path: `DISPLAY` message + `MOVE <status> TO IO-STATUS` + `Z-DISPLAY-IO-STATUS` (decodes VSAM two-byte status, binary-unpacking `STAT1='9'` cases into `IO-STATUS-04`) + `Z-ABEND-PROGRAM` (`CALL 'CEE3ABD' USING ABCODE, TIMING`, `ABCODE 999`) [app/cbl/CBTRN01C.cbl:469-489] [app/cbl/CBTRN01C.cbl:252-359].
- ▲ anomaly-candidate: D8 contradictory logic — `9000-DALYTRAN-CLOSE`'s error branch displays `ERROR CLOSING CUSTOMER FILE` and tests `CUSTFILE-STATUS`, though it closes `DALYTRAN-FILE`; copy-paste slip that misreports a DALYTRAN close failure ● [app/cbl/CBTRN01C.cbl:361-377].
- ● Business "misses" (bad card, missing account) are NOT errors here — they display and continue ● [app/cbl/CBTRN01C.cbl:177-184].

### External calls

- ● `CALL 'CEE3ABD' USING ABCODE, TIMING` — LE abend, code 999 [app/cbl/CBTRN01C.cbl:469-473].
- ● `DISPLAY` to `SYSOUT` throughout [app/cbl/CBTRN01C.cbl:156] [app/cbl/CBTRN01C.cbl:168] [app/cbl/CBTRN01C.cbl:232-238] [app/cbl/CBTRN01C.cbl:246-249].
- ● No other `CALL`s; no CICS, DB2, MQ [app/cbl/CBTRN01C.cbl:154-494].

## CBTRN02C — daily transaction validation and posting engine (critical path)

Batch COBOL, `PROGRAM-ID. CBTRN02C` ● [app/cbl/CBTRN02C.cbl:22-23]; same header comment `Post the records from daily transaction file.` ● [app/cbl/CBTRN02C.cbl:5]. This program does the work the unit's name promises: per-record validation, then posting to the transaction master, the account master and the transaction-category balance file, with rejects written to a trailer-annotated reject file.

### Files in use

● [app/cbl/CBTRN02C.cbl:29-61] (opens at [app/cbl/CBTRN02C.cbl:195-200] [app/cbl/CBTRN02C.cbl:236-343]):

| Connector | DD | Org / access | Key | Open | Anchor |
|---|---|---|---|---|---|
| `DALYTRAN-FILE` | `DALYTRAN` | SEQUENTIAL | — | INPUT | ● [app/cbl/CBTRN02C.cbl:29-32] [app/cbl/CBTRN02C.cbl:238] |
| `TRANSACT-FILE` | `TRANFILE` | INDEXED / RANDOM | `FD-TRANS-ID` | **OUTPUT** | ● [app/cbl/CBTRN02C.cbl:34-38] [app/cbl/CBTRN02C.cbl:256] |
| `XREF-FILE` | `XREFFILE` | INDEXED / RANDOM | `FD-XREF-CARD-NUM` | INPUT | ● [app/cbl/CBTRN02C.cbl:40-44] [app/cbl/CBTRN02C.cbl:275] |
| `DALYREJS-FILE` | `DALYREJS` | SEQUENTIAL | — | OUTPUT | ● [app/cbl/CBTRN02C.cbl:46-49] [app/cbl/CBTRN02C.cbl:293] |
| `ACCOUNT-FILE` | `ACCTFILE` | INDEXED / RANDOM | `FD-ACCT-ID` | **I-O** | ● [app/cbl/CBTRN02C.cbl:51-55] [app/cbl/CBTRN02C.cbl:311] |
| `TCATBAL-FILE` | `TCATBALF` | INDEXED / RANDOM | `FD-TRAN-CAT-KEY` | **I-O** | ● [app/cbl/CBTRN02C.cbl:57-61] [app/cbl/CBTRN02C.cbl:329] |

Note on `OPEN OUTPUT TRANSACT-FILE`: the JCL allocates the **existing** KSDS `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` `DISP=SHR` ● [app/jcl/POSTTRAN.jcl:28-29]. A `WRITE` that is not status `'00'` (e.g. duplicate `FD-TRANS-ID` → `'22'`) displays, shows the IO status, and abends ● [app/cbl/CBTRN02C.cbl:562-578]. ○ Whether z/OS VSAM `OPEN OUTPUT` on an existing cluster preserves prior records (the COMBTRAN→POSTTRAN daily sequence only makes sense if it does) is Q2 in questions.md.

### Main algorithm (numbered, with actual formulas)

1. ● Open the six files; any failure abends with code 999 [app/cbl/CBTRN02C.cbl:195-200] [app/cbl/CBTRN02C.cbl:236-343] [app/cbl/CBTRN02C.cbl:707-711].
2. ● Loop `PERFORM UNTIL END-OF-FILE = 'Y'` [app/cbl/CBTRN02C.cbl:202-219]; on each successfully read record:
   1. ● `ADD 1 TO WS-TRANSACTION-COUNT`; reset `WS-VALIDATION-FAIL-REASON = 0`, `WS-VALIDATION-FAIL-REASON-DESC = SPACES` [app/cbl/CBTRN02C.cbl:205-209].
   2. ● `1500-VALIDATE-TRAN` [app/cbl/CBTRN02C.cbl:370-378]:
      - `1500-A-LOOKUP-XREF`: `READ XREF-FILE INTO CARD-XREF-RECORD` by `FD-XREF-CARD-NUM = DALYTRAN-CARD-NUM`; miss → reason `100`, `'INVALID CARD NUMBER FOUND'` [app/cbl/CBTRN02C.cbl:380-392].
      - `1500-B-LOOKUP-ACCT` (only if still valid): `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` by `FD-ACCT-ID = XREF-ACCT-ID`; miss → reason `101`, `'ACCOUNT RECORD NOT FOUND'` [app/cbl/CBTRN02C.cbl:393-399]. On hit:
        - ● Overlimit test: `COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`; pass iff `ACCT-CREDIT-LIMIT >= WS-TEMP-BAL`, else reason `102` `'OVERLIMIT TRANSACTION'` [app/cbl/CBTRN02C.cbl:403-413].
        - ● Expiry test: pass iff `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` (verbatim field name; string compare against the first 10 bytes of the 26-char original timestamp), else reason `103` `'TRANSACTION RECEIVED AFTER ACCT EXPIRATION'` [app/cbl/CBTRN02C.cbl:414-420].
        - ▲ anomaly-candidate: D8 overlapping conditions — the two tests are sequential, not `ELSE`-chained: a transaction failing BOTH gets reason 103 (the later check overwrites 102), so the reject trailer records only the last failure ● [app/cbl/CBTRN02C.cbl:407-420].
        - ▲ anomaly-candidate: D5 date handling — the expiry decision is a byte-string compare; its correctness silently requires `ACCT-EXPIRAION-DATE` and `DALYTRAN-ORIG-TS(1:10)` to be same-format `YYYY-MM-DD`-style strings. Neither format is defined in this packet (`ACCT-EXPIRAION-DATE` lives in `CVACT01Y`, out of packet; the producer of `DALYTRAN.PS` is out of packet) (◐ risk, ○ formats — Q4) [app/cbl/CBTRN02C.cbl:414].
      - ▲ anomaly-candidate: D3 stub marker — `* ADD MORE VALIDATIONS HERE` sits at the end of `1500-VALIDATE-TRAN`; the validation set is explicitly incomplete by design ● [app/cbl/CBTRN02C.cbl:377].
   3. ● If reason `0` → `2000-POST-TRANSACTION`, else `ADD 1 TO WS-REJECT-COUNT` + `2500-WRITE-REJECT-REC` [app/cbl/CBTRN02C.cbl:211-216].
3. ● `2000-POST-TRANSACTION` [app/cbl/CBTRN02C.cbl:424-444]:
   1. ● Copy all `DALYTRAN-*` fields to the `TRAN-*` equivalents (id, type, category, source, description, amount, merchant id/name/city/zip, card number, orig ts) [app/cbl/CBTRN02C.cbl:425-436].
   2. ● `Z-GET-DB2-FORMAT-TIMESTAMP` builds `TRAN-PROC-TS` (26 chars, see below) [app/cbl/CBTRN02C.cbl:437-438] [app/cbl/CBTRN02C.cbl:692-705].
   3. ● `2700-UPDATE-TCATBAL`: key = `XREF-ACCT-ID` ++ `DALYTRAN-TYPE-CD` ++ `DALYTRAN-CAT-CD`; `READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD`; `'23'` (record not found) is tolerated — display `TCATBAL record not found for key : <key> .. Creating.` and set `WS-CREATE-TRANCAT-REC 'Y'`; any status other than `'00'`/`'23'` abends [app/cbl/CBTRN02C.cbl:467-493].
      - ● Create path `2700-A`: `INITIALIZE TRAN-CAT-BAL-RECORD`, re-move the key fields, `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, `WRITE FD-TRAN-CAT-BAL-RECORD` (failure abends) [app/cbl/CBTRN02C.cbl:503-524].
      - ● Update path `2700-B`: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, `REWRITE FD-TRAN-CAT-BAL-RECORD` (failure abends) [app/cbl/CBTRN02C.cbl:526-542].
   4. ● `2800-UPDATE-ACCOUNT-REC`: `ADD DALYTRAN-AMT TO ACCT-CURR-BAL`; if `DALYTRAN-AMT >= 0` then `ADD DALYTRAN-AMT TO ACCT-CURR-CYC-CREDIT` else `ADD DALYTRAN-AMT TO ACCT-CURR-CYC-DEBIT` (the debit bucket accumulates negative amounts); `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD` [app/cbl/CBTRN02C.cbl:545-554].
      - ▲ anomaly-candidate: D7 silent fallback — the `REWRITE`'s `INVALID KEY` sets reason `109` `'ACCOUNT RECORD NOT FOUND'` but nothing ever consumes it: posting continues to the transaction write, no display/abend/reject is produced, and the reason is wiped by the next record's reset [app/cbl/CBTRN02C.cbl:554-559] [app/cbl/CBTRN02C.cbl:442] [app/cbl/CBTRN02C.cbl:208] ●.
   5. ● `2900-WRITE-TRANSACTION-FILE`: `WRITE FD-TRANFILE-REC FROM TRAN-RECORD`; status ≠ `'00'` → display + abend [app/cbl/CBTRN02C.cbl:562-578].
   - ▲ anomaly-candidate: D2 non-atomic multi-file update — the posting order is TCATBAL → account master → transaction master; an abend at step 3.5 (e.g. duplicate `TRAN-ID`, status `'22'`) leaves both balances already updated and the transaction record unwritten; a rerun re-applies the balances for every record before the failure point (no rollback/checkpoint) (◐ operational consequence) ● [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:566-577].
   - ▲ anomaly-candidate: D2 read-modify-write without serialization — `READ`→`ADD`→`REWRITE` on the shared `TCATBALF` and `ACCTDATA` KSDS files, both allocated `DISP=SHR` [app/jcl/POSTTRAN.jcl:39-42]; the same files are opened in the online region (`CEMT SET FIL(...) OPE` in `TRANFILE.jcl` ● [app/jcl/TRANFILE.jcl:116-122]), so a concurrent CICS update between the batch `READ` and `REWRITE` is lost (◐ same pattern flagged for `ACCTFILE` in the interest unit's `INTCALC.jcl`).
4. ● After EOF: close the six files; display `TRANSACTIONS PROCESSED : <n>` and `TRANSACTIONS REJECTED  : <n>`; if `WS-REJECT-COUNT > 0` then `MOVE 4 TO RETURN-CODE`; `GOBACK` [app/cbl/CBTRN02C.cbl:221-234].

`2500-WRITE-REJECT-REC`: `MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA` (350 bytes) + `MOVE WS-VALIDATION-TRAILER TO VALIDATION-TRAILER` (80 bytes: reason `PIC 9(04)` + description `X(76)`); `WRITE FD-REJS-RECORD FROM REJECT-RECORD`; write failure abends ● [app/cbl/CBTRN02C.cbl:446-465].

### Worked numeric example (validation + posting arithmetic)

Account `FD-ACCT-ID = 10000000010` with `ACCT-CREDIT-LIMIT = 0005000.00`, `ACCT-CURR-CYC-CREDIT = 0001000.00`, `ACCT-CURR-CYC-DEBIT = 0000000.00`, `ACCT-CURR-BAL = 0000250.00` (field formats owned by `CVACT01Y`, out of packet) ◐ [app/cbl/CBTRN02C.cbl:403-407] [app/cbl/CBTRN02C.cbl:547-552].

- Purchase `DALYTRAN-AMT = +200.00`, `DALYTRAN-ORIG-TS(1:10) = '2026-09-18'`, card resolves via xref:
  1. ● `WS-TEMP-BAL = 1000.00 - 0.00 + 200.00 = 1200.00`; `5000.00 >= 1200.00` → pass [app/cbl/CBTRN02C.cbl:403-407].
  2. ● Expiry `ACCT-EXPIRAION-DATE` (say `'2030-12-31'`) `>= '2026-09-18'` → pass [app/cbl/CBTRN02C.cbl:414].
  3. ● Post: `TRAN-PROC-TS = '2026-09-19-08.15.30.420000'`-style 26-char timestamp; TCATBAL row for `(10000000010, type, cat)`: existing `TRAN-CAT-BAL 300.00` → `REWRITE` with `500.00` (or `WRITE` a new row `200.00` on status 23) [app/cbl/CBTRN02C.cbl:437-442] [app/cbl/CBTRN02C.cbl:495-542].
  4. ● `ACCT-CURR-BAL = 250.00 + 200.00 = 450.00`; `DALYTRAN-AMT >= 0` → `ACCT-CURR-CYC-CREDIT = 1000.00 + 200.00 = 1200.00`; `REWRITE` account record; then the 350-byte `TRAN-RECORD` is `WRITE`-en to the master [app/cbl/CBTRN02C.cbl:547-564].
- Payment/refund `DALYTRAN-AMT = -50.00`: `WS-TEMP-BAL = 1000.00 - 0.00 - 50.00 = 950.00` → passes; `ACCT-CURR-BAL += -50.00`; negative branch: `ACCT-CURR-CYC-DEBIT = 0.00 + (-50.00) = -50.00` — the debit bucket stores negative sums, and the validation formula `CREDIT - DEBIT + AMT` stays consistent (`1000.00 - (-50.00) + (-50.00) = 1000.00`) ● [app/cbl/CBTRN02C.cbl:403-405] [app/cbl/CBTRN02C.cbl:548-552].
- Overlimit: `DALYTRAN-AMT = +9000.00` → `WS-TEMP-BAL = 1000.00 - 0.00 + 9000.00 = 10000.00 > 5000.00` → reason `102` `'OVERLIMIT TRANSACTION'`; the reject record (350-byte original transaction + 80-byte trailer `0102` + description) is written to `DALYREJS(+1)`; run ends with `RETURN-CODE = 4` ● [app/cbl/CBTRN02C.cbl:407-413] [app/cbl/CBTRN02C.cbl:446-465] [app/cbl/CBTRN02C.cbl:229-231].

### Timestamp generation (`Z-GET-DB2-FORMAT-TIMESTAMP`)

● `MOVE FUNCTION CURRENT-DATE TO COBOL-TS` (21 chars: `COB-YYYY` X(04), `COB-MM/DD/HH/MIN/SS/MIL` X(02) each, `COB-REST` X(05)), then re-assemble into `DB2-FORMAT-TS` X(26): `DB2-YYYY`-`DB2-MM`-`DB2-DD`-`DB2-HH`.`DB2-MIN`.`DB2-SS`.`DB2-MIL` ++ literal `'0000'` — i.e. `YYYY-MM-DD-HH.MIN.SS.hh0000`, separators via `DB2-STREEP-1/2/3` (`'-'`) and `DB2-DOT-1/2/3` (`'.'`) [app/cbl/CBTRN02C.cbl:149-174] [app/cbl/CBTRN02C.cbl:692-705]. Same construction pattern (same WS names) as the interest unit's `CBACT04C` per `retrospec/ledger/canonical.md` (`DB2-FORMAT-TS`, 26 chars) ◐ [app/cbl/CBTRN02C.cbl:159].

### Error and edge handling

- ● Open/read/write/close failures all follow display → `9910-DISPLAY-IO-STATUS` → `9999-ABEND-PROGRAM` (`CEE3ABD`, code 999) [app/cbl/CBTRN02C.cbl:236-343] [app/cbl/CBTRN02C.cbl:707-727].
- ● Business validation failures are NOT abends: they go to the reject file with a numeric reason and description; the job still completes, with `RETURN-CODE = 4` if any rejects occurred [app/cbl/CBTRN02C.cbl:211-216] [app/cbl/CBTRN02C.cbl:229-231].
- ● TCATBAL `'23'` key-not-found is a normal path (create the row) [app/cbl/CBTRN02C.cbl:474-479].
- ▲ anomaly-candidate: D8 contradictory logic — `9300-DALYREJS-CLOSE`'s error branch displays the right message but moves `XREFFILE-STATUS` (not `DALYREJS-STATUS`) into `IO-STATUS`, misreporting the failing status ● [app/cbl/CBTRN02C.cbl:648-651].
- ● The EOF guard covers the whole body, so no stale post-EOF processing (contrast `CBTRN01C`) [app/cbl/CBTRN02C.cbl:205-217].

### External calls

- ● `CALL 'CEE3ABD' USING ABCODE, TIMING` — abend code 999 [app/cbl/CBTRN02C.cbl:707-711].
- ● `DISPLAY` to `SYSOUT` [app/cbl/CBTRN02C.cbl:194] [app/cbl/CBTRN02C.cbl:227-232] [app/cbl/CBTRN02C.cbl:476-477].
- ● No other `CALL`s; no CICS, DB2, MQ [app/cbl/CBTRN02C.cbl:193-727].

## CVTRA05Y — transaction record (owned by this unit)

`TRAN-RECORD`, RECLN = 350 ● [app/cpy/CVTRA05Y.cpy:2-18]: `TRAN-ID` X(16), `TRAN-TYPE-CD` X(02), `TRAN-CAT-CD` 9(04), `TRAN-SOURCE` X(10), `TRAN-DESC` X(100), `TRAN-AMT` S9(09)V99, `TRAN-MERCHANT-ID` 9(09), `TRAN-MERCHANT-NAME` X(50), `TRAN-MERCHANT-CITY` X(50), `TRAN-MERCHANT-ZIP` X(10), `TRAN-CARD-NUM` X(16), `TRAN-ORIG-TS` X(26), `TRAN-PROC-TS` X(26), `FILLER` X(20) ●. This is the layout `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` posts ● [app/cbl/CBTRN02C.cbl:107] [app/cbl/CBTRN02C.cbl:564]. The interest unit's `CBACT04C` uses the same copybook (canonical registry lists it as cross-unit, "owned by other units" — that owner is this unit) ◐ [app/cpy/CVTRA05Y.cpy:4]. Full field table with offsets in `data-dictionary.md`.

## CVTRA06Y — daily transaction record (owned by this unit)

`DALYTRAN-RECORD`, RECLN = 350 ● [app/cpy/CVTRA06Y.cpy:2-18] (header comment verbatim: `Data-structure for DALYTRANsaction record` [app/cpy/CVTRA06Y.cpy:2]): field-for-field the same layout as `TRAN-RECORD` with `DALYTRAN-` prefixes (`DALYTRAN-ID`, `DALYTRAN-TYPE-CD`, `DALYTRAN-CAT-CD`, `DALYTRAN-SOURCE`, `DALYTRAN-DESC`, `DALYTRAN-AMT`, `DALYTRAN-MERCHANT-ID`, `DALYTRAN-MERCHANT-NAME`, `DALYTRAN-MERCHANT-CITY`, `DALYTRAN-MERCHANT-ZIP`, `DALYTRAN-CARD-NUM`, `DALYTRAN-ORIG-TS`, `DALYTRAN-PROC-TS`, `FILLER` X(20)) ●. This is the layout `READ DALYTRAN-FILE INTO DALYTRAN-RECORD` fills in both programs ● [app/cbl/CBTRN01C.cbl:99] [app/cbl/CBTRN01C.cbl:203] [app/cbl/CBTRN02C.cbl:102] [app/cbl/CBTRN02C.cbl:346].

## app/jcl/POSTTRAN.jcl — daily posting run contract

Job `POSTTRAN` ● [app/jcl/POSTTRAN.jcl:1-2]; comment: `Process and load daily transaction file and create transaction category balance and update transaction master vsam` ● [app/jcl/POSTTRAN.jcl:19-21]. Single step `STEP15 EXEC PGM=CBTRN02C` ● [app/jcl/POSTTRAN.jcl:23]; `STEPLIB` = `AWS.M2.CARDDEMO.LOADLIB` ● [app/jcl/POSTTRAN.jcl:24-25]. DDs: `TRANFILE` = `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (SHR) ● [app/jcl/POSTTRAN.jcl:28-29]; `DALYTRAN` = `AWS.M2.CARDDEMO.DALYTRAN.PS` (SHR) ● [app/jcl/POSTTRAN.jcl:30-31]; `XREFFILE` = `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` ● [app/jcl/POSTTRAN.jcl:32-33]; `DALYREJS` = `AWS.M2.CARDDEMO.DALYREJS(+1)`, `DISP=(NEW,CATLG,DELETE)`, `RECFM=F`, `LRECL=430`, `BLKSIZE=0`, `SPACE=(CYL,(1,1),RLSE)` ● [app/jcl/POSTTRAN.jcl:34-38] (`LRECL=430` matches `FD-REJS-RECORD` 350+80 ● [app/cbl/CBTRN02C.cbl:82-84]); `ACCTFILE` = `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` ● [app/jcl/POSTTRAN.jcl:39-40]; `TCATBALF` = `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` ● [app/jcl/POSTTRAN.jcl:41-42]. ▲ anomaly-candidate: D2 — `ACCTFILE`/`TCATBALF` allocated `DISP=SHR` while the program opens them I-O and `REWRITE`s (see `CBTRN02C` step 3.4) (◐ operational risk) [app/jcl/POSTTRAN.jcl:39-42] [app/cbl/CBTRN02C.cbl:474-528] [app/cbl/CBTRN02C.cbl:554].

## app/jcl/COMBTRAN.jcl — merge backup + system transactions into the master

Job `COMBTRAN` (`COMBINE TRANSACTIONS`) ● [app/jcl/COMBTRAN.jcl:1-2]. `STEP05R EXEC PGM=SORT`: `SORTIN` concatenates `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` (SHR) and `AWS.M2.CARDDEMO.SYSTRAN(0)` (SHR) ● [app/jcl/COMBTRAN.jcl:22-26]; `SYMNAMES` defines field `TRAN-ID,1,16,CH` and `SYSIN` sorts `SORT FIELDS=(TRAN-ID,A)` — ascending by the 16-byte transaction id ● [app/jcl/COMBTRAN.jcl:27-31]; `SORTOUT` = `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)`, `DISP=(NEW,CATLG,DELETE)`, `DCB=(*.SORTIN)`, `SPACE=(CYL,(1,1),RLSE)` ● [app/jcl/COMBTRAN.jcl:32-37]. `STEP10 EXEC PGM=IDCAMS`: `REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` loads the combined file (DD `TRANSACT` = `TRANSACT.COMBINED(+1)`) into `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (DD `TRANVSAM`, both `DISP=SHR`) ● [app/jcl/COMBTRAN.jcl:41-48].

- ◐ `AWS.M2.CARDDEMO.SYSTRAN` is the generation dataset the interest unit (`INTCALC`/`CBACT04C`) writes as `(+1)` per `retrospec/ledger/canonical.md` — this job is where those interest transactions re-enter the transaction master ● for the reference [app/jcl/COMBTRAN.jcl:25-26].
- ◐ `AWS.M2.CARDDEMO.TRANSACT.BKUP` generations are produced outside this packet (a grep shows `(+1)` writes in `app/jcl/TRANBKP.jcl:33` and `app/jcl/TRANREPT.jcl:33,39`, and the GDG defined in `app/jcl/DEFGDGB.jcl:25` — single lines seen, files not read) ● for the reference [app/jcl/COMBTRAN.jcl:23-24].
- ▲ anomaly-candidate: ◐ (D2-adjacent operational) `REPRO` into the existing master cluster fails on duplicate keys if the cluster still holds records that also occur in the combined file; whether the daily cycle empties/recreates the cluster first (via `TRANFILE.jcl`-style re-definition) is not declared anywhere in this packet (○ Q3) [app/jcl/COMBTRAN.jcl:43-48].

## app/jcl/DALYREJS.jcl — rejects GDG provisioning

Job `DALYREJS` (`DEF GDG FOR REJS`) ● [app/jcl/DALYREJS.jcl:1]. `STEP05` (IDCAMS) defines generation data group `AWS.M2.CARDDEMO.DALYREJS` with `LIMIT(5)` and `SCRATCH` ● [app/jcl/DALYREJS.jcl:21-28]. ▲ anomaly-candidate: D8 contradictory comment — the step banner reads `DELETE TRANSACATION MASTER VSAM FILE IF ONE ALREADY EXISTS` (typo verbatim) while the step actually `DEFINE`s the rejects GDG; stale copy-paste documentation ● [app/jcl/DALYREJS.jcl:18-28]. ▲ anomaly-candidate: D4 hardcoded limit — `LIMIT(5)` keeps 5 reject generations; older ones are scratched (a `(+1)` allocation beyond the limit fails until old generations are rolled off) ● [app/jcl/DALYREJS.jcl:26].

## app/jcl/TRANFILE.jcl — transaction master provisioning

Job `TRANFILE` (`DEFINE TRANSACTION MASTER`) ● [app/jcl/TRANFILE.jcl:1-2]. Steps:

1. ● `CLCIFIL` (SDSF) closes CICS region files via console commands `/F CICSAWSA,'CEMT SET FIL(TRANSACT ) CLO'` and `/F CICSAWSA,'CEMT SET FIL(CXACAIX ) CLO'` [app/jcl/TRANFILE.jcl:22-28].
2. ● `STEP05` (IDCAMS) `DELETE AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS CLUSTER` and `DELETE AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX ALTERNATEINDEX`, each followed by `IF MAXCC LE 08 THEN SET MAXCC = 0` (idempotent re-create) [app/jcl/TRANFILE.jcl:32-41].
3. ● `STEP10` (IDCAMS) `DEFINE CLUSTER`: `CYLINDERS(1 5)`, `VOLUMES(AWSHJ1)`, `KEYS(16 0)`, `RECORDSIZE(350 350)`, `SHAREOPTIONS(2 3)`, `ERASE`, `INDEXED`, with explicit `DATA`/`INDEX` components [app/jcl/TRANFILE.jcl:46-62]. `KEYS(16 0)` matches `FD-TRANS-ID` X(16) at offset 0 ● [app/cbl/CBTRN02C.cbl:73] [app/cpy/CVTRA05Y.cpy:5]; `RECORDSIZE(350 350)` matches `TRAN-RECORD` RECLN 350 ● [app/cpy/CVTRA05Y.cpy:2].
4. ● `STEP15` (IDCAMS) `REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` seeds the master from flat file `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` (DD `TRANSACT`, `DISP=SHR`) [app/jcl/TRANFILE.jcl:67-75].
5. ● `STEP20` (IDCAMS) `DEFINE ALTERNATEINDEX` `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX`, `RELATE(...KSDS)`, `KEYS(26 304)`, `NONUNIQUEKEY`, `UPGRADE`, `RECORDSIZE(350,350)`, `VOLUMES(AWSHJ1)`, `CYLINDERS(5,1)`, with `DATA`/`INDEX` components [app/jcl/TRANFILE.jcl:79-92]. The comment says `CREATE ALTERNATE INDEX ON PROCESSED TIMESTAMP` ● [app/jcl/TRANFILE.jcl:76-78]; ◐ the key `KEYS(26 304)` is the 26-byte `TRAN-PROC-TS` at 0-based displacement 304 — derived by summing `TRAN-RECORD` field lengths (16+2+4+10+100+11+9+50+50+10+16+26 = 304) ● [app/cpy/CVTRA05Y.cpy:5-17] [app/jcl/TRANFILE.jcl:84]. `NONUNIQUEKEY` is consistent with batch posting of several transactions within the same hundredth of a second (`DB2-FORMAT-TS` has 2-digit hundredths + literal `'0000'`) ● [app/cbl/CBTRN02C.cbl:701] [app/jcl/TRANFILE.jcl:85].
6. ● `STEP25` (IDCAMS) `DEFINE PATH` `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` with `PATHENTRY(...AIX)` [app/jcl/TRANFILE.jcl:96-102].
7. ● `STEP30` (IDCAMS) `BLDINDEX INDATASET(...KSDS) OUTDATASET(...AIX)` [app/jcl/TRANFILE.jcl:106-112].
8. ● `OPCIFIL` (SDSF) reopens the CICS files: `CEMT SET FIL(TRANSACT ) OPE` / `FIL(CXACAIX ) OPE` [app/jcl/TRANFILE.jcl:116-122].

◐ The CICS resource name `CXACAIX` (used in the `CEMT` commands) is out of this packet's scope — presumably the CICS FCT entry for the AIX path `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` (○ Q6) [app/jcl/TRANFILE.jcl:27] [app/jcl/TRANFILE.jcl:121].

## app/jcl/TRANIDX.jcl — standalone alternate-index rebuild

Job `TRANIDX` (`Define AIX on Transaction Master`) ● [app/jcl/TRANIDX.jcl:1-2]. Three steps identical to `TRANFILE.jcl`'s `STEP20`/`STEP25`/`STEP30`: `DEFINE ALTERNATEINDEX` `KEYS(26 304) NONUNIQUEKEY UPGRADE` ● [app/jcl/TRANIDX.jcl:22-35], `DEFINE PATH` ● [app/jcl/TRANIDX.jcl:39-45], `BLDINDEX` ● [app/jcl/TRANIDX.jcl:49-55]. No cluster delete/define and no CICS toggling — this job rebuilds just the AIX + path on an existing master.

## Anomaly-class inspection notes (for the interpret phase)

Every class from `references/anomaly-checklist.md` inspected across all nine files; instantiation used: COBOL/mainframe column of the checklist (VSAM read-add-REWRITE, WHEN OTHER, control-break/EOF tails, JCL secrets, static in-stream JCL).

- **D1 unreachable / dead paths — findings.** ● `CBTRN01C` opens `CUSTOMER-FILE`, `CARD-FILE`, `TRANSACT-FILE` but never reads them [app/cbl/CBTRN01C.cbl:157-162] [app/cbl/CBTRN01C.cbl:202-250]; ● redundant always-true guards `IF END-OF-...-FILE = 'N'` inside `PERFORM UNTIL ... = 'Y'` [app/cbl/CBTRN01C.cbl:164-165] [app/cbl/CBTRN02C.cbl:202-203]; ◐ whole-program dead path: no invoker of `CBTRN01C` exists anywhere in the corpus (rg over the workspace finds only its own source; `POSTTRAN.jcl` runs `CBTRN02C` ● [app/jcl/POSTTRAN.jcl:23]).
- **D2 non-atomic counters & IDs — findings.** ● read-`ADD`-`REWRITE` sequences on shared masters `TCATBALF` [app/cbl/CBTRN02C.cbl:474] [app/cbl/CBTRN02C.cbl:527-528] and `ACCTFILE` [app/cbl/CBTRN02C.cbl:547-554], both `DISP=SHR` [app/jcl/POSTTRAN.jcl:39-42], with the online region holding the same files open [app/jcl/TRANFILE.jcl:120-121] — no enqueue/serialization; ◐ non-atomic multi-file posting order (balances committed before the transaction record; abend at the write leaves them updated — rerun double-applies) [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:566-577].
- **D3 stub bodies — findings.** ● `CBTRN01C` promises posting, performs none (no `WRITE`/`REWRITE` in the program) [app/cbl/CBTRN01C.cbl:5] [app/cbl/CBTRN01C.cbl:154-494]; ● explicit validation stub marker `ADD MORE VALIDATIONS HERE` [app/cbl/CBTRN02C.cbl:377].
- **D4 hardcoded limits — findings (documented limits).** ● rejects GDG `LIMIT(5)` [app/jcl/DALYREJS.jcl:26]; ● `SPACE=(CYL,(1,1),RLSE)` allocations for `DALYREJS` and `SORTOUT` [app/jcl/POSTTRAN.jcl:37] [app/jcl/COMBTRAN.jcl:36]; ● `CYLINDERS(1 5)` cluster / `CYLINDERS(5,1)` AIX [app/jcl/TRANFILE.jcl:50] [app/jcl/TRANFILE.jcl:89]; overflow of any of these fails the allocating job/writer at runtime. No COBOL-side loop/array limits; counters are `PIC 9(09)` [app/cbl/CBTRN02C.cbl:184-187].
- **D5 date & century handling — one candidate, otherwise none found.** ◐ string-compare expiry decision `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` requires both sides to be same-format sortable strings; formats are defined outside this packet (`CVACT01Y`, DALYTRAN producer) [app/cbl/CBTRN02C.cbl:414] (○ Q4); ● checked, none found otherwise: all year handling is 4-digit (`FUNCTION CURRENT-DATE` → `COB-YYYY` X(04) → `DB2-YYYY` X(04)) with no 2-digit years, century windows or date arithmetic [app/cbl/CBTRN02C.cbl:149-174] [app/cbl/CBTRN02C.cbl:692-705]; `CBTRN01C` computes no dates at all ● [app/cbl/CBTRN01C.cbl:154-494].
- **D6 loop-tail / last-record loss — finding.** ● `CBTRN01C` executes the xref/account lookup one extra time after EOF with stale record contents (only the `DISPLAY` is guarded) [app/cbl/CBTRN01C.cbl:164-186]; ● `CBTRN02C` has the correct whole-body guard [app/cbl/CBTRN02C.cbl:205-217] — no last-record loss there (no control-break aggregation exists in this unit).
- **D7 silent fallbacks — finding.** ● account-master `REWRITE INVALID KEY` sets reason 109 that nothing consumes: no display, no reject, no abend, and the next record resets it [app/cbl/CBTRN02C.cbl:554-559] [app/cbl/CBTRN02C.cbl:208] [app/cbl/CBTRN02C.cbl:442]; ● contrast: every other error path in the unit is loud (display + abend, or a reject record) [app/cbl/CBTRN02C.cbl:236-343] [app/cbl/CBTRN02C.cbl:574-577].
- **D8 dead or contradictory logic — findings.** ● `9000-DALYTRAN-CLOSE` reports `ERROR CLOSING CUSTOMER FILE` and tests `CUSTFILE-STATUS` while closing `DALYTRAN-FILE` [app/cbl/CBTRN01C.cbl:361-377]; ● `9300-DALYREJS-CLOSE` moves `XREFFILE-STATUS` in its error path [app/cbl/CBTRN02C.cbl:648-651]; ● validation reasons 102/103 overwrite each other when both checks fail [app/cbl/CBTRN02C.cbl:407-420]; ● `DALYREJS.jcl` comment contradicts the step body [app/jcl/DALYREJS.jcl:18-28]; ● both programs carry the identical function comment while only `CBTRN02C` posts [app/cbl/CBTRN01C.cbl:5] [app/cbl/CBTRN02C.cbl:5].
- **D9 resource leaks / unclosed handles — checked, none found.** ● every open has a matching close on the normal path in both programs [app/cbl/CBTRN01C.cbl:188-193] [app/cbl/CBTRN02C.cbl:221-226]; the abend path intentionally terminates the step via `CEE3ABD` (region teardown closes files) [app/cbl/CBTRN01C.cbl:469-473] [app/cbl/CBTRN02C.cbl:707-711].
- **S1 plaintext secrets — checked, none found.** ● no credentials or keys in any of the nine packet files [app/cbl/CBTRN01C.cbl:1-494] [app/cbl/CBTRN02C.cbl:1-731] [app/cpy/CVTRA05Y.cpy:1-21] [app/cpy/CVTRA06Y.cpy:1-21] [app/jcl/COMBTRAN.jcl:1-52] [app/jcl/DALYREJS.jcl:1-32] [app/jcl/POSTTRAN.jcl:1-45] [app/jcl/TRANFILE.jcl:1-125] [app/jcl/TRANIDX.jcl:1-58].
- **S2 authorization gaps — checked, none found.** ● no screens, transactions, endpoints or role checks exist in this batch unit; the "validation" is existence/limit/expiry checking, not authorization [app/cbl/CBTRN02C.cbl:370-422] [app/cbl/CBTRN01C.cbl:154-494].
- **S3 injection & unvalidated input — checked, none found.** ● no SQL/dynamic command construction; JCL in-stream data (`SORT`, `IDCAMS`, `CEMT` commands) is static literal text [app/jcl/COMBTRAN.jcl:27-31] [app/jcl/TRANFILE.jcl:25-27] [app/jcl/TRANFILE.jcl:119-121]; ● input length/format validation is limited to the business checks (existence, limit, expiry) — the record layout itself is fixed-length by `DCB`/VSAM definition [app/jcl/POSTTRAN.jcl:36] [app/jcl/TRANFILE.jcl:53-54]; no string built from input feeds any command interface in this unit.
