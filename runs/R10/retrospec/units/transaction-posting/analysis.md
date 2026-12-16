# transaction-posting — analysis

Unit purpose (ledger): daily transaction validation and posting to accounts and the transaction master.
Packet: `transaction-posting.p1` (single packet; five artifacts written directly). Critical paths `app/cbl/CBTRN01C.cbl` (lines 1-494) and `app/cbl/CBTRN02C.cbl` (lines 1-731) read in full, no windowing, no partial read. Copybooks `CVACT01Y`, `CVACT03Y`, `CVTRA01Y` (not in the packet) were opened only to resolve the PIC clauses of fields this unit reads or updates.

Glyphs: `●` confirmed in source (anchor proves it) · `◐` inferred · `○` gap (see `questions.md`).

---

## 1. Program CBTRN02C — daily transaction validation and posting (the money path)

### 1.1 Role and entry point

- ● Batch COBOL program, `PROGRAM-ID. CBTRN02C`, self-described "Post the records from daily transaction file." [app/cbl/CBTRN02C.cbl:2-5,23].
- ● No `USING` on the `PROCEDURE DIVISION`: the program takes no PARM; everything comes from the six DD-bound files [app/cbl/CBTRN02C.cbl:193].
- ● Invoked by job `POSTTRAN`, step `STEP15`, `EXEC PGM=CBTRN02C`, `STEPLIB` = `AWS.M2.CARDDEMO.LOADLIB` [app/jcl/POSTTRAN.jcl:23-25].
- ● No CICS, no DB2, no SQL: VSAM/QSAM file I/O plus the LE service `CEE3ABD` for abends and the intrinsic `FUNCTION CURRENT-DATE` for the processing timestamp [app/cbl/CBTRN02C.cbl:28-61,693,711].
- ● Scheduling: in the CA7 listing, `POSTTRAN` (SCHID=030) is triggered on completion of job `CBPAUP0J` and itself triggers `WAITSTEP`, which triggers `OPENFIL` [app/scheduler/CardDemo.ca7:70,97,124]. ● Upstream, `CBPAUP0J` is itself the triggered job of `CLOSEFIL` [app/scheduler/CardDemo.ca7:18,42-43], so the daily chain is `CLOSEFIL → CBPAUP0J → POSTTRAN → WAITSTEP → OPENFIL`. ● `CLOSEFIL` (JCL outside the packet, targeted span) issues `CEMT SET FIL(...) CLO` for `TRANSACT`, `CCXREF`, `ACCTDAT`, `CXACAIX`, `USRSEC` in region `CICSAWSA`; `OPENFIL` issues the matching `OPE` [app/jcl/CLOSEFIL.jcl:1,22,26-30] [app/jcl/OPENFIL.jcl:1,22,26-30]. ○ What `CBPAUP0J` does (no JCL of that name under `app/jcl/`) is not visible here (question).

### 1.2 Files

| Internal file | DDNAME | Org / access | Open mode | Record key | Status field | Anchor |
|---|---|---|---|---|---|---|
| `DALYTRAN-FILE` | `DALYTRAN` | SEQUENTIAL / SEQUENTIAL | INPUT | — | `DALYTRAN-STATUS` | ● [app/cbl/CBTRN02C.cbl:29-32,66-69,238] |
| `TRANSACT-FILE` | `TRANFILE` | INDEXED / RANDOM | **OUTPUT** | `FD-TRANS-ID PIC X(16)` | `TRANFILE-STATUS` | ● [app/cbl/CBTRN02C.cbl:34-38,71-74,256] |
| `XREF-FILE` | `XREFFILE` | INDEXED / RANDOM | INPUT | `FD-XREF-CARD-NUM PIC X(16)` | `XREFFILE-STATUS` | ● [app/cbl/CBTRN02C.cbl:40-44,76-79,275] |
| `DALYREJS-FILE` | `DALYREJS` | SEQUENTIAL / SEQUENTIAL | OUTPUT | — | `DALYREJS-STATUS` | ● [app/cbl/CBTRN02C.cbl:46-49,81-84,293] |
| `ACCOUNT-FILE` | `ACCTFILE` | INDEXED / RANDOM | I-O (READ + REWRITE) | `FD-ACCT-ID PIC 9(11)` | `ACCTFILE-STATUS` | ● [app/cbl/CBTRN02C.cbl:51-55,86-89,311] |
| `TCATBAL-FILE` | `TCATBALF` | INDEXED / RANDOM | I-O (READ + WRITE + REWRITE) | `FD-TRAN-CAT-KEY` = `FD-TRANCAT-ACCT-ID 9(11)` + `FD-TRANCAT-TYPE-CD X(02)` + `FD-TRANCAT-CD 9(04)` | `TCATBALF-STATUS` | ● [app/cbl/CBTRN02C.cbl:57-61,91-97,329] |

