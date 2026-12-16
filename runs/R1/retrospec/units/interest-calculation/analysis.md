# Unit `interest-calculation` — Analysis

Packet: `interest-calculation.p1` (single packet — this file is the unit artifact).
Critical path: `app/cbl/CBACT04C.cbl` — read END TO END, no sampling, no windowing.

Confidence glyphs per `.specify/extensions/retrospec/references/confidence.md`:
`●` CONFIRMED (read in source) · `◐` INFERRED · `○` GAP (needs a human).

Out-of-packet copybooks `CVACT01Y`, `CVACT03Y`, `CVTRA05Y` were read as targeted
spans only, to resolve `COPY` references whose fields are load-bearing on the
money path (`ACCT-CURR-BAL`, `ACCT-GROUP-ID`, `XREF-CARD-NUM`, `TRAN-*`); the
spans read are cited.

---

## 1. Role of the program

- `●` `CBACT04C` is a **batch COBOL interest calculator**; its own header states
  `Function : This is a interest calculator program.`
  [app/cbl/CBACT04C.cbl:1-6].
- `●` It is invoked from JCL job `INTCALC` as a single step,
  `//STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` [app/jcl/INTCALC.jcl:22].
- `●` It receives the JCL PARM through the LINKAGE SECTION:
  `01 EXTERNAL-PARMS` with `PARM-LENGTH PIC S9(04) COMP` and
  `PARM-DATE PIC X(10)`, entered by
  `PROCEDURE DIVISION USING EXTERNAL-PARMS` [app/cbl/CBACT04C.cbl:175-180].
- `●` The program is **not** a reporting program: it mutates the account master
  in place (`OPEN I-O ACCOUNT-FILE`, `REWRITE`) and creates new transaction
  records [app/cbl/CBACT04C.cbl:291], [app/cbl/CBACT04C.cbl:356],
  [app/cbl/CBACT04C.cbl:500].

## 2. Files (entry points of data)

| Logical name | ddname | Organization / access | Open mode | Anchor |
|---|---|---|---|---|
| `TCATBAL-FILE` | `TCATBALF` | INDEXED, SEQUENTIAL, key `FD-TRAN-CAT-KEY` | INPUT | [app/cbl/CBACT04C.cbl:28-32], [app/cbl/CBACT04C.cbl:236] |
| `XREF-FILE` | `XREFFILE` | INDEXED, RANDOM, key `FD-XREF-CARD-NUM`, ALT key `FD-XREF-ACCT-ID` | INPUT | [app/cbl/CBACT04C.cbl:34-39], [app/cbl/CBACT04C.cbl:254] |
| `ACCOUNT-FILE` | `ACCTFILE` | INDEXED, RANDOM, key `FD-ACCT-ID` | **I-O** | [app/cbl/CBACT04C.cbl:41-45], [app/cbl/CBACT04C.cbl:291] |
| `DISCGRP-FILE` | `DISCGRP` | INDEXED, RANDOM, key `FD-DISCGRP-KEY` | INPUT | [app/cbl/CBACT04C.cbl:47-51], [app/cbl/CBACT04C.cbl:272] |
| `TRANSACT-FILE` | `TRANSACT` | SEQUENTIAL | **OUTPUT** | [app/cbl/CBACT04C.cbl:53-56], [app/cbl/CBACT04C.cbl:309] |

- `●` All five are opened up-front, in order, by
  `0000-TCATBALF-OPEN` … `0400-TRANFILE-OPEN`
  [app/cbl/CBACT04C.cbl:182-186], and closed symmetrically at the end
  [app/cbl/CBACT04C.cbl:224-228].
- `●` Every open/close/read/write is followed by the same guard idiom: status
  `'00'` implies `APPL-RESULT = 0`, otherwise `12`; `IF APPL-AOK CONTINUE ELSE
  DISPLAY … PERFORM 9910-DISPLAY-IO-STATUS PERFORM 9999-ABEND-PROGRAM`
  (e.g. [app/cbl/CBACT04C.cbl:234-250]). There is **no** tolerant path: any
  unexpected file status aborts the whole job.
- `●` `9999-ABEND-PROGRAM` issues `CALL 'CEE3ABD' USING ABCODE, TIMING` with
  `ABCODE = 999` and `TIMING = 0` (immediate abend)
  [app/cbl/CBACT04C.cbl:628-632].
- `▲ anomaly-candidate: the open error message for the disclosure-group file is
  wrong — it says 'ERROR OPENING DALY REJECTS FILE' while opening
  DISCGRP-FILE, a copy/paste leftover that will misdirect operations at 3 a.m.`
  [app/cbl/CBACT04C.cbl:281]

## 3. Main control flow (driver loop)

`●` [app/cbl/CBACT04C.cbl:188-222]. Reconstructed step by step:

1. `PERFORM UNTIL END-OF-FILE = 'Y'` — the loop is driven purely by the
   transaction-category-balance file [app/cbl/CBACT04C.cbl:188].
2. `IF END-OF-FILE = 'N'` then `PERFORM 1000-TCATBALF-GET-NEXT`
   [app/cbl/CBACT04C.cbl:189-190]. The read sets `END-OF-FILE = 'Y'` when file
   status is `'10'` [app/cbl/CBACT04C.cbl:330-340].
