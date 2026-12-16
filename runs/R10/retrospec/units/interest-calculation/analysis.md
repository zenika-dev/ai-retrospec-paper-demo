# interest-calculation — analysis

Unit purpose (ledger): monthly interest accrual by account group and the disclosure-group rate lookup.
Packet: `interest-calculation.p1` (single packet; five artifacts written directly). Critical path `app/cbl/CBACT04C.cbl` read in full, lines 1-652, no windowing.

Glyphs: `●` confirmed in source (anchor proves it) · `◐` inferred · `○` gap (see `questions.md`).

---

## 1. Program CBACT04C — batch interest calculator

### 1.1 Role and entry point

- ● Batch COBOL program, `PROGRAM-ID. CBACT04C`, self-described as "interest calculator program" [app/cbl/CBACT04C.cbl:4-5,23].
- ● Entry: `PROCEDURE DIVISION USING EXTERNAL-PARMS`, a LINKAGE structure `PARM-LENGTH PIC S9(04) COMP` + `PARM-DATE PIC X(10)` — i.e. the JCL `PARM=` string [app/cbl/CBACT04C.cbl:175-180].
- ● Invoked by job `INTCALC`, step `STEP15`, `EXEC PGM=CBACT04C,PARM='2022071800'` [app/jcl/INTCALC.jcl:22].
- ● No CICS, no DB2, no SQL: the program uses only VSAM/QSAM file I/O plus the LE service `CEE3ABD` for abends [app/cbl/CBACT04C.cbl:27-56,632].
- ● `PARM-LENGTH` is never tested; `PARM-DATE` is used as-is as a 10-byte prefix [app/cbl/CBACT04C.cbl:176-178,476-480]. ◐ A PARM shorter than 10 bytes would leave the tail of `PARM-DATE` undefined and thus leak into `TRAN-ID`.

### 1.2 Files

| Internal file | DDNAME | Org / access | Open mode | Record key | Status field | Anchor |
|---|---|---|---|---|---|---|
| `TCATBAL-FILE` | `TCATBALF` | INDEXED / SEQUENTIAL | INPUT | `FD-TRAN-CAT-KEY` (acct-id + type-cd + cat-cd) | `TCATBALF-STATUS` | ● [app/cbl/CBACT04C.cbl:28-32,61-67,236] |
| `XREF-FILE` | `XREFFILE` | INDEXED / RANDOM | INPUT | `FD-XREF-CARD-NUM`, ALTERNATE `FD-XREF-ACCT-ID` | `XREFFILE-STATUS` | ● [app/cbl/CBACT04C.cbl:34-39,69-74,254] |
| `ACCOUNT-FILE` | `ACCTFILE` | INDEXED / RANDOM | I-O (read + REWRITE) | `FD-ACCT-ID` | `ACCTFILE-STATUS` | ● [app/cbl/CBACT04C.cbl:41-45,84-87,291] |
| `DISCGRP-FILE` | `DISCGRP` | INDEXED / RANDOM | INPUT | `FD-DISCGRP-KEY` (group-id + type-cd + cat-cd) | `DISCGRP-STATUS` | ● [app/cbl/CBACT04C.cbl:47-51,76-82,272] |
| `TRANSACT-FILE` | `TRANSACT` | SEQUENTIAL / SEQUENTIAL | OUTPUT | — | `TRANFILE-STATUS` | ● [app/cbl/CBACT04C.cbl:53-56,89-92,309] |

- ● Inputs: transaction-category balances (driver), account master, card cross-reference, disclosure-group rates. Outputs: rewritten account master records, a new sequential transaction file [app/cbl/CBACT04C.cbl:236,254,272,291,309,356,500].
- ● `TCATBAL-FILE` is opened INPUT only: the category balances are **never reset or rewritten** by this program [app/cbl/CBACT04C.cbl:236]. ○ Who maintains/resets `TCATBALF` between cycles is not visible in this packet (Q in questions.md).
- ● Because access to `TCATBAL-FILE` is SEQUENTIAL on an INDEXED file, records arrive in key order `TRANCAT-ACCT-ID` → `TRANCAT-TYPE-CD` → `TRANCAT-CD`; the account-break logic (§1.4 step 5) depends on this grouping [app/cbl/CBACT04C.cbl:28-31,63-66,194].
- ● JCL binds `XREFFIL1` to the alternate-index PATH `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` [app/jcl/INTCALC.jcl:31-32]. ◐ This is the standard Enterprise COBOL/VSAM convention (base ddname + `1`) for the `ALTERNATE RECORD KEY` declared at [app/cbl/CBACT04C.cbl:38].

### 1.3 Working storage of note