- ● Dataset bindings in `POSTTRAN`: `TRANFILE` → `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`; `DALYTRAN` → `AWS.M2.CARDDEMO.DALYTRAN.PS`; `XREFFILE` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`; `DALYREJS` → `AWS.M2.CARDDEMO.DALYREJS(+1)` new GDG generation, `DCB=(RECFM=F,LRECL=430,BLKSIZE=0)`; `ACCTFILE` → `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`; `TCATBALF` → `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` [app/jcl/POSTTRAN.jcl:28-42].
- ● The FD record of `DALYREJS-FILE` is `FD-REJECT-RECORD PIC X(350)` + `FD-VALIDATION-TRAILER PIC X(80)` = 430 bytes, matching the JCL `LRECL=430` [app/cbl/CBTRN02C.cbl:81-84] [app/jcl/POSTTRAN.jcl:36].
- ● **The transaction master is opened `OUTPUT`, not `I-O` or `EXTEND`** [app/cbl/CBTRN02C.cbl:256], while the job comment says "update transaction master vsam" [app/jcl/POSTTRAN.jcl:20-21] and the same KSDS is loaded by `TRANFILE.jcl`/`COMBTRAN.jcl` REPRO steps [app/jcl/TRANFILE.jcl:67-75] [app/jcl/COMBTRAN.jcl:41-49]. ◐ For a VSAM KSDS, `OPEN OUTPUT` is a load-mode open: the cluster is defined without `REUSE` [app/jcl/TRANFILE.jcl:49-62], so under standard VSAM rules the open either fails on a non-empty cluster or, if the cluster is empty/reusable, replaces the content — in neither case does it *add* the day's transactions to an existing master. ▲ anomaly-candidate: `OPEN OUTPUT` on the transaction master contradicts the documented "update" intent and the other jobs that load the same KSDS [app/cbl/CBTRN02C.cbl:256] [app/jcl/POSTTRAN.jcl:20-21,28-29]. ○ Intended semantics are a question.
- ● `POSTTRAN.jcl` contains no CICS `CEMT SET FIL(...) CLO/OPE` steps, unlike `TRANFILE.jcl` which closes/opens `TRANSACT` and `CXACAIX` in region `CICSAWSA` around its IDCAMS work [app/jcl/POSTTRAN.jcl:23-42] [app/jcl/TRANFILE.jcl:22-27,116-121]. ◐ The transaction master cluster is `SHAREOPTIONS(2 3)` [app/jcl/TRANFILE.jcl:55]; a batch `OPEN OUTPUT` while CICS holds the file open is a cross-region sharing conflict. ● The CA7 chain places `CLOSEFIL` (CEMT close of `TRANSACT`, `CCXREF`, `ACCTDAT`, `CXACAIX`, `USRSEC`) two jobs upstream of `POSTTRAN` and `OPENFIL` (matching reopen) two jobs downstream [app/scheduler/CardDemo.ca7:18,42-43,70,97,124] [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/OPENFIL.jcl:26-30], so the master, cross-reference and account files are closed in CICS when the batch runs. ● No CICS file for the category-balance KSDS (`TCATBALF`) appears in the `CLOSEFIL`/`OPENFIL` lists [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/OPENFIL.jcl:26-30]. ○ Whether CICS holds `TCATBALF` open at all (and hence whether the `I-O` open at line 329 is sharing-safe) is a question.

### 1.3 Working storage of note

- ● `WS-VALIDATION-TRAILER`: `WS-VALIDATION-FAIL-REASON PIC 9(04)` + `WS-VALIDATION-FAIL-REASON-DESC PIC X(76)` (80 bytes) — a single reason slot per transaction [app/cbl/CBTRN02C.cbl:180-182].
- ● `REJECT-RECORD`: `REJECT-TRAN-DATA PIC X(350)` + `VALIDATION-TRAILER PIC X(80)` [app/cbl/CBTRN02C.cbl:176-178].
- ● `WS-COUNTERS`: `WS-TRANSACTION-COUNT PIC 9(09) VALUE 0`, `WS-REJECT-COUNT PIC 9(09) VALUE 0`, `WS-TEMP-BAL PIC S9(09)V99` [app/cbl/CBTRN02C.cbl:184-187].
- ● `WS-FLAGS`: `WS-CREATE-TRANCAT-REC PIC X(01) VALUE 'N'` [app/cbl/CBTRN02C.cbl:189-190].
- ● `COBOL-TS` (21 bytes: `COB-YYYY X(04)`, `COB-MM X(02)`, `COB-DD X(02)`, `COB-HH X(02)`, `COB-MIN X(02)`, `COB-SS X(02)`, `COB-MIL X(02)`, `COB-REST X(05)`) receives `FUNCTION CURRENT-DATE`; `DB2-FORMAT-TS PIC X(26)` with a FILLER REDEFINES into `DB2-YYYY`, `DB2-STREEP-1..3`, `DB2-MM`, `DB2-DD`, `DB2-HH`, `DB2-DOT-1..3`, `DB2-MIN`, `DB2-SS`, `DB2-MIL PIC 9(002)`, `DB2-REST X(04)` [app/cbl/CBTRN02C.cbl:149-174].
- ● `APPL-RESULT PIC S9(9) COMP` with `APPL-AOK VALUE 0`, `APPL-EOF VALUE 16`; intermediate 8 (pre-op) and 12 (error) [app/cbl/CBTRN02C.cbl:142-144,237,242].
- ● `END-OF-FILE PIC X(01) VALUE 'N'`, `ABCODE`, `TIMING PIC S9(9) BINARY` [app/cbl/CBTRN02C.cbl:146-148].
- ● Copybooks brought in: `CVTRA06Y` (`DALYTRAN-RECORD`), `CVTRA05Y` (`TRAN-RECORD`), `CVACT03Y` (`CARD-XREF-RECORD`), `CVACT01Y` (`ACCOUNT-RECORD`), `CVTRA01Y` (`TRAN-CAT-BAL-RECORD`) [app/cbl/CBTRN02C.cbl:102,107,112,121,126].
- ● The data-name `FD-ACCT-DATA` is declared twice in the FILE SECTION, once under `FD-TRANFILE-REC` (`PIC X(334)`) and once under `FD-ACCTFILE-REC` (`PIC X(289)`); neither is referenced in the PROCEDURE DIVISION, so the duplicate is legal but any future unqualified reference would be ambiguous [app/cbl/CBTRN02C.cbl:74,89,193-727]. ▲ anomaly-candidate (copy-paste FD naming).

### 1.4 Main algorithm (numbered)

1. ● `DISPLAY 'START OF EXECUTION OF PROGRAM CBTRN02C'`; open the six files in order DALYTRAN (INPUT), TRANFILE (OUTPUT), XREFFILE (INPUT), DALYREJS (OUTPUT), ACCTFILE (I-O), TCATBALF (I-O); any status other than `'00'` → display + abend (§1.9) [app/cbl/CBTRN02C.cbl:194-200,236-343].
2. ● Loop `PERFORM UNTIL END-OF-FILE = 'Y'`; body guarded by `IF END-OF-FILE = 'N'` [app/cbl/CBTRN02C.cbl:202-203].
3. ● `1000-DALYTRAN-GET-NEXT`: `READ DALYTRAN-FILE INTO DALYTRAN-RECORD`; status `'00'` → `APPL-RESULT` 0; `'10'` → 16 → `END-OF-FILE = 'Y'`; anything else → 12 → `DISPLAY 'ERROR READING DALYTRAN FILE'` + abend [app/cbl/CBTRN02C.cbl:204,345-369].
4. ● If still not EOF: `ADD 1 TO WS-TRANSACTION-COUNT` (every record read, valid or not); reset `WS-VALIDATION-FAIL-REASON` to 0 and `WS-VALIDATION-FAIL-REASON-DESC` to SPACES; `PERFORM 1500-VALIDATE-TRAN` (§1.5) [app/cbl/CBTRN02C.cbl:205-210].
5. ● `IF WS-VALIDATION-FAIL-REASON = 0` → `PERFORM 2000-POST-TRANSACTION` (§1.6); `ELSE` → `ADD 1 TO WS-REJECT-COUNT`, `PERFORM 2500-WRITE-REJECT-REC` (§1.7) [app/cbl/CBTRN02C.cbl:211-216]. The validate/post block sits *inside* the inner `IF END-OF-FILE = 'N'`, so no stale record is processed at EOF (contrast CBTRN01C, §2.4 step 4) [app/cbl/CBTRN02C.cbl:205-217].
6. ● After EOF: close the six files (each checked, error → abend), `DISPLAY 'TRANSACTIONS PROCESSED :' WS-TRANSACTION-COUNT`, `DISPLAY 'TRANSACTIONS REJECTED  :' WS-REJECT-COUNT` [app/cbl/CBTRN02C.cbl:221-228,582-690].
7. ● `IF WS-REJECT-COUNT > 0 MOVE 4 TO RETURN-CODE` — the step ends RC=4 when at least one reject was written, RC=0 otherwise; `DISPLAY 'END OF EXECUTION ...'`, `GOBACK` [app/cbl/CBTRN02C.cbl:229-234].
8. ● There is no checkpoint, restart key, or commit point anywhere in the program: each posted transaction's VSAM updates are final as soon as the WRITE/REWRITE completes [app/cbl/CBTRN02C.cbl:193-234,424-444]. ◐ An abend in the middle of the file (any non-`'00'` status in §1.9) leaves the already-processed transactions posted to `ACCTFILE`/`TCATBALF`; a plain rerun re-reads `DALYTRAN.PS` from the top and re-adds them. ▲ anomaly-candidate: no restart protection on a money-updating batch [app/cbl/CBTRN02C.cbl:202-219,545-560]. ○ Operational restart procedure is a question.

### 1.5 Validation rules (`1500-VALIDATE-TRAN`, `1500-A-LOOKUP-XREF`, `1500-B-LOOKUP-ACCT`)

- ● Driver: `PERFORM 1500-A-LOOKUP-XREF`; only `IF WS-VALIDATION-FAIL-REASON = 0` → `PERFORM 1500-B-LOOKUP-ACCT`; the comment `* ADD MORE VALIDATIONS HERE` follows [app/cbl/CBTRN02C.cbl:370-378]. ▲ anomaly-candidate (D3, stub scope): the validation hook is explicitly marked unfinished [app/cbl/CBTRN02C.cbl:377].

| Reason | Description text (verbatim, 76-byte field) | Where set | Test (verbatim operands) | Anchor |
|---|---|---|---|---|
| `100` | `'INVALID CARD NUMBER FOUND'` | `1500-A-LOOKUP-XREF` | `MOVE DALYTRAN-CARD-NUM TO FD-XREF-CARD-NUM`; `READ XREF-FILE INTO CARD-XREF-RECORD` → `INVALID KEY` | ● [app/cbl/CBTRN02C.cbl:380-392] |
| `101` | `'ACCOUNT RECORD NOT FOUND'` | `1500-B-LOOKUP-ACCT` | `MOVE XREF-ACCT-ID TO FD-ACCT-ID`; `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` → `INVALID KEY` | ● [app/cbl/CBTRN02C.cbl:393-399] |
| `102` | `'OVERLIMIT TRANSACTION'` | `1500-B-LOOKUP-ACCT`, `NOT INVALID KEY` branch | `COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`; `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL CONTINUE ELSE` reason 102 | ● [app/cbl/CBTRN02C.cbl:403-413] |
| `103` | `'TRANSACTION RECEIVED AFTER ACCT EXPIRATION'` | `1500-B-LOOKUP-ACCT`, `NOT INVALID KEY` branch | `IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10) CONTINUE ELSE` reason 103 | ● [app/cbl/CBTRN02C.cbl:414-420] |
| `109` | `'ACCOUNT RECORD NOT FOUND'` | `2800-UPDATE-ACCOUNT-REC` (posting, not validation) | `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD` → `INVALID KEY` | ● [app/cbl/CBTRN02C.cbl:554-559] — never surfaces, see §1.6 step 6 |

Details of each rule:

- **100 — card cross-reference.** ● The only card check is the existence of the card number as a key of the cross-reference KSDS; the card master (`CARDFILE`) is not opened by CBTRN02C at all, so card status/expiry is never examined [app/cbl/CBTRN02C.cbl:28-61,380-392]. ● The lookup uses `READ ... INTO` with `INVALID KEY` only; `XREFFILE-STATUS` is not tested after the read, so a non-key I/O error (e.g. status `'9x'`) that does not raise `INVALID KEY` is treated as success [app/cbl/CBTRN02C.cbl:383-391]. ▲ anomaly-candidate (D7).
- **101 — account.** ● Same pattern: `INVALID KEY` only, `ACCTFILE-STATUS` not tested [app/cbl/CBTRN02C.cbl:395-421]. ● `ACCT-ACTIVE-STATUS PIC X(01)` [app/cpy/CVACT01Y.cpy:6] is never referenced by the program: a transaction on an inactive/closed account passes validation [app/cbl/CBTRN02C.cbl:370-422]. ▲ anomaly-candidate (missing rule).
- **102 — overlimit.** ● Formula: `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`, then reject when `ACCT-CREDIT-LIMIT < WS-TEMP-BAL` (the code writes it as `IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL CONTINUE ELSE ...`) [app/cbl/CBTRN02C.cbl:403-413]. ● The test does **not** use `ACCT-CURR-BAL` (the running balance that §1.6 updates) and does not use `ACCT-CASH-CREDIT-LIMIT` [app/cbl/CBTRN02C.cbl:403-407] [app/cpy/CVACT01Y.cpy:7-9].
  - ● Sign convention feeding this formula (from §1.6): amounts `>= 0` are accumulated into `ACCT-CURR-CYC-CREDIT`, amounts `< 0` into `ACCT-CURR-CYC-DEBIT` [app/cbl/CBTRN02C.cbl:548-552]. ◐ Hence `ACCT-CURR-CYC-DEBIT` holds a non-positive running sum, and `CYC-CREDIT - CYC-DEBIT` equals the sum of positive amounts **plus** the absolute value of negative amounts — a gross cycle volume, not a net exposure. ▲ anomaly-candidate: the "credit"/"debit" bucket naming is inverted relative to card-industry usage (purchases are debits) and the overlimit test compares a gross volume to the credit limit [app/cbl/CBTRN02C.cbl:403-407,548-552]. ○ Whether this is the intended rule is a question.
  - Worked example (● formula, values illustrative): `ACCT-CREDIT-LIMIT = 5000.00`, `ACCT-CURR-CYC-CREDIT = 3200.00`, `ACCT-CURR-CYC-DEBIT = -400.00`, `DALYTRAN-AMT = +1500.00` → `WS-TEMP-BAL = 3200.00 - (-400.00) + 1500.00 = 5100.00`; `5000.00 >= 5100.00` is false → reason 102. With `DALYTRAN-AMT = -1500.00` → `3200.00 + 400.00 - 1500.00 = 2100.00` → passes.
  - ● `WS-TEMP-BAL` is `PIC S9(09)V99` while `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`, `ACCT-CREDIT-LIMIT` are `PIC S9(10)V99` [app/cbl/CBTRN02C.cbl:187] [app/cpy/CVACT01Y.cpy:8,13-14]; the `COMPUTE` has no `ON SIZE ERROR` [app/cbl/CBTRN02C.cbl:403-405]. ◐ A result of 1,000,000,000.00 or more loses its high-order digit (e.g. `999,999,999.99 + 1.00` stored as `0.99`) and then passes the limit test. ▲ anomaly-candidate (D4, hardcoded limit smaller than the operands) [app/cbl/CBTRN02C.cbl:187,403-407].
- **103 — expiry.** ● `ACCT-EXPIRAION-DATE PIC X(10)` (typo preserved from the copybook) is compared alphanumerically with the first 10 bytes of `DALYTRAN-ORIG-TS PIC X(26)`; a transaction is rejected when the origination date is strictly later than the expiry date (equal dates pass) [app/cbl/CBTRN02C.cbl:414-420] [app/cpy/CVACT01Y.cpy:11] [app/cpy/CVTRA06Y.cpy:16].
  - Worked example (● operator, values illustrative): `ACCT-EXPIRAION-DATE = '2025-12-31'`, `DALYTRAN-ORIG-TS = '2026-01-15-10.30.00.000000'` → `(1:10) = '2026-01-15'`; `'2025-12-31' >= '2026-01-15'` is false → reason 103. With `DALYTRAN-ORIG-TS = '2025-12-31-23.59.59.000000'` → equal → passes.
  - ◐ The comparison is only meaningful if both fields hold zero-padded `YYYY-MM-DD` text; an origination timestamp of SPACES or LOW-VALUES compares lower than any date and therefore **passes** (D5, date-as-string arithmetic) [app/cbl/CBTRN02C.cbl:414]. ○ Format guarantees on `DALYTRAN-ORIG-TS` are a question.
- **Precedence / single reason slot.** ● Tests 102 and 103 run sequentially inside the same `NOT INVALID KEY` branch and both `MOVE` into the same `WS-VALIDATION-FAIL-REASON`: a transaction that is both overlimit and past expiry is rejected with reason `103` only, the 102 reason and description having been overwritten [app/cbl/CBTRN02C.cbl:403-420,180-182]. ▲ anomaly-candidate (D8): last-writer-wins on the reason code hides multi-cause rejects. ○ Intended precedence is a question.
- **Not validated anywhere:** ● `DALYTRAN-TYPE-CD` / `DALYTRAN-CAT-CD` are never checked against a transaction-type or category reference (the program opens no such file) [app/cbl/CBTRN02C.cbl:28-61,370-422]; `DALYTRAN-ID` is not checked for uniqueness before posting (see §1.6 step 7) [app/cbl/CBTRN02C.cbl:425,562-579]; `DALYTRAN-AMT` has no zero/sign/plausibility check [app/cbl/CBTRN02C.cbl:370-422].

### 1.6 Posting (`2000-POST-TRANSACTION`, `2700-*`, `2800-*`, `2900-*`)

Order of effects for one valid transaction — category balance first, then account, then transaction master:

1. ● Build `TRAN-RECORD` field by field from `DALYTRAN-RECORD`: `TRAN-ID ← DALYTRAN-ID`, `TRAN-TYPE-CD ← DALYTRAN-TYPE-CD`, `TRAN-CAT-CD ← DALYTRAN-CAT-CD`, `TRAN-SOURCE ← DALYTRAN-SOURCE`, `TRAN-DESC ← DALYTRAN-DESC`, `TRAN-AMT ← DALYTRAN-AMT`, `TRAN-MERCHANT-ID ← DALYTRAN-MERCHANT-ID`, `TRAN-MERCHANT-NAME ← DALYTRAN-MERCHANT-NAME`, `TRAN-MERCHANT-CITY ← DALYTRAN-MERCHANT-CITY`, `TRAN-MERCHANT-ZIP ← DALYTRAN-MERCHANT-ZIP`, `TRAN-CARD-NUM ← DALYTRAN-CARD-NUM`, `TRAN-ORIG-TS ← DALYTRAN-ORIG-TS` [app/cbl/CBTRN02C.cbl:425-436].
   - ● **The transaction id is not assigned by this program**: `TRAN-ID` is a verbatim copy of the incoming `DALYTRAN-ID` [app/cbl/CBTRN02C.cbl:425]. ○ Who assigns `DALYTRAN-ID` and guarantees its uniqueness against the interest ids (`PARM + sequence`, see unit interest-calculation) and online ids is a question.
   - ● `DALYTRAN-PROC-TS` is **not** copied; `TRAN-PROC-TS` is set from the system clock (step 2). The trailing `FILLER PIC X(20)` of `TRAN-RECORD` is never assigned [app/cbl/CBTRN02C.cbl:425-438] [app/cpy/CVTRA05Y.cpy:17-18] [app/cpy/CVTRA06Y.cpy:17]. ◐ Its content is whatever WORKING-STORAGE initialisation the compiler applied (no `VALUE` clause in the copybook).
2. ● `PERFORM Z-GET-DB2-FORMAT-TIMESTAMP`; `MOVE DB2-FORMAT-TS TO TRAN-PROC-TS` [app/cbl/CBTRN02C.cbl:437-438]. Timestamp algorithm: `MOVE FUNCTION CURRENT-DATE TO COBOL-TS`, then `DB2-YYYY ← COB-YYYY`, `DB2-MM ← COB-MM`, `DB2-DD ← COB-DD`, `DB2-HH ← COB-HH`, `DB2-MIN ← COB-MIN`, `DB2-SS ← COB-SS`, `DB2-MIL ← COB-MIL`, `DB2-REST ← '0000'`, separators `'-'` into `DB2-STREEP-1..3` and `'.'` into `DB2-DOT-1..3` [app/cbl/CBTRN02C.cbl:692-705].
   - Worked example (● mapping): `CURRENT-DATE = '2026092014053277+0000'` → `COB-YYYY='2026'`, `COB-MM='09'`, `COB-DD='20'`, `COB-HH='14'`, `COB-MIN='05'`, `COB-SS='32'`, `COB-MIL='77'`, `COB-REST='+0000'` → `TRAN-PROC-TS = '2026-09-20-14.05.32.770000'`. ◐ The microsecond part is hundredths of a second × 10 000: resolution is 10 ms, and the timezone offset in `COB-REST` is discarded.
3. ● `PERFORM 2700-UPDATE-TCATBAL` [app/cbl/CBTRN02C.cbl:440]: key `FD-TRANCAT-ACCT-ID ← XREF-ACCT-ID`, `FD-TRANCAT-TYPE-CD ← DALYTRAN-TYPE-CD`, `FD-TRANCAT-CD ← DALYTRAN-CAT-CD`; `WS-CREATE-TRANCAT-REC = 'N'`; `READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD`, `INVALID KEY` → `DISPLAY 'TCATBAL record not found for key : ' FD-TRAN-CAT-KEY '.. Creating.'`, flag `'Y'` [app/cbl/CBTRN02C.cbl:467-479]. ● Status check: `IF TCATBALF-STATUS = '00' OR '23'` → ok, else `'ERROR READING TRANSACTION BALANCE FILE'` + abend (`'23'` = record not found is the expected miss) [app/cbl/CBTRN02C.cbl:481-493].
   - ● Create path `2700-A-CREATE-TCATBAL-REC`: `INITIALIZE TRAN-CAT-BAL-RECORD`; `TRANCAT-ACCT-ID ← XREF-ACCT-ID`, `TRANCAT-TYPE-CD ← DALYTRAN-TYPE-CD`, `TRANCAT-CD ← DALYTRAN-CAT-CD`; `ADD DALYTRAN-AMT TO TRAN-CAT-BAL` (0 + amount); `WRITE FD-TRAN-CAT-BAL-RECORD FROM TRAN-CAT-BAL-RECORD`; status `'00'` else `'ERROR WRITING TRANSACTION BALANCE FILE'` + abend [app/cbl/CBTRN02C.cbl:503-524].
   - ● Update path `2700-B-UPDATE-TCATBAL-REC`: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`; `REWRITE FD-TRAN-CAT-BAL-RECORD FROM TRAN-CAT-BAL-RECORD`; status `'00'` else `'ERROR REWRITING TRANSACTION BALANCE FILE'` + abend [app/cbl/CBTRN02C.cbl:526-542].
   - Worked example (● formula): key `00000000012` + `'02'` + `0003`, `DALYTRAN-AMT = 75.25`: record absent → new `TRAN-CAT-BAL = 0 + 75.25 = 75.25`; record present with `TRAN-CAT-BAL = 120.00` → `195.25`. Negative amounts reduce the category balance the same way (`120.00 + (-50.00) = 70.00`).
   - ● `TRAN-CAT-BAL PIC S9(09)V99` [app/cpy/CVTRA01Y.cpy:9]; the `ADD` has no `ON SIZE ERROR` [app/cbl/CBTRN02C.cbl:508,527]. ◐ Overflow past 999,999,999.99 truncates silently.
   - ● The create path keys the new record on `DALYTRAN-TYPE-CD` / `DALYTRAN-CAT-CD` exactly as received; since neither code is validated (§1.5, "Not validated anywhere"), an unknown or mistyped type/category code silently creates a new `TCATBAL` row instead of being rejected [app/cbl/CBTRN02C.cbl:370-378,503-510]. ○ Whether category-balance rows may only exist for codes present in the type/category reference files is a question.
