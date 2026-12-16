# interest-calculation — analysis (packet interest-calculation.p1)

Scope: one batch program, `CBACT04C` (interest calculator), its two copybooks
(`CVTRA01Y`, `CVTRA02Y`), the disclosure-group seed data (`discgrp.txt`), and
the two JCL scripts (`DISCGRP.jcl`, `INTCALC.jcl`). All six packet files were
read fully, no windowing. Copybooks referenced by `COPY` but outside this
packet (`CVACT01Y`, `CVACT03Y`, `CVTRA05Y`) are not described; fields that
live in them are marked as such.

# Program CBACT04C [app/cbl/CBACT04C.cbl:1-6]

## Role

Batch COBOL program; the source header calls it "a interest calculator
program" for the CardDemo application [app/cbl/CBACT04C.cbl:5]. It walks the
transaction-category balance file sequentially, looks up the annual rate per
(account group, transaction type, transaction category) in the disclosure-group
file, accrues monthly interest per balance line, writes one interest
transaction per non-zero line to the transaction output file, and posts the
account's accumulated interest to the account master (balance update plus
current-cycle credit/debit counters reset) [app/cbl/CBACT04C.cbl:180-232].

## Files handled [app/cbl/CBACT04C.cbl:27-56]

| SELECT | ASSIGN | ORGANIZATION / ACCESS | RECORD KEY | STATUS |
|---|---|---|---|---|
| `TCATBAL-FILE` | `TCATBALF` | INDEXED / SEQUENTIAL | `FD-TRAN-CAT-KEY` | `TCATBALF-STATUS` |
| `XREF-FILE` | `XREFFILE` | INDEXED / RANDOM | `FD-XREF-CARD-NUM` (ALTERNATE RECORD KEY `FD-XREF-ACCT-ID`) | `XREFFILE-STATUS` |
| `ACCOUNT-FILE` | `ACCTFILE` | INDEXED / RANDOM | `FD-ACCT-ID` | `ACCTFILE-STATUS` |
| `DISCGRP-FILE` | `DISCGRP` | INDEXED / RANDOM | `FD-DISCGRP-KEY` | `DISCGRP-STATUS` |

Anchors: `TCATBAL-FILE` [app/cbl/CBACT04C.cbl:28-32], `XREF-FILE`
[app/cbl/CBACT04C.cbl:34-39], `ACCOUNT-FILE` [app/cbl/CBACT04C.cbl:41-45],
`DISCGRP-FILE` [app/cbl/CBACT04C.cbl:47-51]; `TRANSACT-FILE` / `TRANSACT`,
SEQUENTIAL/SEQUENTIAL, status `TRANFILE-STATUS` [app/cbl/CBACT04C.cbl:53-56].

Open modes: `OPEN INPUT` for TCATBAL, XREF, DISCGRP [app/cbl/CBACT04C.cbl:236,
254, 272]; `OPEN I-O` for ACCOUNT [app/cbl/CBACT04C.cbl:291]; `OPEN OUTPUT`
for TRANSACT [app/cbl/CBACT04C.cbl:309].

## Main algorithm (numbered)

1. Open the five files in the order above; any non-`'00'` status DISPLAYs an
   error line and abends (paragraph `9999-ABEND-PROGRAM`) [app/cbl/CBACT04C.cbl:182-186, 234-249, 252-268, 270-286, 289-305, 307-323].
2. Loop `PERFORM UNTIL END-OF-FILE = 'Y'`; `END-OF-FILE` is initialised `VALUE 'N'` [app/cbl/CBACT04C.cbl:137, 188].
3. Each pass: `1000-TCATBALF-GET-NEXT` reads the next TCATBAL record; file status `'10'` maps to `APPL-EOF` (16) and sets `END-OF-FILE = 'Y'`; any other non-`'00'` status abends [app/cbl/CBACT04C.cbl:325-347].
4. Successful read: `ADD 1 TO WS-RECORD-COUNT`, `DISPLAY TRAN-CAT-BAL-RECORD` [app/cbl/CBACT04C.cbl:192-193].
5. Account-change detection: `IF TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM` [app/cbl/CBACT04C.cbl:194]. `WS-LAST-ACCT-NUM` is `PIC X(11) VALUE SPACES`, so the first record always enters this branch [app/cbl/CBACT04C.cbl:167].
   a. Flush the previous account: `PERFORM 1050-UPDATE-ACCOUNT` unless `WS-FIRST-TIME = 'Y'`, in which case `MOVE 'N' TO WS-FIRST-TIME` [app/cbl/CBACT04C.cbl:195-199].
   b. `MOVE 0 TO WS-TOTAL-INT` [app/cbl/CBACT04C.cbl:200].
    c. Track the account: `MOVE TRANCAT-ACCT-ID TO FD-ACCT-ID` [app/cbl/CBACT04C.cbl:202], then `1100-GET-ACCT-DATA` [app/cbl/CBACT04C.cbl:203]. The inner `READ` is `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` with **no** `KEY IS` phrase — only `INVALID KEY` and `END-READ` [app/cbl/CBACT04C.cbl:373-376]. This is a sequential READ, not a keyed random access. Compare `1110-GET-XREF-DATA` which explicitly uses `KEY IS FD-XREF-ACCT-ID` [app/cbl/CBACT04C.cbl:394-395] ●. The intended keyed lookup on `FD-ACCT-ID` is only asserted by the `RECORD KEY FD-ACCT-ID` in the SELECT [app/cbl/CBACT04C.cbl:44]; whether the prior `MOVE` sets the position for the subsequent `READ` is not provable from the source ○.
   d. `MOVE TRANCAT-ACCT-ID TO FD-XREF-ACCT-ID` then `READ XREF-FILE ... KEY IS FD-XREF-ACCT-ID` (alternate key) [app/cbl/CBACT04C.cbl:204-205, 393-398].