- ● `WS-MONTHLY-INT PIC S9(09)V99` — interest for one (account, type, category) row; `WS-TOTAL-INT PIC S9(09)V99` — accumulated interest for the current account [app/cbl/CBACT04C.cbl:168-169].
- ● `WS-LAST-ACCT-NUM PIC X(11) VALUE SPACES`, `WS-FIRST-TIME PIC X(01) VALUE 'Y'` — control-break state [app/cbl/CBACT04C.cbl:167,170]. ● The break test compares numeric `TRANCAT-ACCT-ID PIC 9(11)` with alphanumeric `WS-LAST-ACCT-NUM` [app/cbl/CBACT04C.cbl:194] [app/cpy/CVTRA01Y.cpy:6]; ◐ a mixed numeric/alphanumeric comparison is performed as an alphanumeric compare of the 11 digit characters, so it behaves as intended (initial SPACES never match a real id).
- ● `WS-RECORD-COUNT PIC 9(09)` (incremented, never displayed or otherwise used) and `WS-TRANID-SUFFIX PIC 9(06) VALUE 0` (transaction-id sequence, starts at 0 each run) [app/cbl/CBACT04C.cbl:171-173,192,474].
- ● `APPL-RESULT PIC S9(9) COMP` with 88-levels `APPL-AOK VALUE 0`, `APPL-EOF VALUE 16`; intermediate values 8 (pre-op) and 12 (error) [app/cbl/CBACT04C.cbl:133-135,235,240].
- ● `ABCODE PIC S9(9) BINARY`, `TIMING PIC S9(9) BINARY` — arguments to `CEE3ABD` [app/cbl/CBACT04C.cbl:138-139,630-632].

### 1.4 Main algorithm (numbered)

1. ● `DISPLAY 'START OF EXECUTION OF PROGRAM CBACT04C'`; open the five files in order TCATBALF, XREFFILE, DISCGRP, ACCTFILE, TRANSACT; any non-`'00'` open status → display + abend (§1.9) [app/cbl/CBACT04C.cbl:181-186,234-323].
2. ● Loop `PERFORM UNTIL END-OF-FILE = 'Y'` [app/cbl/CBACT04C.cbl:188-222].
3. ● Read next `TCATBAL-FILE` record INTO `TRAN-CAT-BAL-RECORD` (`1000-TCATBALF-GET-NEXT`). Status `'00'` → continue; `'10'` → `END-OF-FILE = 'Y'`; anything else → display `'ERROR READING TRANSACTION CATEGORY FILE'` + abend [app/cbl/CBACT04C.cbl:190,325-348].
4. ● If not EOF: `ADD 1 TO WS-RECORD-COUNT` and `DISPLAY TRAN-CAT-BAL-RECORD` (every input record is echoed to SYSOUT) [app/cbl/CBACT04C.cbl:191-193].
5. ● **Account control break**: `IF TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM` [app/cbl/CBACT04C.cbl:194]:
   1. ● If `WS-FIRST-TIME NOT = 'Y'` → `PERFORM 1050-UPDATE-ACCOUNT` for the **previous** account (ACCOUNT-RECORD and FD-ACCT-ID still hold the previous account at this point: the MOVEs of the new id happen only at lines 201-202, after the PERFORM) [app/cbl/CBACT04C.cbl:195-196,201-202]. Else set `WS-FIRST-TIME = 'N'` (first record of the run, nothing to flush) [app/cbl/CBACT04C.cbl:197-199].
   2. ● `MOVE 0 TO WS-TOTAL-INT`; `MOVE TRANCAT-ACCT-ID TO WS-LAST-ACCT-NUM`; `MOVE TRANCAT-ACCT-ID TO FD-ACCT-ID`; `PERFORM 1100-GET-ACCT-DATA` (random READ of `ACCOUNT-FILE` INTO `ACCOUNT-RECORD`) [app/cbl/CBACT04C.cbl:200-203,372-391].
   3. ● `MOVE TRANCAT-ACCT-ID TO FD-XREF-ACCT-ID`; `PERFORM 1110-GET-XREF-DATA` (READ `XREF-FILE` INTO `CARD-XREF-RECORD` `KEY IS FD-XREF-ACCT-ID`, i.e. via the alternate index) [app/cbl/CBACT04C.cbl:204-205,393-413].
   4. ◐ For an account with several cards, the alternate-key READ returns the first card in AIX sequence; the card number written on every interest transaction of that account (`TRAN-CARD-NUM`) is therefore that one card. ▲ anomaly-candidate: interest attributed to one card of a multi-card account, selection not business-driven [app/cbl/CBACT04C.cbl:394-395,495]. ○ Which card the business expects is a question.
   5. ● The `ALTERNATE RECORD KEY IS FD-XREF-ACCT-ID` clause carries **no `WITH DUPLICATES`** [app/cbl/CBACT04C.cbl:38]. ◐ Under VSAM/Enterprise COBOL rules the AIX attributes are checked at OPEN: if `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` were defined `NONUNIQUEKEY` the OPEN would fail (status `'39'`, attribute conflict) and the job would abend before any READ; if it is `UNIQUEKEY`, an account can have at most one cross-reference row and the multi-card case of 5.4 cannot arise in this file. The AIX definition is not in this packet, so which of the two holds is ○ (folded into the multi-card question).