3. `IF END-OF-FILE = 'N'` (still) then `ADD 1 TO WS-RECORD-COUNT` and
   `DISPLAY TRAN-CAT-BAL-RECORD` — **one SYSOUT line per input record**
   [app/cbl/CBACT04C.cbl:191-193].
4. **Account break detection**: `IF TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM`
   [app/cbl/CBACT04C.cbl:194]:
   - if `WS-FIRST-TIME NOT = 'Y'` then `PERFORM 1050-UPDATE-ACCOUNT` (flush the
     **previous** account), else set `WS-FIRST-TIME = 'N'`
     [app/cbl/CBACT04C.cbl:195-199];
   - `MOVE 0 TO WS-TOTAL-INT` (reset the accumulator)
     [app/cbl/CBACT04C.cbl:200];
   - remember the new account, read the account master
     (`1100-GET-ACCT-DATA`) and the card cross-reference
     (`1110-GET-XREF-DATA`) [app/cbl/CBACT04C.cbl:201-205].
5. For **every** input record: build the disclosure-group key from the
   account's group id and the record's category/type, then
   `PERFORM 1200-GET-INTEREST-RATE` [app/cbl/CBACT04C.cbl:210-213].
6. `IF DIS-INT-RATE NOT = 0` then `PERFORM 1300-COMPUTE-INTEREST` then
   `PERFORM 1400-COMPUTE-FEES` [app/cbl/CBACT04C.cbl:214-217].
   A zero rate therefore produces **neither interest nor a transaction record**.
7. `ELSE PERFORM 1050-UPDATE-ACCOUNT` [app/cbl/CBACT04C.cbl:219-220] — see the
   defect in section 7.1.

- `●` Grouping by account works because `TCATBAL-FILE` is an INDEXED file read
  `ACCESS MODE IS SEQUENTIAL`, i.e. in ascending `FD-TRAN-CAT-KEY` order, and
  `FD-TRANCAT-ACCT-ID` is the leading component of that key
  [app/cbl/CBACT04C.cbl:28-32], [app/cbl/CBACT04C.cbl:63-66]. Control-break
  logic is thus correct **only** as long as that ordering holds.
- `●` The program accrues interest **per (account, transaction type,
  transaction category)** and sums it **per account**
  [app/cbl/CBACT04C.cbl:464-467].

## 4. The interest algorithm (the money path)

### 4.1 Rate lookup — `1200-GET-INTEREST-RATE`

`●` [app/cbl/CBACT04C.cbl:415-440]. Steps:

1. The key is assembled from three different sources
   [app/cbl/CBACT04C.cbl:210-212]:
   - `MOVE ACCT-GROUP-ID TO FD-DIS-ACCT-GROUP-ID` — from the **account master**
     record [app/cpy/CVACT01Y.cpy:16];
   - `MOVE TRANCAT-CD TO FD-DIS-TRAN-CAT-CD` — from the balance record
     [app/cpy/CVTRA01Y.cpy:8];
   - `MOVE TRANCAT-TYPE-CD TO FD-DIS-TRAN-TYPE-CD` — from the balance record
     [app/cpy/CVTRA01Y.cpy:7].
2. `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` with an `INVALID KEY` clause that
   only DISPLAYs `'DISCLOSURE GROUP RECORD MISSING'` /
   `'TRY WITH DEFAULT GROUP CODE'` [app/cbl/CBACT04C.cbl:416-420].
3. `IF DISCGRP-STATUS = '00' OR '23'` is acceptable; anything else abends
   [app/cbl/CBACT04C.cbl:422-435]. `'23'` (record not found) is thus an
   explicitly tolerated status.
4. **Fallback**: `IF DISCGRP-STATUS = '23' MOVE 'DEFAULT' TO
   FD-DIS-ACCT-GROUP-ID PERFORM 1200-A-GET-DEFAULT-INT-RATE`
   [app/cbl/CBACT04C.cbl:436-439]. Only the *group id* is replaced; the
   transaction type and category of the key are **kept**.
5. `●` `'DEFAULT'` is 7 characters moved into `PIC X(10)`, so the effective key
   prefix is `'DEFAULT   '` (space-padded) [app/cbl/CBACT04C.cbl:437],
   [app/cbl/CBACT04C.cbl:79]. This matches the seeded data exactly, where the
   group id column holds `DEFAULT   ` [app/data/ASCII/discgrp.txt:18-34].
6. `●` `1200-A-GET-DEFAULT-INT-RATE` re-reads the same file with the patched
   key [app/cbl/CBACT04C.cbl:443-444], then tests `DISCGRP-STATUS = '00'` and
   treats **anything else — including a second `'23'`** — as
   `APPL-RESULT = 12`, DISPLAY and `9999-ABEND-PROGRAM`
   [app/cbl/CBACT04C.cbl:446-459]. The fallback has no fallback.