6. Per balance line (every loop pass, not only at account changes): build the DISCGRP key by `MOVE ACCT-GROUP-ID TO FD-DIS-ACCT-GROUP-ID`, `MOVE TRANCAT-CD TO FD-DIS-TRAN-CAT-CD`, `MOVE TRANCAT-TYPE-CD TO FD-DIS-TRAN-TYPE-CD`, then `PERFORM 1200-GET-INTEREST-RATE` [app/cbl/CBACT04C.cbl:210-213]. `ACCT-GROUP-ID` is a field of `ACCOUNT-RECORD`, defined in copybook `CVACT01Y` (outside this packet) [app/cbl/CBACT04C.cbl:112, 210].
7. Rate look-up `1200-GET-INTEREST-RATE`: `READ DISCGRP-FILE INTO DIS-GROUP-RECORD`, `INVALID KEY` only DISPLAYs `'DISCLOSURE GROUP RECORD MISSING'` / `'TRY WITH DEFAULT GROUP CODE'` [app/cbl/CBACT04C.cbl:415-420]. Status `'00'` or `'23'` are both tolerated: `IF DISCGRP-STATUS = '00' OR '23'` maps both to `APPL-AOK`; any other status abends [app/cbl/CBACT04C.cbl:422-435]. **Syntactic note:** as written, `DISCGRP-STATUS = '00' OR '23'` is a relational condition followed by a bare quoted literal on the right of `OR`; in strict COBOL a quoted literal is not a valid relational or condition-name disjunct (the usual forms would be `DISCGRP-STATUS = '00' OR DISCGRP-STATUS = '23'` or an `88` level name). The source is syntactically irregular here [app/cbl/CBACT04C.cbl:422] ●; whether the reference compiler rejects it, parses it as `(DISCGRP-STATUS = '00') OR (literal '23')` (always false second disjuct, making the test effectively `= '00'` only), or accepts it as non-standard is not resolvable from the sources in this packet ○. The dual-value intent is nonetheless confirmed by the immediately following `IF DISCGRP-STATUS = '23'` fallback branch [app/cbl/CBACT04C.cbl:436-438] ●. If status is `'23'`, `MOVE 'DEFAULT' TO FD-DIS-ACCT-GROUP-ID` (same `FD-DIS-TRAN-TYPE-CD` / `FD-DIS-TRAN-CAT-CD` retained) and `PERFORM 1200-A-GET-DEFAULT-INT-RATE`, which re-reads DISCGRP with the `DEFAULT` group key [app/cbl/CBACT04C.cbl:436-438]. **Contrast of the two reads:** `1200-GET-INTEREST-RATE`'s `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` carries an `INVALID KEY` phrase that only DISPLAYs `'DISCLOSURE GROUP RECORD MISSING'` / `'TRY WITH DEFAULT GROUP CODE'` — no abend — so a not-found (`'23'`) is tolerated and is what drives the `DEFAULT` fallback [app/cbl/CBACT04C.cbl:415-420, 422-438] ●. `1200-A-GET-DEFAULT-INT-RATE`'s `READ` is BARE — no `INVALID KEY` clause — [app/cbl/CBACT04C.cbl:444-445] and its status test accepts only `'00'`: `IF DISCGRP-STATUS = '00'` maps to `APPL-AOK`, any other status (including `'23'`, i.e. a `DEFAULT` row missing for that `(type,cat)`) maps to `MOVE 12`, failing `APPL-AOK` and abending [app/cbl/CBACT04C.cbl:446-459] ●. There is no second fallback past `1200-A`: a `(type,cat)` combo absent from both the account group and `DEFAULT` abends there ●.
8. Gate: `IF DIS-INT-RATE NOT = 0` then `PERFORM 1300-COMPUTE-INTEREST` and `PERFORM 1400-COMPUTE-FEES` [app/cbl/CBACT04C.cbl:214-217].
9. End of file: the loop's `ELSE` branch `PERFORM 1050-UPDATE-ACCOUNT` flushes the last account exactly once [app/cbl/CBACT04C.cbl:219-221].
10. Close all five files, DISPLAY end-of-execution, `GOBACK` [app/cbl/CBACT04C.cbl:224-232].

