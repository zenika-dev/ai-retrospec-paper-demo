# transaction-type-reference.j1 - unit: transaction-type-reference

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 | 21 | 1 | 20 | 0 | F01 |
| D5 | 11 | 0 | 11 | 0 | none confirmed (all candidates display-only 2-digit-year placeholders) |
| D7 | 25 | 7 | 18 | 1 (scanner-missed) | F02, F03, F04 |
| D9 | 1 | 0 | 1 | 0 | none confirmed |
| D1 | 0 | 5 | 0 | 5 | F05, F06, F07, F08, F09 |
| D6 | 0 | 0 | 0 | 0 | none found in this packet |
| D8 | 0 | 5 | 0 | 5 | F10, F11, F12, F13, F14 |
| S2 | 0 | 1 | 0 | 1 | F15 |

Stack instantiation used (cobol/jcl/sql per `retrospec/ledger/anomaly-candidates.json` stack_profile): D4 = OCCURS/PIC sizes bounding arrays and page counters; D5 = 2-digit years / century windows; D6 = control-break flush at EOF in the cursor page loops and the batch read loop; D7 = WHEN OTHER arms and ignored file/SQL status; D8 = duplicate/shadowed WHEN branches, set-but-never-read flags, non-halting error paragraphs; D9 = cursors/files opened on paths that exit without close; S2 = maintenance actions (delete/update/insert of reference data) with no in-code role check.

## Findings

### F01 - D4 - severity: medium - ◐
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:403` (increment at `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:770`, decrement at `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:784`)
- what: `WS-CA-SCREEN-NUM`, the page counter, is declared `PIC 9(1)`; the `ADD +1` on page down and `SUBTRACT 1` on page up carry no `ON SIZE ERROR`.
- why: after page 9 the counter truncates to 0 (`PAGENOO` shows 0 and the re-arm at `COTRTLIC.cbl:1646-1647` then treats it as first page). Codes are 2-digit numeric, so a fully populated table (up to 99 types, ~15 pages) exceeds the 9-page counter; reachable only above 63 rows - hence ◐.

### F02 - D7 - severity: medium - ●
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1777` (EVALUATE at `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1761-1790`)
- what: the backward paging loop (`8100-READ-BACKWARDS`) has `WHEN SQLCODE = ZERO` and `WHEN OTHER` only - no `SQLCODE = +100` branch, so normal end-of-data on page up is processed by the error arm.
- why: +100 (no rows left behind the start key, e.g. after a concurrent delete under a filter) sets `WS-DB2-ERROR`, formats a DB2 error, and leaves `WS-CA-FIRST-TR-CODE` stale, instead of ending gracefully as the forward loop does at `COTRTLIC.cbl:1694-1705`. The user sees a partial previous page in an error state.