4. ● `PERFORM 2800-UPDATE-ACCOUNT-REC` [app/cbl/CBTRN02C.cbl:441]: `ADD DALYTRAN-AMT TO ACCT-CURR-BAL`; `IF DALYTRAN-AMT >= 0 ADD DALYTRAN-AMT TO ACCT-CURR-CYC-CREDIT ELSE ADD DALYTRAN-AMT TO ACCT-CURR-CYC-DEBIT` [app/cbl/CBTRN02C.cbl:545-552].
   - Worked example (● formulas): `ACCT-CURR-BAL = 1250.00`, `ACCT-CURR-CYC-CREDIT = 3200.00`, `ACCT-CURR-CYC-DEBIT = -400.00`. Amount `+75.25` → `ACCT-CURR-BAL = 1325.25`, `ACCT-CURR-CYC-CREDIT = 3275.25`, debit unchanged. Amount `-50.00` → `ACCT-CURR-BAL = 1200.00`, `ACCT-CURR-CYC-DEBIT = -450.00`, credit unchanged. ● A zero amount goes to the credit bucket (`>= 0`) [app/cbl/CBTRN02C.cbl:548].
   - ● The `ACCOUNT-RECORD` being rewritten is the one read in `1500-B-LOOKUP-ACCT` with `FD-ACCT-ID` still set to `XREF-ACCT-ID` [app/cbl/CBTRN02C.cbl:394-395,554]. ● All other fields of the record (`ACCT-ACTIVE-STATUS`, `ACCT-CREDIT-LIMIT`, `ACCT-CASH-CREDIT-LIMIT`, `ACCT-OPEN-DATE`, `ACCT-EXPIRAION-DATE`, `ACCT-REISSUE-DATE`, `ACCT-ADDR-ZIP`, `ACCT-GROUP-ID`, `FILLER`) are rewritten unchanged from the READ image [app/cpy/CVACT01Y.cpy:6,8-12,15-17] [app/cbl/CBTRN02C.cbl:395,545-554].
   - ● None of the three `ADD ... TO ACCT-CURR-BAL / ACCT-CURR-CYC-CREDIT / ACCT-CURR-CYC-DEBIT` carries an `ON SIZE ERROR` [app/cbl/CBTRN02C.cbl:547-551]; the targets are `PIC S9(10)V99` [app/cpy/CVACT01Y.cpy:7,13-14]. ◐ A sum beyond 9,999,999,999.99 truncates silently and is then rewritten to the account master.
