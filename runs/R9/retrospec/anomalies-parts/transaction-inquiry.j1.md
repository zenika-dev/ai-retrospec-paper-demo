# transaction-inquiry.j1 - unit: transaction-inquiry

Judge packet transaction-inquiry.j1. Scanned classes D4, D5, D7 (49 candidates: D4=9, D5=16, D7=24, counts verified against `retrospec/ledger/anomaly-candidates.json`); manual classes D1, D6, D8, S2 hunted by reading the packet files end to end: `app/cbl/COTRN00C.cbl`, `app/cbl/COTRN01C.cbl`, `app/cbl/COTRN02C.cbl`, `app/bms/COTRN00.bms`, `app/bms/COTRN01.bms`, `app/bms/COTRN02.bms`. No unit analysis exists for this unit (Protocol A scope); hunted from sources only. Context reads (other units' files, supporting only): `app/cpy/COCOM01Y.cpy`, `app/cpy/CSDAT01Y.cpy`, `app/cpy/CVTRA05Y.cpy`, `app/cpy-bms/COTRN00.CPY`, `app/cpy-bms/COTRN01.CPY`, `app/cpy-bms/COTRN02.CPY`, `app/cpy/COMEN02Y.cpy`, `app/cbl/CSUTLDTC.cbl`, `app/cbl/COMEN01C.cbl`, `app/cbl/COSGN00C.cbl`, `app/csd/CARDDEMO.CSD`. Stack instantiation: COBOL/CICS/VSAM (browse pagination via STARTBR/READNEXT/READPREV, BMS maps, XCTL commarea chains, DFHAID). Mechanics verified before judging: the generated `*AO` maps REDEFINE the `*AI` maps (`app/cpy-bms/COTRN00.CPY:373`, `app/cpy-bms/COTRN01.CPY:145`, `app/cpy-bms/COTRN02.CPY:145`) so `*I`-suffix moves do display — recorded so downstream does not misread that idiom as a defect; and `IF EIBAID NOT = A AND B AND C` parses as an abbreviated combined relation condition (EIBAID≠A ∧ EIBAID≠B ∧ EIBAID≠C; DFHAID items are elementary PIC X values), which grounds F05/F07/F09.

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 | 9 | 0 | 9 | 2 | F03, F15 (both scanner-missed; all 9 scanned candidates are widths/idioms, not bounds) |
| D5 | 16 | 11 | 5 | 1 | F01 (family, confirms the 11 two-digit-year candidates); F02 scanner-missed |
| D7 | 24 | 0 | 24 | 1 | F04 (scanner-missed; every scanned WHEN OTHER is an explicit handler or a normal path) |
| D1 | 0 | — | — | 1 | F11 |
| D6 | 0 | — | — | 3 | F05, F06, F07 |
| D8 | 0 | — | — | 5 | F08, F09, F10, F12, F13 |
| S2 | 0 | — | — | 1 | F14 |

Confirmed candidates: 11; dismissed candidates: 38; findings beyond the candidate scan: 14 (4 scanner-missed on scanned classes + 10 manual-class). Total findings F01-F15.

## Findings

### F01 - D5 - severity: low - ●
- anchor: `app/bms/COTRN00.bms:51` (family, 11 members: also `app/bms/COTRN01.bms:51`, `app/bms/COTRN02.bms:51`, `app/cbl/COTRN00C.cbl:385`, `app/cbl/COTRN00C.cbl:388`, `app/cbl/COTRN00C.cbl:578`, `app/cbl/COTRN00C.cbl:580`, `app/cbl/COTRN01C.cbl:254`, `app/cbl/COTRN01C.cbl:256`, `app/cbl/COTRN02C.cbl:563`, `app/cbl/COTRN02C.cbl:565`)
- what: every date shown on all three screens is century-truncated to `mm/dd/yy` — the header `CURDATE` is built as `WS-CURDATE-YEAR(3:2)` → `WS-CURDATE-YY`, and the list Date column slices `WS-TIMESTAMP-DT-YYYY(3:2)` out of `TRAN-ORIG-TS`.
- why: presentation ambiguity only: no 2-digit-year arithmetic, comparison, or century window exists anywhere in the unit (verified by reading all date handling), so the century is lost for display but never for logic. The BMS `INITIAL='mm/dd/yy'` literals are placeholders overwritten at runtime.

### F02 - D5 - severity: medium - ●
- anchor: `app/cbl/COTRN02C.cbl:397-407` (family, 2 members: also `app/cbl/COTRN02C.cbl:417-427`)
- what: the Orig/Proc date validation accepts any date that CSUTLDTC reports with message number 2513: `IF CSUTLDTC-RESULT-MSG-NUM NOT = '2513'` treats 2513 as pass.
- why: 2513 is CEEDAYS `FC-UNSUPP-RANGE` (`app/cbl/CSUTLDTC.cbl:66`, token 0x09D1 = 2513), so dates outside CEEDAYS's convertible range (before 1582-10-15) bypass validity checking and are written to `TRAN-ORIG-TS`/`TRAN-PROC-TS` (`app/cbl/COTRN02C.cbl:464-465`); whether month/day is even validated for such dates is not determinable from this unit's sources (○ on that sub-question). Same pattern exists in CORPT00C (other unit).

### F03 - D4 - severity: low - ●
- anchor: `app/cbl/COTRN00C.cbl:290-303` (family: also `app/cbl/COTRN00C.cbl:344-357`; the row fields are `app/bms/COTRN00.bms:153-442`)
- what: page size is the magic number 10 — fill loops `UNTIL WS-IDX >= 11` / `UNTIL WS-IDX <= 0`, INITIALIZE `VARYING ... UNTIL WS-IDX > 10`, and POPULATE/INITIALIZE branches 1..10 hard-coded.
- why: 10 transactions per page, ever; no in-loop overflow is possible (all bounds consistent), but the limit is duplicated as literals in five paragraphs and coupled by position to the map's 10 rows — a map change silently breaks the loops.

### F04 - D7 - severity: medium - ●
- anchor: `app/cbl/COTRN00C.cbl:556-562` (family, 3 members: also `app/cbl/COTRN01C.cbl:232-238`, `app/cbl/COTRN02C.cbl:541-547`)
- what: every `EXEC CICS RECEIVE MAP` captures `RESP`/`RESP2` into WS-RESP-CD/WS-REAS-CD but the codes are never evaluated — contrast the READ/STARTBR/WRITE handlers which all EVALUATE them.
- why: on a failed receive (e.g., MAPFAIL on a CLEAR-key input) the program proceeds on stale/unparsed map fields and the AID evaluation drives selection and XCTL decisions with unvalidated data. Additionally `ENDBR` and the `SEND`s issue no RESP option at all (`app/cbl/COTRN00C.cbl:694-696`, `app/cbl/COTRN02C.cbl:704-706`), so browse-teardown and send failures are invisible.

### F05 - D6 - severity: medium - ●
- anchor: `app/cbl/COTRN00C.cbl:339-341`
- what: PF7 backward paging discards one record per page: the priming `READPREV` always executes and its record is never displayed.
- why: the guard `IF EIBAID NOT = DFHENTER AND DFHPF8` is always true for the only caller (PROCESS-PF7-KEY, entered with EIBAID=PF7), and a READPREV after `STARTBR(TRNID-FIRST)` already returns the record *before* the key — no priming is needed backward (unlike forward, where the priming READNEXT legitimately skips the already-displayed key record at `app/cbl/COTRN00C.cbl:285-287`). Each backward page therefore omits the previous page's last row and shifts the page content back by one (top row empty at top-of-file).

### F06 - D6 - severity: low - ●
- anchor: `app/cbl/COTRN00C.cbl:359-369`
- what: the backward page-number decrement is guarded by `IF TRANSACT-NOT-EOF`, so when the backward fill loop itself hit top-of-file the counter is never decremented.
- why: paging back into the first page leaves the stale page number displayed (e.g. "Page 2" over first-page records); because POPULATE only refreshes `CDEMO-CT00-TRNID-FIRST` when row 1 is filled (`app/cbl/COTRN00C.cbl:390-393`), which never happens on the short final backward page, repeated PF7 re-browses the same stale key and the counter never recovers.

### F07 - D6 - severity: medium - ●
- anchor: `app/cbl/COTRN00C.cbl:285-287`
- what: entering the list from COTRN01C's PF5 ("Browse Tran.") skips the first record of the file: EIBAID is still X'F5' when first-entry PROCESS-ENTER-KEY reaches PROCESS-PAGE-FORWARD, so the guard `(EIBAID≠ENTER)∧(EIBAID≠PF7)∧(EIBAID≠PF3)` is true and the priming READNEXT runs with TRAN-ID=LOW-VALUES.
- why: XCTL keeps the same task, so EIBAID holds the key pressed on the *calling* screen (`app/cbl/COTRN01C.cbl:125-127` sets context 0, making COTRN00C take the first-entry branch at `app/cbl/COTRN00C.cbl:112-115`); the priming read consumes and discards TRANSACT record 1, so page 1 lists records 2-11. The guard's enumeration of AIDs was written for the re-entry paths and never accounts for the first-entry path's stale EIBAID.

### F08 - D8 - severity: low - ●
- anchor: `app/cbl/COTRN00C.cbl:52` (family, 7 members: also `app/cbl/COTRN00C.cbl:54`, `app/cbl/COTRN01C.cbl:45-47`, `app/cbl/COTRN01C.cbl:50`, `app/cbl/COTRN02C.cbl:49-51`, `app/cbl/COTRN02C.cbl:53`, `app/cbl/COTRN02C.cbl:54`)
- what: never-read working storage: `WS-REC-COUNT` and `WS-PAGE-NUM` in COTRN00C (declared, zero uses), `WS-USR-MODIFIED`+88s in COTRN01C (set `USR-MODIFIED-NO` at `app/cbl/COTRN01C.cbl:89`, never tested) and in COTRN02C (set at `app/cbl/COTRN02C.cbl:110`, never tested), `WS-TRAN-DATE` in COTRN01C, and `WS-TRAN-AMT`/`WS-TRAN-DATE` in COTRN02C (only the `-N`/`-E` variants are used).
- why: flags set but never read — dead state (rg-verified). The `CDEMO-CT01/CT02-INFO` blocks are commarea overlays carrying COTRN00C's pagination state and are not dead.

### F09 - D8 - severity: low - ●
- anchor: `app/cbl/COTRN00C.cbl:361-367`
- what: two constant-true conditions in PROCESS-PAGE-BACKWARD: `IF NEXT-PAGE-YES` (its only caller, PF7-KEY, sets it at `app/cbl/COTRN00C.cbl:242` immediately before the PERFORM) and the conjunct `CDEMO-CT00-PAGE-NUM > 1` (PF7-KEY only calls backward when page-num > 1, `app/cbl/COTRN00C.cbl:245`).
- why: redundant guards with no behavioral effect in the normal path, but they make the ELSE at :365-367 reachable only via EOF or a read error after the extra READPREV — and on an unexpected READPREV error (ERR-FLG set at `app/cbl/COTRN00C.cbl:680-686`) the page counter is silently reset to 1 while the screen still shows the previous page's records.

### F10 - D8 - severity: medium - ●
- anchor: `app/cbl/COTRN02C.cbl:471-495`
- what: PF5 (COPY-LAST-TRAN-DATA) unconditionally falls through into `PERFORM PROCESS-ENTER-KEY` at :495, so with CONFIRMI='Y' already typed, PF5 adds the new transaction in the same interaction.
- why: the key advertised as "F5=Copy Last Tran." (`app/bms/COTRN02.bms:301-302`) performs an INSERT of the copied data that the user has not yet reviewed (CONFIRMI evaluation at `app/cbl/COTRN02C.cbl:169-172`); with CONFIRMI empty the same fall-through ends in the error "Confirm to add this transaction..." instead of a clean copy confirmation.

### F11 - D1 - severity: low - ●
- anchor: `app/cbl/COTRN00C.cbl:443-444` (family, 2 members: also `app/cbl/COTRN00C.cbl:503-504`)
- what: `WHEN OTHER CONTINUE` in POPULATE-TRAN-DATA and INITIALIZE-TRAN-DATA is unreachable.
- why: WS-IDX is bounded to 1..10 by both callers (forward fill `UNTIL WS-IDX >= 11`, backward `UNTIL WS-IDX <= 0`), so no producer of a value outside 1..10 exists; dead defensive no-ops. All other WHEN branches in the unit were checked and are reachable.

### F12 - D8 - severity: low - ●
- anchor: `app/cbl/COTRN02C.cbl:237-249`
- what: `IF ERR-FLG-ON` in VALIDATE-INPUT-DATA-FIELDS is dead, and `IF NOT ERR-FLG-ON` at `app/cbl/COTRN02C.cbl:480` is always true.
- why: every WS-ERR-FLG='Y' writer in the program pairs the flag with `PERFORM SEND-TRNADD-SCREEN`, whose body ends in `EXEC CICS RETURN` (`app/cbl/COTRN02C.cbl:530-534`) — the task ends, so control never returns past a validation error and the flag can never be ON where it is tested; the whole MOVE SPACES block at :238-248 is dead code.

### F13 - D8 - severity: low - ●
- anchor: `app/cbl/COTRN01C.cbl:269-278`
- what: the inquiry program reads the TRANSACT record with `READ ... UPDATE` but never REWRITEs, DELETEs, or UNLOCKs it.
- why: a pure view acquires an exclusive VSAM record lock for the life of the task (until the RETURN at `app/cbl/COTRN01C.cbl:136-139`, including the XCTL chain on PF3), delaying any concurrent update of that same transaction — update authority is claimed and never used; contradictory logic in a read-only flow.

### F14 - S2 - severity: high - ●
- anchor: `app/cbl/COTRN02C.cbl:713-721`
- what: no authorization or role check exists anywhere in the unit: none of the three programs references `CDEMO-USER-ID`/`CDEMO-USER-TYPE`/`CDEMO-USRTYP-*` (rg-verified), so the financial `EXEC CICS WRITE` to TRANSACT in COTRN02C is gated only by session presence (`IF EIBCALEN = 0` → sign-on, `app/cbl/COTRN02C.cbl:115-117`).
- why: authentication yes, authorization no. Role machinery exists but is enforced only at the menu/UI layer (`app/cbl/COMEN01C.cbl:136-137`), the menu option for this program is marked 'U' with the original "Transaction Add (Admin Only)" label commented out (`app/cpy/COMEN02Y.cpy:69-72`), and CT00/CT01/CT02 are defined ENABLED (`app/csd/CARDDEMO.CSD:419-439`), so the transaction-add write path is reachable by any authenticated user with no program-level role check (context anchors are other units' files).

### F15 - D4 - severity: medium - ●
- anchor: `app/cbl/COTRN00C.cbl:56` (family: also `app/cbl/COTRN00C.cbl:383`, `app/cbl/COTRN01C.cbl:49` and `:177`, `app/cbl/COTRN02C.cbl:59` and `:481`)
- what: the display/edit amount fields are `PIC +99999999.99` (8 integer digits) while `TRAN-AMT` is `PIC S9(09)V99` (`app/cpy/CVTRA05Y.cpy:10`) — `MOVE TRAN-AMT TO WS-TRAN-AMT` silently truncates the high-order integer digit.
- why: a transaction amount ≥ 100,000,000 (possible in the record, only creatable by other units' writers — COTRN02C's own input shape check caps entry at 8 integer digits, `app/cbl/COTRN02C.cbl:340-343`) lists/displays with its leading digit chopped, e.g. 123456789.12 shown as +23456789.12 on the list and view screens and on PF5 copy-last.

## Dismissals

- `app/cbl/COTRN00C.cbl:89` - D4 - family (3 members: also `app/cbl/COTRN01C.cbl:80`, `app/cbl/COTRN02C.cbl:101`) - `OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` is the canonical CICS DFHCOMMAREA declaration (32767 = CICS commarea platform max), not an application limit; the commarea MOVEs fit (all three commarea layouts are 218 bytes).
- `app/cbl/COTRN00C.cbl:65` - D4 - family (3 members: also `app/cbl/COTRN01C.cbl:56`, `app/cbl/COTRN02C.cbl:75`) - `CDEMO-CTxx-PAGE-NUM PIC 9(08)` is commarea storage/display width for a page counter, not a loop bound (the real page bound is F03); overflow at 99,999,999 pages is not reachable interactively.
- `app/cbl/COTRN02C.cbl:55` - D4 - family (3 members: also `:56`, `:57`) - `WS-ACCT-ID-N 9(11)`, `WS-CARD-NUM-N 9(16)`, `WS-TRAN-ID-N 9(16)` are work fields sized exactly to the domain keys (ACCT-ID 9(11), CARD-NUM 9(16), TRAN-ID X(16)); NUMVAL of at most that many digits fits.
- `app/bms/COTRN02.bms:217` - D5 - `INITIAL='(YYYY-MM-DD)'` is a format hint literal for TORIGDT; the field format itself is century-explicit.
- `app/bms/COTRN02.bms:222` - D5 - same format hint for TPROCDT.
- `app/cbl/COTRN02C.cbl:60` - D5 - `WS-DATE-FORMAT 'YYYY-MM-DD'` is the CSUTLDTC mask constant, century-explicit; no 2-digit handling.
- `app/cbl/COTRN02C.cbl:360` - D5 - error-message literal for the Orig Date shape check; month/day range validation is delegated to CSUTLDTC (the actual gap there is F02).
- `app/cbl/COTRN02C.cbl:375` - D5 - same for Proc Date.
- `app/cbl/COTRN00C.cbl:129` - D7 - WHEN OTHER on EIBAID: explicit invalid-key message, error flag, rescreen — handled, not silent.
- `app/cbl/COTRN00C.cbl:179` - D7 - WHEN OTHER is the no-selection case; clearing the selection fields is the correct neutral action before listing.
- `app/cbl/COTRN00C.cbl:196` - D7 - invalid sel-flag: message is set and the screen is re-sent downstream via PROCESS-PAGE-FORWARD (`app/cbl/COTRN00C.cbl:326`) on every path; the commented-out PERFORM at :202 and the unset WS-ERR-FLG are cosmetic (message still reaches the user).
- `app/cbl/COTRN00C.cbl:443` - D7 - WHEN OTHER CONTINUE is an unreachable defensive no-op (WS-IDX bounded 1..10); recorded as D1 finding F11.
- `app/cbl/COTRN00C.cbl:503` - D7 - same family as :443.
- `app/cbl/COTRN00C.cbl:612` - D7 - STARTBR WHEN OTHER: DISPLAY trace + user message + error flag + send; handled.
- `app/cbl/COTRN00C.cbl:646` - D7 - READNEXT WHEN OTHER: DISPLAY + message + error flag + send; handled.
- `app/cbl/COTRN00C.cbl:680` - D7 - READPREV WHEN OTHER: handled the same way.
- `app/cbl/COTRN01C.cbl:128` - D7 - EIBAID WHEN OTHER: explicit invalid-key message + rescreen.
- `app/cbl/COTRN01C.cbl:153` - D7 - WHEN OTHER is the normal non-empty-Tran-ID path (sets length flag and continues); not a fallback.
- `app/cbl/COTRN01C.cbl:289` - D7 - READ WHEN OTHER: DISPLAY + message + error flag + send; handled.
- `app/cbl/COTRN02C.cbl:148` - D7 - EIBAID WHEN OTHER: explicit invalid-key message + rescreen.
- `app/cbl/COTRN02C.cbl:182` - D7 - every CONFIRMI value is explicitly handled (Y adds, N/spaces prompts to confirm, other → invalid-value error); no silent branch.
- `app/cbl/COTRN02C.cbl:224` - D7 - neither key entered: explicit "Account or Card Number must be entered" error.
- `app/cbl/COTRN02C.cbl:318` - D7 - WHEN OTHER is the normal all-mandatory-fields-present path.
- `app/cbl/COTRN02C.cbl:335` - D7 - WHEN OTHER is the normal both-codes-numeric path.
- `app/cbl/COTRN02C.cbl:349` - D7 - WHEN OTHER is the normal amount-shape-ok path.
- `app/cbl/COTRN02C.cbl:364` - D7 - WHEN OTHER is the normal orig-date-shape-ok path (range check follows via CSUTLDTC, see F02).
- `app/cbl/COTRN02C.cbl:379` - D7 - same for proc-date shape.
- `app/cbl/COTRN02C.cbl:597` - D7 - READ-CXACAIX WHEN OTHER: DISPLAY + message + error flag + send; handled.
- `app/cbl/COTRN02C.cbl:630` - D7 - READ-CCXREF WHEN OTHER: handled.
- `app/cbl/COTRN02C.cbl:661` - D7 - STARTBR WHEN OTHER: handled.
- `app/cbl/COTRN02C.cbl:690` - D7 - READPREV WHEN OTHER: handled (the ENDFILE→`MOVE ZEROS TO TRAN-ID` at :688-689 is the intended empty-file-first-ID case).
- `app/cbl/COTRN02C.cbl:742` - D7 - WRITE WHEN OTHER: DISPLAY + message + error flag + send; DUPKEY/DUPREC also messaged (:735-741).

## Manual-class notes

D1 (unreachable/dead paths): walked every EVALUATE/WHEN and IF condition in the three programs. All WHEN OTHER branches are reachable except the two WS-IDX no-ops (F11). Statements after XCTL are paragraph boundaries (nothing dead). The commented-out code at `app/cbl/COTRN00C.cbl:197` and `:202` is dead commentary only. The abbreviated combined-relation guards at `app/cbl/COTRN00C.cbl:285` and `:339` were checked against the DFHAID elementary-item layout and parse as intended — neither is constant-false (the :339 one is constant-true, which is F05/F09's mechanism). One finding: F11.

D6 (loop-tail/last-record loss): no control-break aggregation exists in this unit; the browse/pagination loops are the loop-tail surface. Forward paging flushes correctly (partial last page is counted and shown, `app/cbl/COTRN00C.cbl:305-320`); backward paging is off by one (F05), its page counter is not decremented when the fill hits top-of-file (F06), and the stale-EIBAID first entry skips the first record (F07). Also noted, ○ (needs a human / runtime check): ADD-TRANSACTION's empty-file bootstrap — if `STARTBR` at HIGH-VALUES on an *empty* TRANSACT file returns NOTFND, the error path at `app/cbl/COTRN02C.cbl:655-660` fires and the first-ever transaction could never be added; the seeded demo file is never empty, and CICS's empty-data-set STARTBR response cannot be determined from this unit's sources.

D8 (dead/contradictory logic): hunted flags set-but-never-read (F08, including WS-USR-MODIFIED in both COTRN01C and COTRN02C), constant-in-context conditions (F09), flag checks made dead by the send-and-RETURN idiom (F12), and contradictory flows (F10 PF5-copy performing the add; F13 READ UPDATE never rewritten). Also examined: the `WHEN OTHER` at `app/cbl/COTRN00C.cbl:196-203` leaves WS-ERR-FLG unset and has its PERFORM SEND commented out, but the error message still reaches the user through the unconditional send at `app/cbl/COTRN00C.cbl:326` on every continuation path — noted here, not counted a defect.

S2 (authorization gaps): the only session gate in the unit is `IF EIBCALEN = 0` → sign-on (`app/cbl/COTRN00C.cbl:107-109`, `app/cbl/COTRN01C.cbl:94-96`, `app/cbl/COTRN02C.cbl:115-117`) — authentication only. No program references the commarea's `CDEMO-USER-ID`/`CDEMO-USER-TYPE`; role enforcement exists solely at the menu/UI layer (`app/cbl/COMEN01C.cbl:136-137`), where this unit's options are all 'U' and the "Transaction Add (Admin Only)" label is commented out (`app/cpy/COMEN02Y.cpy:69-72`); CT00/CT01/CT02 are ENABLED (`app/csd/CARDDEMO.CSD:419-439`). The financial WRITE in COTRN02C is therefore ungated by any role check (F14). Context anchors in this paragraph are other units' files; the finding's primary anchor is in-unit.