7. `●` **The two reads are not symmetric.** The primary read guards its
   `READ` with `INVALID KEY … END-READ` [app/cbl/CBACT04C.cbl:416-420]; the
   retry's `READ` carries **no `INVALID KEY` phrase and no `END-READ`**
   [app/cbl/CBACT04C.cbl:444], and the program declares no `USE` declarative
   anywhere [app/cbl/CBACT04C.cbl:1-652]. `◐` The fall-through described in
   item 6 therefore assumes control actually reaches
   [app/cbl/CBACT04C.cbl:446] after an invalid-key condition that nothing
   handles; the standard makes the effect of an unhandled invalid-key
   condition implementation-defined, so the abend route is the *likely*
   behaviour, not a proven one. The asymmetry itself is confirmed; its
   consequence is not.

`▲ anomaly-candidate: the default-rate fallback is not idempotent. If an
account's own ACCT-GROUP-ID is already 'DEFAULT' (or if the (type, category)
pair simply does not exist under the DEFAULT group), the retry re-reads the very
same missing key and the job abends with ABCODE 999 mid-run — after some
accounts have already been REWRITten.` [app/cbl/CBACT04C.cbl:436-439],
[app/cbl/CBACT04C.cbl:443-459]

`▲ anomaly-candidate: on INVALID KEY the READ … INTO does not refresh
DIS-GROUP-RECORD, so DIS-INT-RATE still holds the PREVIOUS record's rate. The
code is saved from using a stale rate only because status '23' always routes to
1200-A, which either overwrites the record or abends — an invariant held by
coincidence of control flow, not by an explicit reset.`
[app/cbl/CBACT04C.cbl:416-420], [app/cbl/CBACT04C.cbl:436-439]

### 4.2 The formula — `1300-COMPUTE-INTEREST`

`●` The one statement that computes money, verbatim
[app/cbl/CBACT04C.cbl:462-470]:

```cobol
       1300-COMPUTE-INTEREST.

           COMPUTE WS-MONTHLY-INT
            = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200

           ADD WS-MONTHLY-INT  TO WS-TOTAL-INT
           PERFORM 1300-B-WRITE-TX.
```

Step by step:

1. `●` **Operands**: `TRAN-CAT-BAL` is the *category* balance
   `PIC S9(09)V99` [app/cpy/CVTRA01Y.cpy:9]; `DIS-INT-RATE` is
   `PIC S9(04)V99` [app/cpy/CVTRA02Y.cpy:9]. The balance used is the one the
   `TCATBAL` record carries — **not** `ACCT-CURR-BAL`.
2. `●` **Divisor 1200** appears as a bare literal on the COMPUTE and nowhere
   else; the source never decomposes it [app/cbl/CBACT04C.cbl:464-465].
   `◐` Read as 100 (percent to fraction) times 12 (annual to monthly), which
   makes `DIS-INT-RATE` an **annual percentage** (e.g. stored `0015.00` =
   15.00 % APR [app/data/ASCII/discgrp.txt:1]). The inference rests entirely on
   the receiving field being named `WS-MONTHLY-INT`
   [app/cbl/CBACT04C.cbl:168]: the declaration
   `05 DIS-INT-RATE PIC S9(04)V99.` carries no comment and no "annual" or
   "percent" name component [app/cpy/CVTRA02Y.cpy:9], so "annual percentage"
   is inferred, not proven — on the most load-bearing semantic fact of the
   unit. See the `[Q]` on the accrual period in `questions.md`.
3. `●` **No `ROUNDED` clause.** The receiving field `WS-MONTHLY-INT` is
   `PIC S9(09)V99` [app/cbl/CBACT04C.cbl:168], so the quotient is **truncated**
   to 2 decimals (COBOL default truncation, toward zero).
4. `●` **No `ON SIZE ERROR`** on the COMPUTE [app/cbl/CBACT04C.cbl:464-465],
   nor on `ADD WS-MONTHLY-INT TO WS-TOTAL-INT`
   [app/cbl/CBACT04C.cbl:467], nor on `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`
   [app/cbl/CBACT04C.cbl:352]. The **absence of the phrase** is what these
   three lines prove.
   `◐` *What happens* on overflow — silent high-order truncation with no
   diagnostic — is the customary behaviour of the compilers this code targets,
   not a source fact: the standard leaves the result of an unhandled size-error
   condition undefined, so the overflow outcome is as compiler-dependent as the
   intermediate precision in point 5 [app/cbl/CBACT04C.cbl:464-467],
   [app/cbl/CBACT04C.cbl:352].
5. `◐` **Intermediate precision** is whatever the compiler picks for the
   `(bal * rate)` product before the division; the standard permits a
   compiler-determined intermediate. Only the final truncation to `V99` is
   visible in the source. The exact intermediate behaviour is a compiler /
   `ARITH` option matter the source cannot settle.

**Worked example A (exact).** `TRAN-CAT-BAL = 1000.00`,
`DIS-INT-RATE = 0015.00` (the seeded rate for group `A000000000`, type `01`,
category `0001` [app/data/ASCII/discgrp.txt:1]):
`(1000.00 * 15.00) / 1200 = 15000.00 / 1200 = 12.50` so `WS-MONTHLY-INT = 12.50`.

**Worked example B (truncation).** `TRAN-CAT-BAL = 100.00`,
`DIS-INT-RATE = 0025.00` (type `01`, category `0002`
[app/data/ASCII/discgrp.txt:2]):
`(100.00 * 25.00) / 1200 = 2500.00 / 1200 = 2.08333…` truncated to
`WS-MONTHLY-INT = 2.08`. `0.00333…` is dropped **per category, per account, per
month**, always in the customer's favour (truncation toward zero on a positive
accrual).

