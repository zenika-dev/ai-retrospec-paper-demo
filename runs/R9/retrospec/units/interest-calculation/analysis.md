# interest-calculation — analysis

Unit: `interest-calculation` — packet `interest-calculation.p1` (single-packet unit; nothing windowed, no fragments).

**Read coverage:** all six packet files read end to end, no sampling. The critical path `app/cbl/CBACT04C.cbl` (652 lines) was read fully, through the final paragraph `9910-DISPLAY-IO-STATUS` and the version trailer [app/cbl/CBACT04C.cbl:635-652]. No `▲ windowed read`, no `▲ partial read`. Seed-data slicing and zoned-overpunch decoding were done byte-exactly with a fixed-width parser, not by eye.

---

## CBACT04C — batch monthly interest calculator

**Role:** ● Batch COBOL program `CBACT04C` — "interest calculator program" per its header comment [app/cbl/CBACT04C.cbl:2-5], PROGRAM-ID at [app/cbl/CBACT04C.cbl:23]. It scans a per-(account, transaction-type, category) balance file (`TCATBALF`), looks up the interest rate for each row in the disclosure-group VSAM file, accrues monthly interest per row, writes one interest transaction per rate-bearing row to a new `SYSTRAN` generation, and on account change folds the accumulated interest into the account master balance. It has no CICS, no DB2, no queues; it is a pure z/OS batch VSAM program. ● entry: `PROCEDURE DIVISION USING EXTERNAL-PARMS` [app/cbl/CBACT04C.cbl:180]; triggered by JCL `INTCALC` `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` [app/jcl/INTCALC.jcl:22].

### Files in use