5. ● `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD` with **only** an `INVALID KEY` clause that sets reason `109` / `'ACCOUNT RECORD NOT FOUND'`; `ACCTFILE-STATUS` is not tested and no abend is raised [app/cbl/CBTRN02C.cbl:554-559].
6. ● **Reason 109 is dead output**: nothing reads `WS-VALIDATION-FAIL-REASON` after `2000-POST-TRANSACTION` returns — the main loop tested it *before* posting and the next iteration resets it to 0 — and `2900-WRITE-TRANSACTION-FILE` is performed unconditionally right after [app/cbl/CBTRN02C.cbl:208-216,441-442,554-559]. ◐ Consequence: if the account REWRITE fails, the category balance has already been updated (step 3), the transaction is still written to the master (step 7), no reject record is produced, and the run ends RC=0 unless other rejects occurred. ▲ anomaly-candidate (D7 silent fallback + D8 dead code) [app/cbl/CBTRN02C.cbl:554-559]. ○ Intended handling is a question.
7. ● `PERFORM 2900-WRITE-TRANSACTION-FILE`: `WRITE FD-TRANFILE-REC FROM TRAN-RECORD`; status `'00'` else `'ERROR WRITING TO TRANSACTION FILE'` + abend [app/cbl/CBTRN02C.cbl:442,562-579]. ◐ A duplicate `TRAN-ID` within the day's file yields VSAM status `'22'` and therefore an abend **after** the category balance and the account were already updated for that transaction (steps 3-5) — partial posting with no compensation [app/cbl/CBTRN02C.cbl:440-442,564-577]. ▲ anomaly-candidate (D2 non-atomic multi-file update; ordering puts the uniqueness failure last).