**Worked example C (negative balance).** `TRAN-CAT-BAL = -500.00`,
`DIS-INT-RATE = 0015.00`:
`(-500.00 * 15.00) / 1200 = -6.25` so `WS-MONTHLY-INT = -6.25`.

`▲ anomaly-candidate: there is no sign guard. A credit (negative) category
balance produces NEGATIVE interest, which is added to WS-TOTAL-INT, subtracted
from ACCT-CURR-BAL and written out as a transaction with a negative TRAN-AMT
under type '01' / category '05'. Whether paying interest on a credit balance is
intended is nowhere expressed in the code.` [app/cbl/CBACT04C.cbl:464-467],
[app/cbl/CBACT04C.cbl:352], [app/cbl/CBACT04C.cbl:490]

`▲ anomaly-candidate: there is no period or proration handling of any kind. The
constant 1200 hard-codes "exactly one twelfth of a year"; PARM-DATE is never
used in the computation (only to build TRAN-ID), no prior-accrual date is read,
and nothing prevents the job from being run twice in the same month — each run
would accrue a full month again.` [app/cbl/CBACT04C.cbl:464-465],
[app/cbl/CBACT04C.cbl:476-480]

### 4.3 Posting the interest — `1050-UPDATE-ACCOUNT`

`●` [app/cbl/CBACT04C.cbl:350-370]. The paragraph, commented in source as
`* Update the balances in account record to reflect posted trans.`
[app/cbl/CBACT04C.cbl:351]:

1. `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` — accrued interest **increases** the
   current balance (a card balance is debt) [app/cbl/CBACT04C.cbl:352],
   [app/cpy/CVACT01Y.cpy:7].
2. `MOVE 0 TO ACCT-CURR-CYC-CREDIT` and `MOVE 0 TO ACCT-CURR-CYC-DEBIT`
   [app/cbl/CBACT04C.cbl:353-354], [app/cpy/CVACT01Y.cpy:13-14].
3. `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`
   [app/cbl/CBACT04C.cbl:356]; any status other than `'00'` abends
   [app/cbl/CBACT04C.cbl:357-369].

`●` The ordering is correct: at a control break `1050-UPDATE-ACCOUNT` runs
**before** `WS-LAST-ACCT-NUM` / `FD-ACCT-ID` are overwritten, so it flushes the
*previous* account, whose key travels inside `ACCOUNT-RECORD.ACCT-ID` via the
`REWRITE … FROM` [app/cbl/CBACT04C.cbl:196-203], [app/cpy/CVACT01Y.cpy:5].

`▲ anomaly-candidate: the interest program silently performs a cycle reset. Two
fields that have nothing to do with interest — ACCT-CURR-CYC-CREDIT and
ACCT-CURR-CYC-DEBIT — are zeroed for every account it touches. An account with
transaction-category balances but a zero rate everywhere still gets its cycle
totals wiped; an account with no TCATBAL rows at all never does. The cycle reset
is thus conditional on interest data.` [app/cbl/CBACT04C.cbl:353-354],
[app/cbl/CBACT04C.cbl:194-206]

### 4.4 The interest transaction — `1300-B-WRITE-TX`

`●` [app/cbl/CBACT04C.cbl:473-515]. One `TRAN-RECORD`
[app/cpy/CVTRA05Y.cpy:4-18] is written per **category** that carries a non-zero
rate:

| Target field | Value | Anchor |
|---|---|---|
| `TRAN-ID` | `STRING PARM-DATE, WS-TRANID-SUFFIX DELIMITED BY SIZE` | [app/cbl/CBACT04C.cbl:476-480] |
| `TRAN-TYPE-CD` | literal `'01'` | [app/cbl/CBACT04C.cbl:482] |
| `TRAN-CAT-CD` | literal `'05'` | [app/cbl/CBACT04C.cbl:483] |
| `TRAN-SOURCE` | literal `'System'` | [app/cbl/CBACT04C.cbl:484] |
| `TRAN-DESC` | `STRING 'Int. for a/c ', ACCT-ID` | [app/cbl/CBACT04C.cbl:485-489] |
| `TRAN-AMT` | `WS-MONTHLY-INT` (the per-category amount) | [app/cbl/CBACT04C.cbl:490] |
| `TRAN-MERCHANT-ID` | `0` | [app/cbl/CBACT04C.cbl:491] |
| `TRAN-MERCHANT-NAME/CITY/ZIP` | `SPACES` | [app/cbl/CBACT04C.cbl:492-494] |
| `TRAN-CARD-NUM` | `XREF-CARD-NUM` (from the cross-reference read) | [app/cbl/CBACT04C.cbl:495], [app/cpy/CVACT03Y.cpy:5] |
| `TRAN-ORIG-TS`, `TRAN-PROC-TS` | `DB2-FORMAT-TS` (current timestamp) | [app/cbl/CBACT04C.cbl:496-498] |

- `●` `WS-TRANID-SUFFIX` is `PIC 9(06) VALUE 0`, incremented by
  `ADD 1 TO WS-TRANID-SUFFIX` with no `ON SIZE ERROR`
  [app/cbl/CBACT04C.cbl:173], [app/cbl/CBACT04C.cbl:474].
