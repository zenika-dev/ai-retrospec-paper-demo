# Analysis: interest-calculation

## Unit role

CBACT04C is a **batch COBOL interest calculator** that reads a transaction-category balance VSAM file sequentially, looks up the applicable interest rate per account-group / transaction-type / transaction-category from a disclosure-group VSAM file, computes monthly interest, writes a transaction record for each interest charge, and updates the account master with accumulated interest at account boundaries. ● [app/cbl/CBACT04C.cbl:1-6]

The program is invoked via JCL `INTCALC.jcl` which passes a date parameter (`PARM='2022071800'`) and allocates five datasets: the transaction-category balance file (input), cross-reference file (input), account file (I-O), disclosure-group file (input), and transaction output file (output). ● [app/jcl/INTCALC.jcl:22-41]

## Business logic

### Input: transaction-category balance file (TCATBALF)

The program reads the TCATBALF VSAM KSDS file **sequentially** (ACCESS MODE IS SEQUENTIAL, keyed by `FD-TRAN-CAT-KEY`). ● [app/cbl/CBACT04C.cbl:28-32] Each record is a `TRAN-CAT-BAL-RECORD` with a composite key of account ID (11 digits), transaction type code (2 chars), and transaction category code (4 digits), and a signed balance field `TRAN-CAT-BAL` (S9(9)V99). ● [app/cpy/CVTRA01Y.cpy:4-10] The file is organized so that all records for a given account are grouped together (sequential read by account ID). ● [app/cbl/CBACT04C.cbl:188-194]

### Account-break processing

The main loop (`PERFORM UNTIL END-OF-FILE = 'Y'`) reads TCATBALF records one at a time. ● [app/cbl/CBACT04C.cbl:188-222] When the account ID changes (`TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM`), the program:

1. If not the first account, calls `1050-UPDATE-ACCOUNT` to post accumulated interest to the previous account's balance. ● [app/cbl/CBACT04C.cbl:195-196]
2. Resets `WS-TOTAL-INT` to 0 for the new account. ● [app/cbl/CBACT04C.cbl:200]
3. Saves the new account ID as `WS-LAST-ACCT-NUM`. ● [app/cbl/CBACT04C.cbl:201]
4. Reads the account master record via `1100-GET-ACCT-DATA` (random READ by `FD-ACCT-ID`). ● [app/cbl/CBACT04C.cbl:202-203]
5. Reads the card cross-reference record via `1110-GET-XREF-DATA` (random READ by alternate key `FD-XREF-ACCT-ID`) to obtain the card number. ● [app/cbl/CBACT04C.cbl:204-205]

For every TCATBALF record (regardless of account break), the program:

6. Moves `ACCT-GROUP-ID` (from the account record, supplied by copybook `CVACT01Y`) to `FD-DIS-ACCT-GROUP-ID`. ● [app/cbl/CBACT04C.cbl:210]
7. Moves `TRANCAT-CD` to `FD-DIS-TRAN-CAT-CD` and `TRANCAT-TYPE-CD` to `FD-DIS-TRAN-TYPE-CD`. ● [app/cbl/CBACT04C.cbl:211-212]
8. Calls `1200-GET-INTEREST-RATE` to look up the disclosure-group record by the composite key (account-group-ID, tran-type-CD, tran-cat-CD). ● [app/cbl/CBACT04C.cbl:213]
9. If `DIS-INT-RATE` is not zero, calls `1300-COMPUTE-INTEREST` then `1400-COMPUTE-FEES`. ● [app/cbl/CBACT04C.cbl:214-217]

### Interest rate lookup with default fallback

`1200-GET-INTEREST-RATE` performs a random READ of DISCGRP-FILE into `DIS-GROUP-RECORD` using the composite key. ● [app/cbl/CBACT04C.cbl:416-420] If the read returns file status `23` (record not found), the program falls back to a `'DEFAULT'` account-group-ID: ● [app/cbl/CBACT04C.cbl:436-438]