## Interest computation (1300, 1300-B, 1400)

Formula, verbatim [app/cbl/CBACT04C.cbl:462-467]:

```
COMPUTE WS-MONTHLY-INT
 = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200
ADD WS-MONTHLY-INT  TO WS-TOTAL-INT
```

Operand types: `TRAN-CAT-BAL PIC S9(09)V99` [app/cpy/CVTRA01Y.cpy:9],
`DIS-INT-RATE PIC S9(04)V99` [app/cpy/CVTRA02Y.cpy:9], `WS-MONTHLY-INT` /
`WS-TOTAL-INT PIC S9(09)V99` [app/cbl/CBACT04C.cbl:168-169]. The `/ 1200` is
consistent with `DIS-INT-RATE` holding an **annual** percentage (e.g. `15.00`
= 15% APR) so `/1200` yields a monthly accrual (÷100 then ÷12) — this is
inferred from the formula shape, not stated in code ◐. The seed data
**contradicts** this reading: column 22 (the implied decimal-position digit
of `S9(04)V99`) is `{` in every row, so `DIS-INT-RATE` as loaded verbatim
through DISCGRP.jcl REPRO [app/jcl/DISCGRP.jcl:61] is `00150{` / `00250{` /
`00000{` — a non-numeric value, not `15.00`/`25.00`/`0.00`. The gate
`IF DIS-INT-RATE NOT = 0` [app/cbl/CBACT04C.cbl:214] and the `COMPUTE`
[app/cbl/CBACT04C.cbl:464-465] therefore operate on a value whose numeric
value is undefined; how the compiler/runtime treats a `{` in a signed numeric
field is not established by the sources in this packet ○. `COMPUTE` has no
`ROUNDED`, so for a *valid* operand the result is truncated to two decimals
(the code only shows the absence of `ROUNDED`) [app/cbl/CBACT04C.cbl:464-465] ◐.

Worked example (computed here from the formula, **assuming** the seed rate
reads as `15.00`, which the loaded bytes `00150{` do not prove): balance
`12000.00`, rate `15.00` (seed row 1) → `12000.00 * 15.00 = 180000.00`;
`180000.00 / 1200 = 150.00` → `WS-MONTHLY-INT = 150.00`
[app/data/ASCII/discgrp.txt:1] — illustrative only, rate interpretation
unproven for the real data path ○. Truncation example: balance `1000.00`, rate
`15.50` → `15500.00 / 1200 = 12.9166...` → stored `12.91` (derived; the
truncation semantics are `◐` per the missing `ROUNDED` at
[app/cbl/CBACT04C.cbl:464-465]).

Each non-zero line also writes a transaction record, `1300-B-WRITE-TX`
[app/cbl/CBACT04C.cbl:473-515]:

1. `ADD 1 TO WS-TRANID-SUFFIX` — global sequence, `PIC 9(06) VALUE 0`, never reset per account or run [app/cbl/CBACT04C.cbl:474, 173].
2. `TRAN-ID` = `STRING PARM-DATE, WS-TRANID-SUFFIX DELIMITED BY SIZE` — 10 + 6 = 16 characters, matching `FD-TRANS-ID PIC X(16)` [app/cbl/CBACT04C.cbl:476-480, 91]. Worked example: `PARM = '2022071800'` [app/jcl/INTCALC.jcl:22], first suffix `000001` → `TRAN-ID = '2022071800000001'`.
3. Fixed constants: `TRAN-TYPE-CD = '01'`, `TRAN-CAT-CD = '05'`, `TRAN-SOURCE = 'System'` [app/cbl/CBACT04C.cbl:482-484].
4. `TRAN-DESC = STRING 'Int. for a/c ', ACCT-ID` [app/cbl/CBACT04C.cbl:485-489].
5. `TRAN-AMT = WS-MONTHLY-INT`; merchant fields zeroed/spaced (`TRAN-MERCHANT-ID = 0`, `SPACES` into `TRAN-MERCHANT-NAME` / `-CITY` / `-ZIP`) [app/cbl/CBACT04C.cbl:490-494].
6. `TRAN-CARD-NUM = XREF-CARD-NUM` (field of `CARD-XREF-RECORD`, copybook `CVACT03Y`, outside this packet) [app/cbl/CBACT04C.cbl:495, 102].
7. `Z-GET-DB2-FORMAT-TIMESTAMP` builds `DB2-FORMAT-TS PIC X(26)` from `FUNCTION CURRENT-DATE` [app/cbl/CBACT04C.cbl:613-624], moved into `TRAN-ORIG-TS` and `TRAN-PROC-TS` [app/cbl/CBACT04C.cbl:497-498]. **Format actually built by the code** (layout [app/cbl/CBACT04C.cbl:151-165] + moves [614-624]): `YYYY(4) '-'(1) MM(2) '-'(1) DD(2) '-'(1) HH(2) '.'(1) MIN(2) '.'(1) SS(2) '.'(1) MIL(2) REST(4)`, 26 bytes total, i.e. `YYYY-MM-DD-HH.MIN.SS.MM0000` ●. The source comment at [app/cbl/CBACT04C.cbl:140] (`EEEE-MM-DD-UU.MM.SS.HH0000`) does not match the bytes the code emits: in the code the hour is the 4th component after three dashes, the time fields are separated by dots, and the 4-byte zero tail (`MOVE '0000' TO DB2-REST` [app/cbl/CBACT04C.cbl:622]) follows the millisecond field — in the comment it is positioned after the hour-like component ●. (The `DB2-*` fields carry stray trailing comment letters in the source listing [app/cbl/CBACT04C.cbl:152-158]; they are comments, not data, and do not affect byte order.)
8. `WRITE FD-TRANFILE-REC FROM TRAN-RECORD`; status `'00'`/abend handling as elsewhere [app/cbl/CBACT04C.cbl:500-514]. `TRAN-RECORD` is defined in `CVTRA05Y` (outside this packet) [app/cbl/CBACT04C.cbl:117].

