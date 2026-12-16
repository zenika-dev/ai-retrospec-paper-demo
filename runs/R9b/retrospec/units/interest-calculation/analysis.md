# interest-calculation — analysis

Unit: `interest-calculation` (packet `interest-calculation.p1`, single-packet unit — no merge step).
Unit charter: monthly interest accrual by account group and the disclosure-group rate lookup.

Coverage: all six packet files read fully, end to end. No windowed reads, no partial reads.

Out-of-packet references used only as declared, not read: `CVACT03Y`, `CVACT01Y`,
`CVTRA05Y` (COPY statements in the program; their layouts belong to other units).
Nothing outside the packet file list was read.

---

## app/cbl/CBACT04C.cbl — batch interest calculator program

### Role

- "This is a interest calculator program." ● [app/cbl/CBACT04C.cbl:5]; `PROGRAM-ID. CBACT04C.` ● [app/cbl/CBACT04C.cbl:23]; type "BATCH COBOL Program" ● [app/cbl/CBACT04C.cbl:4].
- JCL comment: "Process transaction balance file and compute interest and fees." ● [app/jcl/INTCALC.jcl:20].
- Entry: `PROCEDURE DIVISION USING EXTERNAL-PARMS` ● [app/cbl/CBACT04C.cbl:180], executed by `//INTCALC JOB` `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` ● [app/jcl/INTCALC.jcl:1,22].

### Files opened (SELECT + DD)

| File | Program (SELECT) | Dataset (DD) | Mode |
|---|---|---|---|
| `TCATBAL-FILE` — INDEXED, ACCESS SEQUENTIAL, RECORD KEY `FD-TRAN-CAT-KEY` ● [app/cbl/CBACT04C.cbl:28-32] | `TCATBALF` | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` ● [app/jcl/INTCALC.jcl:27-28] | INPUT ● [app/cbl/CBACT04C.cbl:236] |
| `XREF-FILE` — INDEXED, ACCESS RANDOM, RECORD KEY `FD-XREF-CARD-NUM`, ALTERNATE RECORD KEY `FD-XREF-ACCT-ID` ● [app/cbl/CBACT04C.cbl:34-39] | `XREFFILE` (+ separate DD `XREFFIL1` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` ● [app/jcl/INTCALC.jcl:29-32]) | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` ● [app/jcl/INTCALC.jcl:29-30] | INPUT ● [app/cbl/CBACT04C.cbl:254] |
| `ACCOUNT-FILE` — INDEXED, ACCESS RANDOM, RECORD KEY `FD-ACCT-ID` ● [app/cbl/CBACT04C.cbl:41-45] | `ACCTFILE` | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` ● [app/jcl/INTCALC.jcl:33-34] | I-O (read + REWRITE) ● [app/cbl/CBACT04C.cbl:291] |
| `DISCGRP-FILE` — INDEXED, ACCESS RANDOM, RECORD KEY `FD-DISCGRP-KEY` ● [app/cbl/CBACT04C.cbl:47-51] | `DISCGRP` | `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` ● [app/jcl/INTCALC.jcl:35-36] | INPUT ● [app/cbl/CBACT04C.cbl:272] |
| `TRANSACT-FILE` — SEQUENTIAL, ACCESS SEQUENTIAL ● [app/cbl/CBACT04C.cbl:53-56] | `TRANSACT` | `AWS.M2.CARDDEMO.SYSTRAN(+1)`, new GDG generation, `RECFM=F,LRECL=350` ● [app/jcl/INTCALC.jcl:37-41] | OUTPUT ● [app/cbl/CBACT04C.cbl:309] |

Random reads work by populating the key fields of the FD record before the READ: `FD-ACCT-ID` ● [app/cbl/CBACT04C.cbl:202], `FD-XREF-ACCT-ID` ● [app/cbl/CBACT04C.cbl:204], `FD-DIS-ACCT-GROUP-ID`/`FD-DIS-TRAN-CAT-CD`/`FD-DIS-TRAN-TYPE-CD` (inside `FD-DISCGRP-KEY`) ● [app/cbl/CBACT04C.cbl:210-212].

### Main algorithm (numbered steps)