- `MOVE 'DEFAULT' TO FD-DIS-ACCT-GROUP-ID` ● [app/cbl/CBACT04C.cbl:437]
- Calls `1200-A-GET-DEFAULT-INT-RATE` which re-reads DISCGRP-FILE with the DEFAULT group key (keeping the same tran-type and tran-cat from the previous key move). ● [app/cbl/CBACT04C.cbl:443-460]

File status `00` or `23` are both treated as success (`APPL-AOK`); any other status causes an ABEND. ● [app/cbl/CBACT04C.cbl:422-435]

### Interest computation formula

The core interest formula in `1300-COMPUTE-INTEREST` is: ● [app/cbl/CBACT04C.cbl:464-465]

```
WS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200
```

Where:
- `TRAN-CAT-BAL` is `PIC S9(09)V99` — the balance for this transaction category. ● [app/cpy/CVTRA01Y.cpy:9]
- `DIS-INT-RATE` is `PIC S9(04)V99` — the interest rate from the disclosure group record. ● [app/cpy/CVTRA02Y.cpy:9]
- Division by `1200` converts an annual percentage rate to a monthly decimal rate (12 months × 100 for the percentage).

The computed `WS-MONTHLY-INT` (S9(9)V99) is added to `WS-TOTAL-INT` (S9(9)V99), the running total for the current account. ● [app/cbl/CBACT04C.cbl:467]

**Worked numeric example:** If `TRAN-CAT-BAL = 1000.00` and `DIS-INT-RATE = 15.00` (representing 15.00% APR), then `WS-MONTHLY-INT = (1000.00 * 15.00) / 1200 = 15000.00 / 1200 = 12.50`. ◐ [app/cbl/CBACT04C.cbl:464-465] (formula confirmed; example computed from it)

### Transaction record generation

After computing interest, `1300-B-WRITE-TX` builds and writes a transaction record: ● [app/cbl/CBACT04C.cbl:473-515]

1. Increments `WS-TRANID-SUFFIX` (PIC 9(6)) to generate a unique transaction ID suffix. ● [app/cbl/CBACT04C.cbl:474]
2. Constructs `TRAN-ID` by STRINGing `PARM-DATE` (10 chars from the JCL PARM) and `WS-TRANID-SUFFIX` (6 digits) together, DELIMITED BY SIZE. ● [app/cbl/CBACT04C.cbl:476-480] The resulting `TRAN-ID` is 16 characters (matching `FD-TRANS-ID PIC X(16)`). ● [app/cbl/CBACT04C.cbl:91]
3. Sets transaction metadata: `TRAN-TYPE-CD = '01'`, `TRAN-CAT-CD = '05'`, `TRAN-SOURCE = 'System'`. ● [app/cbl/CBACT04C.cbl:482-484]
4. Builds `TRAN-DESC` as `'Int. for a/c ' || ACCT-ID` via STRING. ● [app/cbl/CBACT04C.cbl:485-489]
5. Sets `TRAN-AMT = WS-MONTHLY-INT`, clears merchant fields, copies `XREF-CARD-NUM` to `TRAN-CARD-NUM`. ● [app/cbl/CBACT04C.cbl:490-495]
6. Calls `Z-GET-DB2-FORMAT-TIMESTAMP` to produce a DB2-format timestamp from `FUNCTION CURRENT-DATE`, and sets both `TRAN-ORIG-TS` and `TRAN-PROC-TS` to it. ● [app/cbl/CBACT04C.cbl:496-498]
7. Writes `FD-TRANFILE-REC FROM TRAN-RECORD` to the output TRANSACT file. ● [app/cbl/CBACT04C.cbl:500]

### Account update at break

`1050-UPDATE-ACCOUNT` posts accumulated interest to the account master: ● [app/cbl/CBACT04C.cbl:350-370]

1. `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` — adds the total interest for this account to the current balance. ● [app/cbl/CBACT04C.cbl:352]
2. `MOVE 0 TO ACCT-CURR-CYC-CREDIT` — zeroes the current-cycle credit total. ● [app/cbl/CBACT04C.cbl:353]
3. `MOVE 0 TO ACCT-CURR-CYC-DEBIT` — zeroes the current-cycle debit total. ● [app/cbl/CBACT04C.cbl:354]
4. `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD` — writes the updated record back to the account VSAM file (opened I-O). ● [app/cbl/CBACT04C.cbl:356]