`1400-COMPUTE-FEES` is a stub: comment "To be implemented", body is only `EXIT` [app/cbl/CBACT04C.cbl:518-520].

## Signed-balance sign domain

The gate only tests zero-ness, not sign: `IF DIS-INT-RATE NOT = 0` [app/cbl/CBACT04C.cbl:214]. Every quantity in the accrual path is signed:

- `TRAN-CAT-BAL PIC S9(09)V99` [app/cpy/CVTRA01Y.cpy:9]; `DIS-INT-RATE PIC S9(04)V99` [app/cpy/CVTRA02Y.cpy:9]; `WS-MONTHLY-INT` / `WS-TOTAL-INT PIC S9(09)V99` [app/cbl/CBACT04C.cbl:168-169].
- `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200` [app/cbl/CBACT04C.cbl:464-465]: with `TRAN-CAT-BAL` negative and `DIS-INT-RATE` positive, `WS-MONTHLY-INT` is **negative**.
- That negative `WS-MONTHLY-INT` is written verbatim as `TRAN-AMT` [app/cbl/CBACT04C.cbl:490] into the SYSTRAN transaction record — a negative interest transaction, with `TRAN-TYPE-CD = '01'` / `TRAN-CAT-CD = '05'` (the interest codes) [app/cbl/CBACT04C.cbl:482-483], so the sign is carried solely in the amount, not in a debit/credit flag.
- `ADD WS-MONTHLY-INT TO WS-TOTAL-INT` [app/cbl/CBACT04C.cbl:467] then `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` [app/cbl/CBACT04C.cbl:352]: a negative total **decrements** `ACCT-CURR-BAL`. So negative balances (e.g. overdrawn/credit lines) produce negative posted interest and a lower account balance — the arithmetic is well-defined and internally consistent, but the downstream meaning of a negative `TRAN-AMT` with the interest transaction codes is not determined by this packet ○.
- No sign guard, sign test, or absolute-value handling appears anywhere between the read and the two postings (verified absence across [app/cbl/CBACT04C.cbl:188-222, 350-356, 462-470]) ●. `WS-TOTAL-INT` is re-zeroed per account at [app/cbl/CBACT04C.cbl:200] before accumulation begins, so it starts at 0 each account.

## Account posting (1050)

`1050-UPDATE-ACCOUNT`, comment "Update the balances in account record to
reflect posted trans." [app/cbl/CBACT04C.cbl:350-351]:

1. `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` [app/cbl/CBACT04C.cbl:352].
2. `MOVE 0 TO ACCT-CURR-CYC-CREDIT`, `MOVE 0 TO ACCT-CURR-CYC-DEBIT` [app/cbl/CBACT04C.cbl:353-354].
3. `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`; status `'00'`/abend handling [app/cbl/CBACT04C.cbl:356-368].

`ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT` are fields of
`ACCOUNT-RECORD`; their definitions live in `CVACT01Y`, outside this packet
[app/cbl/CBACT04C.cbl:112]. The record being rewritten is the one last read
by `1100-GET-ACCT-DATA` for the account being flushed [app/cbl/CBACT04C.cbl:372-376], so the update targets the previous account at account-change time and the final account at EOF.

## Status conventions and error handling

