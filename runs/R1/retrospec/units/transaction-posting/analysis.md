# Unit `transaction-posting` — analysis

Packet `transaction-posting.p1` (the unit's only packet). All 9 packet files were
read in full; no `▲ partial read`, no `▲ windowed read`.

Confidence: `●` CONFIRMED (the anchor proves it) · `◐` INFERRED · `○` GAP.

---

## 0. How the two programs relate

- `●` The unit owns **two** COBOL programs that carry the *same* header
  `Function    : Post the records from daily transaction file.`:
  `CBTRN01C` [app/cbl/CBTRN01C.cbl:1-6] and `CBTRN02C`
  [app/cbl/CBTRN02C.cbl:1-6]. They read the same input DD name `DALYTRAN`
  [app/cbl/CBTRN01C.cbl:29-32], [app/cbl/CBTRN02C.cbl:29-32].
- `●` Only **`CBTRN02C`** actually posts. `CBTRN01C` performs no `WRITE`, no
  `REWRITE` and no `DELETE` anywhere in its PROCEDURE DIVISION
  [app/cbl/CBTRN01C.cbl:154-489]; its entire per-record effect is a set of
  `DISPLAY` statements [app/cbl/CBTRN01C.cbl:168], [app/cbl/CBTRN01C.cbl:178],
  [app/cbl/CBTRN01C.cbl:181-183], [app/cbl/CBTRN01C.cbl:232-238],
  [app/cbl/CBTRN01C.cbl:246-249].
  `▲ anomaly-candidate: program named and commented as a poster that posts
  nothing — the header comment contradicts the code [app/cbl/CBTRN01C.cbl:5],
  [app/cbl/CBTRN01C.cbl:154-197].`
- `●` The posting job `POSTTRAN` executes **only** `CBTRN02C`
  [app/jcl/POSTTRAN.jcl:23]; it is the single `EXEC PGM=` of the job
  [app/jcl/POSTTRAN.jcl:23-42].
- `◐` `CBTRN01C` therefore has no runner in this repository: a repo-wide search
  over `app/` for the literal `CBTRN01C` matched only its own source file
  (`grep -rl CBTRN01C app/` → `app/cbl/CBTRN01C.cbl`). Stated `◐` because a
  grep is not an anchorable source span; the anchor that *is* provable is that
  the only posting JCL in the packet runs `CBTRN02C`
  [app/jcl/POSTTRAN.jcl:23].
- `◐` Read as a pair, `CBTRN01C` looks like an earlier / read-only precursor of
  `CBTRN02C`: same driving loop shape, same XREF-to-ACCOUNT resolution chain,
  and a `CEE3ABD` abend helper plus file-status renderer whose bodies are
  line-for-line identical [app/cbl/CBTRN01C.cbl:469-489] vs
  [app/cbl/CBTRN02C.cbl:707-727], but with the mutation half missing.
  `●` **The two programs name those paragraphs differently** — grep for the
  wrong one and it does not exist in that program: `CBTRN01C` has
  `Z-ABEND-PROGRAM` [app/cbl/CBTRN01C.cbl:469] and `Z-DISPLAY-IO-STATUS`
  [app/cbl/CBTRN01C.cbl:476], while `CBTRN02C` has `9999-ABEND-PROGRAM`
  [app/cbl/CBTRN02C.cbl:707] and `9910-DISPLAY-IO-STATUS`
  [app/cbl/CBTRN02C.cbl:714]. `○` Whether `CBTRN01C` is a retired first version, a
  dry-run/verification utility, or dead code is not decidable from the source —
  see `questions.md` Q-01.
- `●` Nothing is handed from one program to the other: `CBTRN01C` produces no
  dataset. Its only outputs are SYSOUT `DISPLAY`s
  [app/cbl/CBTRN01C.cbl:156-195].

---

## 1. `CBTRN01C` — daily transaction verification pass (no posting)

### 1.1 Role and interfaces

- `●` Batch COBOL, `PROGRAM-ID. CBTRN01C`, author `AWS`
  [app/cbl/CBTRN01C.cbl:22-24].
- `●` Six files are SELECTed: `DALYTRAN-FILE` (sequential, DD `DALYTRAN`),
  `CUSTOMER-FILE` (indexed/random, DD `CUSTFILE`, key `FD-CUST-ID`),
  `XREF-FILE` (indexed/random, DD `XREFFILE`, key `FD-XREF-CARD-NUM`),
  `CARD-FILE` (indexed/random, DD `CARDFILE`, key `FD-CARD-NUM`),
  `ACCOUNT-FILE` (indexed/random, DD `ACCTFILE`, key `FD-ACCT-ID`),
  `TRANSACT-FILE` (indexed/random, DD `TRANFILE`, key `FD-TRANS-ID`)
  [app/cbl/CBTRN01C.cbl:29-62].
- `●` All six are opened `INPUT` [app/cbl/CBTRN01C.cbl:254],
  [app/cbl/CBTRN01C.cbl:273], [app/cbl/CBTRN01C.cbl:291],
  [app/cbl/CBTRN01C.cbl:309], [app/cbl/CBTRN01C.cbl:327],
  [app/cbl/CBTRN01C.cbl:345] — including `TRANSACT-FILE`, the transaction
  master [app/cbl/CBTRN01C.cbl:345].
- `●` `CUSTOMER-FILE`, `CARD-FILE` and `TRANSACT-FILE` are opened and closed but
  never READ: the only `READ` verbs in the program are against `DALYTRAN-FILE`
  [app/cbl/CBTRN01C.cbl:203], `XREF-FILE` [app/cbl/CBTRN01C.cbl:229] and
  `ACCOUNT-FILE` [app/cbl/CBTRN01C.cbl:243].
  `▲ anomaly-candidate: three datasets are allocated, opened and closed for no
  functional purpose — an unnecessary allocation/enqueue on the customer, card
  and transaction-master files [app/cbl/CBTRN01C.cbl:307-323],
  [app/cbl/CBTRN01C.cbl:343-359].`

### 1.2 Algorithm, numbered

1. `●` `DISPLAY 'START OF EXECUTION OF PROGRAM CBTRN01C'`, then open all six
   files in order DALYTRAN, CUSTFILE, XREFFILE, CARDFILE, ACCTFILE, TRANFILE
   [app/cbl/CBTRN01C.cbl:156-162].
2. `●` Loop `PERFORM UNTIL END-OF-DAILY-TRANS-FILE = 'Y'`
   [app/cbl/CBTRN01C.cbl:164-186].
3. `●` `PERFORM 1000-DALYTRAN-GET-NEXT` → `READ DALYTRAN-FILE INTO
   DALYTRAN-RECORD`; status `'00'` → APPL-RESULT 0; status `'10'` (EOF) →
   APPL-RESULT 16 → `END-OF-DAILY-TRANS-FILE = 'Y'`; any other status →
   APPL-RESULT 12 → display, dump status, abend
   [app/cbl/CBTRN01C.cbl:202-225].
4. `●` If not EOF, `DISPLAY DALYTRAN-RECORD` — the whole 350-byte record,
   including the card number, is written to SYSOUT
   [app/cbl/CBTRN01C.cbl:167-169].
   `▲ anomaly-candidate: full card number (DALYTRAN-CARD-NUM, PIC X(16)) echoed
   unmasked to job output [app/cbl/CBTRN01C.cbl:168],
   [app/cbl/CBTRN01C.cbl:181], [app/cbl/CBTRN01C.cbl:236].`
5. `●` `MOVE 0 TO WS-XREF-READ-STATUS`, `MOVE DALYTRAN-CARD-NUM TO
   XREF-CARD-NUM`, `PERFORM 2000-LOOKUP-XREF`
   [app/cbl/CBTRN01C.cbl:170-172].
   `▲ anomaly-candidate: these three statements sit OUTSIDE the
   "IF END-OF-DAILY-TRANS-FILE = 'N'" guard that protects the DISPLAY
   [app/cbl/CBTRN01C.cbl:167-172], so after the EOF read the loop still
   performs one extra XREF lookup (and possibly an ACCOUNT read) on the
   STALE last record. The equivalent block in CBTRN02C is correctly inside
   the guard [app/cbl/CBTRN02C.cbl:205-217].`
   - `●` **The two lookup keys are written into the result-record buffers, not
     into scratch fields.** `MOVE DALYTRAN-CARD-NUM TO XREF-CARD-NUM`
     [app/cbl/CBTRN01C.cbl:171] targets the first field *of*
     `CARD-XREF-RECORD` [app/cpy/CVACT03Y.cpy:4-5], which the very next
     `READ XREF-FILE RECORD INTO CARD-XREF-RECORD` then overwrites wholesale
     [app/cbl/CBTRN01C.cbl:229]; `MOVE XREF-ACCT-ID TO ACCT-ID`
     [app/cbl/CBTRN01C.cbl:175] likewise targets the first field of
     `ACCOUNT-RECORD` [app/cpy/CVACT01Y.cpy:4-5], overwritten by
     `READ ACCOUNT-FILE RECORD INTO ACCOUNT-RECORD`
     [app/cbl/CBTRN01C.cbl:243]. Both are then copied on into the FD key
     fields [app/cbl/CBTRN01C.cbl:228], [app/cbl/CBTRN01C.cbl:242].
     `◐` Harmless as written — nothing reads the pre-READ value back — but it
     means two copybook record areas are mutated by this program even though
     it persists nothing, and it is why the stale-record path below has a key
     to work with at all.
   - `●` **Empty daily file — the real first-iteration behaviour.** `DALYTRAN-
     RECORD` comes from `COPY CVTRA06Y` in WORKING-STORAGE with no `VALUE`
     clause [app/cbl/CBTRN01C.cbl:99], [app/cpy/CVTRA06Y.cpy:4-18]. On a file
     with zero records, `1000-DALYTRAN-GET-NEXT` returns `'10'` on the *first*
     read and sets the EOF flag [app/cbl/CBTRN01C.cbl:203-217]; the `DISPLAY`
     is skipped, but statements 170-172 still execute
     [app/cbl/CBTRN01C.cbl:167-172] and the XREF lookup runs against a
     **never-initialised** `DALYTRAN-CARD-NUM`. `◐` That key will not match,
     so the program prints one spurious
     `'CARD NUMBER ... COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-'`
     naming garbage [app/cbl/CBTRN01C.cbl:180-184] before closing cleanly with
     RC 0. This is distinct from the non-empty case described above, where the
     extra lookup at least runs on the stale last record.
6. `●` `2000-LOOKUP-XREF`: `MOVE XREF-CARD-NUM TO FD-XREF-CARD-NUM`, then
   `READ XREF-FILE RECORD INTO CARD-XREF-RECORD KEY IS FD-XREF-CARD-NUM`.
   `INVALID KEY` → `DISPLAY 'INVALID CARD NUMBER FOR XREF'` and
   `MOVE 4 TO WS-XREF-READ-STATUS`. `NOT INVALID KEY` → displays card number,
   account id and customer id [app/cbl/CBTRN01C.cbl:227-239].
7. `●` If `WS-XREF-READ-STATUS = 0`: `MOVE XREF-ACCT-ID TO ACCT-ID` and
   `PERFORM 3000-READ-ACCOUNT`; if the account read failed, `DISPLAY 'ACCOUNT '
   ACCT-ID ' NOT FOUND'` [app/cbl/CBTRN01C.cbl:173-179].
8. `●` Else (card unknown): `DISPLAY 'CARD NUMBER ' DALYTRAN-CARD-NUM ' COULD
   NOT BE VERIFIED. SKIPPING TRANSACTION ID-' DALYTRAN-ID`
   [app/cbl/CBTRN01C.cbl:180-184]. "Skipping" is accurate only in the sense
   that nothing is done for *any* record.
9. `●` `3000-READ-ACCOUNT`: `MOVE ACCT-ID TO FD-ACCT-ID`, `READ ACCOUNT-FILE
   RECORD INTO ACCOUNT-RECORD KEY IS FD-ACCT-ID`; `INVALID KEY` → display +
   `MOVE 4 TO WS-ACCT-READ-STATUS` [app/cbl/CBTRN01C.cbl:241-250].
10. `●` After the loop, close the six files in the same order and
    `DISPLAY 'END OF EXECUTION OF PROGRAM CBTRN01C'`, `GOBACK`
    [app/cbl/CBTRN01C.cbl:188-197].
11. `●` No record counters, no reject file, no return code is set — the program
    always ends with RC 0 unless it abends [app/cbl/CBTRN01C.cbl:154-197].

### 1.3 Error handling

- `●` Every OPEN/CLOSE follows the same template: seed `APPL-RESULT` with 8,
  perform the verb, set 0 on `'00'` else 12, and on non-zero
  `DISPLAY` a message, `MOVE <file>-STATUS TO IO-STATUS`,
  `PERFORM Z-DISPLAY-IO-STATUS`, `PERFORM Z-ABEND-PROGRAM`
  [app/cbl/CBTRN01C.cbl:252-268].
- `●` `Z-ABEND-PROGRAM` calls the Language Environment service `CEE3ABD` with
  `ABCODE = 999` and `TIMING = 0` [app/cbl/CBTRN01C.cbl:469-473].
  `◐` `TIMING = 0` is the LE convention for "abend immediately, no normal
  termination processing", so buffers are not guaranteed flushed.
- `●` `Z-DISPLAY-IO-STATUS` renders the two-byte file status as four characters,
  handling the VSAM `'9x'` form by reinterpreting byte 2 as a binary number
  [app/cbl/CBTRN01C.cbl:476-489].
- `●` **Copy-paste defect**: `9000-DALYTRAN-CLOSE` tests `DALYTRAN-STATUS`
  but, on failure, displays `'ERROR CLOSING CUSTOMER FILE'` and dumps
  `CUSTFILE-STATUS` — the wrong message *and* the wrong status field
  [app/cbl/CBTRN01C.cbl:361-377].
  `▲ anomaly-candidate: diagnostic reports a different file than the one that
  failed [app/cbl/CBTRN01C.cbl:372-373].`
- `●` `9000-` to `9500-` seed the result with `ADD 8 TO ZERO GIVING APPL-RESULT`
  where the OPEN paragraphs use `MOVE 8 TO APPL-RESULT` — same effect, two
  idioms [app/cbl/CBTRN01C.cbl:362] vs [app/cbl/CBTRN01C.cbl:253].

---

## 2. `CBTRN02C` — the real poster

### 2.1 Role and interfaces

- `●` `PROGRAM-ID. CBTRN02C`, author `AWS` [app/cbl/CBTRN02C.cbl:22-24].
- `●` Six files [app/cbl/CBTRN02C.cbl:29-61]:

  | Logical file | DD | Organization | Key | OPEN mode |
  |---|---|---|---|---|
  | `DALYTRAN-FILE` | `DALYTRAN` | SEQUENTIAL | — | `INPUT` [app/cbl/CBTRN02C.cbl:238] |
  | `TRANSACT-FILE` | `TRANFILE` | INDEXED / RANDOM | `FD-TRANS-ID` | **`OUTPUT`** [app/cbl/CBTRN02C.cbl:256] |
  | `XREF-FILE` | `XREFFILE` | INDEXED / RANDOM | `FD-XREF-CARD-NUM` | `INPUT` [app/cbl/CBTRN02C.cbl:275] |
  | `DALYREJS-FILE` | `DALYREJS` | SEQUENTIAL | — | `OUTPUT` [app/cbl/CBTRN02C.cbl:293] |
  | `ACCOUNT-FILE` | `ACCTFILE` | INDEXED / RANDOM | `FD-ACCT-ID` | `I-O` [app/cbl/CBTRN02C.cbl:311] |
  | `TCATBAL-FILE` | `TCATBALF` | INDEXED / RANDOM | `FD-TRAN-CAT-KEY` | `I-O` [app/cbl/CBTRN02C.cbl:329] |

- `●` **What the source proves**: `0100-TRANFILE-OPEN` codes
  `OPEN OUTPUT TRANSACT-FILE` and abends unless `TRANFILE-STATUS = '00'`
  [app/cbl/CBTRN02C.cbl:254-270]. The file is declared
  `ORGANIZATION IS INDEXED` / `ACCESS MODE IS RANDOM`
  [app/cbl/CBTRN02C.cbl:34-38], and the JCL points that DD at the live
  transaction master `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` with `DISP=SHR`
  [app/jcl/POSTTRAN.jcl:28-29]. The only verb ever issued against the file is
  `WRITE` [app/cbl/CBTRN02C.cbl:564] — the program never reads it.
- `◐` **What that means at runtime**: on a VSAM KSDS, `OPEN OUTPUT` is a *load*
  open — it replaces the cluster's contents rather than adding to them. Stated
  `◐`, not `●`: the anchor [app/cbl/CBTRN02C.cbl:254-270] proves the verb and
  its status check, not the access-method behaviour, which is external
  knowledge (the IBM VSAM/COBOL open-mode contract) and is asserted nowhere in
  this repository. Every downstream consequence below inherits this `◐`.
  `▲ anomaly-candidate (◐, resting on the open-mode premise above): every
  POSTTRAN run empties the transaction master and leaves only the transactions
  posted by that run. If the premise holds this is the single most destructive
  behaviour in the unit [app/cbl/CBTRN02C.cbl:256],
  [app/jcl/POSTTRAN.jcl:28-29]. It is the premise a reviewer should confirm
  first, because 2.9 (idempotency), the TRANSACT.VSAM.KSDS row of flows.md
  section 7, the COMBTRAN ordering constraint in 3.2 and Q-02/Q-14 all depend
  on it and on nothing else.`
  `◐` The existence of the separate `COMBTRAN` job, which re-merges a backup
  generation `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` with the system-generated
  `AWS.M2.CARDDEMO.SYSTRAN(0)` and REPROs the result back into the master
  [app/jcl/COMBTRAN.jcl:22-48], reads as the compensating step for exactly that
  truncation. `○` Whether that ordering is the intended operational contract is
  not stated anywhere — Q-02.

### 2.2 Main algorithm, numbered

1. `●` `DISPLAY 'START OF EXECUTION OF PROGRAM CBTRN02C'`, then the six opens in
   order DALYTRAN, TRANFILE, XREFFILE, DALYREJS, ACCTFILE, TCATBALF
   [app/cbl/CBTRN02C.cbl:194-200].
2. `●` `PERFORM UNTIL END-OF-FILE = 'Y'` [app/cbl/CBTRN02C.cbl:202-219].
3. `●` `PERFORM 1000-DALYTRAN-GET-NEXT` — identical status logic to `CBTRN01C`:
   `'00'` to 0, `'10'` to 16 to EOF, anything else to 12 and abend
   [app/cbl/CBTRN02C.cbl:345-369].
4. `●` `ADD 1 TO WS-TRANSACTION-COUNT` [app/cbl/CBTRN02C.cbl:206].
5. `●` Reset the verdict: `MOVE 0 TO WS-VALIDATION-FAIL-REASON`,
   `MOVE SPACES TO WS-VALIDATION-FAIL-REASON-DESC`
   [app/cbl/CBTRN02C.cbl:208-209].
6. `●` `PERFORM 1500-VALIDATE-TRAN` [app/cbl/CBTRN02C.cbl:210].
7. `●` If `WS-VALIDATION-FAIL-REASON = 0` → `PERFORM 2000-POST-TRANSACTION`;
   else `ADD 1 TO WS-REJECT-COUNT` and `PERFORM 2500-WRITE-REJECT-REC`
   [app/cbl/CBTRN02C.cbl:211-216].
8. `●` After the loop: close all six files, `DISPLAY 'TRANSACTIONS PROCESSED :'`
   and `'TRANSACTIONS REJECTED  :'`, and `IF WS-REJECT-COUNT > 0 MOVE 4 TO
   RETURN-CODE` [app/cbl/CBTRN02C.cbl:221-232]. So **any** reject makes the
   step end RC=4; the job has no `COND`/`IF` to act on it
   [app/jcl/POSTTRAN.jcl:23-42].

### 2.3 Validation rules — exact order and meaning

`●` `1500-VALIDATE-TRAN` runs exactly two checks, short-circuiting after the
first [app/cbl/CBTRN02C.cbl:370-378]; the comment
`* ADD MORE VALIDATIONS HERE` [app/cbl/CBTRN02C.cbl:377] marks it as
deliberately incomplete.

**Check 1 — card is known (`1500-A-LOOKUP-XREF`)**
`●` `MOVE DALYTRAN-CARD-NUM TO FD-XREF-CARD-NUM`, `READ XREF-FILE INTO
CARD-XREF-RECORD`. `INVALID KEY` → reason **`100`**, description
`'INVALID CARD NUMBER FOUND'` [app/cbl/CBTRN02C.cbl:380-392].
`●` On success this is what supplies `XREF-ACCT-ID`, used both as the account
key and as the TCATBAL key [app/cbl/CBTRN02C.cbl:394],
[app/cbl/CBTRN02C.cbl:469].

**Check 2 — account exists (`1500-B-LOOKUP-ACCT`), only if check 1 passed**
`●` `MOVE XREF-ACCT-ID TO FD-ACCT-ID`, `READ ACCOUNT-FILE INTO ACCOUNT-RECORD`.
`INVALID KEY` → reason **`101`**, `'ACCOUNT RECORD NOT FOUND'`
[app/cbl/CBTRN02C.cbl:393-399].

**Check 2a — credit limit (inside `NOT INVALID KEY`)**
`●` The projected exposure is computed as

```
COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT
                    - ACCT-CURR-CYC-DEBIT
                    + DALYTRAN-AMT
```
[app/cbl/CBTRN02C.cbl:403-405], then
`IF ACCT-CREDIT-LIMIT >= WS-TEMP-BAL` → pass, else reason **`102`**,
`'OVERLIMIT TRANSACTION'` [app/cbl/CBTRN02C.cbl:407-413].

- `●` The comparison is `>=`: a transaction that lands *exactly* on the credit
  limit is **accepted** [app/cbl/CBTRN02C.cbl:407].
- `●` `ACCT-CURR-BAL` is **not** an operand of the limit test — only the two
  current-cycle buckets are [app/cbl/CBTRN02C.cbl:403-405].
- `●` **Both operands of this test are owned by a different unit.** Neither
  `CBTRN02C` nor `CBTRN01C` contains a single statement that zeroes, subtracts
  from or otherwise shrinks `ACCT-CURR-CYC-CREDIT` or `ACCT-CURR-CYC-DEBIT`:
  the only writes in the whole unit are the two `ADD`s of
  `2800-UPDATE-ACCOUNT-REC` [app/cbl/CBTRN02C.cbl:549],
  [app/cbl/CBTRN02C.cbl:551], and the only read is this test
  [app/cbl/CBTRN02C.cbl:403-404]. **Evidence from the sibling unit
  `interest-calculation`, cited here because the coupling is real and not an
  assumption**: `CBACT04C`'s `1050-UPDATE-ACCOUNT` issues
  `MOVE 0 TO ACCT-CURR-CYC-CREDIT` and `MOVE 0 TO ACCT-CURR-CYC-DEBIT`
  immediately before its `REWRITE` of the same account record
  **[app/cbl/CBACT04C.cbl:353-354]**, [app/cbl/CBACT04C.cbl:350-356].
  So "current cycle" does **not** mean a calendar period known to this
  program: `◐` it means *since the last successful interest run*, and this
  unit's authorisation check is only meaningful relative to that run.
  `▲ anomaly-candidate: the credit-limit rule has an unstated cross-job
  precondition. If the interest run is skipped, fails, or is run against a
  different account population, the buckets keep growing monotonically
  [app/cbl/CBTRN02C.cbl:549], [app/cbl/CBTRN02C.cbl:551] until WS-TEMP-BAL
  exceeds ACCT-CREDIT-LIMIT permanently and every subsequent transaction on
  the account fails check 102 [app/cbl/CBTRN02C.cbl:407-413] — a hard decline
  with no expiry and no diagnostic distinguishing it from a genuine
  over-limit. The two programs share no scheduling constraint that enforces
  the pairing [app/jcl/POSTTRAN.jcl:1-42]. See Q-22.`
- `●` No `ROUNDED`, no `ON SIZE ERROR` on this `COMPUTE`
  [app/cbl/CBTRN02C.cbl:403-405].
- `●` `WS-TEMP-BAL` is `PIC S9(09)V99` [app/cbl/CBTRN02C.cbl:187] while both
  cycle buckets and the credit limit are `PIC S9(10)V99`
  [app/cpy/CVACT01Y.cpy:8], [app/cpy/CVACT01Y.cpy:13-14].
  `▲ anomaly-candidate: the receiving field is one decimal digit SHORTER than
  its operands; a result of 1 000 000 000.00 or more is silently truncated on
  the left, which can turn an over-limit transaction into an apparently tiny
  one and let it through [app/cbl/CBTRN02C.cbl:187],
  [app/cbl/CBTRN02C.cbl:403-405].`

**Check 2b — account not expired (also inside `NOT INVALID KEY`)**
`●` `IF ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` → pass, else reason
**`103`**, `'TRANSACTION RECEIVED AFTER ACCT EXPIRATION'`
[app/cbl/CBTRN02C.cbl:414-420]. The source typo `ACCT-EXPIRAION-DATE` is
preserved [app/cpy/CVACT01Y.cpy:11].

- `●` This is an **alphanumeric** comparison of `PIC X(10)`
  [app/cpy/CVACT01Y.cpy:11] against the first 10 bytes of a `PIC X(26)`
  timestamp [app/cpy/CVTRA06Y.cpy:16].
- `◐` It only yields a correct chronological ordering if both are
  `YYYY-MM-DD`; nothing in either declaration or any comment states the format.
  Q-03.

**Rule-ordering defects**

- `●` Checks 2a and 2b are **not** short-circuited relative to each other: 2b
  runs unconditionally after 2a [app/cbl/CBTRN02C.cbl:407-420].
  `▲ anomaly-candidate: a transaction that is BOTH over limit and past
  expiration is reported as 103 only — reason 102 is overwritten and the
  overlimit condition disappears from the reject file
  [app/cbl/CBTRN02C.cbl:410], [app/cbl/CBTRN02C.cbl:417].`
- `●` `ACCT-ACTIVE-STATUS` [app/cpy/CVACT01Y.cpy:6] is never referenced
  anywhere in `CBTRN02C` — the copybook is included
  [app/cbl/CBTRN02C.cbl:121] but the field appears in no statement of the
  PROCEDURE DIVISION [app/cbl/CBTRN02C.cbl:193-727].
  `▲ anomaly-candidate: transactions post to closed / inactive accounts.`
- `●` `ACCT-CASH-CREDIT-LIMIT` [app/cpy/CVACT01Y.cpy:9] is likewise never used —
  there is no cash-advance-specific limit check.
- `●` No card-level check at all: `CBTRN02C` does not open the card file
  [app/cbl/CBTRN02C.cbl:29-61], so card status and card expiry are never tested
  (unlike `CBTRN01C`, which at least allocates `CARDFILE`
  [app/cbl/CBTRN01C.cbl:46-50]).
- `●` `DALYTRAN-AMT` is never range- or sign-checked; `DALYTRAN-TYPE-CD` and
  `DALYTRAN-CAT-CD` are never validated against any code table — they are moved
  straight through [app/cbl/CBTRN02C.cbl:426-427] and used as part of the
  TCATBAL key [app/cbl/CBTRN02C.cbl:470-471].

**Reason-code catalogue (`WS-VALIDATION-FAIL-REASON`, `PIC 9(04)`
[app/cbl/CBTRN02C.cbl:181])**

| Code | Description literal | Set at | Reaches the reject file? |
|---|---|---|---|
| `0000` | (spaces) | [app/cbl/CBTRN02C.cbl:208-209] | n/a — means "post it" |
| `0100` | `INVALID CARD NUMBER FOUND` | [app/cbl/CBTRN02C.cbl:385-387] | `●` yes |
| `0101` | `ACCOUNT RECORD NOT FOUND` | [app/cbl/CBTRN02C.cbl:397-399] | `●` yes |
| `0102` | `OVERLIMIT TRANSACTION` | [app/cbl/CBTRN02C.cbl:410-412] | `●` yes, unless overwritten by 103 |
| `0103` | `TRANSACTION RECEIVED AFTER ACCT EXPIRATION` | [app/cbl/CBTRN02C.cbl:417-419] | `●` yes |
| `0109` | `ACCOUNT RECORD NOT FOUND` | [app/cbl/CBTRN02C.cbl:556-558] | `●` **no** — see 2.5 |

`●` Codes 104-108 do not exist in the source; the numbering jumps from 103 to
109 [app/cbl/CBTRN02C.cbl:417], [app/cbl/CBTRN02C.cbl:556]. `○` Whether the gap
encodes retired rules is unknowable from the code — Q-04.

### 2.4 The posting algorithm (`2000-POST-TRANSACTION`)

`●` [app/cbl/CBTRN02C.cbl:424-444].

1. `●` Build `TRAN-RECORD` field by field from `DALYTRAN-RECORD`: `TRAN-ID`,
   `TRAN-TYPE-CD`, `TRAN-CAT-CD`, `TRAN-SOURCE`, `TRAN-DESC`, `TRAN-AMT`,
   `TRAN-MERCHANT-ID`, `TRAN-MERCHANT-NAME`, `TRAN-MERCHANT-CITY`,
   `TRAN-MERCHANT-ZIP`, `TRAN-CARD-NUM`, `TRAN-ORIG-TS`
   [app/cbl/CBTRN02C.cbl:425-436]. Every pair is same-picture, so no
   truncation: compare [app/cpy/CVTRA06Y.cpy:4-18] with
   [app/cpy/CVTRA05Y.cpy:4-18] — the two layouts are field-for-field identical,
   both 350 bytes.
2. `●` `PERFORM Z-GET-DB2-FORMAT-TIMESTAMP` then
   `MOVE DB2-FORMAT-TS TO TRAN-PROC-TS` — the posting stamp is the machine
   clock at posting time, not a business date
   [app/cbl/CBTRN02C.cbl:437-438], [app/cbl/CBTRN02C.cbl:692-705].
3. `●` `PERFORM 2700-UPDATE-TCATBAL` (category balance)
   [app/cbl/CBTRN02C.cbl:440].
4. `●` `PERFORM 2800-UPDATE-ACCOUNT-REC` (account balances)
   [app/cbl/CBTRN02C.cbl:441].
5. `●` `PERFORM 2900-WRITE-TRANSACTION-FILE` (transaction master)
   [app/cbl/CBTRN02C.cbl:442].

`●` **Order matters**: both balance mutations are persisted *before* the
transaction master write [app/cbl/CBTRN02C.cbl:440-442].
`▲ anomaly-candidate: if the master WRITE fails (e.g. duplicate key, status
'22'), 2900 abends [app/cbl/CBTRN02C.cbl:566-578] with the account and the
category balance ALREADY updated on disk — money moved with no transaction
record behind it.`

**`TRAN-DESC` — comparison with the `interest-calculation` unit**
`●` Here the full field is copied: `MOVE DALYTRAN-DESC TO TRAN-DESC`, both
`PIC X(100)` [app/cbl/CBTRN02C.cbl:429], [app/cpy/CVTRA06Y.cpy:9],
[app/cpy/CVTRA05Y.cpy:9]. All 100 bytes of `TRAN-DESC` are therefore defined by
this writer, which **differs** from the interest writer `CBACT04C`, reported by
the `interest-calculation` unit to leave bytes 25-100 uninitialised. `◐` The
consequence is that the transaction master mixes fully-populated descriptions
(posted daily transactions) with partly-uninitialised ones (interest
transactions) — a reader cannot assume the field is clean.

**`FILLER PIC X(20)` at the tail of `TRAN-RECORD`**
`●` [app/cpy/CVTRA05Y.cpy:18] is never set by `2000-POST-TRANSACTION`
[app/cbl/CBTRN02C.cbl:425-438] and `TRAN-RECORD` is a WORKING-STORAGE item
brought in by `COPY CVTRA05Y` with no `VALUE` clause
[app/cbl/CBTRN02C.cbl:107].
`▲ anomaly-candidate: bytes 331-350 of every posted transaction record carry
whatever the compiler's WORKING-STORAGE initialisation left there, identical
for every record of the run [app/cpy/CVTRA05Y.cpy:18],
[app/cbl/CBTRN02C.cbl:107].`

### 2.5 Balance mutation — every statement that moves money

**Category balance (`2700-UPDATE-TCATBAL` / `-A` / `-B`)**
`●` [app/cbl/CBTRN02C.cbl:467-542].

1. `●` Key is built as `XREF-ACCT-ID` + `DALYTRAN-TYPE-CD` + `DALYTRAN-CAT-CD`
   into `FD-TRAN-CAT-KEY` [app/cbl/CBTRN02C.cbl:469-471]. Note the account id
   comes from the **xref**, not from the account record.
2. `●` `MOVE 'N' TO WS-CREATE-TRANCAT-REC`; `READ TCATBAL-FILE INTO
   TRAN-CAT-BAL-RECORD`; `INVALID KEY` → display `'TCATBAL record not found for
   key : ... .. Creating.'` and set the flag to `'Y'`
   [app/cbl/CBTRN02C.cbl:473-479].
3. `●` Status gate: `IF TCATBALF-STATUS = '00' OR '23'` → ok, else abend
   [app/cbl/CBTRN02C.cbl:481-493]; so the code tolerates exactly one status
   besides success, and it is the status the `INVALID KEY` branch just above
   corresponds to [app/cbl/CBTRN02C.cbl:474-479]. `◐` `'23'` is the VSAM
   "record not found" status — that mapping is the COBOL file-status contract,
   external knowledge, not something the anchor proves; no comment or literal
   in the source names it.
4. `●` Create path `2700-A-CREATE-TCATBAL-REC`
   [app/cbl/CBTRN02C.cbl:503-524]:
   `INITIALIZE TRAN-CAT-BAL-RECORD`, then move the three key parts, then
   `ADD DALYTRAN-AMT TO TRAN-CAT-BAL` (adding to a field `INITIALIZE` has just
   zeroed), then `WRITE FD-TRAN-CAT-BAL-RECORD FROM TRAN-CAT-BAL-RECORD`.
   Non-`'00'` → abend.
   `▲ anomaly-candidate: INITIALIZE without REPLACING does not touch FILLER
   items, so the FILLER PIC X(22) of the new record [app/cpy/CVTRA01Y.cpy:10]
   keeps whatever the previous READ INTO left in WORKING-STORAGE
   [app/cbl/CBTRN02C.cbl:504], [app/cbl/CBTRN02C.cbl:474] — residual data from
   another account's balance record is written into the new one.`
5. `●` Update path `2700-B-UPDATE-TCATBAL-REC`
   [app/cbl/CBTRN02C.cbl:526-542]: `ADD DALYTRAN-AMT TO TRAN-CAT-BAL` then
   `REWRITE FD-TRAN-CAT-BAL-RECORD FROM TRAN-CAT-BAL-RECORD`. Non-`'00'` →
   abend.
6. `●` `ADD ... TO TRAN-CAT-BAL` carries **no `ROUNDED`** (none needed: both
   operands are `V99`, `PIC S9(09)V99` [app/cpy/CVTRA06Y.cpy:10],
   [app/cpy/CVTRA01Y.cpy:9]) and **no `ON SIZE ERROR`**
   [app/cbl/CBTRN02C.cbl:508], [app/cbl/CBTRN02C.cbl:527].
   `▲ anomaly-candidate: a category balance that would exceed
   999 999 999.99 wraps silently.`

**Account balances (`2800-UPDATE-ACCOUNT-REC`)**
`●` [app/cbl/CBTRN02C.cbl:545-560]:

```
ADD DALYTRAN-AMT  TO ACCT-CURR-BAL
IF DALYTRAN-AMT >= 0
   ADD DALYTRAN-AMT TO ACCT-CURR-CYC-CREDIT
ELSE
   ADD DALYTRAN-AMT TO ACCT-CURR-CYC-DEBIT
END-IF
REWRITE FD-ACCTFILE-REC FROM  ACCOUNT-RECORD
   INVALID KEY
     MOVE 109 TO WS-VALIDATION-FAIL-REASON
     MOVE 'ACCOUNT RECORD NOT FOUND' TO WS-VALIDATION-FAIL-REASON-DESC
END-REWRITE.
```

- `●` `ACCT-CURR-BAL` moves by the signed amount — a positive `DALYTRAN-AMT`
  **increases** the balance [app/cbl/CBTRN02C.cbl:547].
- `●` Sign routing: `>= 0` → `ACCT-CURR-CYC-CREDIT`, `< 0` →
  `ACCT-CURR-CYC-DEBIT` [app/cbl/CBTRN02C.cbl:548-552]. A zero-amount
  transaction is routed to the credit bucket.
- `●` `ACCT-CURR-CYC-DEBIT` therefore accumulates **negative** values
  [app/cbl/CBTRN02C.cbl:551], and the limit test **subtracts** it
  [app/cbl/CBTRN02C.cbl:404].
  `▲ anomaly-candidate: sign inconsistency between the accumulator and its
  consumer — a negative-amount transaction (payment/refund) RAISES the
  projected exposure instead of lowering it. Worked example in 2.6(b).`
- `●` No `ROUNDED`, no `ON SIZE ERROR` on any of the three `ADD`s
  [app/cbl/CBTRN02C.cbl:547-551]; the account fields are `PIC S9(10)V99`
  [app/cpy/CVACT01Y.cpy:7], [app/cpy/CVACT01Y.cpy:13-14] — **ten** integer
  digits, so the largest value any of them can hold is **9 999 999 999.99** —
  and the amount is `PIC S9(09)V99` [app/cpy/CVTRA06Y.cpy:10], i.e. up to
  999 999 999.99 per transaction.
  `▲ anomaly-candidate: a SINGLE transaction can overflow. Against a balance
  already at or above 9 000 000 000.00, one maximal DALYTRAN-AMT carries the
  sum past 9 999 999 999.99 and, with no ON SIZE ERROR, the high-order digit
  is discarded silently [app/cbl/CBTRN02C.cbl:547], [app/cpy/CVACT01Y.cpy:7],
  [app/cpy/CVTRA06Y.cpy:10]. Cumulative overflow of the two cycle buckets past
  the same 9 999 999 999.99 ceiling truncates the same way
  [app/cbl/CBTRN02C.cbl:549], [app/cbl/CBTRN02C.cbl:551],
  [app/cpy/CVACT01Y.cpy:13-14] — and see the cross-unit note closing this
  section: nothing in THIS unit ever resets those buckets.`
- `●` **`2800` never checks `ACCTFILE-STATUS`** — it is the only money-moving
  paragraph in the program without the `APPL-RESULT` gate that every other I/O
  paragraph carries (contrast [app/cbl/CBTRN02C.cbl:512-524]).
  `▲ anomaly-candidate: a REWRITE failing with anything other than an invalid
  key (e.g. a '9x' logic error) is completely unnoticed
  [app/cbl/CBTRN02C.cbl:554-559].`
- `●` **Reason 109 goes nowhere.** It is set *after* the
  `IF WS-VALIDATION-FAIL-REASON = 0` test that already chose the posting branch
  [app/cbl/CBTRN02C.cbl:211-216], so `2500-WRITE-REJECT-REC` is never reached
  for it; control returns to `2000-POST-TRANSACTION`, which proceeds to
  `2900-WRITE-TRANSACTION-FILE` regardless [app/cbl/CBTRN02C.cbl:441-442].
  `▲ anomaly-candidate: an account update that silently fails still produces a
  transaction-master record and an already-updated category balance, and the
  next record resets the reason to 0 [app/cbl/CBTRN02C.cbl:208]. The failure
  leaves no trace anywhere — not in DALYREJS, not in WS-REJECT-COUNT, not in
  the return code.`

**Cross-unit note — this unit only ever GROWS the two cycle buckets**

- `●` Every statement in this unit that touches `ACCT-CURR-CYC-CREDIT` or
  `ACCT-CURR-CYC-DEBIT` is an `ADD` [app/cbl/CBTRN02C.cbl:548-552]; there is
  no `MOVE 0`, no `SUBTRACT` and no `INITIALIZE` against either field anywhere
  in `CBTRN02C` [app/cbl/CBTRN02C.cbl:193-727] or `CBTRN01C`
  [app/cbl/CBTRN01C.cbl:154-489].
- `●` The reset lives in the sibling unit `interest-calculation`:
  `MOVE 0 TO ACCT-CURR-CYC-CREDIT` / `MOVE 0 TO ACCT-CURR-CYC-DEBIT` in
  `CBACT04C`'s `1050-UPDATE-ACCOUNT` **[app/cbl/CBACT04C.cbl:353-354]** —
  cited here as **evidence from outside this unit's packet**, read directly in
  that program's source, so the coupling is confirmed and not inferred.
- `◐` Consequence for anyone reasoning about this unit in isolation: the
  posting run is a pure accumulator on the two fields its own authorisation
  rule consumes [app/cbl/CBTRN02C.cbl:403-405], and the only thing that ever
  closes the loop is the interest job. That is a money-path dependency between
  the two units — stronger than the `SYSTRAN`/`COMBTRAN` dataset join
  documented in `flows.md` §6, which only concerns history, not authorisation.
  Q-22 asks the business to state the intended cycle boundary.

**Transaction master (`2900-WRITE-TRANSACTION-FILE`)**
`●` `WRITE FD-TRANFILE-REC FROM TRAN-RECORD`; `'00'` → ok, otherwise display,
dump status and abend [app/cbl/CBTRN02C.cbl:562-579]. The key used is
`FD-TRANS-ID`, i.e. the first 16 bytes of the written record = `TRAN-ID` =
`DALYTRAN-ID` [app/cbl/CBTRN02C.cbl:37], [app/cbl/CBTRN02C.cbl:73],
[app/cbl/CBTRN02C.cbl:425].

### 2.6 Worked numeric examples

`◐` Derived by executing the anchored statements by hand; the source contains no
test data for these paths.

**(a) Normal purchase.** Account: `ACCT-CURR-BAL` 800.00, `ACCT-CURR-CYC-CREDIT`
1 000.00, `ACCT-CURR-CYC-DEBIT` -200.00, `ACCT-CREDIT-LIMIT` 5 000.00.
Transaction `DALYTRAN-AMT` = +150.00.

- Limit test [app/cbl/CBTRN02C.cbl:403-407]:
  `WS-TEMP-BAL = 1000.00 - (-200.00) + 150.00 = 1350.00`; `5000.00 >= 1350.00`
  → pass.
- Expiry test [app/cbl/CBTRN02C.cbl:414] passes.
- `2700`: TCATBAL for (acct, type, cat) += 150.00
  [app/cbl/CBTRN02C.cbl:508], [app/cbl/CBTRN02C.cbl:527].
- `2800` [app/cbl/CBTRN02C.cbl:547-549]: `ACCT-CURR-BAL` = 950.00;
  `ACCT-CURR-CYC-CREDIT` = 1 150.00; `ACCT-CURR-CYC-DEBIT` unchanged -200.00.
- `2900`: one 350-byte record written under key = `DALYTRAN-ID`.

**(b) The debit-sign inversion.** Same account, transaction `DALYTRAN-AMT` =
-300.00 (a payment).

- Limit test: `WS-TEMP-BAL = 1000.00 - (-200.00) + (-300.00) = 900.00` → passes.
- `2800` [app/cbl/CBTRN02C.cbl:551]: `ACCT-CURR-BAL` = 500.00;
  `ACCT-CURR-CYC-DEBIT` = -200.00 + (-300.00) = **-500.00**.
- The *next* transaction's limit test now computes
  `1000.00 - (-500.00) + amt = 1500.00 + amt` — the 300.00 payment **increased**
  the measured exposure by 300.00 [app/cbl/CBTRN02C.cbl:403-405],
  [app/cbl/CBTRN02C.cbl:551]. `○` Whether `ACCT-CURR-CYC-DEBIT` is meant to
  hold a positive magnitude (making the `-` correct and the `ADD` wrong) or a
  signed value (making the `-` wrong) cannot be settled from the code — Q-05.

**(c) Exactly on the limit.** Limit 5 000.00, cycle credit 4 900.00, cycle debit
0.00, amount 100.00 → `WS-TEMP-BAL` = 5 000.00, `5000.00 >= 5000.00` →
**posted** [app/cbl/CBTRN02C.cbl:407].

### 2.7 The rejection path

- `●` `2500-WRITE-REJECT-REC` [app/cbl/CBTRN02C.cbl:446-465]:
  `MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA` (the complete, unmodified 350-byte
  input record) and `MOVE WS-VALIDATION-TRAILER TO VALIDATION-TRAILER`
  (4-digit reason + 76-byte description), then
  `WRITE FD-REJS-RECORD FROM REJECT-RECORD` — a 430-byte fixed record
  [app/cbl/CBTRN02C.cbl:81-84], [app/cbl/CBTRN02C.cbl:176-182].
- `●` A failed reject write abends the program
  [app/cbl/CBTRN02C.cbl:452-464].
- `●` **Recoverability of content**: because the whole input record is carried
  verbatim [app/cbl/CBTRN02C.cbl:447], a rejected transaction can in principle
  be corrected and resubmitted — the reject record is a superset of the input
  record.
- `●` **Automatic reprocessing does not exist in this unit**: no packet program
  or JCL reads `AWS.M2.CARDDEMO.DALYREJS`; `POSTTRAN` only writes it
  [app/jcl/POSTTRAN.jcl:34-38] and `DALYREJS.jcl` only defines the GDG base
  [app/jcl/DALYREJS.jcl:21-28]. `○` The manual procedure for rejects is outside
  the code — Q-06.
- `●` **Rejects can be destroyed by an abend.** The DD is
  `DISP=(NEW,CATLG,DELETE)` [app/jcl/POSTTRAN.jcl:34]: the third subparameter
  is the *abnormal-termination* disposition and it is `DELETE`. Any abend in
  `CBTRN02C` — including one raised *by a later transaction* — scratches the
  whole rejects generation, losing every reject already written in that run.
  `▲ anomaly-candidate: the audit trail of rejected money is discarded exactly
  in the failure case where it is most needed [app/jcl/POSTTRAN.jcl:34].`
- `●` The GDG base is `LIMIT(5) SCRATCH` [app/jcl/DALYREJS.jcl:24-28]: only the
  five most recent reject generations survive; older ones are physically
  scratched.

### 2.8 Partial-batch consistency

- `●` There is **no transaction manager**: the program runs under plain batch
  JCL [app/jcl/POSTTRAN.jcl:23-42], uses no CICS or DB2 verbs, and issues no
  syncpoint or rollback anywhere [app/cbl/CBTRN02C.cbl:193-727].
- `●` Updates are applied record-by-record directly to VSAM
  [app/cbl/CBTRN02C.cbl:510], [app/cbl/CBTRN02C.cbl:528],
  [app/cbl/CBTRN02C.cbl:554], [app/cbl/CBTRN02C.cbl:564].
- `◐` Consequence of an abend at transaction *n*: transactions 1..n-1 are fully
  posted to `ACCTDATA` and `TCATBALF` (both `DISP=SHR`, no backup taken in this
  job [app/jcl/POSTTRAN.jcl:39-42]); the transaction master has been emptied by
  the `OPEN OUTPUT` [app/cbl/CBTRN02C.cbl:256] and holds only 1..n-1; the
  rejects generation is deleted [app/jcl/POSTTRAN.jcl:34]; and `DALYTRAN.PS`
  still holds *all* records with no position marker
  [app/jcl/POSTTRAN.jcl:30-31].
- `◐` There is therefore no safe restart: re-running from the top re-applies
  1..n-1 to the balances (see 2.9) while re-emptying the master.
  `○` The documented restart procedure, if any, is not in the code — Q-07.

### 2.9 Duplicate detection and idempotency

- `●` **No duplicate check exists.** `DALYTRAN-ID` is never looked up against the
  transaction master before posting; the master is opened `OUTPUT`, not `I-O`,
  so it cannot even be read [app/cbl/CBTRN02C.cbl:256], and the only verb
  against it is `WRITE` [app/cbl/CBTRN02C.cbl:564].
- `◐` Posting the same daily file twice therefore **doubles** the money: each
  run re-executes `ADD DALYTRAN-AMT TO ACCT-CURR-BAL`
  [app/cbl/CBTRN02C.cbl:547] and `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`
  [app/cbl/CBTRN02C.cbl:508], [app/cbl/CBTRN02C.cbl:527] against the *same*
  `DISP=SHR` VSAM clusters [app/jcl/POSTTRAN.jcl:39-42], while the transaction
  master still looks correct because `OPEN OUTPUT` wiped and reloaded it
  [app/cbl/CBTRN02C.cbl:256].
  `▲ anomaly-candidate: the operation is NOT idempotent, and the artefact an
  operator would inspect to detect a double post (the transaction master) is
  precisely the one that hides it.`
- `◐` Within a *single* run, two input records sharing a `DALYTRAN-ID` collide
  on the KSDS key: the second `WRITE` returns a non-`'00'` status and the
  program abends [app/cbl/CBTRN02C.cbl:566-578] — after both have already hit
  the balances.
- `●` `CBTRN01C` performs no duplicate check either; it never reads the
  transaction master it opens [app/cbl/CBTRN01C.cbl:345],
  [app/cbl/CBTRN01C.cbl:203], [app/cbl/CBTRN01C.cbl:229],
  [app/cbl/CBTRN01C.cbl:243].

### 2.10 File I/O and FILE STATUS — checked, and checked-then-ignored

`●` Complete inventory for `CBTRN02C`:

| Verb | File | Status checked? | Anchor |
|---|---|---|---|
| `OPEN INPUT` | DALYTRAN | yes, else abend | [app/cbl/CBTRN02C.cbl:238-251] |
| `OPEN OUTPUT` | TRANSACT | yes, else abend | [app/cbl/CBTRN02C.cbl:256-269] |
| `OPEN INPUT` | XREF | yes, else abend | [app/cbl/CBTRN02C.cbl:275-288] |
| `OPEN OUTPUT` | DALYREJS | yes, else abend | [app/cbl/CBTRN02C.cbl:293-306] |
| `OPEN I-O` | ACCOUNT | yes, else abend | [app/cbl/CBTRN02C.cbl:311-324] |
| `OPEN I-O` | TCATBAL | yes, else abend | [app/cbl/CBTRN02C.cbl:329-342] |
| `READ` | DALYTRAN | yes: '00'/'10'/other | [app/cbl/CBTRN02C.cbl:346-368] |
| `READ ... INVALID KEY` | XREF | **no status check** — INVALID KEY only | [app/cbl/CBTRN02C.cbl:383-391] |
| `READ ... INVALID KEY` | ACCOUNT | **no status check** — INVALID KEY only | [app/cbl/CBTRN02C.cbl:395-421] |
| `READ ... INVALID KEY` | TCATBAL | yes: '00' or '23' | [app/cbl/CBTRN02C.cbl:474-493] |
| `WRITE` | TCATBAL (create) | yes, else abend | [app/cbl/CBTRN02C.cbl:510-524] |
| `REWRITE` | TCATBAL (update) | yes, else abend | [app/cbl/CBTRN02C.cbl:528-542] |
| `REWRITE ... INVALID KEY` | ACCOUNT | **no status check at all** | [app/cbl/CBTRN02C.cbl:554-559] |
| `WRITE` | TRANSACT | yes, else abend | [app/cbl/CBTRN02C.cbl:564-578] |
| `WRITE` | DALYREJS | yes, else abend | [app/cbl/CBTRN02C.cbl:451-464] |
| `CLOSE` (six) | all | yes, else abend | [app/cbl/CBTRN02C.cbl:582-690] |

- `●` `9300-DALYREJS-CLOSE` tests `DALYREJS-STATUS` but dumps
  `XREFFILE-STATUS` on failure [app/cbl/CBTRN02C.cbl:640],
  [app/cbl/CBTRN02C.cbl:649] — the same copy-paste class of defect as
  [app/cbl/CBTRN01C.cbl:372-373].
  `▲ anomaly-candidate: misleading diagnostic on the rejects-file close path.`
- `●` The XREF and ACCOUNT reads in `1500-A`/`1500-B` rely solely on
  `INVALID KEY`, so an I/O *error* (as opposed to "not found") is reported to
  the business as reason 100 or 101 — "invalid card number" / "account not
  found" [app/cbl/CBTRN02C.cbl:384-387], [app/cbl/CBTRN02C.cbl:396-399].
  `▲ anomaly-candidate: infrastructure failures are laundered into business
  rejections; a broken index would silently reject an entire day's file with
  RC=4 rather than abending.`

### 2.11 Timestamp construction (`Z-GET-DB2-FORMAT-TIMESTAMP`)

- `●` `MOVE FUNCTION CURRENT-DATE TO COBOL-TS`, then reassemble into
  `DB2-FORMAT-TS` [app/cbl/CBTRN02C.cbl:692-705], with the layout declared at
  [app/cbl/CBTRN02C.cbl:150-174] and the intended shape given in the comment
  `* T I M E S T A M P   D B 2  X(26)     EEEE-MM-DD-UU.MM.SS.HH0000`
  [app/cbl/CBTRN02C.cbl:149].
- `◐` `FUNCTION CURRENT-DATE` returns `YYYYMMDDHHMMSShh` where `hh` is
  *hundredths* of a second; `COB-MIL PIC X(02)` takes those two digits
  [app/cbl/CBTRN02C.cbl:157] and they are moved into `DB2-MIL PIC 9(002)`
  [app/cbl/CBTRN02C.cbl:173], with `DB2-REST` forced to `'0000'`
  [app/cbl/CBTRN02C.cbl:701].
  `▲ anomaly-candidate: the fractional part of every TRAN-PROC-TS is
  hundredths padded with four zeros, so the stamp has 10 ms granularity at
  best; combined with NONUNIQUEKEY on the alternate index over that field
  [app/jcl/TRANIDX.jcl:27-28] many transactions in a run share a key value.`
- `●` `COB-REST PIC X(05)` [app/cbl/CBTRN02C.cbl:158] receives the remaining
  bytes of `CURRENT-DATE` and is discarded — the stamp carries no time-zone
  information [app/cbl/CBTRN02C.cbl:692-705].

---

## 3. JCL — commit, restart and dataset lifecycle

### 3.1 `POSTTRAN` — the posting job

- `●` One step, `STEP15 EXEC PGM=CBTRN02C`, `STEPLIB` =
  `AWS.M2.CARDDEMO.LOADLIB` [app/jcl/POSTTRAN.jcl:23-25]. Header comment:
  `Process and load daily transaction file and create transaction category
  balance and update transaction master vsam` [app/jcl/POSTTRAN.jcl:20-21].
- `●` DD to dataset mapping [app/jcl/POSTTRAN.jcl:28-42]:

  | DD | DSN | DISP |
  |---|---|---|
  | `TRANFILE` | `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` | `SHR` |
  | `DALYTRAN` | `AWS.M2.CARDDEMO.DALYTRAN.PS` | `SHR` |
  | `XREFFILE` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | `SHR` |
  | `DALYREJS` | `AWS.M2.CARDDEMO.DALYREJS(+1)` | `(NEW,CATLG,DELETE)` |
  | `ACCTFILE` | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | `SHR` |
  | `TCATBALF` | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | `SHR` |

- `●` `DALYREJS` is the only non-`SHR` allocation: `DISP=(NEW,CATLG,DELETE)`,
  `UNIT=SYSDA`, `DCB=(RECFM=F,LRECL=430,BLKSIZE=0)`, `SPACE=(CYL,(1,1),RLSE)`
  [app/jcl/POSTTRAN.jcl:34-38]. `LRECL=430` matches `FD-REJS-RECORD`
  (350 + 80) exactly [app/cbl/CBTRN02C.cbl:81-84].
- `●` **`DISP=SHR` on every updated VSAM cluster** — `ACCTDATA` and `TCATBALF`
  are updated in place while shareable [app/jcl/POSTTRAN.jcl:39-42].
  `▲ anomaly-candidate: a batch job that mutates the account master with
  DISP=SHR has no dataset-level serialisation against a concurrently-open CICS
  region; TRANFILE.jcl explicitly closes the CICS files before touching the
  same master [app/jcl/TRANFILE.jcl:22-28], and POSTTRAN does not.`
- `●` What survives an abend: the `SHR` datasets keep every update already
  applied (no back-out); the new `DALYREJS` generation is **deleted**
  [app/jcl/POSTTRAN.jcl:34]. There is no checkpoint/restart facility — no
  `CHKPT` DD and no `RESTART` parameter anywhere in the job
  [app/jcl/POSTTRAN.jcl:1-42].

### 3.2 `COMBTRAN` — merge of posted and system-generated transactions

- `●` `STEP05R EXEC PGM=SORT` concatenates `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)`
  and `AWS.M2.CARDDEMO.SYSTRAN(0)` as `SORTIN`, sorts with
  `SORT FIELDS=(TRAN-ID,A)` using `SYMNAMES` `TRAN-ID,1,16,CH`, and writes
  `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` with `DISP=(NEW,CATLG,DELETE)` and
  `DCB=(*.SORTIN)` [app/jcl/COMBTRAN.jcl:22-37].
- `●` `SYSTRAN(0)` is the generation the interest run writes as `(+1)` (the
  ledger records `AWS.M2.CARDDEMO.SYSTRAN` written at
  [app/jcl/INTCALC.jcl:41]) — this is the concrete join between
  `transaction-posting` and `interest-calculation`
  [app/jcl/COMBTRAN.jcl:25-26].
- `●` `STEP10 EXEC PGM=IDCAMS` then `REPRO INFILE(TRANSACT)
  OUTFILE(TRANVSAM)` from `TRANSACT.COMBINED(+1)` into
  `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` with `DISP=SHR` and **no preceding
  DELETE/DEFINE** [app/jcl/COMBTRAN.jcl:41-48].
  `▲ anomaly-candidate: REPRO without REPLACE into a non-empty KSDS fails on
  the first duplicate key; the job's correctness depends on the master having
  been emptied first — an ordering constraint stated nowhere
  [app/jcl/COMBTRAN.jcl:41-48], [app/cbl/CBTRN02C.cbl:256].`
- `●` Both `(+1)` references to `TRANSACT.COMBINED` are in the same job
  [app/jcl/COMBTRAN.jcl:37], [app/jcl/COMBTRAN.jcl:44], so they resolve to the
  same generation; `DISP=(NEW,CATLG,DELETE)` means an abend in STEP10 scratches
  the sorted work file [app/jcl/COMBTRAN.jcl:33].
- `●` **`STEP10` is unconditioned on `STEP05R` having succeeded.** There is no
  `COND=` on the `EXEC` [app/jcl/COMBTRAN.jcl:41], and none anywhere in the
  job [app/jcl/COMBTRAN.jcl:1-52]. `◐` A SORT that fails signals it with a
  high return code rather than an abend, so the *normal* disposition of
  `SORTOUT` applies — `DISP=(NEW,CATLG,DELETE)`, whose first subparameter
  position is `CATLG` [app/jcl/COMBTRAN.jcl:33-37] — and a partial or empty
  `TRANSACT.COMBINED(+1)` is catalogued. `STEP10` then runs anyway and REPROs
  that generation into the live master with `DISP=SHR`
  [app/jcl/COMBTRAN.jcl:41-48].
  `▲ anomaly-candidate: the live transaction master is reloaded from the
  output of a step nobody checked. Combined with the emptying described in
  §2.1, a failed sort can leave the master holding a truncated history with no
  non-zero return code from STEP10 to signal it [app/jcl/COMBTRAN.jcl:22],
  [app/jcl/COMBTRAN.jcl:41-48].`
- `●` **No conditional execution exists anywhere in this unit's JCL**: not one
  `COND=` parameter and not one `RESTART=` parameter in any of the five jobs
  [app/jcl/COMBTRAN.jcl:1-52], [app/jcl/POSTTRAN.jcl:1-42],
  [app/jcl/DALYREJS.jcl:1-32], [app/jcl/TRANFILE.jcl:1-125],
  [app/jcl/TRANIDX.jcl:1-58]. The only conditional logic in the unit is IDCAMS
  `IF MAXCC LE 08 THEN SET MAXCC = 0` inside `TRANFILE` `STEP05`'s `SYSIN`
  [app/jcl/TRANFILE.jcl:37], [app/jcl/TRANFILE.jcl:40], which is a utility
  control statement, not step sequencing. `◐` Every multi-step job in the unit
  therefore runs all its steps regardless of what the previous step returned.
- `○` Which job creates `AWS.M2.CARDDEMO.TRANSACT.BKUP` is outside this packet
  — Q-08.

### 3.3 `DALYREJS` — GDG base definition

- `●` `STEP05 EXEC PGM=IDCAMS`, `DEFINE GENERATIONDATAGROUP
  (NAME(AWS.M2.CARDDEMO.DALYREJS) LIMIT(5) SCRATCH)`
  [app/jcl/DALYREJS.jcl:21-28]. Five generations, oldest physically scratched.
- `●` The step comment says `DELETE TRANSACATION MASTER VSAM FILE IF ONE
  ALREADY EXISTS` (typo `TRANSACATION` preserved) while the step actually
  defines a GDG for rejects [app/jcl/DALYREJS.jcl:18-28].
  `▲ anomaly-candidate: copy-pasted comment describing a different action.`

### 3.4 `TRANFILE` — (re)define and seed the transaction master

- `●` `CLCIFIL EXEC PGM=SDSF` issues `CEMT SET FIL(TRANSACT ) CLO` and
  `CEMT SET FIL(CXACAIX ) CLO` against region `CICSAWSA` before the batch work
  [app/jcl/TRANFILE.jcl:22-28]; `OPCIFIL` reopens them at the end
  [app/jcl/TRANFILE.jcl:116-122].
- `●` **`OPCIFIL` carries no `COND=EVEN`** — its `EXEC` statement has no
  condition parameter at all [app/jcl/TRANFILE.jcl:116], and the job contains
  no `COND=` anywhere [app/jcl/TRANFILE.jcl:1-125].
  `◐` Standard JCL step sequencing therefore flushes (skips) `OPCIFIL` if any
  of `STEP05`-`STEP30` abends [app/jcl/TRANFILE.jcl:32-112], and the close
  issued by `CLCIFIL` is never undone.
  `▲ anomaly-candidate: an abend anywhere in the middle of TRANFILE leaves the
  online CICS region running WITHOUT its transaction master and without the
  CXACAIX alternate index — the reopen step is the one step that does not run.
  Recovery is a manual CEMT SET FIL(...) OPE by an operator; nothing in the
  job or the unit automates it [app/jcl/TRANFILE.jcl:22-28],
  [app/jcl/TRANFILE.jcl:116-122].`
  `○` Whether the site's operating procedure covers this is outside the code
  — it is the operational half of Q-21.
- `●` `STEP05` deletes the cluster and the alternate index, forcing `MAXCC = 0`
  when the delete fails with `MAXCC LE 08` [app/jcl/TRANFILE.jcl:32-41].
- `●` `STEP10` defines `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`:
  `CYLINDERS(1 5)`, `VOLUMES(AWSHJ1)`, **`KEYS(16 0)`**,
  **`RECORDSIZE(350 350)`**, `SHAREOPTIONS(2 3)`, `ERASE`, `INDEXED`
  [app/jcl/TRANFILE.jcl:49-62]. `KEYS(16 0)` = 16-byte key at offset 0 =
  `TRAN-ID` [app/cpy/CVTRA05Y.cpy:5]; `RECORDSIZE(350 350)` matches
  `FD-TRANFILE-REC` 16+334 [app/cbl/CBTRN02C.cbl:72-74] and the copybook's
  documented `RECLN = 350` [app/cpy/CVTRA05Y.cpy:2].
- `◐` `SHAREOPTIONS(2 3)` = one updater plus concurrent readers, with
  cross-region integrity left to the user [app/jcl/TRANFILE.jcl:55]; this is
  what lets `POSTTRAN`'s `DISP=SHR` `OPEN OUTPUT` proceed while CICS may hold
  the file open.
- `●` `STEP15` REPROs `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` into the master
  [app/jcl/TRANFILE.jcl:67-75] — i.e. the master is **seeded from a
  daily-transaction-format file**. `◐` That is only sound because `CVTRA06Y`
  and `CVTRA05Y` are byte-identical layouts [app/cpy/CVTRA06Y.cpy:4-18],
  [app/cpy/CVTRA05Y.cpy:4-18].
- `●` `STEP20`/`STEP25`/`STEP30` define the alternate index, its PATH, and run
  `BLDINDEX` [app/jcl/TRANFILE.jcl:79-112].

### 3.5 `TRANIDX` — the alternate index, standalone

- `●` `DEFINE ALTERNATEINDEX (NAME(AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX)
  RELATE(AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS) KEYS(26 304) NONUNIQUEKEY UPGRADE
  RECORDSIZE(350,350) VOLUMES(AWSHJ1) CYLINDERS(5,1))`
  [app/jcl/TRANIDX.jcl:25-34].
- `●` **`KEYS(26 304)` resolves exactly to `TRAN-PROC-TS`.** Summing the
  `TRAN-RECORD` picture lengths [app/cpy/CVTRA05Y.cpy:5-18] —
  16, 2, 4, 10, 100, 11 (`S9(09)V99` DISPLAY = 11 bytes), 9, 50, 50, 10, 16,
  26 — puts `TRAN-ORIG-TS` at offset 278-303 and `TRAN-PROC-TS` at offset
  304-329, with the trailing FILLER closing the record at 350 bytes. The
  alternate index is therefore on the **processing** timestamp.
- `●` `NONUNIQUEKEY` is required because many records share a processing stamp
  (2.11) [app/jcl/TRANIDX.jcl:28]. `UPGRADE` [app/jcl/TRANIDX.jcl:29] means the
  index is maintained automatically on base cluster updates — including
  `CBTRN02C`'s `OPEN OUTPUT` reload [app/cbl/CBTRN02C.cbl:256].
- `●` `STEP25` defines the PATH `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH`
  [app/jcl/TRANIDX.jcl:39-44]; `STEP30` runs `BLDINDEX`
  [app/jcl/TRANIDX.jcl:49-54].
- `●` `TRANIDX.jcl` STEP20/25/30 duplicate `TRANFILE.jcl` STEP20/25/30
  [app/jcl/TRANIDX.jcl:22-54], [app/jcl/TRANFILE.jcl:79-112].
  `▲ anomaly-candidate: duplicated JCL with no shared PROC — two places to
  change the alternate-index definition [app/jcl/TRANIDX.jcl:25-34],
  [app/jcl/TRANFILE.jcl:82-91].`
- `●` **The duplication is not exact, and the difference makes `TRANIDX`
  non-re-runnable.** `TRANFILE` guards its defines: `STEP05` deletes both the
  cluster and the alternate index and forces `IF MAXCC LE 08 THEN SET
  MAXCC = 0` after each delete, so a re-run starts from a clean name space
  [app/jcl/TRANFILE.jcl:32-41]. `TRANIDX` goes straight to
  `DEFINE ALTERNATEINDEX` [app/jcl/TRANIDX.jcl:22-34] and then
  `DEFINE PATH` [app/jcl/TRANIDX.jcl:39-44] with **no `DELETE` and no `MAXCC`
  reset anywhere in the job** [app/jcl/TRANIDX.jcl:1-58].
  `◐` A second run therefore fails both defines on a duplicate-name condition,
  and because no step is conditioned (see §3.2), `STEP30 BLDINDEX`
  [app/jcl/TRANIDX.jcl:49-54] runs regardless against whatever AIX the earlier
  run left behind.
  `▲ anomaly-candidate: TRANIDX is a one-shot job that looks re-runnable and
  fails noisily but not fatally on a re-run — two IDCAMS steps returning a
  non-zero code, the third proceeding anyway [app/jcl/TRANIDX.jcl:22-54] vs
  [app/jcl/TRANFILE.jcl:32-41].`
- `●` `TRANIDX` does not close the CICS files first, unlike `TRANFILE`
  [app/jcl/TRANIDX.jcl:1-58] vs [app/jcl/TRANFILE.jcl:22-28].

---

## 4. Naming collisions and source typos inside this unit

- `●` `FD-CUST-DATA` is declared twice in `CBTRN01C`: as the 334-byte remainder
  of the **daily transaction** record [app/cbl/CBTRN01C.cbl:69] and as the
  491-byte remainder of the **customer** record [app/cbl/CBTRN01C.cbl:74].
- `●` `FD-ACCT-DATA` is declared twice with different lengths: `X(289)` in the
  account FD [app/cbl/CBTRN01C.cbl:89] and `X(334)` in the transaction-master
  FD [app/cbl/CBTRN01C.cbl:94]; the same pair recurs in `CBTRN02C`
  [app/cbl/CBTRN02C.cbl:74], [app/cbl/CBTRN02C.cbl:89]. The ledger already
  records this collision for `CBACT04C`.
- `●` In both programs the second field of the **daily transaction** FD is named
  `FD-CUST-DATA` — a misnomer, it holds transaction data
  [app/cbl/CBTRN01C.cbl:69], [app/cbl/CBTRN02C.cbl:69].
- `●` `FD-FD-TRAN-CAT-DATA` — doubled prefix, preserved
  [app/cbl/CBTRN02C.cbl:97]; the ledger records the same typo from `CBACT04C`.
- `●` `ACCT-EXPIRAION-DATE` — missing `T`, preserved, and used in the money path
  [app/cpy/CVACT01Y.cpy:11], [app/cbl/CBTRN02C.cbl:414].
- `●` `DB2-STREEP-1/2/3` — Dutch `streep` ("dash") in an otherwise English code
  base [app/cbl/CBTRN02C.cbl:162-166].
- `●` JCL comment typo `TRANSACATION` appears in two jobs
  [app/jcl/DALYREJS.jcl:19], [app/jcl/TRANFILE.jcl:30].