### F03 - D7 - severity: medium - ●
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1706-1718` (same pattern at `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1681-1691`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1952-1963`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1980-1991`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:2007-2018`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:2036-2047`)
- what: `WS-DB2-ERROR` is SET in the fetch/open/close error arms of COTRTLIC but is only ever tested at `COTRTLIC.cbl:687` (after the priming query) and `COTRTLIC.cbl:1612` (after the forward OPEN); the lookahead arm at 1681-1691 is inconsistent and never sets it at all.
- why: no caller between `PERFORM 8000-READ-FORWARD` / `8100-READ-BACKWARDS` and `2000-SEND-MAP` (e.g. `COTRTLIC.cbl:771-775`, `COTRTLIC.cbl:854-868`, `COTRTLIC.cbl:874-877`) checks the flag, so a mid-flow SQL failure produces a partial or blank screen with no user-visible error - the only plain-text error sender, `SEND-LONG-TEXT` (`COTRTLIC.cbl:2085-2095`), is invoked solely on the priming-query path (`COTRTLIC.cbl:688-690`).

### F04 - D7 - severity: medium - ◐
- anchor: `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:84-88` (read loop at `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:91-107`)
- what: a failed `OPEN` is only DISPLAYed (`'OPEN FILE NOT OK'`) and execution continues; the driver's `READ` (`COBTUPDT.cbl:100-107`) checks no file status, only the `AT END` condition.
- why: with the file unopened every READ fails without AT END, so `LASTREC` never becomes 'Y' and the `PERFORM UNTIL` re-treats the stale `WS-INPUT-REC` indefinitely - an endless loop of failing inserts and non-halting abends instead of a clean stop. (Consequence deduced from COBOL sequential-file status semantics, hence ◐.)

### F05 - D1 - severity: low - ●
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:279-301` (plus `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:117-120`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:175-177`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:226-228`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:312`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:380`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:49`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:54`, `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:56-57`)
- what: nine working-storage declarations in COTRTLIC have no procedure-division reference: the 7-key delete IN-list builder `WS-TYPE-CD-DELETE-FILTER`, `WS-ROW-RECORDS-CHANGED` (+88s), `WS-EDIT-SELECT-COUNTER`, `TRAN-TYPE-CD-X`/`-N`, `WS-IN-TYPE-CD-N`, `WS-CA-TYPE-CD-N`, and constants `LIT-ADMINMAPSET`, `LIT-DSNTIAC`, `LIT-TRANTYPE-TABLE`.
- why: dead data - the delete flow (`9300-DELETE-RECORD`, `COTRTLIC.cbl:1896-1940`) deletes by a single key and never uses the IN-list block; the numeric REDEFINES of X(02) fields are never converted.