### 1.7 Reject record (`2500-WRITE-REJECT-REC`)

- ● `MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA` (350 bytes, the input record verbatim); `MOVE WS-VALIDATION-TRAILER TO VALIDATION-TRAILER` (80 bytes: 4-digit reason + 76-char description); `WRITE FD-REJS-RECORD FROM REJECT-RECORD`; status `'00'` else `'ERROR WRITING TO REJECTS FILE'` + abend [app/cbl/CBTRN02C.cbl:446-465].
- ● Output dataset `AWS.M2.CARDDEMO.DALYREJS(+1)`, a GDG whose base is defined by job `DALYREJS` with `LIMIT(5) SCRATCH` [app/jcl/POSTTRAN.jcl:34-38] [app/jcl/DALYREJS.jcl:24-28]. ○ No program in this packet reads the rejects; the consumer and the 5-generation retention policy are a question.
- ● Rejected transactions have **no** effect on `ACCTFILE`, `TCATBALF` or `TRANFILE` (the `ELSE` branch performs only the reject write) [app/cbl/CBTRN02C.cbl:211-216].

### 1.8 Counters and return code

- ● `WS-TRANSACTION-COUNT` = records read (valid + rejected); `WS-REJECT-COUNT` = rejects written; both displayed at end; `RETURN-CODE = 4` iff `WS-REJECT-COUNT > 0` [app/cbl/CBTRN02C.cbl:206,214,227-231].
- ● Posted count is not displayed separately (derivable as processed − rejected, but only if no reason-109 case occurred, see §1.6 step 6) [app/cbl/CBTRN02C.cbl:227-228].

### 1.9 File-status handling and abend path

- ● Pattern for every OPEN/CLOSE and for the DALYTRAN READ, TCATBAL READ/WRITE/REWRITE, TRANFILE WRITE, DALYREJS WRITE: perform the I/O, map status `'00'` → 0 else 12 (READ: `'10'` → 16), then `IF APPL-AOK CONTINUE ELSE DISPLAY <message>, MOVE <status> TO IO-STATUS, PERFORM 9910-DISPLAY-IO-STATUS, PERFORM 9999-ABEND-PROGRAM` [app/cbl/CBTRN02C.cbl:236-369,446-465,467-542,562-690]. ● The pre-set `MOVE 8 TO APPL-RESULT` precedes only the twelve OPEN/CLOSE operations, the DALYREJS WRITE and the TRANFILE WRITE [app/cbl/CBTRN02C.cbl:237,255,274,292,310,328,450,563,583,601,620,638,656,675]; the DALYTRAN READ and the three TCATBAL operations omit it and rely on the status mapping alone [app/cbl/CBTRN02C.cbl:346-356,474-485,510-516,528-534].
- ● Exceptions to the pattern: XREF READ (§1.5 rule 100), ACCOUNT READ (§1.5 rule 101) and ACCOUNT REWRITE (§1.6 step 5) rely on `INVALID KEY` alone [app/cbl/CBTRN02C.cbl:383-391,395-421,554-559].
- ● `9999-ABEND-PROGRAM`: `DISPLAY 'ABENDING PROGRAM'`, `TIMING = 0`, `ABCODE = 999`, `CALL 'CEE3ABD' USING ABCODE, TIMING` — user abend U0999, hard-coded [app/cbl/CBTRN02C.cbl:707-711].
- ● `9910-DISPLAY-IO-STATUS`: if `IO-STATUS NOT NUMERIC OR IO-STAT1 = '9'` → display `IO-STAT1` + binary value of `IO-STAT2` as `NNNN`; else display `'00'` + the two status characters [app/cbl/CBTRN02C.cbl:714-727].
- ● `9300-DALYREJS-CLOSE` tests `DALYREJS-STATUS` but on error moves **`XREFFILE-STATUS`** to `IO-STATUS`, so the displayed status would be the cross-reference file's, not the rejects file's [app/cbl/CBTRN02C.cbl:640-649]. ▲ anomaly-candidate (copy-paste defect in diagnostics).

### 1.10 External calls

- ● `CALL 'CEE3ABD' USING ABCODE, TIMING` (LE abend service) [app/cbl/CBTRN02C.cbl:711].
- ● `FUNCTION CURRENT-DATE` intrinsic [app/cbl/CBTRN02C.cbl:693].
- ● No other CALL, no CICS, no SQL, no MQ [app/cbl/CBTRN02C.cbl:193-727].

---

## 2. Program CBTRN01C — lookup-only predecessor (does not post)

### 2.1 Role and entry point

- ● Batch COBOL program, `PROGRAM-ID. CBTRN01C`, header claims the same function as CBTRN02C: "Post the records from daily transaction file." [app/cbl/CBTRN01C.cbl:2-5,23].
- ● `MAIN-PARA` entry, no `USING` [app/cbl/CBTRN01C.cbl:154-155].
- ◐ No JCL or scheduler file under `app/` names `CBTRN01C` (search over the inventory tree: the only hits are the two `.cbl` files themselves); the program has no visible trigger. ○ Whether it is retired, run manually, or a prototype is a question.
- ● Having read the program end to end (lines 154-489): **it writes nothing** — no `WRITE`, `REWRITE`, or `DELETE` statement exists; all six files are opened `INPUT` [app/cbl/CBTRN01C.cbl:254,273,291,309,327,345]. ▲ anomaly-candidate (D3 stub body): the header promises posting, the body performs lookups and `DISPLAY`s only [app/cbl/CBTRN01C.cbl:5,155-197].

### 2.2 Files

| Internal file | DDNAME | Org / access | Open mode | Record key | Used by logic? | Anchor |
|---|---|---|---|---|---|---|
| `DALYTRAN-FILE` | `DALYTRAN` | SEQUENTIAL / SEQUENTIAL | INPUT | — | yes (driver) | ● [app/cbl/CBTRN01C.cbl:29-32,66-69,203] |
| `CUSTOMER-FILE` | `CUSTFILE` | INDEXED / RANDOM | INPUT | `FD-CUST-ID PIC 9(09)` | **no** — opened and closed, never read | ● [app/cbl/CBTRN01C.cbl:34-38,71-74,273,381] |
| `XREF-FILE` | `XREFFILE` | INDEXED / RANDOM | INPUT | `FD-XREF-CARD-NUM PIC X(16)` | yes | ● [app/cbl/CBTRN01C.cbl:40-44,76-79,229] |
| `CARD-FILE` | `CARDFILE` | INDEXED / RANDOM | INPUT | `FD-CARD-NUM PIC X(16)` | **no** — opened and closed, never read | ● [app/cbl/CBTRN01C.cbl:46-50,81-84,309,417] |
| `ACCOUNT-FILE` | `ACCTFILE` | INDEXED / RANDOM | INPUT | `FD-ACCT-ID PIC 9(11)` | yes | ● [app/cbl/CBTRN01C.cbl:52-56,86-89,243] |
| `TRANSACT-FILE` | `TRANFILE` | INDEXED / RANDOM | **INPUT** | `FD-TRANS-ID PIC X(16)` | **no** — opened and closed, never read or written | ● [app/cbl/CBTRN01C.cbl:58-62,91-94,345,453] |