- `●` `PARM-DATE X(10)` + `WS-TRANID-SUFFIX 9(06)` = 16 characters, exactly the
  width of `TRAN-ID PIC X(16)` [app/cbl/CBACT04C.cbl:178],
  [app/cpy/CVTRA05Y.cpy:5]. The JCL PARM `'2022071800'` is indeed 10 characters
  [app/jcl/INTCALC.jcl:22].
- `●` `TRAN-DESC` is only **partly** written. The `STRING` transfers
  `'Int. for a/c '` (13 characters) then `ACCT-ID PIC 9(11)` (11) = **24
  characters** [app/cbl/CBACT04C.cbl:485-489], [app/cpy/CVACT01Y.cpy:5], and
  COBOL `STRING` leaves the remainder of the receiving item **unchanged**;
  `TRAN-DESC` is `PIC X(100)` [app/cpy/CVTRA05Y.cpy:9]. `TRAN-RECORD` is a
  WORKING-STORAGE copybook with **no `VALUE` clause on any field**
  [app/cbl/CBACT04C.cbl:117], [app/cpy/CVTRA05Y.cpy:4-18]; the program contains
  **no `INITIALIZE`** and its only `MOVE SPACES` are the three merchant fields
  [app/cbl/CBACT04C.cbl:473-500], [app/cbl/CBACT04C.cbl:492-494]. Positions
  **25-100 of `TRAN-DESC`** are therefore never assigned and are written to
  `SYSTRAN` as-is in every record — the same defect as the trailing
  `FILLER X(20)` [app/cpy/CVTRA05Y.cpy:18], but on 76 bytes of a field the
  rest of the system will read as a description.

`▲ anomaly-candidate: 76 of the 100 bytes of TRAN-DESC are never initialised
and never assigned, yet they are written to the transaction file on every
interest record. Their content is whatever the runtime left in WORKING-STORAGE
at program start.` [app/cbl/CBACT04C.cbl:485-489], [app/cpy/CVTRA05Y.cpy:9],
[app/cbl/CBACT04C.cbl:473-500]

- `●` The output record is `TRAN-RECORD` (350 bytes
  [app/cpy/CVTRA05Y.cpy:2]) written through
  `FD-TRANFILE-REC` = `PIC X(16)` + `PIC X(334)` = 350
  [app/cbl/CBACT04C.cbl:89-92], matching `LRECL=350` in the JCL
  [app/jcl/INTCALC.jcl:39]. `●` Lengths agree.

`▲ anomaly-candidate: TRAN-ID uniqueness depends entirely on the operator
passing a correct, never-repeated PARM date, and the 6-digit suffix silently
wraps to 000000 after 999999 interest transactions in a single run, producing
duplicate transaction ids without any error.` [app/cbl/CBACT04C.cbl:474-480]

`▲ anomaly-candidate: PARM-LENGTH is declared but never examined. A missing or
short JCL PARM leaves PARM-DATE pointing at unvalidated storage and it is copied
straight into the transaction id of every interest transaction.`
[app/cbl/CBACT04C.cbl:176-178], [app/cbl/CBACT04C.cbl:476-479]

`▲ anomaly-candidate: interest transactions are stamped TRAN-TYPE-CD '01' /
TRAN-CAT-CD '05', but the seeded disclosure-group table has no row for type 01
category 0005 — under any group, including DEFAULT. If these system
transactions are ever aggregated back into the TCATBAL file, the next run's rate
lookup misses, falls back to DEFAULT, misses again and abends.`
[app/cbl/CBACT04C.cbl:482-483], [app/data/ASCII/discgrp.txt:18-21],
[app/cbl/CBACT04C.cbl:443-459]

### 4.5 Fees

- `●` `1400-COMPUTE-FEES` is an **empty stub**: its entire body is the comment
  `* To be implemented` followed by `EXIT.`
  [app/cbl/CBACT04C.cbl:518-520]. The INTCALC job description nevertheless
  claims it computes them: `//* Process transaction balance file and compute
  interest and fees.` [app/jcl/INTCALC.jcl:20].

- `●` **The call site pre-constrains the missing functionality.**
  `PERFORM 1400-COMPUTE-FEES` sits *inside* `IF DIS-INT-RATE NOT = 0`
  [app/cbl/CBACT04C.cbl:214-217], so when the stub is implemented in place,
  fees will be computed only for (type, category) pairs that already carry a
  non-zero interest rate. Against the seeded reference data that structurally
  excludes the **whole `ZEROAPR` group** (0.00 on all 17 rows)
  [app/data/ASCII/discgrp.txt:35-51] and **every type `02` and `03` row of
  every group** [app/data/ASCII/discgrp.txt:5-10],
  [app/data/ASCII/discgrp.txt:22-27] — exactly the zero-interest cases a fee
  would normally cover.

`▲ anomaly-candidate: the JCL advertises fee computation that the program does
not implement.` [app/jcl/INTCALC.jcl:20], [app/cbl/CBACT04C.cbl:518-520]

`▲ anomaly-candidate: the fee stub is reachable only on the non-zero-rate
branch, so implementing it where it stands would make fees structurally
impossible for the ZEROAPR group and for every zero-rate transaction type -
a design constraint baked in before the feature exists.`
[app/cbl/CBACT04C.cbl:214-217], [app/cbl/CBACT04C.cbl:518-520],
[app/data/ASCII/discgrp.txt:35-51]