### F06 - D1 - severity: low - ●
- anchor: `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:46` (plus `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:84-87`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:108-118`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:130-136`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:195-196`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:213-216`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:219-224`)
- what: `WS-UCTRANS`, `WS-RETURN-FLAG` (with 88s incl. `INPUT-PENDING`), `WS-EDIT-DATE-X` (+ both REDEFINES, `WS-EDIT-CURRENCY-9-2(-F)`), `TTUP-UPDATE-RECORD`, 88 `CODING-TO-BE-DONE`, `LIT-ADMINMAPSET`/`LIT-ADMINMAP` and `LIT-LISTTTRANID`/`LIT-LISTTMAPSET`/`LIT-LISTTMAP` are declaration-only in COTRTUPC.
- why: dead data carried over from a template program (the sibling credit-card update screen uses these); no procedure-division reference, grep-verified.

### F07 - D1 - severity: low - ●
- anchor: `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1585` (88 declared at `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:183`)
- what: `WHEN DATA-WAS-CHANGED-BEFORE-UPDATE` in `9600-WRITE-PROCESSING`'s second EVALUATE can never match - nothing in the program ever SETs the 88 (grep: only declaration 183 and use 1585).
- why: unreachable branch; the optimistic-concurrency refresh it implies (set `TTUP-SHOW-DETAILS`) can never run, and the `WHEN OTHER` at `COTRTUPC.cbl:1587` silently absorbs the case as success.

### F08 - D1 - severity: low - ●
- anchor: `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1016-1018`
- what: `WHEN TTUP-CONFIRM-DELETE AND CCARD-AID-PFK12` in `2000-DECIDE-ACTION` is unreachable - the earlier `WHEN CCARD-AID-PFK12` at `COTRTUPC.cbl:988` is state-unguarded and matches every PF12 first.
- why: dead branch whose body (`SET TTUP-CONFIRM-DELETE TO TRUE`) is also a no-op since the guard already requires the state; the live PF12 arm at `COTRTUPC.cbl:1000-1002` instead cancels the delete.

### F09 - D1 - severity: low - ●
- anchor: `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:40-46`
- what: the FD record `WS-INPUT-VARS` (`INPUT-TYPE`, `INPUT-TR-NUMBER`, `INPUT-TR-DESC`) is never referenced - the `READ ... INTO WS-INPUT-REC` at `COBTUPDT.cbl:101` bypasses the buffer and all logic uses `INPUT-REC-*`.
- why: dead FD layout; a record description that silently drifts from the record actually processed if the input file layout changes.

### F10 - D8 - severity: medium - ●
- anchor: `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:230-233` (callers at `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:128`, `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:162`, `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:184`, `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:193`, `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:214`, `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:224`)
- what: `9999-ABEND` performs `DISPLAY`, `MOVE 4 TO RETURN-CODE` and `EXIT` - it never halts, abends or transfers control.
- why: every "abend" (invalid record type, SQL error, +100 no-row) returns into the driver loop and the batch keeps processing the remaining input records after a fatal error; only the final rc=4 signals that anything failed, and WS-RETURN-MSG retains just the last error.

### F11 - D8 - severity: low - ●
- anchor: `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1645-1646`
- what: the -532 (referential-integrity) delete error STRING lists `SQLERRM OF SQLCA` twice in a row.
- why: duplicate operand produces a doubled, garbled message in `WS-RETURN-MSG` on the "delete associated child records first" path.

### F12 - D8 - severity: low - ●
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:721-727`
- what: the main EVALUATE contains an empty `WHEN CCARD-AID-PFK07 AND CA-FIRST-PAGE` immediately followed by a second WHEN with the identical condition and the real body.
- why: redundant duplicate branch - the first WHEN is dead (subsumed by the second); cosmetic, but it obscures the page-up-on-first-page logic.

### F13 - D8 - severity: low - ●
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:320-322` (SETs at `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1620` and `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1739`)
- what: `MORE-RECORDS-TO-READ` is SET to TRUE before both page loops but no statement ever tests it - both loops are `PERFORM UNTIL READ-LOOP-EXIT` only.
- why: flag set but never read; leftover from a different loop-control scheme.

### F14 - D8 - severity: low - ●
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:854-868`
- what: the F10-after-update arm is the only arm of the main EVALUATE without a `GO TO COMMON-RETURN` - execution falls out of `END-EVALUATE` into the trailing `IF INPUT-ERROR` block at `COTRTLIC.cbl:882-896`.
- why: after a -911 deadlock, `9200-UPDATE-RECORD` sets `INPUT-ERROR` (`COTRTLIC.cbl:1872`), so this path copies the stale (space) `WS-RETURN-MSG` to `CCARD-ERROR-MSG`, whereas the sibling F10-delete arm (`COTRTLIC.cbl:810-834`) exits cleanly; inconsistent flow control.

### F15 - S2 - severity: high - ●
- anchor: `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:814-815` (plus `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:858-859`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:485-486`, `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:516-517`, `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:110-129`)
- what: delete, update and insert of `CARDDEMO.TRANSACTION_TYPE` proceed with no role or authorization check in code; the user-type flags `CDEMO-USRTYP-ADMIN`/`CDEMO-USRTYP-USER` are SET into the commarea (`COTRTLIC.cbl:520`, `:611`, `:634`, `:751`; `COTRTUPC.cbl:448`) but never tested anywhere.
- why: any user able to start transactions CTLI/CTTU - or run the COBTUPDT batch, which has no authorization concept at all - can add, alter or delete transaction-type reference data; protection is delegated entirely to CICS transaction/job security, which is not visible in these sources (hence high, not critical).

## Dismissals

- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:118,168,182,193,389,437,459` - D4 - family (7 members): 7-row screen work areas matching the 7-row BMS map (`COTRTLI.bms:133-279`); every loop is bounded by `WS-MAX-SCREEN-LINES` VALUE 7 (`COTRTLIC.cbl:60`) - no overflow path.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:283` - D4 - dead declaration: the `WS-TYPE-CD-DELETE-FILTER` block (279-301) is never referenced (D1 finding F05); no loop or array bound applies to it.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:495` and `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:342` - D4 - standard CICS linkage idiom (`OCCURS 1 TO 32767 DEPENDING ON EIBCALEN`); bounded by CICS, no overflow.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:228,312,380` - D4 - dead numeric REDEFINES, never referenced (D1 finding F05); no bound risk.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:267-268` and `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:69-70` - D4 - centering scratch counters 9(3) over X(45)/X(40) messages: mid <= 23/21, len <= 45/40 - cannot overflow.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:405` - D4 - flag, not counter: `WS-CA-LAST-PAGE-DISPLAYED` uses 88 values 0/9 (`CA-LAST-PAGE-SHOWN`/`NOT-SHOWN`), only ever SET, no arithmetic.
- `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:116` - D4 - dead declaration (`WS-EDIT-DATE-X` never referenced; D1 finding F06).
- `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:119` - D4 - `WS-EDIT-NUMERIC-2` 9(02) receives NUMVAL of a code pre-validated as numeric by `1245-EDIT-NUM-REQD` and bounded by the 2-char map field `TRTYPCD` (`COTRTUP.bms:86`) - cannot overflow.
- `app/app-transaction-type-db2/bms/COTRTLI.bms:51` and `app/app-transaction-type-db2/bms/COTRTUP.bms:51` - D5 - 'mm/dd/yy' is the ASKIP/protected CURDATE placeholder; display only, no century window or date arithmetic anywhere in the unit.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:538-539` and `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:386-387` - D5 - `YYYY-STORE-PFKEY` is the CSSTRPFY PF-key mapping paragraph (COPY at `COTRTLIC.cbl:2060` / `COTRTUPC.cbl:1671`); the name matches 'YYYY' but it contains no date logic.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1307,1309` and `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1124,1126` - D5 - display-only truncation of the 4-digit year (`WS-CURDATE-YEAR(3:2)`) into the 8-char CURDATE map field; full year retained in CSDAT01Y, no windowing, comparison or arithmetic on 2 digits.
- `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:74` - D5 - comment line over the CSUTLDWY copybook; no 2-digit-year logic reachable in this program.
- `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:122` - D7 - the branch explicitly flags 'ERROR: TYPE NOT VALID' and calls `9999-ABEND`; not silent itself - the defect is that `9999-ABEND` does not halt (reported as D8 finding F10).
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:870` - D7 - default arm (re-list from first key + send) for the normalized ENTER; unknown PF keys were already remapped to ENTER at `COTRTLIC.cbl:585-587`.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1034` - D7 - explicitly flags `INPUT-ERROR`, the row error flag and 'Action code selected is invalid'; not a swallow.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1416` - D7 - display fallback: a blank edited description renders as '*' (mirrors the receive-side '*' handling at `COTRTLIC.cbl:945-947`); cosmetic.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1456,1470` - D7 - default screen-attribute arms (LOW-VALUES + FSE); benign UI defaults.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1553` - D7 - default clears the info message; benign.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1822` - D7 - `9100-CHECK-FILTERS`: sets `INPUT-ERROR` and formats a DB2 message; explicit handling.
- `app/app-transaction-type-db2/cbl/COTRTLIC.cbl:1926` - D7 - `9300-DELETE-RECORD`: explicit 'Delete failed' branch with message and exit; not silent.
- `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:548` - D7 - default arm runs the normal input-processing pipeline; legitimate.
- `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1006` - D7 - safe reset default (`TTUP-DETAILS-NOT-FETCHED`) for PF12 states not explicitly listed.
- `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1073` - D7 - deliberate `ABEND-ROUTINE` on unexpected state ('UNEXPECTED DATA SCENARIO'); the opposite of a silent fallback.
- `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1165` - D7 - safe display default (initialize + show original values).
- `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1296` - D7 - defensive default unprotecting the key field; reachable only with an unknown state byte, all managed states being covered by earlier WHENs.
- `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1323` - D7 - default cursor placement; benign.
- `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1587` - D7 - success-by-elimination after the explicit error branches of `9600-WRITE-PROCESSING`; the only unhandled case is a positive warning SQLCODE, remote for this UPDATE.
- `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1607` - D7 - explicit insert-failure branch with message; not silent.
- `app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1650` - D7 - explicit delete-failure branch with message (the duplicate SQLERRM inside it is D8 finding F11).
- `app/app-transaction-type-db2/cbl/COBTUPDT.cbl:83` - D9 - `TR-RECORD` is closed on every exit path: the driver (`COBTUPDT.cbl:91-98`) performs `2001-CLOSE-STOP` (`:97`, `:235`) before the only `STOP RUN` (`:99`), and `9999-ABEND` returns rather than exits, so even error paths reach the close. Cursor-bearing programs: close paragraphs run on all loop exits (`COTRTLIC.cbl:1721-1722`, `:1795-1796`); the open-failure `GO TO` at `COTRTLIC.cbl:1613` skips close only for a cursor that never opened. No unclosed-handle path found.

## Manual-class notes

**D1 (unreachable/dead paths):** read all five packet files end to end and cross-checked every suspicious declaration and WHEN branch against its writers (grep). Five findings: dead storage families in COTRTLIC (F05) and COTRTUPC (F06), two unreachable WHEN branches in COTRTUPC (F07, F08), and the dead FD record in COBTUPDT (F09). Also observed, no functional effect: `COTRTLI.bms:280-300` defines an 8th screen row (`TRTSELA`/`TRTTYPA`/`TRTDSCA`) that the program's 7-row map REDEFINES never cover (`EACH-ROWI`/`EACH-ROWO` OCCURS 7, `COTRTLIC.cbl:437`, `:459`, trailing FILLER) - a protected, never-populated leftover row.

**D6 (loop-tail / last-record loss):** examined the COBTUPDT driver (priming READ then `PERFORM UNTIL LASTREC = 'Y'` with treat-then-read inside - every record treated, no control break), the COTRTLIC forward page loop (rows displayed as fetched; +100 handled at `COTRTLIC.cbl:1694-1705`; a partial last page is still sent), the backward page loop (partial page displayed but in error state - that defect is reported as F02 under D7, where the scanner candidate anchors), and COTRTUPC (single-row SQL only, no aggregation loops). None found in this packet.

**D8 (dead or contradictory logic):** examined EVALUATE WHEN duplication and ordering, flag writer/reader pairs, and repeated operands. Five findings: COBTUPDT's non-halting `9999-ABEND` (F10), the duplicated `SQLERRM` operand (F11), the duplicated PF7 WHEN (F12), the set-never-read `MORE-RECORDS-TO-READ` (F13), and the F10-update arm missing `GO TO COMMON-RETURN` (F14). Also observed, cosmetic: `TRTYPCDO OF CTRTUPAO` listed twice in one MOVE at `COTRTUPC.cbl:1177-1178` (no-op duplicate); the multi-WHEN shared-body pattern at `COTRTLIC.cbl:1550-1552` and `COTRTUPC.cbl:1149-1164` is the legal COBOL idiom, not a defect; the STRING error arms at `COTRTUPC.cbl:1568-1577` and `:1609-1617` lack the `IF WS-RETURN-MSG-OFF` guard used elsewhere (message-overwrite risk only).

**S2 (actions with no authorization check):** delete, update and insert of `CARDDEMO.TRANSACTION_TYPE` are reachable with no in-code role check - F15. The commarea carries `CDEMO-USRTYP-ADMIN`/`USER` flags, but they are only ever SET (`COTRTLIC.cbl:520`, `:611`, `:634`, `:751`; `COTRTUPC.cbl:448`), never tested; the one place a non-admin type is recorded is the PF2 transfer to the add program (`COTRTLIC.cbl:634`), and nothing consumes it. COBTUPDT (batch insert/update/delete of the same table) has no authorization concept at all in code; whether CICS transaction security and job-level security compensate is outside these sources.