- ● Copybooks: `CVTRA06Y`, `CVCUS01Y`, `CVACT03Y`, `CVACT02Y`, `CVACT01Y`, `CVTRA05Y` [app/cbl/CBTRN01C.cbl:99,104,109,114,119,124]. `CVCUS01Y` and `CVACT02Y` are declared but no field of theirs is referenced in the procedure division [app/cbl/CBTRN01C.cbl:155-489].

### 2.3 Working storage of note

- ● `WS-MISC-VARIABLES`: `WS-XREF-READ-STATUS PIC 9(04)`, `WS-ACCT-READ-STATUS PIC 9(04)` — 0 = found, 4 = `INVALID KEY` [app/cbl/CBTRN01C.cbl:149-151,233,247].
- ● `END-OF-DAILY-TRANS-FILE PIC X(01) VALUE 'N'`, `APPL-RESULT` with the same 0/8/12/16 conventions, `ABCODE`, `TIMING` [app/cbl/CBTRN01C.cbl:142-148].
- ● Duplicate FILE SECTION data-names: `FD-CUST-DATA` is declared under both `FD-TRAN-RECORD` (`X(334)`) and `FD-CUSTFILE-REC` (`X(491)`); `FD-ACCT-DATA` under both `FD-ACCTFILE-REC` (`X(289)`) and `FD-TRANFILE-REC` (`X(334)`). None of the four is referenced in the PROCEDURE DIVISION [app/cbl/CBTRN01C.cbl:69,74,89,94,154-489]. ▲ anomaly-candidate (copy-paste FD naming, same pattern as CBTRN02C §1.3).

### 2.4 Main algorithm (numbered)

1. ● `DISPLAY 'START OF EXECUTION OF PROGRAM CBTRN01C'`; open DALYTRAN, CUSTFILE, XREFFILE, CARDFILE, ACCTFILE, TRANFILE — all `INPUT`; non-`'00'` → abend [app/cbl/CBTRN01C.cbl:156-162,252-359].
2. ● Loop `PERFORM UNTIL END-OF-DAILY-TRANS-FILE = 'Y'`; `IF END-OF-DAILY-TRANS-FILE = 'N'` → `PERFORM 1000-DALYTRAN-GET-NEXT`; if still `'N'` → `DISPLAY DALYTRAN-RECORD` (every input record echoed) [app/cbl/CBTRN01C.cbl:164-169].
3. ● Then, **outside** the inner EOF test: `WS-XREF-READ-STATUS = 0`; `MOVE DALYTRAN-CARD-NUM TO XREF-CARD-NUM`; `PERFORM 2000-LOOKUP-XREF`; if found (`= 0`) → `WS-ACCT-READ-STATUS = 0`, `MOVE XREF-ACCT-ID TO ACCT-ID`, `PERFORM 3000-READ-ACCOUNT`, and on miss `DISPLAY 'ACCOUNT ' ACCT-ID ' NOT FOUND'`; if not found → `DISPLAY 'CARD NUMBER ' DALYTRAN-CARD-NUM ' COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-' DALYTRAN-ID` [app/cbl/CBTRN01C.cbl:170-184].
4. ● Because step 3 is not guarded by the inner `IF END-OF-DAILY-TRANS-FILE = 'N'` (that `IF` closes at line 169), the iteration in which the READ returns `'10'` still performs the XREF and ACCOUNT lookups once more, on the `DALYTRAN-RECORD` content left over from the previous record (`READ ... INTO` does not move on an unsuccessful read) [app/cbl/CBTRN01C.cbl:164-186,203]. ▲ anomaly-candidate (D6 loop tail): one spurious duplicate lookup/display of the last record at EOF; harmless only because the program writes nothing.
5. ● `2000-LOOKUP-XREF`: `MOVE XREF-CARD-NUM TO FD-XREF-CARD-NUM`; `READ XREF-FILE RECORD INTO CARD-XREF-RECORD KEY IS FD-XREF-CARD-NUM`; `INVALID KEY` → `DISPLAY 'INVALID CARD NUMBER FOR XREF'`, status 4; `NOT INVALID KEY` → displays `XREF-CARD-NUM`, `XREF-ACCT-ID`, `XREF-CUST-ID` [app/cbl/CBTRN01C.cbl:227-239].
6. ● `3000-READ-ACCOUNT`: `MOVE ACCT-ID TO FD-ACCT-ID`; `READ ACCOUNT-FILE RECORD INTO ACCOUNT-RECORD KEY IS FD-ACCT-ID`; `INVALID KEY` → `DISPLAY 'INVALID ACCOUNT NUMBER FOUND'`, status 4; else `DISPLAY 'SUCCESSFUL READ OF ACCOUNT FILE'` [app/cbl/CBTRN01C.cbl:241-250]. ● Nothing is done with the account record afterwards [app/cbl/CBTRN01C.cbl:173-179].
7. ● Close all six files, `DISPLAY 'END OF EXECUTION OF PROGRAM CBTRN01C'`, `GOBACK` [app/cbl/CBTRN01C.cbl:188-197,361-467]. ● No `RETURN-CODE` is set: the step always ends RC=0 regardless of unverifiable cards [app/cbl/CBTRN01C.cbl:155-197].

### 2.5 Error handling

- ● Same `APPL-RESULT` / `Z-DISPLAY-IO-STATUS` / `Z-ABEND-PROGRAM` (`CEE3ABD`, `ABCODE = 999`) pattern as CBTRN02C [app/cbl/CBTRN01C.cbl:202-225,252-467,469-489].
- ● `9000-DALYTRAN-CLOSE` tests `DALYTRAN-STATUS` but on error displays `'ERROR CLOSING CUSTOMER FILE'` and moves **`CUSTFILE-STATUS`** to `IO-STATUS` [app/cbl/CBTRN01C.cbl:361-376]. ▲ anomaly-candidate (copy-paste defect in diagnostics).

### 2.6 CBTRN01C vs CBTRN02C — what each does and does not do

| Aspect | CBTRN01C | CBTRN02C | Anchors |
|---|---|---|---|
| Card lookup via XREF | ● yes, display only | ● yes → reason 100 | [app/cbl/CBTRN01C.cbl:227-239] [app/cbl/CBTRN02C.cbl:380-392] |
| Account lookup | ● yes, display only | ● yes → reason 101 | [app/cbl/CBTRN01C.cbl:241-250] [app/cbl/CBTRN02C.cbl:393-399] |
| Overlimit / expiry rules | ● none | ● reasons 102, 103 | [app/cbl/CBTRN01C.cbl:164-186] [app/cbl/CBTRN02C.cbl:403-420] |
| Category balance update | ● none (no TCATBAL file) | ● create-or-add | [app/cbl/CBTRN01C.cbl:29-62] [app/cbl/CBTRN02C.cbl:467-542] |
| Account balance update | ● none (ACCTFILE INPUT) | ● `ACCT-CURR-BAL`, cycle credit/debit, REWRITE | [app/cbl/CBTRN01C.cbl:327] [app/cbl/CBTRN02C.cbl:545-559] |
| Transaction master | ● opened INPUT, never touched | ● opened OUTPUT, one WRITE per posted transaction | [app/cbl/CBTRN01C.cbl:345] [app/cbl/CBTRN02C.cbl:256,564] |
| Reject file | ● none | ● `DALYREJS`, 430-byte records | — / [app/cbl/CBTRN02C.cbl:446-465] |
| Customer / card master files | ● opened, unused | ● not opened | [app/cbl/CBTRN01C.cbl:273,309] [app/cbl/CBTRN02C.cbl:28-61] |
| Counters / RC | ● none | ● processed/rejected, RC=4 on rejects | — / [app/cbl/CBTRN02C.cbl:227-231] |
| EOF handling | ● stale-record lookup at EOF | ● correct | [app/cbl/CBTRN01C.cbl:164-186] [app/cbl/CBTRN02C.cbl:202-219] |
| JCL trigger | ◐ none found | ● `POSTTRAN` STEP15 | — / [app/jcl/POSTTRAN.jcl:23] |