## 5. Timestamp construction — `Z-GET-DB2-FORMAT-TIMESTAMP`

`●` [app/cbl/CBACT04C.cbl:613-626]. `MOVE FUNCTION CURRENT-DATE TO COBOL-TS`
fills the 21-byte layout `COB-YYYY/MM/DD/HH/MIN/SS/MIL/REST`
[app/cbl/CBACT04C.cbl:141-149], which is then reassembled into the DB2
timestamp picture `EEEE-MM-DD-UU.MM.SS.HH0000`
[app/cbl/CBACT04C.cbl:140], [app/cbl/CBACT04C.cbl:150-165].

- `●` The microsecond part is `COB-MIL` (hundredths of a second) followed by the
  literal `'0000'` [app/cbl/CBACT04C.cbl:621-622], so the timestamp has
  **centisecond resolution padded to microseconds** — two interest transactions
  written in the same hundredth of a second carry an identical `TRAN-ORIG-TS`
  and `TRAN-PROC-TS` [app/cbl/CBACT04C.cbl:497-498].
- `●` `TRAN-ORIG-TS` and `TRAN-PROC-TS` are set to the *same* value; the
  original/processed distinction is not carried
  [app/cbl/CBACT04C.cbl:497-498].

## 6. Error and edge handling

- `●` **Account not found**: `1100-GET-ACCT-DATA` DISPLAYs
  `'ACCOUNT NOT FOUND: '` on `INVALID KEY`, then immediately falls into the
  status check, which sees `'23'`, sets `APPL-RESULT = 12` and **abends**
  [app/cbl/CBACT04C.cbl:372-391]. The DISPLAY is informative, not a recovery.
  An orphan `TCATBAL` row therefore kills the job.
- `●` **Cross-reference not found**: identical pattern in `1110-GET-XREF-DATA`
  — DISPLAY then abend [app/cbl/CBACT04C.cbl:393-413]. The read is by the
  alternate key: `READ XREF-FILE INTO CARD-XREF-RECORD KEY IS FD-XREF-ACCT-ID`
  [app/cbl/CBACT04C.cbl:394-395].
- `●` **Disclosure group not found** is the single tolerated missing-record case
  (section 4.1) [app/cbl/CBACT04C.cbl:422].
- `●` **EOF** is detected only via file status `'10'` on `TCATBAL-FILE`; the
  `READ` carries no `AT END` phrase [app/cbl/CBACT04C.cbl:326-340].
- `●` `9910-DISPLAY-IO-STATUS` formats the 2-byte status into a 4-digit display,
  handling the non-numeric / `'9x'` binary form via `TWO-BYTES-BINARY`
  [app/cbl/CBACT04C.cbl:635-648], [app/cbl/CBACT04C.cbl:125-131].
- `●` **No unit of work.** `ACCOUNT-FILE` is updated record-by-record with
  `REWRITE` and the transaction file is written as it goes; an abend in the
  middle leaves the account master **partially updated** with no rollback and no
  restart checkpoint [app/cbl/CBACT04C.cbl:356], [app/cbl/CBACT04C.cbl:500],
  [app/cbl/CBACT04C.cbl:628-632].
- `●` **An abend is worse than "partially updated": it destroys the evidence.**
  The transaction file is allocated
  `//TRANSACT DD DISP=(NEW,CATLG,DELETE)` [app/jcl/INTCALC.jcl:37]; the third
  subparameter is the **abnormal-termination** disposition, so every path
  through `9999-ABEND-PROGRAM` [app/cbl/CBACT04C.cbl:628-632] discards the
  whole `SYSTRAN(+1)` generation [app/jcl/INTCALC.jcl:41] — including the
  records already `WRITE`n [app/cbl/CBACT04C.cbl:500]. Meanwhile `ACCTFILE` is
  a pre-existing `DISP=SHR` KSDS [app/jcl/INTCALC.jcl:33-34] updated in place,
  so every `REWRITE` already applied is **permanent**
  [app/cbl/CBACT04C.cbl:352-356]. Joining section 9's DISP to the exposure
  above: a failed run leaves accounts whose `ACCT-CURR-BAL` has been increased
  with **no surviving transaction record at all** — the money moved and the
  audit trail for it is gone, which is strictly worse than a partially updated
  master whose postings are at least documented.

`▲ anomaly-candidate: on abend the interest transaction file is DELETEd by its
own DD disposition while the account rewrites it would have documented survive.
A mid-run failure therefore produces balance increases with zero audit trail,
and nothing in the program or the JCL compensates.` [app/jcl/INTCALC.jcl:37],
[app/cbl/CBACT04C.cbl:352-356], [app/cbl/CBACT04C.cbl:628-632]

`▲ anomaly-candidate: no restart/checkpoint logic on a job that mutates the
account master in place. Re-running after a mid-run abend would re-accrue
interest for the accounts already posted (the program keeps no "already
accrued" marker anywhere).` [app/cbl/CBACT04C.cbl:350-370],
[app/cbl/CBACT04C.cbl:628-632]

## 7. Defects found in the control flow