1. Open the five files; any open error → DISPLAY + status decode + abend ● [app/cbl/CBACT04C.cbl:182-186, 234-323].
2. Loop `PERFORM UNTIL END-OF-FILE = 'Y'` ● [app/cbl/CBACT04C.cbl:188]: read next TCATBALF record into `TRAN-CAT-BAL-RECORD` ● [app/cbl/CBACT04C.cbl:326]; status '10' → `APPL-EOF` → `END-OF-FILE = 'Y'` and the record is not processed ● [app/cbl/CBACT04C.cbl:330-331, 339-340]; any other read error → abend ● [app/cbl/CBACT04C.cbl:342-346].
3. Per record: `ADD 1 TO WS-RECORD-COUNT` ● [app/cbl/CBACT04C.cbl:192]; `DISPLAY TRAN-CAT-BAL-RECORD` — every raw balance record is echoed to SYSOUT ● [app/cbl/CBACT04C.cbl:193].
   ▲ anomaly-candidate: account IDs and balances are dumped per record to the job log ● [app/cbl/CBACT04C.cbl:193].
4. Account break — `IF TRANCAT-ACCT-ID NOT = WS-LAST-ACCT-NUM` ● [app/cbl/CBACT04C.cbl:194]:
   - if not the first account, post the accumulated interest of the PREVIOUS account first (`1050-UPDATE-account`) ● [app/cbl/CBACT04C.cbl:195-197] — ordering matters: this must run before `1100-GET-ACCT-DATA` overwrites `ACCOUNT-RECORD` with the new account's data ◐ [app/cbl/CBACT04C.cbl:196,203];
   - first-time flag flipped to 'N' ● [app/cbl/CBACT04C.cbl:198];
   - `WS-TOTAL-INT = 0`, remember account number, set `FD-ACCT-ID`, read account record ● [app/cbl/CBACT04C.cbl:200-203, 372-391]; set `FD-XREF-ACCT-ID`, read xref by alternate key ● [app/cbl/CBACT04C.cbl:204-205, 393-413].
   - the break logic assumes all rows of one account arrive contiguously: `ACCESS MODE IS SEQUENTIAL` on the INDEXED file returns rows in ascending prime-key order, and the prime key starts with `FD-TRANCAT-ACCT-ID`, so exactly one break per account is guaranteed by the file's key structure ◐ [app/cbl/CBACT04C.cbl:28-32, 194].
5. Build the DISCGRP key: `FD-DIS-ACCT-GROUP-ID ← ACCT-GROUP-ID` (from the account record), `FD-DIS-TRAN-CAT-CD ← TRANCAT-CD`, `FD-DIS-TRAN-TYPE-CD ← TRANCAT-TYPE-CD` ● [app/cbl/CBACT04C.cbl:210-212].
6. Rate lookup `1200-GET-INTEREST-RATE`: random READ; status '23' (not found) is tolerated and triggers the fallback `MOVE 'DEFAULT' TO FD-DIS-ACCT-GROUP-ID` + re-read `1200-A-GET-DEFAULT-INT-RATE` with the SAME transaction type and category key components ● [app/cbl/CBACT04C.cbl:415-439]; the fallback read accepts only status '00' — a missing DEFAULT row abends ● [app/cbl/CBACT04C.cbl:443-459].
7. `IF DIS-INT-RATE NOT = 0` ● [app/cbl/CBACT04C.cbl:214]: compute interest, write the interest transaction (`1300-COMPUTE-INTEREST` → `1300-B-WRITE-TX`) ● [app/cbl/CBACT04C.cbl:215, 462-515], then `1400-COMPUTE-FEES` — an empty stub commented "To be implemented" ● [app/cbl/CBACT04C.cbl:216, 518-520]. Rate 0.00 (e.g. group ZEROAPR) → no interest transaction at all ● [app/cbl/CBACT04C.cbl:214-217].
8. Loop end: the `ELSE` branch containing the final `PERFORM 1050-UPDATE-ACCOUNT` ● [app/cbl/CBACT04C.cbl:219-221] can only execute when `END-OF-FILE = 'Y'` at body entry; `PERFORM UNTIL` is test-before by default, so the body is only entered while the flag is 'N' — the branch is dead code and the LAST account in TCATBALF never gets its `ACCT-CURR-BAL` update / cycle-counter reset ◐ [app/cbl/CBACT04C.cbl:188-222].
   ▲ anomaly-candidate: unreachable final-account update — last account's `WS-TOTAL-INT` is never posted to the account master and its cycle debit/credit counters are not reset (money path) ◐ [app/cbl/CBACT04C.cbl:188-222].