After the main loop ends (EOF), the final account is also updated via `1050-UPDATE-ACCOUNT` in the ELSE branch. ● [app/cbl/CBACT04C.cbl:219-221]

### Fee computation — stub

`1400-COMPUTE-FEES` is a **stub**: it contains only a comment `* To be implemented` and an `EXIT` statement. ● [app/cbl/CBACT04C.cbl:518-520] No fee logic is present in this version of the program.

▲ anomaly-candidate: `1400-COMPUTE-FEES` is called for every interest-bearing record but does nothing — fees are never charged. [app/cbl/CBACT04C.cbl:518-520]

### Timestamp formatting

`Z-GET-DB2-FORMAT-TIMESTAMP` builds a DB2-format timestamp `YYYY-MM-DD-HH.MM.SS.HHNNNN` from `FUNCTION CURRENT-DATE`: ● [app/cbl/CBACT04C.cbl:613-626]

- `FUNCTION CURRENT-DATE` returns a 21-char value (YYYYMMDDHHMMSSMM + 4 char offset) stored in `COBOL-TS`. ● [app/cbl/CBACT04C.cbl:614]
- Components are moved individually into `DB2-FORMAT-TS` which uses a REDEFINES layout with separators (`-` between date parts, `.` between time parts). ● [app/cbl/CBACT04C.cbl:150-165]
- `DB2-REST` is set to `'0000'`. ● [app/cbl/CBACT04C.cbl:622]

## Control flow

### Open phase (lines 182-186)

Five files are opened in order:
1. `0000-TCATBALF-OPEN` — OPEN INPUT TCATBAL-FILE ● [app/cbl/CBACT04C.cbl:182, 234-250]
2. `0100-XREFFILE-OPEN` — OPEN INPUT XREF-FILE ● [app/cbl/CBACT04C.cbl:183, 252-268]
3. `0200-DISCGRP-OPEN` — OPEN INPUT DISCGRP-FILE ● [app/cbl/CBACT04C.cbl:184, 270-286]
4. `0300-ACCTFILE-OPEN` — OPEN I-O ACCOUNT-FILE ● [app/cbl/CBACT04C.cbl:185, 289-305]
5. `0400-TRANFILE-OPEN` — OPEN OUTPUT TRANSACT-FILE ● [app/cbl/CBACT04C.cbl:186, 307-323]

All open paragraphs use the same pattern: set `APPL-RESULT` to 8 (presumed error), check the file status, set 0 on success or 12 on failure, then ABEND if not `APPL-AOK`. ● [app/cbl/CBACT04C.cbl:234-250]

Note: `0200-DISCGRP-OPEN` displays `'ERROR OPENING DALY REJECTS FILE'` — a copy-paste error in the error message; it should say "DISCLOSURE GROUP". ● [app/cbl/CBACT04C.cbl:281]

▲ anomaly-candidate: error message text mismatch in `0200-DISCGRP-OPEN` — says "DALY REJECTS FILE" instead of disclosure group. [app/cbl/CBACT04C.cbl:281]

### Main loop (lines 188-222)

The loop runs `UNTIL END-OF-FILE = 'Y'`. On each iteration: ● [app/cbl/CBACT04C.cbl:188-222]

- If `END-OF-FILE = 'N'`: reads next TCATBALF record. If still not EOF, processes the record (account-break logic + interest rate lookup + computation). ● [app/cbl/CBACT04C.cbl:189-218]
- If `END-OF-FILE = 'Y'`: performs `1050-UPDATE-ACCOUNT` for the final account. ● [app/cbl/CBACT04C.cbl:219-221]

### Close phase (lines 224-228)

Five files are closed in order: TCATBALF, XREFFILE, DISCGRP, ACCTFILE, TRANSACT. Each close paragraph follows the same status-check-and-ABEND pattern. ● [app/cbl/CBACT04C.cbl:224-228, 522-611]