- `APPL-RESULT PIC S9(9) COMP` with `88 APPL-AOK VALUE 0`, `88 APPL-EOF VALUE 16` [app/cbl/CBACT04C.cbl:133-135]. Mappings: 0 = ok, 16 = end-of-file (`'10'`), 12 = I-O error; the code also seeds `APPL-RESULT` with 8 before each file operation (e.g. [app/cbl/CBACT04C.cbl:235]). Meaning of in-flight value 8 is only inferable (never used in a test that was read) ◐.
- Error path in every I-O paragraph: DISPLAY an error message, `MOVE <status> TO IO-STATUS`, `PERFORM 9910-DISPLAY-IO-STATUS`, `PERFORM 9999-ABEND-PROGRAM` (e.g. [app/cbl/CBACT04C.cbl:244-249]).
- `9910-DISPLAY-IO-STATUS` reformats a 2-char file status into a 4-digit display value. The special-format branch fires on `IF IO-STATUS NOT NUMERIC OR IO-STAT1 = '9'` [app/cbl/CBACT04C.cbl:636-637] — i.e. it covers a non-numeric status **or** a fully-numeric `9x` status — and keeps `IO-STAT1` verbatim in display digit 1 [app/cbl/CBACT04C.cbl:638] and numerically maps `IO-STAT2` into the low three display digits via `MOVE 0 TO TWO-BYTES-BINARY` / `MOVE IO-STAT2 TO TWO-BYTES-RIGHT` / `MOVE TWO-BYTES-BINARY TO IO-STATUS-0403` [app/cbl/CBACT04C.cbl:639-641]. The zero-fill (`MOVE '0000' TO IO-STATUS-04` then `MOVE IO-STATUS TO IO-STATUS-04(3:2)`) belongs to the *other* branch (the `ELSE` at [app/cbl/CBACT04C.cbl:643]), not to the `NOT NUMERIC` branch ●.
- `9999-ABEND-PROGRAM`: `MOVE 999 TO ABCODE`, `CALL 'CEE3ABD' USING ABCODE, TIMING` [app/cbl/CBACT04C.cbl:628-632]. Inferred to be the abnormal-termination service for this environment ◐.
- `1200-GET-INTEREST-RATE` is the only I-O path that tolerates `'23'` (record not found) via the `IF DISCGRP-STATUS = '00' OR '23'` test [app/cbl/CBACT04C.cbl:422]. This condition is syntactically irregular: `'23'` is a bare literal on the right of `OR`, which is not a standard valid COBOL disjunct; the intended dual-value test is nonetheless clear from the following `IF DISCGRP-STATUS = '23'` branch [app/cbl/CBACT04C.cbl:436-438] ●.

## Working storage of note [app/cbl/CBACT04C.cbl:166-178]

- `WS-LAST-ACCT-NUM PIC X(11) VALUE SPACES` — account-change detector [app/cbl/CBACT04C.cbl:167].
- `WS-MONTHLY-INT`, `WS-TOTAL-INT` `PIC S9(09)V99` [app/cbl/CBACT04C.cbl:168-169].
- `WS-FIRST-TIME PIC X(01) VALUE 'Y'` — suppresses the pre-first-account flush [app/cbl/CBACT04C.cbl:170].
- `WS-RECORD-COUNT PIC 9(09) VALUE 0` [app/cbl/CBACT04C.cbl:172]; `WS-TRANID-SUFFIX PIC 9(06) VALUE 0` [app/cbl/CBACT04C.cbl:173].
- `EXTERNAL-PARMS`: `PARM-LENGTH PIC S9(04) COMP`, `PARM-DATE PIC X(10)` [app/cbl/CBACT04C.cbl:176-178]; populated by JCL `PARM='2022071800'` [app/jcl/INTCALC.jcl:22].

## Anomaly candidates (inline findings for the interpret phase)