9. Close the five files; any close error → abend ● [app/cbl/CBACT04C.cbl:224-228, 522-611]; DISPLAY end marker; `GOBACK` ● [app/cbl/CBACT04C.cbl:230-232].

### Money computation — `1300-COMPUTE-INTEREST` and `1050-UPDATE-ACCOUNT`

- Formula, verbatim: `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200` ● [app/cbl/CBACT04C.cbl:464-465]. `DIS-INT-RATE` is an annual percentage rate (e.g. 0015.00 = 15% APR): /1200 = rate/100 (→ fraction) / 12 (→ monthly) ◐ [app/cbl/CBACT04C.cbl:464-465].
- `ADD WS-MONTHLY-INT TO WS-TOTAL-INT` — interest accumulates per account across all its transaction-category rows ● [app/cbl/CBACT04C.cbl:467, 200].
- Account posting, verbatim: `ADD WS-TOTAL-INT TO ACCT-CURR-BAL; MOVE 0 TO ACCT-CURR-CYC-CREDIT; MOVE 0 TO ACCT-CURR-CYC-DEBIT; REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD` ● [app/cbl/CBACT04C.cbl:352-356]. Comment above it says "Update the balances in account record to reflect posted trans." ● [app/cbl/CBACT04C.cbl:351] — only interest is added; the comment's "posted trans" wording does not match the code ◐.
- The posting runs unconditionally at the break, whatever `WS-TOTAL-INT` holds: an account whose every row has rate 0 (e.g. group ZEROAPR) gets no interest transaction but is still rewritten — `ADD 0 TO ACCT-CURR-BAL` — and its cycle credit/debit counters are still zeroed ● [app/cbl/CBACT04C.cbl:195-197, 352-356].
- One interest transaction is written PER category row with a nonzero rate (an account with two rate-bearing categories gets two transactions) ● [app/cbl/CBACT04C.cbl:214-217, 462-468].
- All operands are signed (`TRAN-CAT-BAL PIC S9(09)V99` ● [app/cpy/CVTRA01Y.cpy:9], `DIS-INT-RATE PIC S9(04)V99` ● [app/cpy/CVTRA02Y.cpy:9], `WS-MONTHLY-INT`/`WS-TOTAL-INT PIC S9(09)V99` ● [app/cbl/CBACT04C.cbl:168-169]): a negative (credit) balance yields negative interest; seed data contains only positive rates ◐ [app/data/ASCII/discgrp.txt:1-51].
- `COMPUTE` has no `ROUNDED` phrase: the result is truncated to the 2 decimals of `WS-MONTHLY-INT` ● [app/cbl/CBACT04C.cbl:464-465].
  ▲ anomaly-candidate: monthly interest truncates (never rounds) to cents per category row — e.g. (100.55 × 25.00)/1200 = 2.0947… → 2.09 ● [app/cbl/CBACT04C.cbl:464-465].

Worked example (arithmetic derived from the anchored formulas ◐): account with two rate-bearing rows —
row 1: `TRAN-CAT-BAL = 00000001000.00`, `DIS-INT-RATE = 0015.00` → 1000.00 × 15.00 / 1200 = **12.50** ● operands [app/cpy/CVTRA01Y.cpy:9, app/cpy/CVTRA02Y.cpy:9], ● formula [app/cbl/CBACT04C.cbl:464-465];
row 2: `TRAN-CAT-BAL = 00000000100.55`, `DIS-INT-RATE = 0025.00` → 2513.75 / 1200 = 2.0947… → **2.09** stored;
at the account break: `WS-TOTAL-INT = 14.59` → `ACCT-CURR-BAL` += 14.59, `ACCT-CURR-CYC-CREDIT = 0`, `ACCT-CURR-CYC-DEBIT = 0`, account record rewritten ● [app/cbl/CBACT04C.cbl:352-356].