## Data access patterns

| File | DD name | Access mode | Open mode | Key | Copybook |
|---|---|---|---|---|---|
| TCATBALF | TCATBALF | Sequential | INPUT | FD-TRAN-CAT-KEY | CVTRA01Y |
| XREF-FILE | XREFFILE | Random | INPUT | FD-XREF-CARD-NUM (primary), FD-XREF-ACCT-ID (alternate) | CVACT03Y |
| DISCGRP-FILE | DISCGRP | Random | INPUT | FD-DISCGRP-KEY | CVTRA02Y |
| ACCOUNT-FILE | ACCTFILE | Random | I-O | FD-ACCT-ID | CVACT01Y |
| TRANSACT-FILE | TRANSACT | Sequential | OUTPUT | (none) | CVTRA05Y |

● [app/cbl/CBACT04C.cbl:28-56]

## Error handling

Every file operation checks the two-byte file status. The pattern is: ● [app/cbl/CBACT04C.cbl:237-249]

1. Check status = `'00'` → set `APPL-RESULT = 0` (APPL-AOK)
2. Else set `APPL-RESULT = 12`
3. If `APPL-AOK`, continue; else display an error message, move status to `IO-STATUS`, call `9910-DISPLAY-IO-STATUS`, and call `9999-ABEND-PROGRAM`.

`9910-DISPLAY-IO-STATUS` decodes the file status: if non-numeric or stat1 = `'9'`, it converts stat2 to binary and displays a 4-digit status; otherwise it displays the 2-byte status padded to 4 digits. ● [app/cbl/CBACT04C.cbl:635-648]

`9999-ABEND-PROGRAM` calls `CEE3ABD` with `ABCODE = 999` to abnormally terminate the program. ● [app/cbl/CBACT04C.cbl:628-632]

Special cases:
- TCATBALF READ: status `10` is treated as EOF (`APPL-EOF`), not an error. ● [app/cbl/CBACT04C.cbl:330-331]
- DISCGRP READ: status `23` (record not found) is treated as success, triggering the DEFAULT group fallback. ● [app/cbl/CBACT04C.cbl:422]
- ACCOUNT-FILE READ and XREF-FILE READ: `INVALID KEY` displays a message but the subsequent status check may still ABEND (status not `00`). ● [app/cbl/CBACT04C.cbl:374-376, 396-398]

▲ anomaly-candidate: `1100-GET-ACCT-DATA` displays "ACCOUNT NOT FOUND" on INVALID KEY but then unconditionally ABENDs if status ≠ '00' — the invalid-key display is effectively a dead message before the abend. [app/cbl/CBACT04C.cbl:374-390]

▲ anomaly-candidate: `1110-GET-XREF-DATA` similarly displays on INVALID KEY but ABENDs — the card number will be missing but the program never reaches the point of using it because it abends. [app/cbl/CBACT04C.cbl:396-412]

## JCL parameter

`INTCALC.jcl` passes `PARM='2022071800'` to CBACT04C. ● [app/jcl/INTCALC.jcl:22] The `PARM-DATE` field is `PIC X(10)` in the LINKAGE SECTION. ● [app/cbl/CBACT04C.cbl:178] This date is used as the prefix of the generated transaction ID (`TRAN-ID = PARM-DATE || WS-TRANID-SUFFIX`). ● [app/cbl/CBACT04C.cbl:476-480]

The PARM value `2022071800` is 10 characters: `20220718` (date) + `00` (padding/sequence). ● [app/jcl/INTCALC.jcl:22]

## Disclosure-group reference data

The `discgrp.txt` sample data contains 51 records, each 50 bytes, with three account-group classes: ● [app/data/ASCII/discgrp.txt:1-51]

- `A0000000001` through `A0000000007` — specific account groups (7 groups) ● [app/data/ASCII/discgrp.txt:1-17]
- `DEFAULT` — fallback group for accounts whose specific group is not found (padded with spaces to 10 chars) ● [app/data/ASCII/discgrp.txt:18-34]
- `ZEROAPR` — zero-APR group where all interest rates are `0000` (0.00%) ● [app/data/ASCII/discgrp.txt:35-51]