- ▲ anomaly-candidate: `1400-COMPUTE-FEES` is an unimplemented stub ("To be implemented") although the run banner says "compute interest and fees" [app/cbl/CBACT04C.cbl:518-520; app/jcl/INTCALC.jcl:20].
- ▲ anomaly-candidate: the DISCGRP open-failure message is `'ERROR OPENING DALY REJECTS FILE'` — a message evidently copied from another program [app/cbl/CBACT04C.cbl:281].
- ▲ anomaly-candidate: if the TCATBAL file is empty, the EOF flush `PERFORM 1050-UPDATE-ACCOUNT` executes `REWRITE` of an account record that was never `READ`, a runtime error condition [app/cbl/CBACT04C.cbl:188-222, 356].
- ▲ anomaly-candidate: **rate field contaminated in seed data** — byte 22 of every `discgrp.txt` row (the last byte of `DIS-INT-RATE`, cols 17-22) is `{`, not a digit, while the filler (cols 23-50) starts with `0`. If REPRO loads the file verbatim into the KSDS [app/jcl/DISCGRP.jcl:61], the stored `DIS-INT-RATE` contains a non-digit, so the interest gate and calculation operate on an undefined numeric value; the "annual percentage e.g. 15.00" reading is unproven for the real data path [app/data/ASCII/discgrp.txt:1-51; app/cpy/CVTRA02Y.cpy:9; app/cbl/CBACT04C.cbl:214, 464-465].
- ▲ anomaly-candidate: **timestamp format inconsistency** — the layout/moves of `Z-GET-DB2-FORMAT-TIMESTAMP` build `YYYY-MM-DD-HH.MIN.SS.MM0000` [app/cbl/CBACT04C.cbl:151-165, 613-624] while the source comment claims `EEEE-MM-DD-UU.MM.SS.HH0000` [app/cbl/CBACT04C.cbl:140]; the two disagree on the position of the hour and the meaning of the 4-byte zero tail ●.
- ▲ anomaly-candidate: an account missing in `ACCOUNT-FILE` or `XREF-FILE` aborts the whole batch (status `'23'` maps to 12 → `CEE3ABD`), unlike the DISCGRP path which falls back to `DEFAULT` [app/cbl/CBACT04C.cbl:372-391, 393-413, 422-435, 628-632].
- ▲ anomaly-candidate: identifier shadowing — `FD-ACCT-DATA` is declared twice, as `PIC X(289)` in `FD-ACCTFILE-REC` and `PIC X(334)` in `FD-TRANFILE-REC` [app/cbl/CBACT04C.cbl:87, 92].
- ▲ anomaly-candidate: `COMPUT... COMPUTE WS-MONTHLY-INT` uses no `ROUNDED`, so cents are truncated, e.g. `1000.00 * 15.50 / 1200` → `12.91` not `12.92` [app/cbl/CBACT04C.cbl:464-465].
- ▲ anomaly-candidate: **dead working item** — `WS-RECORD-COUNT PIC 9(09)` is declared [app/cbl/CBACT04C.cbl:172] and incremented on every successful read [app/cbl/CBACT04C.cbl:192] but never read, displayed, or tested anywhere else in the source (verified: only occurrences are :172 and :192) ●. It is an unused counter.
- ▲ anomaly-candidate: **dead linkage item** — `PARM-LENGTH PIC S9(04) COMP` is declared in the LINKAGE section [app/cbl/CBACT04C.cbl:177] (group `EXTERNAL-PARMS` at [176-178]) but never referenced anywhere in the source (only occurrence is :177) ●; only `PARM-DATE` [app/cbl/CBACT04C.cbl:178] is used (at [476]). The program neither validates `PARM-LENGTH` nor checks that `PARM-DATE` is 10 chars.
- ▲ anomaly-candidate: **unguarded sequence** — `WS-TRANID-SUFFIX PIC 9(06) VALUE 0` [app/cbl/CBACT04C.cbl:173] is incremented with `ADD 1 TO WS-TRANID-SUFFIX` [app/cbl/CBACT04C.cbl:474] on every `1300-B-WRITE-TX` with no overflow guard and never reset [verified: only occurrences are :173, :474, :477]. As an unsigned `9(06)` it wraps `999999 → 000000` after 1,000,000 interest transactions, after which `TRAN-ID` (`STRING PARM-DATE, WS-TRANID-SUFFIX DELIMITED BY SIZE INTO TRAN-ID`, `TRAN-ID PIC X(16)` [app/cbl/CBACT04C.cbl:476-480, 91]) repeats the earlier suffixes — a collision risk for the transaction ID sequence ●.
- ▲ anomaly-candidate: the `DEFAULT` fallback re-reads with the unchanged TYPE/CAT key components, so a group missing a given (type,cat) combo that the `DEFAULT` rows do not cover will abend in `1200-A`; in the seed data `A0000000000` type 07 cat 0001 carries rate 15.0 while `DEFAULT` type 07 cat 0001 carries 0.0, i.e. the fallback silently changes the rate for those lines [app/cbl/CBACT04C.cbl:436-460; app/data/ASCII/discgrp.txt:17, 34].
- ▲ anomaly-candidate: **asymmetric READ-error handling in the rate lookup** — `1200-GET-INTEREST-RATE`'s `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` carries an `INVALID KEY` clause that only DISPLAYs `'DISCLOSURE GROUP RECORD MISSING'` / `'TRY WITH DEFAULT GROUP CODE'` (no abend), so a not-found (`'23'`) is tolerated and routes to the `DEFAULT` fallback [app/cbl/CBACT04C.cbl:415-420, 422-438] ●; but `1200-A-GET-DEFAULT-INT-RATE`'s `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` is BARE — no `INVALID KEY` clause [app/cbl/CBACT04C.cbl:444-445] — and its status test `IF DISCGRP-STATUS = '00'` accepts only `'00'`, so a `(type,cat)` combo absent from both the account group and `DEFAULT` abends via `9999-ABEND-PROGRAM` with no second fallback [app/cbl/CBACT04C.cbl:446-459, 628-632] ●. The two reads thus differ structurally: the first is deliberately soft (`INVALID KEY` → DISPLAY only), the second is hard (non-`'00'` → abend) ●.
- ▲ anomaly-candidate: `1050-UPDATE-ACCOUNT` rewrites the account record and zeroes the current-cycle credit/debit fields even for accounts whose lines all carried rate 0 (`WS-TOTAL-INT` still 0) [app/cbl/CBACT04C.cbl:214-217, 350-356].
- ▲ anomaly-candidate: `DISPLAY TRAN-CAT-BAL-RECORD` prints every input record to the console — a production debug trace [app/cbl/CBACT04C.cbl:193].