### Interest transaction — `1300-B-WRITE-TX` (fields written)

- Transaction ID: `STRING PARM-DATE, WS-TRANID-SUFFIX DELIMITED BY SIZE INTO TRAN-ID` with the suffix incremented per transaction ● [app/cbl/CBACT04C.cbl:474-480]. `PARM-DATE PIC X(10)` receives the JCL PARM '2022071800' ● [app/cbl/CBACT04C.cbl:178, app/jcl/INTCALC.jcl:22]; `WS-TRANID-SUFFIX PIC 9(06) VALUE 0` ● [app/cbl/CBACT04C.cbl:173]. Example (derived ◐): first transaction of a run with PARM '2022071800' → TRAN-ID = '2022071800' + '000001' = '2022071800000001' (16 bytes, matching `FD-TRANS-ID PIC X(16)` ● [app/cbl/CBACT04C.cbl:91]).
  ▲ anomaly-candidate: TRAN-ID uniqueness rests only on the PARM string + a run-local 6-digit counter that resets to 0 each run; two runs with the same PARM on the same day generate colliding IDs, and the counter saturates at 999999 ◐ [app/cbl/CBACT04C.cbl:474-480, 173; app/jcl/INTCALC.jcl:22].
- Hard-coded values: `TRAN-TYPE-CD = '01'`, `TRAN-CAT-CD = '05'`, `TRAN-SOURCE = 'System'` ● [app/cbl/CBACT04C.cbl:482-484].
- `TRAN-DESC = 'Int. for a/c ' + ACCT-ID` (STRING DELIMITED BY SIZE) ● [app/cbl/CBACT04C.cbl:485-489].
- `TRAN-AMT ← WS-MONTHLY-INT` ● [app/cbl/CBACT04C.cbl:490]; `TRAN-MERCHANT-ID ← 0`, merchant name/city/zip ← SPACES ● [app/cbl/CBACT04C.cbl:491-494].
- `TRAN-CARD-NUM ← XREF-CARD-NUM` (from the xref row read by account id) ● [app/cbl/CBACT04C.cbl:495, 394-398].
- `TRAN-ORIG-TS` and `TRAN-PROC-TS` both ← `DB2-FORMAT-TS`, i.e. the CURRENT run time — the PARM business date never enters the timestamps ● [app/cbl/CBACT04C.cbl:496-498, 613-626].
- `WRITE FD-TRANFILE-REC FROM TRAN-RECORD`; error → abend ● [app/cbl/CBACT04C.cbl:500-514].
- Layouts of `TRAN-RECORD` (CVTRA05Y), `ACCOUNT-RECORD` (CVACT01Y), `CARD-XREF-RECORD` (CVACT03Y) are declared in copybooks outside this unit's packet — COPY at ● [app/cbl/CBACT04C.cbl:102,112,117]; the fields above are anchored at their usage sites, their PIC declarations are ○ for this unit.

### `Z-GET-DB2-FORMAT-TIMESTAMP`

- `MOVE FUNCTION CURRENT-DATE TO COBOL-TS` ● [app/cbl/CBACT04C.cbl:614]; pieces re-assembled into `DB2-FORMAT-TS PIC X(26)` as `YYYY-MM-DD-HH.MM.SS.hh` + `DB2-REST = '0000'` ● [app/cbl/CBACT04C.cbl:150-165, 615-624]. Example (derived ◐): CURRENT-DATE 2022-07-19 14:30:22.12 → '2022-07-19-14.30.22.120000'.
- Despite the DB2 naming, this program contains no SQL/DB2 access — the formatted string feeds only the transaction record ◐ [app/cbl/CBACT04C.cbl:496-498].

### Error and edge handling