◐ CBTRN01C reads as an earlier lookup prototype of which CBTRN02C is the completed version (same file conventions, same status/abend boilerplate, same header text).

---

## 3. Copybooks owned by the packet

### 3.1 CVTRA06Y — `DALYTRAN-RECORD` (RECLN 350)

- ● Input record of the daily transaction file; 14 fields, see data-dictionary §1 [app/cpy/CVTRA06Y.cpy:2-18].
- ● Field-for-field identical in names (prefix `DALYTRAN-` vs `TRAN-`), PIC clauses and order to `TRAN-RECORD` [app/cpy/CVTRA06Y.cpy:4-18] [app/cpy/CVTRA05Y.cpy:4-18].

### 3.2 CVTRA05Y — `TRAN-RECORD` (RECLN 350)

- ● Record of the transaction master KSDS; key `TRAN-ID PIC X(16)` at offset 0 matches `KEYS(16 0)` of the cluster definition [app/cpy/CVTRA05Y.cpy:5] [app/jcl/TRANFILE.jcl:53].
- ● `TRAN-PROC-TS PIC X(26)` starts at byte offset 304 (16+2+4+10+100+11+9+50+50+10+16+26 = 304), which is exactly the alternate index `KEYS(26 304)` — the AIX is on the processing timestamp [app/cpy/CVTRA05Y.cpy:5-17] [app/jcl/TRANFILE.jcl:77,84] [app/jcl/TRANIDX.jcl:20,27].

---

## 4. JCL

### 4.1 POSTTRAN.jcl — run the daily posting

- ● Single step `STEP15 EXEC PGM=CBTRN02C`; DD bindings listed in §1.2 [app/jcl/POSTTRAN.jcl:23-42].
- ● Creates a new rejects generation `AWS.M2.CARDDEMO.DALYREJS(+1)` `DISP=(NEW,CATLG,DELETE)`, `RECFM=F`, `LRECL=430` [app/jcl/POSTTRAN.jcl:34-38].
- ● No SORT, no IDCAMS, no CICS close/open step [app/jcl/POSTTRAN.jcl:1-45].

### 4.2 TRANFILE.jcl — (re)define and seed the transaction master

Steps in order:

1. ● `CLCIFIL EXEC PGM=SDSF`: `/F CICSAWSA,'CEMT SET FIL(TRANSACT ) CLO'` and `/F CICSAWSA,'CEMT SET FIL(CXACAIX ) CLO'` — close the CICS files `TRANSACT` and `CXACAIX` in region `CICSAWSA` [app/jcl/TRANFILE.jcl:22-27].
2. ● `STEP05 IDCAMS`: `DELETE AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS CLUSTER`, `DELETE AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX ALTERNATEINDEX`, each followed by `IF MAXCC LE 08 THEN SET MAXCC = 0` (missing objects tolerated) [app/jcl/TRANFILE.jcl:32-41].
3. ● `STEP10 IDCAMS`: `DEFINE CLUSTER` `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`, `CYLINDERS(1 5)`, `VOLUMES(AWSHJ1)`, `KEYS(16 0)`, `RECORDSIZE(350 350)`, `SHAREOPTIONS(2 3)`, `ERASE`, `INDEXED`; DATA/INDEX components `.DATA`/`.INDEX` [app/jcl/TRANFILE.jcl:46-62]. ● No `REUSE` attribute [app/jcl/TRANFILE.jcl:49-58].
4. ● `STEP15 IDCAMS REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` — loads the KSDS from **`AWS.M2.CARDDEMO.DALYTRAN.PS.INIT`** [app/jcl/TRANFILE.jcl:67-75]. ▲ anomaly-candidate (naming/intent): the transaction master is seeded from a dataset named as a daily-transaction "INIT" file; ○ whether that is the intended seed is a question.
5. ● `STEP20 IDCAMS DEFINE ALTERNATEINDEX` `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` `RELATE(...KSDS)`, `KEYS(26 304)`, `NONUNIQUEKEY`, `UPGRADE`, `RECORDSIZE(350,350)`, `VOLUMES(AWSHJ1)`, `CYLINDERS(5,1)` [app/jcl/TRANFILE.jcl:79-92].
6. ● `STEP25 IDCAMS DEFINE PATH` `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` `PATHENTRY(...AIX)` [app/jcl/TRANFILE.jcl:96-102].
7. ● `STEP30 IDCAMS BLDINDEX INDATASET(...KSDS) OUTDATASET(...AIX)` [app/jcl/TRANFILE.jcl:106-112].
8. ● `OPCIFIL EXEC PGM=SDSF`: reopen `TRANSACT` and `CXACAIX` in CICS [app/jcl/TRANFILE.jcl:116-121].

- ● Because the AIX is `UPGRADE`, every WRITE by CBTRN02C into the base KSDS also maintains the timestamp index [app/jcl/TRANFILE.jcl:86] [app/cbl/CBTRN02C.cbl:564]. ◐ `CXACAIX` is the CICS file name for the AIX path (not defined in this packet).

### 4.3 TRANIDX.jcl — rebuild only the alternate index

- ● Steps `STEP20`/`STEP25`/`STEP30` are a verbatim copy of TRANFILE.jcl steps 5-7 (same names, same `KEYS(26 304) NONUNIQUEKEY UPGRADE`, same PATH, same BLDINDEX), without the delete, define, load and CICS steps [app/jcl/TRANIDX.jcl:22-55] [app/jcl/TRANFILE.jcl:79-112]. ◐ Standalone AIX rebuild after the base cluster has been loaded by another route (e.g. COMBTRAN REPRO). ▲ anomaly-candidate (duplicated JCL, two copies to keep in sync).

### 4.4 COMBTRAN.jcl — monthly merge of backed-up master and system-generated transactions

1. ● `STEP05R EXEC PGM=SORT`: `SORTIN` is the concatenation `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` + `AWS.M2.CARDDEMO.SYSTRAN(0)`; `SYMNAMES` defines `TRAN-ID,1,16,CH`; `SORT FIELDS=(TRAN-ID,A)`; `SORTOUT` = `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)`, `DCB=(*.SORTIN)`, `SPACE=(CYL,(1,1),RLSE)` [app/jcl/COMBTRAN.jcl:22-37]. ● The sort key is bytes 1-16 = `TRAN-ID` [app/cpy/CVTRA05Y.cpy:5].
2. ● `STEP10 IDCAMS REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)`: loads `TRANSACT.COMBINED(+1)` into `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` [app/jcl/COMBTRAN.jcl:41-49].
- ● Scheduling: Control-M job `COMBTRAN` ("MONTHLY COMBTRAN") in folder `MONTHLY-InterestCalculation`, in-condition `MONTHLY-InterestCalculation-INTCALC`, out-condition `MONTHLY-InterestCalculation-COMBTRAN` (consumed by `WAITSTEP`) [app/scheduler/CardDemo.controlm:75-83].
- ◐ `SYSTRAN(0)` is the interest-transaction file written by `INTCALC`/CBACT04C (see unit interest-calculation, which raised the question "what consumes SYSTRAN(+1)" — this step is the answer). ◐ `TRANSACT.BKUP(0)` is produced by job `TRANBKP` ("REPRO and Delete Transaction Master": REPRO of `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` to `AWS.M2.CARDDEMO.TRANSACT.BKUP(+1)`), scheduled daily in Control-M folder `DAILY-TransactionBackup` — seen only as targeted spans [app/jcl/TRANBKP.jcl:1,27,33] [app/scheduler/CardDemo.controlm:8-12]; TRANBKP is outside this packet.
- ◐ The REPRO has no `REPLACE`: if the KSDS already holds records with the same `TRAN-ID`, IDCAMS reports duplicates and stops after its error threshold. ○ The intended daily/monthly sequence among `TRANBKP` (backup+delete), `POSTTRAN` (`OPEN OUTPUT`), `COMBTRAN` (REPRO) and `TRANIDX` — i.e. which job is expected to find the KSDS empty — is not derivable from the packet (question).