# Copybooks

## CVTRA01Y — transaction category balance layout [app/cpy/CVTRA01Y.cpy:1-13]

Header comment declares RECLN = 50 [app/cpy/CVTRA01Y.cpy:2]; declared fields
sum to 50 (17 + 11 + 22). Full layout: `01 TRAN-CAT-BAL-RECORD`; `05
TRAN-CAT-KEY` (10 `TRANCAT-ACCT-ID PIC 9(11)`, 10 `TRANCAT-TYPE-CD PIC X(02)`,
10 `TRANCAT-CD PIC 9(04)`); `05 TRAN-CAT-BAL PIC S9(09)V99`; `05 FILLER PIC
X(22)` [app/cpy/CVTRA01Y.cpy:4-10]. Imported via `COPY CVTRA01Y` at
[app/cbl/CBACT04C.cbl:97]; it overlays the `FD-TRAN-CAT-BAL-RECORD` FD record
(key 17 + `FD-FD-TRAN-CAT-DATA PIC X(33)` [app/cbl/CBACT04C.cbl:61-67]) — same
50-byte length, so the `READ ... INTO TRAN-CAT-BAL-RECORD` [app/cbl/CBACT04C.cbl:326]
sees the structured `TRAN-CAT-BAL` where the FD sees filler. Inferred from the
matching lengths ◐ (no explicit REDEFINES clause was read).

## CVTRA02Y — disclosure group layout [app/cpy/CVTRA02Y.cpy:1-13]

Header comment declares RECLN = 50 [app/cpy/CVTRA02Y.cpy:2]; declared fields
sum to 50 (16 + 6 + 28). Full layout: `01 DIS-GROUP-RECORD`; `05
DIS-GROUP-KEY` (10 `DIS-ACCT-GROUP-ID PIC X(10)`, 10 `DIS-TRAN-TYPE-CD PIC
X(02)`, 10 `DIS-TRAN-CAT-CD PIC 9(04)`); `05 DIS-INT-RATE PIC S9(04)V99`; `05
FILLER PIC X(28)` [app/cpy/CVTRA02Y.cpy:4-10]. Imported via `COPY CVTRA02Y`
at [app/cbl/CBACT04C.cbl:107]; overlays `FD-DISCGRP-REC` (key 16 + `FD-DISCGRP-DATA
PIC X(34)` [app/cbl/CBACT04C.cbl:76-82]).

# Disclosure-group seed data — discgrp.txt [app/data/ASCII/discgrp.txt:1-51]

51 rows, each 50 characters, positioned per the `DIS-GROUP-RECORD` layout
[app/cpy/CVTRA02Y.cpy:4-10]: columns 1-10 `DIS-ACCT-GROUP-ID`, 11-12
`DIS-TRAN-TYPE-CD`, 13-16 `DIS-TRAN-CAT-CD`, 17-22 `DIS-INT-RATE`
(`S9(04)V99`), 23-50 `FILLER X(28)` [app/cpy/CVTRA02Y.cpy:9-10].

**Anchored byte-level finding:** in **every** seed row byte 22 — i.e. the
last byte of `DIS-INT-RATE`, **not** the filler — is `{`, and the first filler
byte (23) is `0` [app/data/ASCII/discgrp.txt:1-51]. Verified: the 6-char slice
at cols 17-22 of all 51 rows is one of `00000{` (30 rows), `00150{` (15 rows),
`00250{` (6 rows); cols 23-50 are `0` in all 51 rows
[app/data/ASCII/discgrp.txt:1-51]. Because `DISCGRP.jcl` REPROs this file
verbatim into the KSDS [app/jcl/DISCGRP.jcl:54-61], the `DIS-INT-RATE` bytes
loaded contain a non-digit, so the "annual percentage e.g. 15.00"
interpretation is **unproven** for the real data path ○ (see the
interest-computation section above).