- Uniform pattern per file op: set `APPL-RESULT` 8 → operation → status '00' → 0, else 12 → if not `APPL-AOK`: DISPLAY message + `9910-DISPLAY-IO-STATUS` + `9999-ABEND-PROGRAM` ● [app/cbl/CBACT04C.cbl:234-249].
- `9999-ABEND-PROGRAM`: DISPLAY 'ABENDING PROGRAM'; `ABCODE = 999`; `CALL 'CEE3ABD' USING ABCODE, TIMING` ● [app/cbl/CBACT04C.cbl:628-632] — the program's only external call; a Language Environment forced abend ◐.
- `9910-DISPLAY-IO-STATUS`: decodes the two-byte file status for display, special-casing non-numeric / '9x' statuses via a binary redefinition trick ● [app/cbl/CBACT04C.cbl:635-648].
- EOF ('10' → `APPL-EOF` 16) is only handled for TCATBALF reads ● [app/cbl/CBACT04C.cbl:330-331, 135].
- Missing account row: DISPLAY 'ACCOUNT NOT FOUND: ' + generic error → abend ● [app/cbl/CBACT04C.cbl:372-390]. Missing xref row: same → abend ● [app/cbl/CBACT04C.cbl:393-412].
- Missing DISCGRP row for the account's group: tolerated → DEFAULT fallback ● [app/cbl/CBACT04C.cbl:416-439]; missing DEFAULT row: abend ● [app/cbl/CBACT04C.cbl:443-459].
  ▲ anomaly-candidate: no atomicity between SYSTRAN writes and account rewrites — an abend mid-run leaves earlier accounts already rewritten (interest posted) while later accounts have no transactions, with no rollback ◐ [app/cbl/CBACT04C.cbl:356, 500, 628-632].
- Wrong error text: the DISCGRP open error displays 'ERROR OPENING DALY REJECTS FILE' — copy-paste from another program's message ● [app/cbl/CBACT04C.cbl:281].
  ▲ anomaly-candidate: misleading abend diagnostics ('DALY REJECTS FILE' for the disclosure-group file) ● [app/cbl/CBACT04C.cbl:281].
- Alternate-index wiring: `READ XREF-FILE ... KEY IS FD-XREF-ACCT-ID` uses the alternate key ● [app/cbl/CBACT04C.cbl:394-398], but the SELECT is `ASSIGN TO XREFFILE` (base cluster) ● [app/cbl/CBACT04C.cbl:34-39] while the JCL allocates a separate `XREFFIL1` DD for the AIX path `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` ● [app/jcl/INTCALC.jcl:31-32].
  ▲ anomaly-candidate: the alternate-index path DD is never referenced by the program's SELECT; on z/OS VSAM semantics, alternate-key reads require the path in the ASSIGN — the target runtime apparently resolves it via catalog; a rewrite must decide the account→card lookup wiring ◐ [app/cbl/CBACT04C.cbl:34-39, 394-398; app/jcl/INTCALC.jcl:29-32].

### Other observations

- `WS-RECORD-COUNT` is incremented per record and never referenced again (whole program read) ● [app/cbl/CBACT04C.cbl:172, 192].
- `PARM-LENGTH PIC S9(04) COMP` (linkage) is never referenced in the procedure division (whole program read) ● [app/cbl/CBACT04C.cbl:177].
- `FD-ACCT-DATA` is declared twice with different lengths, in `FD-ACCTFILE-REC PIC X(289)` and in `FD-TRANFILE-REC PIC X(334)` ● [app/cbl/CBACT04C.cbl:85-92] — same identifier reused for two different payloads.
  ▲ anomaly-candidate: identifier `FD-ACCT-DATA` reused across two FD records with different semantics/lengths ● [app/cbl/CBACT04C.cbl:87, 92].
- Fee stub: `1400-COMPUTE-FEES` is empty, comment "To be implemented" ● [app/cbl/CBACT04C.cbl:518-520] — despite the JCL comment promising "interest and fees" ● [app/jcl/INTCALC.jcl:20]. The `PERFORM 1400-COMPUTE-FEES` sits inside the `IF DIS-INT-RATE NOT = 0` branch, so any future fee logic would only ever run for rate-bearing rows, never for zero-rate rows ● [app/cbl/CBACT04C.cbl:214-217].
  ▲ anomaly-candidate: fee computation is an unimplemented stub on the money path ● [app/cbl/CBACT04C.cbl:518-520].