### 4.5 DALYREJS.jcl — define the rejects GDG

- ● `STEP05 IDCAMS DEFINE GENERATIONDATAGROUP (NAME(AWS.M2.CARDDEMO.DALYREJS) LIMIT(5) SCRATCH)` — at most 5 generations kept, older ones scratched [app/jcl/DALYREJS.jcl:21-28].
- ● The step comment reads "DELETE TRANSACATION MASTER VSAM FILE IF ONE ALREADY EXISTS", which does not describe the step (copy-paste from TRANFILE.jcl) [app/jcl/DALYREJS.jcl:19] [app/jcl/TRANFILE.jcl:30]. ▲ anomaly-candidate (misleading comment).

### 4.6 Dataset flow between the jobs (this packet only)

- ● `TRANFILE` → defines/loads `TRANSACT.VSAM.KSDS` (+AIX, PATH) from `DALYTRAN.PS.INIT` [app/jcl/TRANFILE.jcl:35-112].
- ● `POSTTRAN` → reads `DALYTRAN.PS`, `CARDXREF.VSAM.KSDS`; updates `ACCTDATA.VSAM.KSDS`, `TCATBALF.VSAM.KSDS`; writes `TRANSACT.VSAM.KSDS` (OPEN OUTPUT) and `DALYREJS(+1)` [app/jcl/POSTTRAN.jcl:28-42].
- ● `COMBTRAN` → `TRANSACT.BKUP(0)` + `SYSTRAN(0)` → sort → `TRANSACT.COMBINED(+1)` → REPRO into `TRANSACT.VSAM.KSDS` [app/jcl/COMBTRAN.jcl:23-48].
- ● `TRANIDX` → rebuilds `TRANSACT.VSAM.AIX` from the KSDS [app/jcl/TRANIDX.jcl:25-54].
- ● `DALYREJS` → one-off GDG base definition for `POSTTRAN`'s rejects [app/jcl/DALYREJS.jcl:24-28].
- ● No job in the packet produces `AWS.M2.CARDDEMO.DALYTRAN.PS` (the daily input) [app/jcl/POSTTRAN.jcl:30-31]. ○ Its producer (online capture? external feed?) is a question.

---

## 5. Anomaly candidates (collected)

- ▲ anomaly-candidate: transaction master opened `OUTPUT` (load mode) by the daily poster, contradicting the "update" comment and the REPRO loads by other jobs [app/cbl/CBTRN02C.cbl:256] [app/jcl/POSTTRAN.jcl:20-21] [app/jcl/COMBTRAN.jcl:48].
- ▲ anomaly-candidate (D7/D8): reason `109` set on account REWRITE failure is never written or acted upon; transaction still written to master, category balance already updated [app/cbl/CBTRN02C.cbl:554-559,441-442].
- ▲ anomaly-candidate (D8): single reason slot, `103` overwrites `102` [app/cbl/CBTRN02C.cbl:403-420].
- ▲ anomaly-candidate (D2/non-atomic): TCATBAL → ACCOUNT → TRANSACT update order with abend on duplicate `TRAN-ID` last; no restart protection [app/cbl/CBTRN02C.cbl:440-442,564-577].
- ▲ anomaly-candidate (D4): `WS-TEMP-BAL PIC S9(09)V99` narrower than the `S9(10)V99` operands, no `ON SIZE ERROR` [app/cbl/CBTRN02C.cbl:187,403-405].
- ▲ anomaly-candidate (D5): expiry check is a string compare of `X(10)` date vs `TS(1:10)`; blank timestamp passes [app/cbl/CBTRN02C.cbl:414].
- ▲ anomaly-candidate (D7): XREF/ACCOUNT READs test `INVALID KEY` only, statuses never checked [app/cbl/CBTRN02C.cbl:383-391,395-421].
- ▲ anomaly-candidate (D3): `* ADD MORE VALIDATIONS HERE`; no `ACCT-ACTIVE-STATUS`, card status, type/category validation [app/cbl/CBTRN02C.cbl:377] [app/cpy/CVACT01Y.cpy:6].
- ▲ anomaly-candidate (semantics): positive amounts accumulate into `ACCT-CURR-CYC-CREDIT`, negative into `ACCT-CURR-CYC-DEBIT`; overlimit test uses `CREDIT - DEBIT` (gross volume) [app/cbl/CBTRN02C.cbl:403-407,548-552].
- ▲ anomaly-candidate (diagnostics): `9300-DALYREJS-CLOSE` displays `XREFFILE-STATUS` [app/cbl/CBTRN02C.cbl:649]; CBTRN01C `9000-DALYTRAN-CLOSE` displays `'ERROR CLOSING CUSTOMER FILE'` / `CUSTFILE-STATUS` [app/cbl/CBTRN01C.cbl:372-373].
- ▲ anomaly-candidate (D3): CBTRN01C claims to post but writes nothing; three files opened and never used; no JCL trigger [app/cbl/CBTRN01C.cbl:5,254-345].
- ▲ anomaly-candidate (D6): CBTRN01C performs one extra lookup on the stale last record at EOF [app/cbl/CBTRN01C.cbl:164-186].
- ▲ anomaly-candidate (JCL): TRANIDX duplicates TRANFILE steps 20-30 verbatim [app/jcl/TRANIDX.jcl:22-55] [app/jcl/TRANFILE.jcl:79-112]; DALYREJS.jcl step comment describes a different step [app/jcl/DALYREJS.jcl:19]; transaction master seeded from `DALYTRAN.PS.INIT` [app/jcl/TRANFILE.jcl:69-70].
- ▲ anomaly-candidate (ops): POSTTRAN itself has no CICS close/open steps; the closing is delegated to the CA7 predecessors `CLOSEFIL → CBPAUP0J` and reopening to `WAITSTEP → OPENFIL`, and `TCATBALF` is absent from the CEMT lists [app/jcl/POSTTRAN.jcl:23-42] [app/jcl/TRANFILE.jcl:22-27,55] [app/scheduler/CardDemo.ca7:18,42-43,70,97,124] [app/jcl/CLOSEFIL.jcl:26-30].
- ▲ anomaly-candidate (naming): duplicate FILE SECTION data-names `FD-ACCT-DATA` (CBTRN02C) and `FD-CUST-DATA` / `FD-ACCT-DATA` (CBTRN01C), all unreferenced [app/cbl/CBTRN02C.cbl:74,89] [app/cbl/CBTRN01C.cbl:69,74,89,94].
- ▲ anomaly-candidate (missing rule): unknown `DALYTRAN-TYPE-CD` / `DALYTRAN-CAT-CD` values create new `TCATBAL` rows instead of being rejected [app/cbl/CBTRN02C.cbl:370-378,503-510].
- Checked, none found in this packet: S1 plaintext secrets (no passwords/keys in the programs or JCL [app/cbl/CBTRN02C.cbl:1-731] [app/jcl/POSTTRAN.jcl:1-45]); S2 authorization (batch, no user context); S3 injection (no dynamic command/SQL construction); D1 unreachable branches other than the reason-109 dead output above; D9 resource leaks — every abend path is via `CEE3ABD` after the failing I/O, files left to LE/OS closing [app/cbl/CBTRN02C.cbl:707-711].