Each record's key is 16 bytes: group-ID (10) + tran-type-CD (2) + tran-cat-CD (4). ● [app/cpy/CVTRA02Y.cpy:5-8] The VSAM KSDS is defined with `KEYS(16 0)` — 16-byte key at offset 0. ● [app/jcl/DISCGRP.jcl:40]

Interest rates in the sample data:
- `0150` = 1.50% (DIS-INT-RATE is S9(04)V99, so `0150` = 01.50) ● [app/data/ASCII/discgrp.txt:1]
- `0250` = 2.50% ● [app/data/ASCII/discgrp.txt:2]
- `0000` = 0.00% (zero-APR and some DEFAULT entries) ● [app/data/ASCII/discgrp.txt:5-10]

The `{` character after the rate field is the EBCDIC/ASCII representation of a positive signed number (zone overpunch for zero sign). ● [app/data/ASCII/discgrp.txt:1]

## DISCGRP JCL — dataset definition

`DISCGRP.jcl` defines the disclosure-group VSAM KSDS in three steps: ● [app/jcl/DISCGRP.jcl:1-65]

1. **STEP05** — DELETE existing cluster `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` (IDCAMS), sets MAXCC=0 to ignore errors if not found. ● [app/jcl/DISCGRP.jcl:22-28]
2. **STEP10** — DEFINE CLUSTER with KEYS(16 0), RECORDSIZE(50 50), INDEXED, 1 cylinder primary / 5 secondary, volume AWSHJ1. ● [app/jcl/DISCGRP.jcl:33-49]
3. **STEP15** — REPRO from flat file (`AWS.M2.CARDDEMO.DISCGRP.PS`) into the VSAM KSDS. ● [app/jcl/DISCGRP.jcl:54-61]

## INTCALC JCL — job execution

`INTCALC.jcl` runs CBACT04C with: ● [app/jcl/INTCALC.jcl:1-44]

- `PARM='2022071800'` — date parameter for transaction IDs. ● [app/jcl/INTCALC.jcl:22]
- `STEPLIB` → `AWS.M2.CARDDEMO.LOADLIB` — load library. ● [app/jcl/INTCALC.jcl:23-24]
- `TCATBALF` → `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` — transaction balance input. ● [app/jcl/INTCALC.jcl:27-28]
- `XREFFILE` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` — card cross-reference. ● [app/jcl/INTCALC.jcl:29-30]
- `XREFFIL1` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` — alternate index path for XREF (used for random access by account ID). ● [app/jcl/INTCALC.jcl:31-32]
- `ACCTFILE` → `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` — account master (I-O). ● [app/jcl/INTCALC.jcl:33-34]
- `DISCGRP` → `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` — disclosure group. ● [app/jcl/INTCALC.jcl:35-36]
- `TRANSACT` → `AWS.M2.CARDDEMO.SYSTRAN(+1)` — generation data group for output transactions, RECFM=F, LRECL=350. ● [app/jcl/INTCALC.jcl:37-41]

## Paragraph inventory (PROCEDURE DIVISION)

All paragraphs in the PROCEDURE DIVISION, fully documented: ● [app/cbl/CBACT04C.cbl:180-652]