- PARM-DATE is never validated (no format/parse check in this program) ● [app/cbl/CBACT04C.cbl:476-480].
- Version stamps differ: program 'CardDemo_v2.0-25-gdb72e6b-235 Date: 2025-04-29' ● [app/cbl/CBACT04C.cbl:651] vs copybooks/JCL 'CardDemo_v1.0-15-g27d6c6f-68 Date: 2022-07-19' ● [app/cpy/CVTRA01Y.cpy:12, app/cpy/CVTRA02Y.cpy:12, app/jcl/DISCGRP.jcl:64, app/jcl/INTCALC.jcl:43] — the program was touched ~3 years later than the rest ◐.

---

## app/cpy/CVTRA01Y.cpy — transaction category balance record

- Role: "Data-structure for transaction category balance (RECLN = 50)" ● [app/cpy/CVTRA01Y.cpy:2]; COPY'd into CBACT04C working storage ● [app/cbl/CBACT04C.cbl:97].
- Layout `TRAN-CAT-BAL-RECORD` (verbatim): `TRAN-CAT-KEY` = `TRANCAT-ACCT-ID PIC 9(11)`, `TRANCAT-TYPE-CD PIC X(02)`, `TRANCAT-CD PIC 9(04)`; `TRAN-CAT-BAL PIC S9(09)V99`; `FILLER PIC X(22)` ● [app/cpy/CVTRA01Y.cpy:4-10].
- One row = the balance of one (account, transaction type, category) tuple ◐ [app/cpy/CVTRA01Y.cpy:5-9]; 17-byte key + 11-byte signed balance + 22 filler = 50 bytes, matching the FD record of `TCATBAL-FILE` ● [app/cbl/CBACT04C.cbl:62-67].
- This record is the READ target (`READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD`) and the DISPLAYed object ● [app/cbl/CBACT04C.cbl:326, 193].

## app/cpy/CVTRA02Y.cpy — disclosure group record

- Role: "Data-structure for disclosure group (RECLN = 50)" ● [app/cpy/CVTRA02Y.cpy:2]; COPY'd into CBACT04C ● [app/cbl/CBACT04C.cbl:107].
- Layout `DIS-GROUP-RECORD` (verbatim): `DIS-GROUP-KEY` = `DIS-ACCT-GROUP-ID PIC X(10)`, `DIS-TRAN-TYPE-CD PIC X(02)`, `DIS-TRAN-CAT-CD PIC 9(04)`; `DIS-INT-RATE PIC S9(04)V99`; `FILLER PIC X(28)` ● [app/cpy/CVTRA02Y.cpy:4-10].
- 16-byte key matches the KSDS definition `KEYS(16 0)` ● [app/jcl/DISCGRP.jcl:40]; 50-byte record matches `RECORDSIZE(50 50)` ● [app/jcl/DISCGRP.jcl:41].
- `DIS-INT-RATE` holds an annual percentage with 2 decimals (e.g. 0015.00); the /1200 divisor converts it to a monthly fraction ◐ [app/cbl/CBACT04C.cbl:464-465].

## app/data/ASCII/discgrp.txt — disclosure-group seed data

- 51 fixed 50-byte rows; every row decodes onto the `DIS-GROUP-RECORD` layout: chars 1-10 group id, 11-12 type, 13-16 category, 17-22 rate `S9(04)V99` zoned, 23-50 filler ● offsets per [app/cpy/CVTRA02Y.cpy:5-10], ● 50-byte rows [app/data/ASCII/discgrp.txt:1-51] (decode ◐, byte offsets verified mechanically).
- Rate encoding: zoned decimal with trailing overpunch; '{' = positive digit 0, e.g. '00150{' = 0015.00, '00250{' = 0025.00, '00000{' = 0000.00 ◐ [app/data/ASCII/discgrp.txt:1-2].
- Group values present: 'A000000000' (rows 1-17), 'DEFAULT   ' (rows 18-34), 'ZEROAPR   ' (rows 35-51) ● [app/data/ASCII/discgrp.txt:1-51].
- Type codes present: '01'-'07'; category codes present: '0001'-'0004' ● [app/data/ASCII/discgrp.txt:1-51].
- Rates by group ● [app/data/ASCII/discgrp.txt:1-51]:
  - 'A000000000': type 01 → 15.00 (cat 0001), 25.00 (cats 0002-0004); type 02 → 0.00; type 03 → 0.00; type 04 → 15.00; type 05 → 15.00; type 06 → 15.00; type 07 → 15.00.
  - 'DEFAULT': mirrors 'A000000000' EXCEPT type 07 → 0.00 ● [app/data/ASCII/discgrp.txt:17, 34].
  - 'ZEROAPR': all combos 0.00.