- Groups present: `A000000000` (rows 1-17) [app/data/ASCII/discgrp.txt:1-17],
  `DEFAULT   ` (rows 18-34) [app/data/ASCII/discgrp.txt:18-34], `ZEROAPR   `
  (rows 35-51) [app/data/ASCII/discgrp.txt:35-51]. The `DEFAULT` literal is the
  same value the program moves in on a missing group [app/cbl/CBACT04C.cbl:437].
- Rate slice `DIS-INT-RATE` (cols 17-22) observed values across all 51 rows:
  `00000{` (30 rows), `00150{` (15 rows), `00250{` (6 rows)
  [app/data/ASCII/discgrp.txt:1-51]. Each trailing `{` is inside the rate
  field per the layout [app/cpy/CVTRA02Y.cpy:9] ●. If the `{` is read as a
  digit (undefined behaviour for a non-digit in an alphanumeric position, not
  covered by the sources) the numeric values are 0.0 / 15.0 / 25.0 — this is
  the interpretation assumed by the "annual percentage" reading above and is
  **unproven** for the real data path ○. `ZEROAPR` rows carry the `00000{`
  slice [app/data/ASCII/discgrp.txt:35-51].
- Type/category coverage: type `01` cats `0001`-`0004`; type `02` cats
  `0001`-`0003`; type `03` cats `0001`-`0003`; type `04` cats `0001`-`0003`;
  type `05` cat `0001`; type `06` cats `0001`-`0002`; type `07` cat `0001`
  [app/data/ASCII/discgrp.txt:1-17].
- Notable: for group `A000000000` the non-zero rates are type `01`
  (15.0 at cat `0001`, 25.0 at cats `0002`-`0004`) and types `04`-`07` at
  15.0; types `02` and `03` are 0.0 [app/data/ASCII/discgrp.txt:1-17]. The
  `DEFAULT` group mirrors that except type `07` cat `0001` is 0.0 instead of
  15.0 [app/data/ASCII/discgrp.txt:17, 34].
- Inferred intent of `ZEROAPR` (zero-rate portfolio, e.g. promotional zero-APR
  cards) — not stated anywhere in the packet ◐.
- The JCL loads data into VSAM from `AWS.M2.CARDDEMO.DISCGRP.PS`
  [app/jcl/DISCGRP.jcl:56-61]; that this ASCII file is the seed content of that
  PS is inferred from name/path correspondence, not stated ◐.

# JCL

## INTCALC.jcl — the production run [app/jcl/INTCALC.jcl:1-44]

- Job `INTCALC` "INTEREST CALCULATOR" [app/jcl/INTCALC.jcl:1]; banner "Process
  transaction balance file and compute interest and fees" [app/jcl/INTCALC.jcl:20].
- `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` [app/jcl/INTCALC.jcl:22]; `STEPLIB` from `AWS.M2.CARDDEMO.LOADLIB` [app/jcl/INTCALC.jcl:23-24].
- DDs: `TCATBALF` = `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` (SHR) [app/jcl/INTCALC.jcl:27-28]; `XREFFILE` = `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` [app/jcl/INTCALC.jcl:29-30]; `XREFFIL1` = `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` [app/jcl/INTCALC.jcl:31-32] (inferred to support the alternate-index path of the CARDXREF KSDS; role not otherwise documented ◐); `ACCTFILE` = `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` [app/jcl/INTCALC.jcl:33-34]; `DISCGRP` = `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` [app/jcl/INTCALC.jcl:35-36].
- Output: `TRANSACT` = `AWS.M2.CARDDEMO.SYSTRAN(+1)`, `DISP=(NEW,CATLG,DELETE)`, `RECFM=F,LRECL=350,BLKSIZE=0` — 350 matches `FD-TRANFILE-REC` (16 + 334) [app/jcl/INTCALC.jcl:37-41; app/cbl/CBACT04C.cbl:89-92].

## DISCGRP.jcl — file build [app/jcl/DISCGRP.jcl:1-65]

- STEP05 `IDCAMS` `DELETE AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS CLUSTER`, `MAXCC = 0` [app/jcl/DISCGRP.jcl:22-27].
- STEP10 `DEFINE CLUSTER NAME(AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS)`: `CYLINDERS(1 5)`, `VOLUMES(AWSHJ1)`, `KEYS(16 0)`, `RECORDSIZE(50 50)`, `SHAREOPTIONS(2 3)`, `ERASE`, `INDEXED`; DATA member `.DATA`, INDEX member `.INDEX` [app/jcl/DISCGRP.jcl:33-49]. `KEYS(16 0)` and `RECORDSIZE(50 50)` match the 16-char key and 50-char record of `DIS-GROUP-RECORD` [app/cpy/CVTRA02Y.cpy:4-10].
- STEP15 `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` with `DISCGRP` DD to PS `AWS.M2.CARDDEMO.DISCGRP.PS` and `DISCVSAM` to the new KSDS [app/jcl/DISCGRP.jcl:54-61].