### 7.1 `●` The last account's interest is never posted (dead ELSE branch)

`●` The `ELSE PERFORM 1050-UPDATE-ACCOUNT` at [app/cbl/CBACT04C.cbl:219-220] is
**unreachable**. The loop is `PERFORM UNTIL END-OF-FILE = 'Y'`
[app/cbl/CBACT04C.cbl:188]; the condition is evaluated before each iteration, so
on entry to the body `END-OF-FILE` is necessarily `'N'` and the guarding
`IF END-OF-FILE = 'N'` at [app/cbl/CBACT04C.cbl:189] is always true. When
`1000-TCATBALF-GET-NEXT` sets `END-OF-FILE = 'Y'`
[app/cbl/CBACT04C.cbl:340], the inner `IF` at
[app/cbl/CBACT04C.cbl:191] short-circuits the body and the loop exits — the ELSE
is never taken.

Consequence, on the money path: for the **final account in the file**,
`WS-TOTAL-INT` has been accumulated [app/cbl/CBACT04C.cbl:467] and one
transaction record per category has already been WRITTEN
[app/cbl/CBACT04C.cbl:500], but `1050-UPDATE-ACCOUNT` never runs, so
`ACCT-CURR-BAL` is never incremented and the account record is never rewritten
[app/cbl/CBACT04C.cbl:350-356]. The last account's cycle totals are also not
reset [app/cbl/CBACT04C.cbl:353-354]. The transaction file and the account
master are left **inconsistent for exactly one account per run**.

`▲ anomaly-candidate: dead ELSE branch means the final account of the TCATBAL
file has interest transactions written but its ACCT-CURR-BAL never updated and
its cycle totals never reset.` [app/cbl/CBACT04C.cbl:188-221]

### 7.2 `●` Type mismatch in the control-break comparison

`●` `WS-LAST-ACCT-NUM PIC X(11) VALUE SPACES`
[app/cbl/CBACT04C.cbl:167] is compared against `TRANCAT-ACCT-ID PIC 9(11)`
[app/cpy/CVTRA01Y.cpy:6] by `IF TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM`
[app/cbl/CBACT04C.cbl:194] — an alphanumeric comparison of a numeric-display
item. `◐` It behaves correctly for zoned-decimal unsigned display data, but it
is a latent trap if the field ever becomes `COMP-3` or signed.

### 7.3 `●` Uninstrumented record counter

`●` `WS-RECORD-COUNT` is incremented [app/cbl/CBACT04C.cbl:192] but never
displayed or written anywhere — there is no run control total for a job that
moves money. Meanwhile `DISPLAY TRAN-CAT-BAL-RECORD`
[app/cbl/CBACT04C.cbl:193] dumps every input record, including its balance, to
SYSOUT.

`▲ anomaly-candidate: no run control totals (record count, total interest
accrued) are emitted, while every individual balance record is dumped to
SYSOUT.` [app/cbl/CBACT04C.cbl:192-193]

## 8. The reference data (`DISCGRP`)

- `●` The disclosure-group VSAM file is defined and loaded by job `DISCGRP`:
  `DELETE AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS CLUSTER` + `SET MAXCC = 0`
  [app/jcl/DISCGRP.jcl:22-28], then
  `DEFINE CLUSTER … KEYS(16 0) RECORDSIZE(50 50) … INDEXED`
  [app/jcl/DISCGRP.jcl:33-49], then
  `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` from the flat file
  `AWS.M2.CARDDEMO.DISCGRP.PS` [app/jcl/DISCGRP.jcl:54-61].
- `●` `KEYS(16 0)` matches the copybook key exactly: `X(10) + X(02) + 9(04)` =
  16 bytes at offset 0 [app/jcl/DISCGRP.jcl:40], [app/cpy/CVTRA02Y.cpy:5-8].
  `RECORDSIZE(50 50)` matches the stated `RECLN = 50` and the field sum
  `16 + 6 + 28` [app/jcl/DISCGRP.jcl:41], [app/cpy/CVTRA02Y.cpy:2-10].
- `●` The seeded sample confirms the layout byte for byte: every line is 50
  characters, columns 1-10 group id, 11-12 type, 13-16 category, 17-22 rate as
  6 zoned digits with the trailing sign overpunch (`{` = positive zero digit),
  23-50 filler [app/data/ASCII/discgrp.txt:1-51].
- `●` Exactly three account-group ids appear in the sample data:
  `A000000000`, `DEFAULT   `, `ZEROAPR   `
  [app/data/ASCII/discgrp.txt:1], [app/data/ASCII/discgrp.txt:18],
  [app/data/ASCII/discgrp.txt:35].
- `●` Observed rate values (as stored / decoded): `00150{` = 15.00 %,
  `00250{` = 25.00 %, `00000{` = 0.00 %
  [app/data/ASCII/discgrp.txt:1-4], [app/data/ASCII/discgrp.txt:5].
- `●` `ZEROAPR` carries 0.00 for every (type, category) pair it defines
  [app/data/ASCII/discgrp.txt:35-51] — with `IF DIS-INT-RATE NOT = 0`
  [app/cbl/CBACT04C.cbl:214] this is the promotional "no interest, no
  transaction" group.