6. ● **Rate key build**: `MOVE ACCT-GROUP-ID TO FD-DIS-ACCT-GROUP-ID`, `MOVE TRANCAT-CD TO FD-DIS-TRAN-CAT-CD`, `MOVE TRANCAT-TYPE-CD TO FD-DIS-TRAN-TYPE-CD` — the lookup key is (account's disclosure group, transaction type, transaction category) [app/cbl/CBACT04C.cbl:210-212].
7. ● `PERFORM 1200-GET-INTEREST-RATE` (§1.5) [app/cbl/CBACT04C.cbl:213].
8. ● `IF DIS-INT-RATE NOT = 0` → `PERFORM 1300-COMPUTE-INTEREST` then `PERFORM 1400-COMPUTE-FEES`; a zero rate produces **no interest transaction and no accumulation** for that row [app/cbl/CBACT04C.cbl:214-217].
9. ● At EOF the loop simply ends: the `ELSE PERFORM 1050-UPDATE-ACCOUNT` at lines 219-220 is the `ELSE` of `IF END-OF-FILE = 'N'` (line 189), **not** of the inner `IF END-OF-FILE = 'N'` (line 191). The outer `PERFORM UNTIL END-OF-FILE = 'Y'` (line 188) is a test-before loop over a field that only ever holds `'N'` (initial VALUE, line 137) or `'Y'` (set at line 340), so the body is entered only when `END-OF-FILE = 'N'`, the outer `IF` at 189 is always true, and the `ELSE` at 219-220 is **unreachable**. When the READ returns `'10'`, `END-OF-FILE` becomes `'Y'`, the inner `IF` at 191 is false, control falls through 218 → 221 → 222 and the `UNTIL` test terminates the loop [app/cbl/CBACT04C.cbl:137,188-191,218-222,340].
10. ● Close all five files (each checked, error → abend), `DISPLAY 'END OF EXECUTION OF PROGRAM CBACT04C'`, `GOBACK` [app/cbl/CBACT04C.cbl:224-232,522-611].

- ▲ anomaly-candidate: **the last account of the run is never flushed** (dead `ELSE`, step 9). `1050-UPDATE-ACCOUNT` is only reached from the account-break path (line 196), i.e. for the *previous* account when a new account id appears. For the account whose rows are last in `TCATBALF` key order there is no following break and no EOF flush, so: its interest transactions ARE written to `TRANSACT` (one per row, `1300-B-WRITE-TX`) but `WS-TOTAL-INT` is never added to its `ACCT-CURR-BAL`, its `ACCT-CURR-CYC-CREDIT`/`-DEBIT` are not reset, and its `ACCOUNT-RECORD` is not REWRITTEN [app/cbl/CBACT04C.cbl:188-222,350-356,462-468]. ◐ Money impact: the transaction file and the account master disagree by exactly that account's monthly interest total on every run. ○ Whether this is known and compensated downstream (e.g. by the posting job) is a question (`questions.md`).
- ● Corollary: an **empty input file** is harmless — the first READ returns `'10'`, no account is read, `1050-UPDATE-ACCOUNT` is never performed, the files are closed and the program ends normally with `'END OF EXECUTION OF PROGRAM CBACT04C'` [app/cbl/CBACT04C.cbl:188-191,218-232,325-348]. (An earlier draft of this analysis described a REWRITE on an unread account here; it was based on a misreading of the `IF`/`ELSE` nesting and is withdrawn.)
- ● Commented-out debug `DISPLAY`s of `ACCT-GROUP-ID`, `TRANCAT-CD`, `TRANCAT-TYPE-CD` (lines 207-209) and of `DB2-FORMAT-TS` (line 625) remain in the source; no runtime effect [app/cbl/CBACT04C.cbl:207-209,625].

### 1.5 Disclosure-group rate lookup with DEFAULT fallback (`1200-GET-INTEREST-RATE`, `1200-A-GET-DEFAULT-INT-RATE`)

1. ● `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` with key `FD-DISCGRP-KEY` = (`ACCT-GROUP-ID`, `TRANCAT-TYPE-CD`, `TRANCAT-CD`). `INVALID KEY` → `DISPLAY 'DISCLOSURE GROUP RECORD MISSING'` and `'TRY WITH DEFAULT GROUP CODE'` [app/cbl/CBACT04C.cbl:416-420].
2. ● Status `'00'` **or `'23'`** (record not found) is accepted (`APPL-RESULT = 0`); any other status → `'ERROR READING DISCLOSURE GROUP FILE'` + abend [app/cbl/CBACT04C.cbl:422-435].
3. ● If status is `'23'`: `MOVE 'DEFAULT' TO FD-DIS-ACCT-GROUP-ID` (the type and category parts of the key are left unchanged) and `PERFORM 1200-A-GET-DEFAULT-INT-RATE` [app/cbl/CBACT04C.cbl:436-439].
   - ● `'DEFAULT'` is 7 characters moved into `PIC X(10)`, hence padded to `'DEFAULT   '` — which is exactly how the DEFAULT rows appear in the sample data (`DEFAULT   01000100150{...`) [app/cbl/CBACT04C.cbl:79,437] [app/data/ASCII/discgrp.txt:18].
4. ● `1200-A-GET-DEFAULT-INT-RATE`: second `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` (no INVALID KEY clause). Only `'00'` is accepted; anything else (including `'23'` = no DEFAULT row for that type/category) → `'ERROR READING DEFAULT DISCLOSURE GROUP'` + abend [app/cbl/CBACT04C.cbl:443-460].
5. ● Consequence: when `1300-COMPUTE-INTEREST` runs, `DIS-INT-RATE` always comes from a successful READ in the same iteration (either the group row or the DEFAULT row); a stale rate from a previous record cannot leak because the miss path either finds DEFAULT or abends [app/cbl/CBACT04C.cbl:416-460].
6. ○ Whether a missing DEFAULT row should abend the whole monthly run (current behaviour) or skip the row/account is a business decision not visible in the source.
7. ▲ anomaly-candidate: the interest transactions this program writes carry type `'01'` / category `'05'` (§1.7), yet the sample DEFAULT rows only cover categories 0001-0004 of type 01 [app/data/ASCII/discgrp.txt:18-21] [app/cbl/CBACT04C.cbl:482-483]. ◐ If a later cycle's `TCATBALF` contains a (01, 0005) balance for an account whose group has no such row, the DEFAULT lookup also misses and the job abends. ○ Confirmation needed on whether interest-category balances are expected in `TCATBALF`.

Sample rate table (◐ decoded from `app/data/ASCII/discgrp.txt` using the `DIS-GROUP-RECORD` layout: group X(10), type X(02), category 9(04), rate S9(04)V99 zoned; the trailing `{` is the EBCDIC zoned positive-sign nibble over digit 0 as rendered in ASCII, i.e. `00150{` = +001500 = 15.00) [app/cpy/CVTRA02Y.cpy:6-9] [app/data/ASCII/discgrp.txt:1-51]:

| Group | Type / Cat | Rate | Anchor |
|---|---|---|---|
| `A000000000` | 01/0001 | 15.00 | [app/data/ASCII/discgrp.txt:1] |
| `A000000000` | 01/0002, 01/0003, 01/0004 | 25.00 | [app/data/ASCII/discgrp.txt:2-4] |
| `A000000000` | 02/*, 03/* | 0.00 | [app/data/ASCII/discgrp.txt:5-10] |
| `A000000000` | 04/*, 05/0001, 06/*, 07/0001 | 15.00 | [app/data/ASCII/discgrp.txt:11-17] |
| `DEFAULT   ` | 01/0001 | 15.00 | [app/data/ASCII/discgrp.txt:18] |
| `DEFAULT   ` | 01/0002-0004 | 25.00 | [app/data/ASCII/discgrp.txt:19-21] |
| `DEFAULT   ` | 02/*, 03/*, 07/0001 | 0.00 | [app/data/ASCII/discgrp.txt:22-27,34] |
| `DEFAULT   ` | 04/*, 05/0001, 06/* | 15.00 | [app/data/ASCII/discgrp.txt:28-33] |
| `ZEROAPR   ` | all | 0.00 | [app/data/ASCII/discgrp.txt:35-51] |

◐ The group ids in the sample (`A000000000`, `DEFAULT`, `ZEROAPR`) are the values `ACCT-GROUP-ID` is expected to carry; `ZEROAPR` rows all yield rate 0 and therefore produce no interest transactions via step 8 of §1.4. ○ The set of live groups in production, and the rate semantics (annual percentage), are inferred, not documented.

### 1.6 Interest computation (`1300-COMPUTE-INTEREST`) — the money path

- ● Formula, verbatim: `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200` [app/cbl/CBACT04C.cbl:464-465].
- ● **Balance used**: `TRAN-CAT-BAL` — the per-(account, type, category) balance from the transaction-category balance record, **not** `ACCT-CURR-BAL` of the account master [app/cbl/CBACT04C.cbl:465] [app/cpy/CVTRA01Y.cpy:9]. `ACCT-CURR-BAL` is only the target of the final ADD (§1.8) [app/cbl/CBACT04C.cbl:352].
- ● Rate: `DIS-INT-RATE PIC S9(04)V99` [app/cpy/CVTRA02Y.cpy:9]. ◐ Dividing by 1200 = 12 × 100 means the stored value is an **annual percentage rate** and the result is one month's interest at APR/12.
- ● **No `ROUNDED` clause**: the result is truncated to the two decimal places of `WS-MONTHLY-INT PIC S9(09)V99` [app/cbl/CBACT04C.cbl:168,464-465]. ◐ Truncation is toward zero (COBOL standard truncation of excess low-order digits); the intermediate-precision rules of the compiler determine how many decimals survive before the final truncation, but for a two-operand multiply then divide by an integer literal, the compiler carries enough decimals that the visible effect is "truncate the exact quotient at the cent".
- ● **No `ON SIZE ERROR`**: an overflow of `S9(09)` integer digits would be silently truncated (high-order) [app/cbl/CBACT04C.cbl:464-465]. ◐ Not reachable with realistic balances (`TRAN-CAT-BAL` itself is `S9(09)V99`, rate ≤ 9999.99).
- ● **Sign handling**: none. A negative `TRAN-CAT-BAL` (credit balance) yields a negative `WS-MONTHLY-INT`, which is accumulated and written as a negative-amount transaction [app/cbl/CBACT04C.cbl:464-467,490]. ○ Whether interest is meant to be computed on credit balances is a business question.
- ● Accumulation: `ADD WS-MONTHLY-INT TO WS-TOTAL-INT`, then `PERFORM 1300-B-WRITE-TX` — one transaction per (account, type, category) row with a non-zero rate [app/cbl/CBACT04C.cbl:467-468].

Worked examples (◐ arithmetic applied to the ● formula):

| `TRAN-CAT-BAL` | `DIS-INT-RATE` | exact `bal × rate / 1200` | stored `WS-MONTHLY-INT` |
|---|---|---|---|
| 1000.00 | 15.00 | 15000.00 / 1200 = 12.5000 | 12.50 |
| 100.00 | 19.99 | 1999.00 / 1200 = 1.665833… | **1.66** (a ROUNDED result would have been 1.67) |
| 250.75 | 25.00 | 6268.75 / 1200 = 5.223958… | 5.22 |
| -50.00 | 15.00 | -750.00 / 1200 = -0.625 | **-0.62** (truncation toward zero, negative interest posted) |
| any | 0.00 | — | not computed; row skipped by `IF DIS-INT-RATE NOT = 0` [app/cbl/CBACT04C.cbl:214] |

Per-account roll-up example (◐): account with rows (01,0001) bal 1000.00 @15.00 → 12.50 and (01,0002) bal 400.00 @25.00 → 10000/1200 = 8.3333 → 8.33; `WS-TOTAL-INT` = 20.83; if `ACCT-CURR-BAL` was 1400.00 it becomes 1420.83 at the account break — **provided a later account follows in the file**; for the last account of the run the two transactions (12.50 and 8.33) are written but `ACCT-CURR-BAL` stays 1400.00 (§1.4 step 9 anomaly) [app/cbl/CBACT04C.cbl:467,352,188-222].

### 1.7 Interest transaction record (`1300-B-WRITE-TX`)

Target layout `TRAN-RECORD` (RECLN 350) from `CVTRA05Y` [app/cpy/CVTRA05Y.cpy:4-18]; written with `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` to the sequential `TRANSACT` file [app/cbl/CBACT04C.cbl:500].

| Field | Value set | Anchor |
|---|---|---|
| `TRAN-ID PIC X(16)` | ● `STRING PARM-DATE, WS-TRANID-SUFFIX DELIMITED BY SIZE` → 10-byte PARM + 6-digit run sequence (`ADD 1 TO WS-TRANID-SUFFIX` first, so the first id ends in `000001`) | [app/cbl/CBACT04C.cbl:474-480] |
| `TRAN-TYPE-CD PIC X(02)` | ● `'01'` | [app/cbl/CBACT04C.cbl:482] |
| `TRAN-CAT-CD PIC 9(04)` | ● literal `'05'` moved to a 4-digit numeric field; ◐ stored as `0005` (alphanumeric-to-numeric MOVE right-aligns the digits) | [app/cbl/CBACT04C.cbl:483] [app/cpy/CVTRA05Y.cpy:7] |
| `TRAN-SOURCE PIC X(10)` | ● `'System'` | [app/cbl/CBACT04C.cbl:484] |
| `TRAN-DESC PIC X(100)` | ● `STRING 'Int. for a/c ', ACCT-ID DELIMITED BY SIZE` → `'Int. for a/c '` (13 chars) + 11-digit account id | [app/cbl/CBACT04C.cbl:485-489] |
| `TRAN-AMT PIC S9(09)V99` | ● `WS-MONTHLY-INT` (the per-row interest, not the account total) | [app/cbl/CBACT04C.cbl:490] |
| `TRAN-MERCHANT-ID PIC 9(09)` | ● `0` | [app/cbl/CBACT04C.cbl:491] |
| `TRAN-MERCHANT-NAME/CITY/ZIP` | ● `SPACES` | [app/cbl/CBACT04C.cbl:492-494] |
| `TRAN-CARD-NUM PIC X(16)` | ● `XREF-CARD-NUM` from the cross-reference record read at the account break | [app/cbl/CBACT04C.cbl:495,394] |
| `TRAN-ORIG-TS PIC X(26)`, `TRAN-PROC-TS PIC X(26)` | ● both = `DB2-FORMAT-TS` built by `Z-GET-DB2-FORMAT-TIMESTAMP` from `FUNCTION CURRENT-DATE` — the **wall-clock run time**, not `PARM-DATE` | [app/cbl/CBACT04C.cbl:496-498,613-626] |
| `FILLER PIC X(20)` | ● not set by the program (whatever WORKING-STORAGE holds) | [app/cpy/CVTRA05Y.cpy:18] |

- ● Write status ≠ `'00'` → `'ERROR WRITING TRANSACTION RECORD'` + abend [app/cbl/CBACT04C.cbl:501-514].
- ● Timestamp format: `YYYY-MM-DD-HH.MM.SS.hh0000` — `COB-MIL` (2 chars, hundredths of a second from CURRENT-DATE positions 15-16) goes into `DB2-MIL PIC 9(002)`, followed by the constant `'0000'` in `DB2-REST`; separators `'-'` ×3 and `'.'` ×3 [app/cbl/CBACT04C.cbl:141-165,614-624]. Worked example (◐): `CURRENT-DATE` = `2026092008421537…` → `2026-09-20-08.42.15.370000`.
- Worked example, ids (◐ from the ● STRINGs): `PARM='2022071800'` [app/jcl/INTCALC.jcl:22] → first transaction `TRAN-ID = '2022071800000001'`, second `'2022071800000002'`; for `ACCT-ID = 00000000001`, `TRAN-DESC` begins `'Int. for a/c 00000000001'` (24 characters).
- ● `STRING ... INTO TRAN-DESC` has no `WITH POINTER` and STRING never pads its target: only bytes 1-24 of `TRAN-DESC PIC X(100)` are written; bytes 25-100 keep whatever `TRAN-RECORD` held before (the copybook has no `VALUE` clause) [app/cbl/CBACT04C.cbl:485-489] [app/cpy/CVTRA05Y.cpy:9]. ◐ In practice those bytes are the WORKING-STORAGE initial content (spaces or binary zeros depending on the compiler's storage-initialisation option), identical on every record of the run; they are **not** guaranteed to be spaces. `TRAN-ID` is unaffected: 10 + 6 bytes fill its 16 exactly [app/cbl/CBACT04C.cbl:476-480].
- ● `PARM-DATE` is `PIC X(10)`: a JCL `PARM` longer than 10 bytes is silently truncated to its first 10 characters (`PARM-LENGTH` is never inspected) [app/cbl/CBACT04C.cbl:176-178,476].
- ▲ anomaly-candidate: **TRAN-ID uniqueness rests entirely on `PARM-DATE`**. The suffix restarts at 000001 every run [app/cbl/CBACT04C.cbl:173,474]; the JCL hard-codes `PARM='2022071800'` [app/jcl/INTCALC.jcl:22], so two runs with the same JCL generate identical ids. ○ How the PARM is set per cycle, and whether these ids can collide with ids from other transaction producers, is a question.
- ▲ anomaly-candidate: `WS-TRANID-SUFFIX PIC 9(06)` incremented without `ON SIZE ERROR` — ◐ beyond 999,999 postings in one run the counter wraps to 000000 and ids repeat [app/cbl/CBACT04C.cbl:173,474].
- ● The interest transactions are written to a **new sequential dataset** (`AWS.M2.CARDDEMO.SYSTRAN(+1)`, LRECL 350), not to any VSAM transaction master [app/jcl/INTCALC.jcl:37-41] [app/cbl/CBACT04C.cbl:53-56]. ○ How/when this file is posted downstream (and whether posted interest re-enters `TCATBALF`, i.e. compounding) is outside this packet.

### 1.8 Account update at the break (`1050-UPDATE-ACCOUNT`)

- ● Performed only at each account change, for the **previous** account (line 196). The `PERFORM 1050-UPDATE-ACCOUNT` at line 220 sits in an unreachable `ELSE` (see §1.4 step 9), so there is **no EOF flush**: the last account in key order is never updated [app/cbl/CBACT04C.cbl:188-196,219-221].
- ● Effects on `ACCOUNT-RECORD` (already in memory from `1100-GET-ACCT-DATA`):
  1. `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` — the account's current balance grows by the sum of that account's monthly interest rows [app/cbl/CBACT04C.cbl:352].
  2. `MOVE 0 TO ACCT-CURR-CYC-CREDIT` and `MOVE 0 TO ACCT-CURR-CYC-DEBIT` — **cycle credit and debit counters are reset unconditionally**, even when `WS-TOTAL-INT` is 0 (e.g. every row of the account had a zero rate) [app/cbl/CBACT04C.cbl:353-354].
  3. `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`; status ≠ `'00'` → `'ERROR RE-WRITING ACCOUNT FILE'` + abend [app/cbl/CBACT04C.cbl:356-369].
- ● No `ON SIZE ERROR` on the ADD into `ACCT-CURR-BAL PIC S9(10)V99` [app/cbl/CBACT04C.cbl:352] [app/cpy/CVACT01Y.cpy:7].
- ● Fields of `ACCOUNT-RECORD` **not** touched: `ACCT-ACTIVE-STATUS` (an inactive account still accrues interest), credit limits, dates, `ACCT-GROUP-ID` [app/cbl/CBACT04C.cbl:350-356] [app/cpy/CVACT01Y.cpy:5-17]. ○ Whether inactive/closed accounts should be excluded is not decided in this program.
- ▲ anomaly-candidate: **not idempotent / no restart**. A rerun of `INTCALC` adds interest to `ACCT-CURR-BAL` again and writes a second set of transactions; the JCL has a single step with no restart, checkpoint or condition-code logic [app/jcl/INTCALC.jcl:22-41] [app/cbl/CBACT04C.cbl:352].

### 1.9 File-status handling and abend path

- ● Uniform pattern for every OPEN/READ/WRITE/REWRITE/CLOSE: set `APPL-RESULT` (8 before, 0 on `'00'`, 12 on error, 16 on `'10'` for the driver read), then `IF APPL-AOK CONTINUE ELSE DISPLAY <message>; MOVE <status> TO IO-STATUS; PERFORM 9910-DISPLAY-IO-STATUS; PERFORM 9999-ABEND-PROGRAM` [app/cbl/CBACT04C.cbl:234-250,325-348,350-370,500-514,522-611].
- ● Only two tolerated non-`'00'` statuses in the whole program: `'10'` on `TCATBAL-FILE` READ (EOF) [app/cbl/CBACT04C.cbl:330-331] and `'23'` on the first `DISCGRP-FILE` READ (triggers DEFAULT fallback) [app/cbl/CBACT04C.cbl:422,436].
- ● `INVALID KEY` clauses on account and xref reads only DISPLAY `'ACCOUNT NOT FOUND: '` + key; the following status test (`≠ '00'`) then abends — a missing account or missing cross-reference row is fatal [app/cbl/CBACT04C.cbl:373-390,394-412].
- ● `9999-ABEND-PROGRAM`: `DISPLAY 'ABENDING PROGRAM'`, `TIMING = 0`, `ABCODE = 999`, `CALL 'CEE3ABD' USING ABCODE, TIMING` [app/cbl/CBACT04C.cbl:628-632]. ◐ Produces LE user abend U0999 with no dump timing option; no files are closed first, so the partially written `TRANSACT` generation is disposed by the JCL `DELETE` on abnormal end [app/jcl/INTCALC.jcl:37].
- ● `9910-DISPLAY-IO-STATUS`: if `IO-STATUS NOT NUMERIC OR IO-STAT1 = '9'` (VSAM extended status), output `IO-STATUS-04` = first char + 3-digit binary value of the second byte (`TWO-BYTES-BINARY` redefinition trick); otherwise `'00'` + the two status chars. Display `'FILE STATUS IS: NNNN' IO-STATUS-04` [app/cbl/CBACT04C.cbl:122-131,635-648]. Worked example (◐): status `'35'` → `0035`; status `'9'`+X'0A' → `9010`.
- ▲ anomaly-candidate: misleading message — DISCGRP open failure prints `'ERROR OPENING DALY REJECTS FILE'` (copy-paste from another program) [app/cbl/CBACT04C.cbl:281].
- ▲ anomaly-candidate: misleading message — a cross-reference miss prints `'ACCOUNT NOT FOUND: ' FD-XREF-ACCT-ID`, the same wording as an account-master miss, so the two failures are indistinguishable in SYSOUT except by the follow-up line (`'ERROR READING XREF FILE'` vs `'ERROR READING ACCOUNT FILE'`) [app/cbl/CBACT04C.cbl:375,386,397,408].
- ● Only one error message appends the raw status to its text: `'ERROR OPENING CROSS REF FILE' XREFFILE-STATUS`; every other path relies solely on `9910-DISPLAY-IO-STATUS` for the code [app/cbl/CBACT04C.cbl:263].
- ● All `DISPLAY` output (record echo, messages, `FILE STATUS IS: NNNN`) goes to the job's `SYSOUT DD SYSOUT=*`; `SYSPRINT DD SYSOUT=*` is also allocated but nothing in the program writes to it [app/jcl/INTCALC.jcl:25-26] [app/cbl/CBACT04C.cbl:181,193,230,642,646].
- ▲ anomaly-candidate: `1400-COMPUTE-FEES` is an empty stub (`* To be implemented`, `EXIT.`) yet is performed on the money path [app/cbl/CBACT04C.cbl:216,518-520]. ○ Whether fees are computed elsewhere or simply not implemented is a question.
- ▲ anomaly-candidate (minor): data-name `FD-ACCT-DATA` is declared in two FDs (`ACCOUNT-FILE` X(289) and `TRANSACT-FILE` X(334)); never referenced, so no compile ambiguity, but confusing [app/cbl/CBACT04C.cbl:87,92].
- ▲ anomaly-candidate (minor): `WS-RECORD-COUNT` is maintained but never reported [app/cbl/CBACT04C.cbl:172,192].

### 1.10 External calls

- ● `CALL 'CEE3ABD'` (Language Environment abend service) — the only CALL in the program [app/cbl/CBACT04C.cbl:632].
- ● `FUNCTION CURRENT-DATE` intrinsic for timestamps [app/cbl/CBACT04C.cbl:614].
- ● No CICS commands, no SQL, no MQ [app/cbl/CBACT04C.cbl:1-652].

---

## 2. Copybooks owned by the packet

### 2.1 CVTRA01Y — `TRAN-CAT-BAL-RECORD` (RECLN 50)

- ● Key `TRAN-CAT-KEY` = `TRANCAT-ACCT-ID PIC 9(11)` + `TRANCAT-TYPE-CD PIC X(02)` + `TRANCAT-CD PIC 9(04)`; payload `TRAN-CAT-BAL PIC S9(09)V99`; `FILLER PIC X(22)` [app/cpy/CVTRA01Y.cpy:4-10].
- ● Mirrors the FD key `FD-TRAN-CAT-KEY` in CBACT04C (11+2+4 = 17-byte key, 33-byte data) [app/cbl/CBACT04C.cbl:63-67].
- ◐ Business meaning: the balance accumulated on an account for one transaction type/category during the cycle; it is the base of the interest computation (§1.6).

### 2.2 CVTRA02Y — `DIS-GROUP-RECORD` (RECLN 50)

- ● Key `DIS-GROUP-KEY` = `DIS-ACCT-GROUP-ID PIC X(10)` + `DIS-TRAN-TYPE-CD PIC X(02)` + `DIS-TRAN-CAT-CD PIC 9(04)`; payload `DIS-INT-RATE PIC S9(04)V99`; `FILLER PIC X(28)` [app/cpy/CVTRA02Y.cpy:4-10].
- ● Matches the VSAM definition `KEYS(16 0) RECORDSIZE(50 50)` of the DISCGRP cluster [app/jcl/DISCGRP.jcl:40-41].
- ◐ Business meaning: a "disclosure group" is a pricing group; each (group, type, category) carries one annual rate.

---

## 3. JCL

### 3.1 INTCALC.jcl — run the calculator

- ● Single step `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'`; `STEPLIB` `AWS.M2.CARDDEMO.LOADLIB` [app/jcl/INTCALC.jcl:22-24].
- ● Dataset bindings: `TCATBALF` → `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` (SHR); `XREFFILE` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` (SHR); `XREFFIL1` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` (SHR); `ACCTFILE` → `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` (SHR); `DISCGRP` → `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` (SHR); `TRANSACT` → `AWS.M2.CARDDEMO.SYSTRAN(+1)`, `DISP=(NEW,CATLG,DELETE)`, `UNIT=SYSDA`, `RECFM=F,LRECL=350,BLKSIZE=0`, `SPACE=(CYL,(1,1),RLSE)` [app/jcl/INTCALC.jcl:27-41].
- ● DD-to-program mapping is complete: the five data DDs match the five `ASSIGN TO` names (`TCATBALF`, `XREFFILE`, `ACCTFILE`, `DISCGRP`, `TRANSACT`); `XREFFIL1` is the implicit AIX-path DD for the alternate key (§1.2); `STEPLIB`, `SYSPRINT`, `SYSOUT` are runtime DDs (load library, unused print, `DISPLAY` target). No DD is unused by the program and no program file lacks a DD [app/jcl/INTCALC.jcl:23-41] [app/cbl/CBACT04C.cbl:28,34,41,47,53].
- ● `LRECL=350` equals the FD record `FD-TRANS-ID PIC X(16)` + `FD-ACCT-DATA PIC X(334)` and the copybook `TRAN-RECORD` (RECLN 350) [app/jcl/INTCALC.jcl:39] [app/cbl/CBACT04C.cbl:90-92] [app/cpy/CVTRA05Y.cpy:2].
- ● No SORT step, no COND/IF, no restart or checkpoint step, no pre-step that clears anything [app/jcl/INTCALC.jcl:1-44].
- ● The 10-byte PARM literal is `2022071800` [app/jcl/INTCALC.jcl:22]. ◐ Reads as `YYYYMMDD` + `00` (a processing date with a 2-digit filler/hour); the program treats it as an opaque 16-char id prefix. ○ Actual convention and who updates it per cycle: question.
- ▲ anomaly-candidate: `ACCTFILE` is `DISP=SHR` while the program opens it `I-O` and REWRITEs [app/jcl/INTCALC.jcl:33-34] [app/cbl/CBACT04C.cbl:291,356]. ◐ Safe only if the online region has the file closed/quiesced during the batch window; not enforced here.
- ● The output transaction file is a GDG new generation; comment says "Process transaction balance file and compute interest and fees" [app/jcl/INTCALC.jcl:20,41].

### 3.2 DISCGRP.jcl — (re)build the disclosure-group VSAM file

- ● `STEP05` IDCAMS `DELETE AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS CLUSTER`, `SET MAXCC = 0` (missing cluster tolerated) [app/jcl/DISCGRP.jcl:22-28].
- ● `STEP10` IDCAMS `DEFINE CLUSTER` `NAME(AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS)`, `CYLINDERS(1 5)`, `VOLUMES(AWSHJ1)`, `KEYS(16 0)`, `RECORDSIZE(50 50)`, `SHAREOPTIONS(2 3)`, `ERASE`, `INDEXED`, with `.DATA` and `.INDEX` components [app/jcl/DISCGRP.jcl:33-49].
- ● `STEP15` IDCAMS `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` from flat file `AWS.M2.CARDDEMO.DISCGRP.PS` (DD `DISCGRP`, `DISP=SHR`) into the KSDS (DD `DISCVSAM`, `DISP=OLD` — exclusive) [app/jcl/DISCGRP.jcl:54-61].
- ● No `COND`/`IF` between steps: if `STEP10 DEFINE` fails, `STEP15 REPRO` still runs against a missing cluster and fails on its own [app/jcl/DISCGRP.jcl:22-62].
- ◐ `app/data/ASCII/discgrp.txt` is the ASCII rendering of that `.PS` flat file (same 50-byte layout, 16-byte key at offset 0).
- ● Constraint: the whole rate table is replaced (delete + define + load), never updated in place, by this job [app/jcl/DISCGRP.jcl:22-61].