- ZEROAPR (and any zero-rate row) produces no interest transaction (loop guard `DIS-INT-RATE NOT = 0`) ● [app/cbl/CBACT04C.cbl:214].
  ▲ anomaly-candidate (data): DEFAULT group diverges from 'A000000000' for type 07 (0.00 vs 15.00) — accounts falling back to DEFAULT accrue nothing on type 07 while group-A accounts accrue 15% ● [app/data/ASCII/discgrp.txt:17, 34].
- Provisioning link: `DISCGRP.jcl` REPROs the flat file `AWS.M2.CARDDEMO.DISCGRP.PS` into the KSDS ● [app/jcl/DISCGRP.jcl:54-62]; that this txt is the content of that PS is repo convention, not stated in the packet ◐.

## app/jcl/DISCGRP.jcl — disclosure-group file provisioning job

- Job `//DISCGRP JOB 'DEFINE DISCLOSURE GROUP FILE'` ● [app/jcl/DISCGRP.jcl:1].
- STEP05, IDCAMS: `DELETE AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS CLUSTER` then `SET MAXCC = 0` — delete is non-fatal if the cluster is absent ● [app/jcl/DISCGRP.jcl:22-28].
- STEP10, IDCAMS: `DEFINE CLUSTER (NAME(AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS) CYLINDERS(1 5) VOLUMES(AWSHJ1) KEYS(16 0) RECORDSIZE(50 50) SHAREOPTIONS(2 3) ERASE INDEXED)` with explicit DATA and INDEX components ● [app/jcl/DISCGRP.jcl:33-49].
- STEP15, IDCAMS: `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` — copy `AWS.M2.CARDDEMO.DISCGRP.PS` (DD DISCGRP, DISP=SHR) into `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` (DD DISCVSAM, DISP=OLD) ● [app/jcl/DISCGRP.jcl:54-62].

## app/jcl/INTCALC.jcl — interest calculator run job

- Job `//INTCALC JOB 'INTEREST CALCULATOR'`; single step `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` ● [app/jcl/INTCALC.jcl:1, 22].
- `STEPLIB DD DISP=SHR, DSN=AWS.M2.CARDDEMO.LOADLIB` ● [app/jcl/INTCALC.jcl:23-24]; `SYSPRINT`/`SYSOUT` to `SYSOUT=*` ● [app/jcl/INTCALC.jcl:25-26].
- Inputs, all DISP=SHR: `TCATBALF` → `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`, `XREFFILE` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`, `XREFFIL1` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH`, `ACCTFILE` → `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`, `DISCGRP` → `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` ● [app/jcl/INTCALC.jcl:27-36].
- Output: `TRANSACT DD DISP=(NEW,CATLG,DELETE), UNIT=SYSDA, DCB=(RECFM=F,LRECL=350,BLKSIZE=0), SPACE=(CYL,(1,1),RLSE), DSN=AWS.M2.CARDDEMO.SYSTRAN(+1)` — a new generation of the SYSTRAN generation-data group ● [app/jcl/INTCALC.jcl:37-41]. LRECL 350 matches `FD-TRANFILE-REC` (X(16) + X(334)) ● [app/cbl/CBACT04C.cbl:90-92].
- PARM '2022071800' is 10 characters, matching `PARM-DATE PIC X(10)` ● [app/jcl/INTCALC.jcl:22, app/cbl/CBACT04C.cbl:178]; its semantics (date + trailing '00') are not documented anywhere in this unit ○.