| Connector | DD / dataset | Org / access | Key | Open mode | Anchor |
|---|---|---|---|---|---|
| `TCATBAL-FILE` | `TCATBALF` → `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | INDEXED / SEQUENTIAL | `FD-TRAN-CAT-KEY` | INPUT | [app/cbl/CBACT04C.cbl:28-32], [app/jcl/INTCALC.jcl:27-28] |
| `XREF-FILE` | `XREFFILE` → `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | INDEXED / RANDOM | primary `FD-XREF-CARD-NUM`, alternate `FD-XREF-ACCT-ID` | INPUT | [app/cbl/CBACT04C.cbl:34-39], [app/jcl/INTCALC.jcl:29-30] |
| `ACCOUNT-FILE` | `ACCTFILE` → `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | INDEXED / RANDOM | `FD-ACCT-ID` | I-O (rewritten) | [app/cbl/CBACT04C.cbl:41-45], [app/jcl/INTCALC.jcl:33-34] |
| `DISCGRP-FILE` | `DISCGRP` → `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` | INDEXED / RANDOM | `FD-DISCGRP-KEY` | INPUT | [app/cbl/CBACT04C.cbl:47-51], [app/jcl/INTCALC.jcl:35-36] |
| `TRANSACT-FILE` | `TRANSACT` → `AWS.M2.CARDDEMO.SYSTRAN(+1)` (GDG, NEW) | SEQUENTIAL / SEQUENTIAL | none | OUTPUT | [app/cbl/CBACT04C.cbl:53-56], [app/jcl/INTCALC.jcl:37-41] |

● All rows of this table are read directly from the cited lines. The `XREFFIL1` DD in the JCL supplies the alternate-index path `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` [app/jcl/INTCALC.jcl:31-32]; the program reads `XREF-FILE` by the alternate key `FD-XREF-ACCT-ID` via `KEY IS` [app/cbl/CBACT04C.cbl:38] [app/cbl/CBACT04C.cbl:393-398] — ◐ the path DD is what lets the z/OS VSAM access method resolve account-id keyed reads against the base cluster.

`TRANSACT` is allocated `DISP=(NEW,CATLG,DELETE)`, `RECFM=F`, `LRECL=350`, `BLKSIZE=0`, `SPACE=(CYL,(1,1),RLSE)` as generation `(+1)` of `AWS.M2.CARDDEMO.SYSTRAN` ● [app/jcl/INTCALC.jcl:37-41]. `LRECL=350` matches `FD-TRANFILE-REC` = `FD-TRANS-ID` X(16) + `FD-ACCT-DATA` X(334) = 350 bytes ● [app/cbl/CBACT04C.cbl:89-92].

### Main algorithm (numbered, with actual formulas)

1. **Parameter.** The program receives `EXTERNAL-PARMS`: `PARM-LENGTH` PIC S9(04) COMP and `PARM-DATE` PIC X(10) ● [app/cbl/CBACT04C.cbl:175-178]. The run passes `PARM='2022071800'` (exactly 10 characters) ● [app/jcl/INTCALC.jcl:22]. ◐ `PARM-DATE` looks like `YYYYMMDD` + `00`; the sources nowhere define its semantics beyond its use as the interest-transaction-ID prefix (step 9).
2. **Opens.** `0000`-`0400` open the five files in the order TCATBALF, XREFFILE, DISCGRP (INPUT), ACCTFILE (I-O), TRANSACT (OUTPUT); each failure displays a message, calls `9910-DISPLAY-IO-STATUS`, then `9999-ABEND-PROGRAM` ● [app/cbl/CBACT04C.cbl:182-186] [app/cbl/CBACT04C.cbl:234-323].
3. **Main loop.** `PERFORM UNTIL END-OF-FILE = 'Y'` ● [app/cbl/CBACT04C.cbl:188-222]. Each iteration: read the next `TCATBALF` record (`READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD`) ● [app/cbl/CBACT04C.cbl:325-348]. File status `10` maps to `APPL-EOF` (16) and sets `END-OF-FILE` to `'Y'` ● [app/cbl/CBACT04C.cbl:330-331] [app/cbl/CBACT04C.cbl:339-340]; any other non-`00` status abends ● [app/cbl/CBACT04C.cbl:342-345].
4. **Per record.** `WS-RECORD-COUNT` is incremented ● [app/cbl/CBACT04C.cbl:192] and the whole balance record is echoed to SYSOUT (`DISPLAY TRAN-CAT-BAL-RECORD`) ● [app/cbl/CBACT04C.cbl:193]. ▲ anomaly-candidate: every category-balance record (account ids and balances) is written to the job log [app/cbl/CBACT04C.cbl:193]. ▲ anomaly-candidate: `WS-RECORD-COUNT` is incremented but never read anywhere in the program (dead counter) [app/cbl/CBACT04C.cbl:192].
5. **Control break on account.** `IF TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM` ● [app/cbl/CBACT04C.cbl:194]. Because `TCATBALF` is read sequentially through an INDEXED file whose primary key is `FD-TRAN-CAT-KEY` = (acct-id 9(11), type X(02), cat 9(04)) ● [app/cbl/CBACT04C.cbl:28-32] [app/cbl/CBACT04C.cbl:63-66], records arrive in ascending (acct, type, cat) order, so each account's rows are contiguous and the single-pass group-by is sound ● (grouping follows from the key order; the read mode is `ACCESS MODE IS SEQUENTIAL` [app/cbl/CBACT04C.cbl:30]). On a new account:
   - if not the first account, `PERFORM 1050-UPDATE-ACCOUNT` posts the **previous** account's accumulated interest (see step 8) ● [app/cbl/CBACT04C.cbl:195-196]; on the very first account `WS-FIRST-TIME` is flipped `'Y'`→`'N'` so no phantom flush occurs ● [app/cbl/CBACT04C.cbl:170] [app/cbl/CBACT04C.cbl:195-199];
   - reset `MOVE 0 TO WS-TOTAL-INT` ● [app/cbl/CBACT04C.cbl:200]; remember `WS-LAST-ACCT-NUM` ● [app/cbl/CBACT04C.cbl:201];
   - `1100-GET-ACCT-DATA`: `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` keyed by `FD-ACCT-ID` (loaded from `TRANCAT-ACCT-ID`) ● [app/cbl/CBACT04C.cbl:202-203] [app/cbl/CBACT04C.cbl:372-391]. `INVALID KEY` displays `ACCOUNT NOT FOUND:` and the status-≠00 path abends — a single balance row for an unknown account kills the batch ● [app/cbl/CBACT04C.cbl:373-390];
   - `1110-GET-XREF-DATA`: `READ XREF-FILE INTO CARD-XREF-RECORD KEY IS FD-XREF-ACCT-ID` (the alternate key) ● [app/cbl/CBACT04C.cbl:204-205] [app/cbl/CBACT04C.cbl:393-413]. Same fatal treatment on miss ● [app/cbl/CBACT04C.cbl:396-412].
6. **Rate lookup key.** `MOVE ACCT-GROUP-ID TO FD-DIS-ACCT-GROUP-ID`, `MOVE TRANCAT-CD TO FD-DIS-TRAN-CAT-CD`, `MOVE TRANCAT-TYPE-CD TO FD-DIS-TRAN-TYPE-CD`, then `1200-GET-INTEREST-RATE` ● [app/cbl/CBACT04C.cbl:210-213]. `ACCT-GROUP-ID` is a field of `ACCOUNT-RECORD` (copybook `CVACT01Y`, outside this packet — layout ○, see data-dictionary cross-unit section); the key is rebuilt for **every** record, so no stale-key carry-over ● [app/cbl/CBACT04C.cbl:210-212].
7. **`1200-GET-INTEREST-RATE` (disclosure-group lookup).** `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` by the full 16-byte key (group X(10), type X(02), cat 9(04)) ● [app/cbl/CBACT04C.cbl:415-420] [app/cbl/CBACT04C.cbl:78-81]. Statuses `00` and `23` are both accepted ● [app/cbl/CBACT04C.cbl:422]. On `23` (record missing) the program displays `DISCLOSURE GROUP RECORD MISSING` / `TRY WITH DEFAULT GROUP CODE` ● [app/cbl/CBACT04C.cbl:417-419], overwrites the group-id key component with the literal `'DEFAULT'` and re-reads the same (type, cat) under the `DEFAULT` group via `1200-A-GET-DEFAULT-INT-RATE` ● [app/cbl/CBACT04C.cbl:436-439] [app/cbl/CBACT04C.cbl:443-460]. A `'DEFAULT'` group id of 7 characters is right-padded to the X(10) field by the MOVE rules, matching the seed rows `DEFAULT   ` ◐ [app/cbl/CBACT04C.cbl:437], [app/data/ASCII/discgrp.txt:18-34]. If the `DEFAULT` group also misses, the second read returns non-`00`, and the program abends with `ERROR READING DEFAULT DISCLOSURE GROUP` ● [app/cbl/CBACT04C.cbl:444-459]. So: unknown (group, type, cat) is recoverable only if the `DEFAULT` group covers that (type, cat); otherwise the run dies ● [app/cbl/CBACT04C.cbl:443-459].
8. **Interest accrual (rate ≠ 0).** `IF DIS-INT-RATE NOT = 0` gates both `1300-COMPUTE-INTEREST` and `1400-COMPUTE-FEES` ● [app/cbl/CBACT04C.cbl:214-217]. `1300-COMPUTE-INTEREST`:
   - `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200` ● [app/cbl/CBACT04C.cbl:464-465] — i.e. **monthly interest = category balance × annual rate% / 1200**. `TRAN-CAT-BAL` is `PIC S9(09)V99` (dollars.cents) ● [app/cpy/CVTRA01Y.cpy:9] and `DIS-INT-RATE` is `PIC S9(04)V99` (percent, e.g. 15.00) ● [app/cpy/CVTRA02Y.cpy:9].
   - `ADD WS-MONTHLY-INT TO WS-TOTAL-INT` — per-account accumulation across all its category rows ● [app/cbl/CBACT04C.cbl:467].
   - ▲ anomaly-candidate: the `COMPUTE` has **no `ROUNDED` clause**, so fractional cents are truncated toward zero when stored into `WS-MONTHLY-INT` `PIC S9(09)V99` — a systematic downward bias of up to one cent per accrual [app/cbl/CBACT04C.cbl:464-465] (clause absence ●, magnitude/effect ◐).
   - `1400-COMPUTE-FEES` is `PERFORM`ed on every rate-bearing row ● [app/cbl/CBACT04C.cbl:216], but its body is only the comment `* To be implemented` and `EXIT` — ▲ anomaly-candidate: stub procedure promised by name and performed, but empty (class D3) [app/cbl/CBACT04C.cbl:518-520].
9. **`1300-B-WRITE-TX` (one interest transaction per category row)** ● [app/cbl/CBACT04C.cbl:473-515]:
   - `ADD 1 TO WS-TRANID-SUFFIX` (`PIC 9(06)`) ● [app/cbl/CBACT04C.cbl:173] [app/cbl/CBACT04C.cbl:474];
   - `STRING PARM-DATE, WS-TRANID-SUFFIX DELIMITED BY SIZE INTO TRAN-ID` → transaction id = the 10-char run parameter ++ 6-digit zero-padded counter, e.g. `2022071800000001`; 10+6 = 16 = `FD-TRANS-ID PIC X(16)` ● [app/cbl/CBACT04C.cbl:476-480] [app/cbl/CBACT04C.cbl:91]. ▲ anomaly-candidate: uniqueness is run-local only — two runs with the same `PARM` produce colliding transaction ids, and the 6-digit counter wraps silently past 999999 (no `ON SIZE ERROR` on the `ADD`) (classes D2/D4) [app/cbl/CBACT04C.cbl:474-480] (◐ consequence);
   - `TRAN-TYPE-CD = '01'`, `TRAN-CAT-CD = '05'`, `TRAN-SOURCE = 'System'` — fixed constants, independent of the source category ● [app/cbl/CBACT04C.cbl:482-484];
   - `TRAN-DESC = 'Int. for a/c ' ++ ACCT-ID` ● [app/cbl/CBACT04C.cbl:485-489];
   - `TRAN-AMT = WS-MONTHLY-INT`; merchant id 0 and merchant name/city/zip spaces; `TRAN-CARD-NUM = XREF-CARD-NUM` ● [app/cbl/CBACT04C.cbl:490-495];
   - both `TRAN-ORIG-TS` and `TRAN-PROC-TS` are set to the **same generated** timestamp — ▲ anomaly-candidate: the "original" timestamp is synthesized at posting time from the wall clock, not carried from any origination event [app/cbl/CBACT04C.cbl:496-498];
   - `WRITE FD-TRANFILE-REC FROM TRAN-RECORD`; any non-`00` status abends ● [app/cbl/CBACT04C.cbl:500-514].
   - Note: the generated rows use category `'05'` under type `'01'`, a combination for which **no rate row exists** in the disclosure-group seed (type 01 covers cats 0001-0004 only) ● [app/cbl/CBACT04C.cbl:482-483], [app/data/ASCII/discgrp.txt:1-4]. ◐ If generated interest transactions ever flow back into `TCATBALF` category balances, the rate lookup for (group, 01, 0005) would miss and — absent a `DEFAULT` row for it, which the seed also lacks — the run would abend per step 7.
10. **`1050-UPDATE-ACCOUNT` (posting on account switch).** Comment: `Update the balances in account record to reflect posted trans.` ● [app/cbl/CBACT04C.cbl:350-351]. Body: `ADD WS-TOTAL-INT TO ACCT-CURR-BAL`, `MOVE 0 TO ACCT-CURR-CYC-CREDIT`, `MOVE 0 TO ACCT-CURR-CYC-DEBIT`, then `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD` ● [app/cbl/CBACT04C.cbl:352-356]. `REWRITE` without `KEY` applies to the record of the last `READ` on `ACCOUNT-FILE` — at the moment this runs, that is still the **previous** account's record, which is the correct target ● [app/cbl/CBACT04C.cbl:195-196] [app/cbl/CBACT04C.cbl:356] (sequencing ●; the write-after-read pairing is standard COBOL `REWRITE` semantics ◐). ▲ anomaly-candidate: long read-to-rewrite window — the account record is read when its group starts and rewritten only when the *next* account appears; under `DISP=SHR` a concurrent updater's changes to that record between the `READ` and the `REWRITE` are silently overwritten (non-atomic update, class D2-adjacent) [app/cbl/CBACT04C.cbl:202-203] [app/cbl/CBACT04C.cbl:350-356], [app/jcl/INTCALC.jcl:33-34] (◐ consequence).
11. **EOF / close.** When the `TCATBALF` read returns status `10`, `END-OF-FILE` becomes `'Y'`; processing of that final (non-)record is skipped by the nested `IF END-OF-FILE = 'N'` ● [app/cbl/CBACT04C.cbl:191] [app/cbl/CBACT04C.cbl:330-340]; the loop then exits and the five files are closed in order `9000`-`9400`, each close failure abending ● [app/cbl/CBACT04C.cbl:224-228] [app/cbl/CBACT04C.cbl:522-611]. `DISPLAY 'END OF EXECUTION OF PROGRAM CBACT04C'`, then `GOBACK` ● [app/cbl/CBACT04C.cbl:230-232].
    ▲ anomaly-candidate (highest-impact in this unit): **the EOF flush of the final account never executes.** The `ELSE` branch that would `PERFORM 1050-UPDATE-ACCOUNT` at end of input [app/cbl/CBACT04C.cbl:219-221] is unreachable: inline `PERFORM UNTIL` tests `END-OF-FILE = 'Y'` *before* each iteration, so the loop body is never entered with `END-OF-FILE` already `'Y'`, and inside the body the `IF END-OF-FILE = 'N'` at [app/cbl/CBACT04C.cbl:189] is therefore always true. The last account's `WS-TOTAL-INT` is never added to `ACCT-CURR-BAL` and its cycle debit/credit are never zeroed — class D6 loop-tail (control break without EOF flush) combined with D1 (dead path) [app/cbl/CBACT04C.cbl:188-222] (branch structure ●; unreachability follows from COBOL `PERFORM UNTIL` pre-test semantics ◐).

### Worked numeric example

Inputs (all values verbatim-anchored): a `TCATBALF` row with `TRANCAT-ACCT-ID` = 00000000001, `TRANCAT-TYPE-CD` = `01`, `TRANCAT-CD` = `0001`, `TRAN-CAT-BAL` = 1000.00 ● — layout [app/cpy/CVTRA01Y.cpy:4-10]; account whose `ACCT-GROUP-ID` = `A000000000`, whose disclosure row rates type 01 / cat 0001 at 15.00 ● [app/data/ASCII/discgrp.txt:1]; run parameter `2022071800` ● [app/jcl/INTCALC.jcl:22].

- `WS-MONTHLY-INT = (1000.00 × 15.00) / 1200 = 15000.00 / 1200 = 12.50` ● formula [app/cbl/CBACT04C.cbl:464-465] (arithmetic ●).
- `WS-TOTAL-INT` = 0.00 + 12.50 = 12.50 ● [app/cbl/CBACT04C.cbl:200] [app/cbl/CBACT04C.cbl:467].
- Transaction written: `TRAN-ID` = `2022071800` ++ `000001` = `2022071800000001`; `TRAN-TYPE-CD` `01`; `TRAN-CAT-CD` `05`; `TRAN-SOURCE` `System`; `TRAN-DESC` `Int. for a/c <ACCT-ID>`; `TRAN-AMT` 12.50; merchant fields zero/spaces; `TRAN-CARD-NUM` from the xref; both timestamps = run time ● [app/cbl/CBACT04C.cbl:474-498].
- Second row of the same account: (type `01`, cat `0002`, balance 500.00), rate 25.00 ● [app/data/ASCII/discgrp.txt:2] → `(500.00 × 25.00) / 1200 = 10.4166…` → stored `10.41` (no `ROUNDED`, truncated to the V99 target) ◐ [app/cbl/CBACT04C.cbl:464-465]; `WS-TOTAL-INT` = 22.91 ● [app/cbl/CBACT04C.cbl:467].
- When the next account id appears: `ACCT-CURR-BAL += 22.91`, `ACCT-CURR-CYC-CREDIT = 0`, `ACCT-CURR-CYC-DEBIT = 0`, account record rewritten ● [app/cbl/CBACT04C.cbl:196] [app/cbl/CBACT04C.cbl:352-356].
- A `ZEROAPR` account: every rate row is 0.00 ● [app/data/ASCII/discgrp.txt:35-51] → `DIS-INT-RATE = 0` → no interest transaction and no (stub) fee call ● [app/cbl/CBACT04C.cbl:214-217].

### Timestamp generation (`Z-GET-DB2-FORMAT-TIMESTAMP`)

`MOVE FUNCTION CURRENT-DATE TO COBOL-TS` ● [app/cbl/CBACT04C.cbl:614]. `CURRENT-DATE` yields a 16-character `YYYYMMDDhhmmssnn` value; `COBOL-TS` is a 21-byte group (`COB-YYYY` X(04), `COB-MM`, `COB-DD`, `COB-HH`, `COB-MIN`, `COB-SS`, `COB-MIL` X(02) each, `COB-REST` X(05)) ● [app/cbl/CBACT04C.cbl:141-149] — ◐ the 16 characters fill `COB-YYYY`..`COB-MIL` (hundredths of second in `COB-MIL`), padding the rest with spaces. `DB2-FORMAT-TS` X(26) is then assembled as `YYYY-MM-DD-HH.MM.SS.nn0000`: date/time digits from `COB-TS`, separators `-` into `DB2-STREEP-1/2/3` and `.` into `DB2-DOT-1/2/3`, and `'0000'` into `DB2-REST` ● [app/cbl/CBACT04C.cbl:150-165] [app/cbl/CBACT04C.cbl:613-626]. Example: a 2026-09-19 14:30:05.12 run produces `2026-09-19-14.30.05.120000` ◐. Note the header comment `T I M E S T A M P   D B 2  X(26)     EEEE-MM-DD-UU.MM.SS.HH0000` ● [app/cbl/CBACT04C.cbl:140] — its `UU`/`HH` position labels disagree with the field names (`DB2-HH` holds hours, `DB2-MIL` hundredths); preserved verbatim, actual behavior follows the code ● [app/cbl/CBACT04C.cbl:613-624].

### Error and edge handling

- **Every** file operation (open/read/write/rewrite/close) checks a 2-byte `FILE STATUS`; on failure the program `DISPLAY`s a message, calls `9910-DISPLAY-IO-STATUS`, and abends ● [app/cbl/CBACT04C.cbl:234-348] [app/cbl/CBACT04C.cbl:350-370] [app/cbl/CBACT04C.cbl:372-515] [app/cbl/CBACT04C.cbl:522-611].
- Each open/close paragraph presets `APPL-RESULT` to 8 (neither `APPL-AOK` 0 nor `APPL-EOF` 16) before the operation, so a `CONTINUE` is only reached when the status check explicitly sets 0 ● [app/cbl/CBACT04C.cbl:133-135] [app/cbl/CBACT04C.cbl:235] [app/cbl/CBACT04C.cbl:523].
- `9999-ABEND-PROGRAM` displays `ABENDING PROGRAM`, sets `ABCODE` to 999 and calls `CEE3ABD` (Language Environment abend service) ● [app/cbl/CBACT04C.cbl:628-632]. ▲ anomaly-candidate: all abend paths exit without `CLOSE`; file integrity relies on step termination (class D9 — checked, benign-by-platform here) [app/cbl/CBACT04C.cbl:628-632].
- `9910-DISPLAY-IO-STATUS` renders a 4-digit form: if `IO-STATUS` is non-numeric or `IO-STAT1 = '9'`, it puts `IO-STAT1` in byte 1 and interprets `IO-STAT2` through `TWO-BYTES-BINARY` (move 0, overlay the low byte, read back as binary) into `IO-STATUS-0403`; otherwise it shows `'0000'` overlaid at position 3:2 with the raw status ● [app/cbl/CBACT04C.cbl:122-131] [app/cbl/CBACT04C.cbl:635-648].
- EOF is tolerated **only** on the `TCATBALF` sequential read (status 10 → `APPL-EOF`) ● [app/cbl/CBACT04C.cbl:327-347].
- `ACCOUNT-FILE` and `XREF-FILE` `INVALID KEY` (23) is fatal after a `DISPLAY` — one orphan balance row aborts the entire run ● [app/cbl/CBACT04C.cbl:373-390] [app/cbl/CBACT04C.cbl:396-412].
- `DISCGRP-FILE` `INVALID KEY` (23) is the only tolerated miss, via the `DEFAULT` group retry; a `DEFAULT` miss is fatal ● [app/cbl/CBACT04C.cbl:422-439] [app/cbl/CBACT04C.cbl:443-459].
- Rate = 0 skips both interest and fees silently — by design for zero-APR groups ● [app/cbl/CBACT04C.cbl:214-217], [app/data/ASCII/discgrp.txt:35-51].
- ▲ anomaly-candidate: `0200-DISCGRP-OPEN`'s failure message says `ERROR OPENING DALY REJECTS FILE` although it opens the disclosure-group file — a copy-paste diagnostic from another program's file (contradictory/ misleading logic, D8-adjacent) [app/cbl/CBACT04C.cbl:281].
- ▲ anomaly-candidate: field name `FD-ACCT-DATA` is declared twice with different lengths and meanings — `X(289)` in `FD-ACCTFILE-REC` [app/cbl/CBACT04C.cbl:87] and `X(334)` in `FD-TRANFILE-REC` [app/cbl/CBACT04C.cbl:92] (legal only via qualification; a reuse hazard) [app/cbl/CBACT04C.cbl:84-92].
- ▲ anomaly-candidate: `PARM-DATE` is consumed unvalidated as a transaction-id prefix (trusted batch parameter; no length/format check in code) (S3-adjacent) [app/cbl/CBACT04C.cbl:176-178] [app/cbl/CBACT04C.cbl:476-480], [app/jcl/INTCALC.jcl:22] (◐ risk).

### External calls

- `CALL 'CEE3ABD' USING ABCODE, TIMING` — LE abend, code 999 ● [app/cbl/CBACT04C.cbl:632].
- `DISPLAY` to `SYSOUT` (DD present in the JCL) ● [app/cbl/CBACT04C.cbl:181] [app/cbl/CBACT04C.cbl:193] [app/cbl/CBACT04C.cbl:230] [app/cbl/CBACT04C.cbl:245] [app/cbl/CBACT04C.cbl:263] [app/cbl/CBACT04C.cbl:281] [app/cbl/CBACT04C.cbl:300] [app/cbl/CBACT04C.cbl:318] [app/cbl/CBACT04C.cbl:342] [app/cbl/CBACT04C.cbl:365] [app/cbl/CBACT04C.cbl:375] [app/cbl/CBACT04C.cbl:386] [app/cbl/CBACT04C.cbl:397] [app/cbl/CBACT04C.cbl:408] [app/cbl/CBACT04C.cbl:418-419] [app/cbl/CBACT04C.cbl:431] [app/cbl/CBACT04C.cbl:455] [app/cbl/CBACT04C.cbl:510] [app/cbl/CBACT04C.cbl:533] [app/cbl/CBACT04C.cbl:552] [app/cbl/CBACT04C.cbl:570] [app/cbl/CBACT04C.cbl:588] [app/cbl/CBACT04C.cbl:606] [app/cbl/CBACT04C.cbl:629] [app/cbl/CBACT04C.cbl:642] [app/cbl/CBACT04C.cbl:646], [app/jcl/INTCALC.jcl:25-26].
- No CICS, DB2, MQ or other program calls; no `CALL` other than `CEE3ABD` ● [app/cbl/CBACT04C.cbl:628-632].

### Anomaly-class inspection notes (for the interpret phase)

Checked while reading, no candidate found: **D5 dates** — 4-digit years via `FUNCTION CURRENT-DATE`; no 2-digit-year arithmetic or century windows in this unit ● [app/cbl/CBACT04C.cbl:613-624]; **S1 secrets** — no credentials anywhere in the program, copybooks, JCL or seed data ● [app/cbl/CBACT04C.cbl:1-652], [app/cpy/CVTRA01Y.cpy:1-13], [app/cpy/CVTRA02Y.cpy:1-13], [app/jcl/INTCALC.jcl:1-44], [app/jcl/DISCGRP.jcl:1-65], [app/data/ASCII/discgrp.txt:1-51]; **S2 authorization** — no auth surface in this unit's sources: the whole procedure division is file operations and `DISPLAY`s, with no screens, transactions or role checks ● [app/cbl/CBACT04C.cbl:180-652]; **D9** — normal path closes all five files ● [app/cbl/CBACT04C.cbl:224-228].

---

## CVTRA01Y — transaction category balance record (owned by this unit)

`TRAN-CAT-BAL-RECORD`, RECLN = 50 ● [app/cpy/CVTRA01Y.cpy:2-10]: `TRAN-CAT-KEY` (`TRANCAT-ACCT-ID` 9(11), `TRANCAT-TYPE-CD` X(02), `TRANCAT-CD` 9(04)) + `TRAN-CAT-BAL` S9(09)V99 + `FILLER` X(22) ●. Full field table in `data-dictionary.md`. This is the layout `READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD` fills ● [app/cbl/CBACT04C.cbl:97] [app/cbl/CBACT04C.cbl:326]. Its mirror FD `FD-TRAN-CAT-BAL-RECORD` stores the same 50 bytes with data as opaque `FD-FD-TRAN-CAT-DATA` X(33) ● [app/cbl/CBACT04C.cbl:61-67].

## CVTRA02Y — disclosure group record (owned by this unit)

`DIS-GROUP-RECORD`, RECLN = 50 ● [app/cpy/CVTRA02Y.cpy:2-10]: `DIS-GROUP-KEY` (`DIS-ACCT-GROUP-ID` X(10), `DIS-TRAN-TYPE-CD` X(02), `DIS-TRAN-CAT-CD` 9(04)) + `DIS-INT-RATE` S9(04)V99 + `FILLER` X(28) ●. This is the layout `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` fills ● [app/cbl/CBACT04C.cbl:107] [app/cbl/CBACT04C.cbl:416] [app/cbl/CBACT04C.cbl:444]. Full field table in `data-dictionary.md`.

## app/data/ASCII/discgrp.txt — disclosure-group seed data

51 fixed-width rows, each exactly 50 bytes, matching `DIS-GROUP-RECORD` byte-for-byte (10 + 2 + 4 + 6 + 28) ● [app/data/ASCII/discgrp.txt:1-51], [app/cpy/CVTRA02Y.cpy:4-10]. The rate field is zoned decimal `S9(04)V99` with overpunch sign — every rate in the file ends in `{` (positive zero overpunch): `00150{` = +15.00 (15 rows), `00250{` = +25.00 (6 rows), `00000{` = +0.00 (30 rows) ● [app/data/ASCII/discgrp.txt:1-51]. Three group-id families, each covering the same 17 (type, cat) combinations — (01: 0001-0004), (02: 0001-0003), (03: 0001-0003), (04: 0001-0003), (05: 0001), (06: 0001-0002), (07: 0001) ● [app/data/ASCII/discgrp.txt:1-51]:

| Group id | Rows | Rate matrix (annual %) | Anchor |
|---|---|---|---|
| `A000000000` | 17 | 01/0001 = 15.00; 01/0002-0004 = 25.00; 02/* = 0.00; 03/* = 0.00; 04/* = 15.00; 05/0001 = 15.00; 06/* = 15.00; 07/0001 = 15.00 | [app/data/ASCII/discgrp.txt:1-17] |
| `DEFAULT   ` | 17 | identical to `A000000000` **except** 07/0001 = 0.00 | [app/data/ASCII/discgrp.txt:18-34] |
| `ZEROAPR   ` | 17 | all combinations = 0.00 | [app/data/ASCII/discgrp.txt:35-51] |

○ The corpus also carries `app/data/EBCDIC/AWS.M2.CARDDEMO.DISCGRP.PS` (the PS dataset that `DISCGRP.jcl` STEP15 loads — see below); it is outside this packet and was not read; presumed to be the EBCDIC image of this ASCII seed, unverified here.

## app/jcl/DISCGRP.jcl — disclosure-group file provisioning

Job `DISCGRP` (`DEFINE DISCLOSURE GROUP FILE`) ● [app/jcl/DISCGRP.jcl:1]:

1. `STEP05` (IDCAMS) deletes cluster `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` if present, then `SET MAXCC = 0` so the delete-no-op does not fail the job ● [app/jcl/DISCGRP.jcl:22-27].
2. `STEP10` (IDCAMS) defines the KSDS: `CYLINDERS(1 5)`, `VOLUMES(AWSHJ1)`, `KEYS(16 0)`, `RECORDSIZE(50 50)`, `SHAREOPTIONS(2 3)`, `ERASE`, `INDEXED`, with explicit `DATA`/`INDEX` components ● [app/jcl/DISCGRP.jcl:33-49]. `KEYS(16 0)` matches `FD-DISCGRP-KEY` = 10+2+4 = 16 bytes at offset 0 ● [app/cbl/CBACT04C.cbl:78-81]; `RECORDSIZE(50 50)` matches `CVTRA02Y`'s `RECLN = 50` ● [app/cpy/CVTRA02Y.cpy:2].
3. `STEP15` (IDCAMS) `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` copies the flat file `AWS.M2.CARDDEMO.DISCGRP.PS` (DD `DISCGRP`, `DISP=SHR`) into the VSAM cluster (DD `DISCVSAM`, `DISP=OLD`) ● [app/jcl/DISCGRP.jcl:54-61].

## app/jcl/INTCALC.jcl — interest run contract

Job `INTCALC` (`INTEREST CALCULATOR`); comment: `Process transaction balance file and compute interest and fees.` ● [app/jcl/INTCALC.jcl:1-2] [app/jcl/INTCALC.jcl:20]. Single step `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` ● [app/jcl/INTCALC.jcl:22]; `STEPLIB` = `AWS.M2.CARDDEMO.LOADLIB` ● [app/jcl/INTCALC.jcl:23-24]; input DDs `TCATBALF`, `XREFFILE`, `XREFFIL1`, `ACCTFILE`, `DISCGRP` all `DISP=SHR` ● [app/jcl/INTCALC.jcl:27-36]; output `TRANSACT` = `AWS.M2.CARDDEMO.SYSTRAN(+1)`, `DISP=(NEW,CATLG,DELETE)`, `RECFM=F`, `LRECL=350`, `BLKSIZE=0`, `SPACE=(CYL,(1,1),RLSE)` ● [app/jcl/INTCALC.jcl:37-41]. ▲ anomaly-candidate: `ACCTFILE` is allocated `DISP=SHR` while `CBACT04C` opens it I-O and `REWRITE`s records — a concurrently open region (e.g. the online CICS system) could interleave updates with the batch's long read-to-rewrite windows (see step 10) [app/jcl/INTCALC.jcl:33-34], [app/cbl/CBACT04C.cbl:291] [app/cbl/CBACT04C.cbl:356] (◐ operational risk).