- `●` **`DEFAULT` is not a copy of the standard rates.** `A000000000` and
  `DEFAULT` define the *same* 17 (type, category) pairs in the *same* order
  [app/data/ASCII/discgrp.txt:1-17], [app/data/ASCII/discgrp.txt:18-34], and
  carry identical rates on 16 of them. The **single divergence** is type `07` /
  category `0001`: `A000000000` holds `00150{` = 15.00
  [app/data/ASCII/discgrp.txt:17] while `DEFAULT` holds `00000{` = 0.00
  [app/data/ASCII/discgrp.txt:34]. The full decoded matrix is in
  `data-dictionary.md` section 2.
- `●` Since the fallback replaces only the group id and keeps the type and
  category [app/cbl/CBACT04C.cbl:436-439], an account whose `ACCT-GROUP-ID` is
  absent from the table silently accrues **0 % on type `07`/`0001`**
  [app/data/ASCII/discgrp.txt:34] where the one seeded named group charges
  **15 %** [app/data/ASCII/discgrp.txt:17] — and, because
  `IF DIS-INT-RATE NOT = 0` [app/cbl/CBACT04C.cbl:214] suppresses both the
  accrual and the record, that category produces no transaction either. The
  only operator signal is the two `DISPLAY`s of the primary lookup
  [app/cbl/CBACT04C.cbl:418-419].

`▲ anomaly-candidate: the DEFAULT fallback group differs from the seeded named
group on exactly one row (type 07 / category 0001: 0.00 instead of 15.00), so an
unknown account group is under-charged on that category with no diagnostic
beyond two DISPLAY lines. Whether DEFAULT is meant to mirror the standard rates
is undocumented.` [app/data/ASCII/discgrp.txt:17],
[app/data/ASCII/discgrp.txt:34], [app/cbl/CBACT04C.cbl:436-439]

`▲ anomaly-candidate: the rate table is rebuilt by DELETE + DEFINE + REPRO from
a flat file, with SET MAXCC = 0 swallowing the delete's return code. Interest
rates — the most audit-sensitive reference data in the unit — are replaced
wholesale with no versioning, no effective date and no audit trail.`
[app/jcl/DISCGRP.jcl:22-28], [app/jcl/DISCGRP.jcl:54-61]

`▲ anomaly-candidate: the disclosure-group record has no effective-date or
expiry field at all (key is group+type+category, payload is rate + filler), so
the system cannot represent a rate change over time nor recompute a past
period.` [app/cpy/CVTRA02Y.cpy:4-10]

## 9. JCL / runtime observations

- `●` `INTCALC` is a **single-step job**; there is no preceding step that builds
  or refreshes `TCATBALF` within this job [app/jcl/INTCALC.jcl:22-41].
- `●` The output transaction file is a **GDG new generation**,
  `DSN=AWS.M2.CARDDEMO.SYSTRAN(+1)` with
  `DISP=(NEW,CATLG,DELETE)` and `DCB=(RECFM=F,LRECL=350,BLKSIZE=0)`
  [app/jcl/INTCALC.jcl:37-41].
- `●` `ACCTFILE` is allocated `DISP=SHR` while the program opens it `I-O`
  [app/jcl/INTCALC.jcl:33-34], [app/cbl/CBACT04C.cbl:291].
  `▲ anomaly-candidate: a job that updates the account master in place holds it
  DISP=SHR, so nothing serialises it against concurrent readers/updaters.`
- `●` The JCL allocates `//XREFFIL1 DD … CARDXREF.VSAM.AIX.PATH`
  [app/jcl/INTCALC.jcl:31-32], but **no `SELECT` in the program assigns
  `XREFFIL1`** [app/cbl/CBACT04C.cbl:28-56]. `◐` The alternate-index path is
  most likely required implicitly for the `ALTERNATE RECORD KEY` on `XREFFILE`
  [app/cbl/CBACT04C.cbl:38]; the exact ddname convention the runtime expects is
  not determinable from these files.
- `●` `ALTERNATE RECORD KEY IS FD-XREF-ACCT-ID` is declared **without
  `WITH DUPLICATES`** [app/cbl/CBACT04C.cbl:38], so the design assumes exactly
  one card per account.
  `▲ anomaly-candidate: one-card-per-account is baked into the alternate key
  declaration; for a multi-card account the interest transaction would be
  attributed to whichever single card the index returns.`
  [app/cbl/CBACT04C.cbl:37-38], [app/cbl/CBACT04C.cbl:495]

## 10. Double-posting exposure (design-level)

`●` The program does two independent things with the same money: it adds
`WS-TOTAL-INT` directly into `ACCT-CURR-BAL` [app/cbl/CBACT04C.cbl:352] **and**
it writes transaction records carrying the same amounts to the `SYSTRAN` output
[app/cbl/CBACT04C.cbl:490], [app/cbl/CBACT04C.cbl:500].
`○` Whether a downstream posting job also applies `SYSTRAN` amounts to
`ACCT-CURR-BAL` — which would double-count every interest accrual — cannot be
determined from this packet; no such consumer is visible here.

## 11. Read coverage

`●` `app/cbl/CBACT04C.cbl` was read in full, lines 1-653, including every
paragraph, every `COMPUTE`, every file operation and both error paragraphs. No
`▲ partial read` and no `▲ windowed read` applies to this unit.