| Paragraph | Lines | Role |
|---|---|---|
| (main) | 180-232 | Open files, main loop, close files, GOBACK |
| `0000-TCATBALF-OPEN` | 234-250 | Open TCATBALF for input |
| `0100-XREFFILE-OPEN` | 252-268 | Open XREF-FILE for input |
| `0200-DISCGRP-OPEN` | 270-286 | Open DISCGRP-FILE for input |
| `0300-ACCTFILE-OPEN` | 289-305 | Open ACCOUNT-FILE for I-O |
| `0400-TRANFILE-OPEN` | 307-323 | Open TRANSACT-FILE for output |
| `1000-TCATBALF-GET-NEXT` | 325-348 | Read next TCATBALF record; handle EOF (status 10) |
| `1050-UPDATE-ACCOUNT` | 350-370 | Post WS-TOTAL-INT to ACCT-CURR-BAL, zero cycle totals, REWRITE account record |
| `1100-GET-ACCT-DATA` | 372-391 | Random READ account master by FD-ACCT-ID |
| `1110-GET-XREF-DATA` | 393-413 | Random READ XREF-FILE by alternate key FD-XREF-ACCT-ID |
| `1200-GET-INTEREST-RATE` | 415-440 | Random READ DISCGRP-FILE; fallback to DEFAULT on status 23 |
| `1200-A-GET-DEFAULT-INT-RATE` | 443-460 | Re-read DISCGRP-FILE with DEFAULT group ID |
| `1300-COMPUTE-INTEREST` | 462-470 | Compute monthly interest, add to WS-TOTAL-INT, call 1300-B |
| `1300-B-WRITE-TX` | 473-515 | Build and write transaction record for the interest charge |
| `1400-COMPUTE-FEES` | 518-520 | STUB — no implementation |
| `9000-TCATBALF-CLOSE` | 522-538 | Close TCATBALF |
| `9100-XREFFILE-CLOSE` | 541-557 | Close XREF-FILE |
| `9200-DISCGRP-CLOSE` | 559-575 | Close DISCGRP-FILE |
| `9300-ACCTFILE-CLOSE` | 577-593 | Close ACCOUNT-FILE |
| `9400-TRANFILE-CLOSE` | 595-611 | Close TRANSACT-FILE |
| `Z-GET-DB2-FORMAT-TIMESTAMP` | 613-626 | Build DB2-format timestamp from CURRENT-DATE |
| `9910-DISPLAY-IO-STATUS` | 635-648 | Decode and display file status code |
| `9999-ABEND-PROGRAM` | 628-632 | Call CEE3ABD with code 999 to abend |

## External calls

- `CEE3ABD` — Language Environment abend service, called from `9999-ABEND-PROGRAM` with `ABCODE=999`, `TIMING=0`. ● [app/cbl/CBACT04C.cbl:632]
- `FUNCTION CURRENT-DATE` — COBOL intrinsic function used in `Z-GET-DB2-FORMAT-TIMESTAMP`. ● [app/cbl/CBACT04C.cbl:614]

## Copybooks referenced

| Copybook | Referenced at | Provides |
|---|---|---|
| `CVTRA01Y` | [app/cbl/CBACT04C.cbl:97] | `TRAN-CAT-BAL-RECORD` — transaction category balance layout |
| `CVTRA02Y` | [app/cbl/CBACT04C.cbl:107] | `DIS-GROUP-RECORD` — disclosure group layout |
| `CVACT03Y` | [app/cbl/CBACT04C.cbl:102] | `CARD-XREF-RECORD` — card cross-reference layout (from another unit) |
| `CVACT01Y` | [app/cbl/CBACT04C.cbl:112] | `ACCOUNT-RECORD` — account master layout (from another unit) |
| `CVTRA05Y` | [app/cbl/CBACT04C.cbl:117] | `TRAN-RECORD` — transaction record layout (from another unit) |

The copybooks `CVACT03Y`, `CVACT01Y`, and `CVTRA05Y` are from other domain units. Fields from those copybooks used in this unit: `ACCT-GROUP-ID`, `ACCT-ID`, `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT` (from `CVACT01Y`); `XREF-CARD-NUM` (from `CVACT03Y`); `TRAN-ID`, `TRAN-TYPE-CD`, `TRAN-CAT-CD`, `TRAN-SOURCE`, `TRAN-DESC`, `TRAN-AMT`, `TRAN-MERCHANT-ID`, `TRAN-MERCHANT-NAME`, `TRAN-MERCHANT-CITY`, `TRAN-MERCHANT-ZIP`, `TRAN-CARD-NUM`, `TRAN-ORIG-TS`, `TRAN-PROC-TS` (from `CVTRA05Y`). ◐ [app/cbl/CBACT04C.cbl:210, 352-354, 482-498] (field names observed in usage; definitions are in copybooks outside this unit's files)
