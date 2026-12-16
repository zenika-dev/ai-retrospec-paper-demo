# account-management.j1 - unit: account-management

Stack instantiation used (cobol, jcl, sql): D5 = 2-digit-year display/truncation, century windows (19/20 pivots), date fields built/compared by string slicing; D7 = `WHEN OTHER` branches that swallow or mis-route unexpected states, ignored/overridden error states; D1 = guards testing 88-levels whose SET statements are commented out or whose message values never match, branches preempted by an earlier EVALUATE, code after an all-exiting EVALUATE; D6 = control-break/EOF-tail flush in the batch copy loop; D8 = duplicated operands in compound conditions, flags set but never read, duplicate/dead declarations; S2 = master-file update/display transactions with no in-program role or sign-on check.

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D5 | 55 | 20 | 35 | 0 | F01, F02, F03 |
| D7 | 14 | 1 | 13 | 0 | F04 |
| D1 | 0 | - | - | 4 | F05, F06, F07, F08 |
| D6 | 0 | - | - | 0 | none found in this packet |
| D8 | 0 | - | - | 4 | F09, F10, F11, F12 |
| S2 | 0 | - | - | 1 | F13 |

Scanned candidates: 69 judged — D5's 20 confirmed members collapse into F01 (candidate `COACTUPC.cbl:4052`), F02 (13 call-site members) and F03 (6 display members); D7's single confirmed candidate is `COACTUPC.cbl:2613` (F04).

## Findings

### F01 - D5 - severity: medium - ◐
- anchor: `app/cbl/COACTUPC.cbl:3976-4000` and `app/cbl/COACTUPC.cbl:4047-4052` (validated copy only: `app/cbl/COACTUPC.cbl:1478-1543`; raw parts captured at `app/cbl/COACTUPC.cbl:1142-1209`, `app/cbl/COACTUPC.cbl:1254-1275`)
- what: the open/expiry/reissue and DOB dates written to the master files are rebuilt by `STRING ACUP-NEW-*-YEAR '-' ACUP-NEW-*-MON '-' ACUP-NEW-*-DAY`, i.e. from the raw screen parts, while the date edit validated and normalized only a copy (`MOVE ACUP-NEW-* TO WS-EDIT-DATE-CCYYMMDD`; nothing ever writes the normalized value back to ACUP-NEW).
- why: the 2-column map fields are `JUSTIFY=(RIGHT)` (e.g. `app/bms/COACTUP.bms:299-303`), so a single-digit month/day can arrive space-padded, pass the edit, and be stored as `YYYY- 3- 7` — an embedded space inside the `YYYY-MM-DD` invariant on ACCTDAT/CUSTDAT, and a value different from the one LE-validated. Inferred (`◐`): the exact padded bytes depend on BMS right-justify behavior and the zoned-digit compare in the edit, which the source alone cannot prove; the no-write-back data flow itself is read directly.

### F02 - D5 - severity: low - ●
- anchor: `app/cbl/COACTUPC.cbl:1478-1543` (family of 13 scanned members: `app/cbl/COACTUPC.cbl:1479-1481`, `app/cbl/COACTUPC.cbl:1491-1493`, `app/cbl/COACTUPC.cbl:1504-1506`, `app/cbl/COACTUPC.cbl:1534-1537`; century gate `THIS-CENTURY`/`LAST-CENTURY` in `app/cpy/CSUTLDWY.cpy:9-10`, applied by `app/cpy/CSUTLDPY.cpy:70-84`)
- what: all four date fields (open, expiry, reissue, DOB) are validated by `EDIT-DATE-CCYYMMDD`, whose year edit accepts only centuries 19 and 20 — any year outside 1800-2099 is rejected with "Century is not valid".
- why: a hard, commented-as-intentional century window ("Not having learnt our lesson from history and Y2K", `app/cpy/CSUTLDPY.cpy:66-69`); years 2100+ cannot be entered on any account-management date field. As-is fact for parity: the window must be reproduced, not widened.

### F03 - D5 - severity: low - ●
- anchor: `app/cbl/COACTUPC.cbl:2680-2684` and `app/cbl/COACTVWC.cbl:443-447` (map placeholders `app/bms/COACTUP.bms:47-51`, `app/bms/COACTVW.bms:47-51`; target field `app/cpy/CSDAT01Y.cpy:30-35`)
- what: the screen-header date is built as `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` and sent to the 8-column `CURDATEO` field — the century of the 4-digit `WS-CURDATE-YEAR` (`PIC 9(04)`, `app/cpy/CSDAT01Y.cpy:20`) is truncated to a 2-digit `mm/dd/yy` display on both the update and view screens.
- why: 2-digit-year idiom (D5), but display-only: the truncated value is never used in comparisons or storage, so the impact is cosmetic. A parity rewrite must keep the 8-column layout and 2-digit year to reproduce the screens. All 6 scanned members (both BMS placeholders, both MOVE pairs) confirmed under this finding.

### F04 - D7 - severity: high - ●
- anchor: `app/cbl/COACTUPC.cbl:2606-2615` (unconsumed failure state produced at `app/cbl/COACTUPC.cbl:3936-3942`; success message `app/cbl/COACTUPC.cbl:2968-2969`)
- what: after `9600-WRITE-PROCESSING`, the inner `EVALUATE TRUE` handles only `COULD-NOT-LOCK-ACCT-FOR-UPDATE`, `LOCKED-BUT-UPDATE-FAILED` and `DATA-WAS-CHANGED-BEFORE-UPDATE`; a customer-record lock failure sets `COULD-NOT-LOCK-CUST-FOR-UPDATE` (`app/cbl/COACTUPC.cbl:3939`), which matches none of them, so it falls into `WHEN OTHER` → `SET ACUP-CHANGES-OKAYED-AND-DONE`.
- why: silent fallback that converts a failure into success: the user is shown "Changes committed to database" although neither REWRITE ran — both the account and the customer update are silently dropped and the session state resets as if the save had succeeded.

### F05 - D1 - severity: medium - ●
- anchor: `app/cbl/COACTUPC.cbl:3627` and `app/cbl/COACTUPC.cbl:3636` (only SETs are the commented-out lines `app/cbl/COACTUPC.cbl:3719`, `app/cbl/COACTUPC.cbl:3769`; fall-through target `app/cbl/COACTUPC.cbl:3801-3847`)
- what: the guards `IF DID-NOT-FIND-ACCT-IN-ACCTDAT` / `IF DID-NOT-FIND-CUST-IN-CUSTDAT` in `9000-READ-ACCT` can never be true — the 88s are message-value conditions on `WS-RETURN-MSG`, their `SET ... TO TRUE` statements are commented out, and the `STRING`-built NOTFND messages (`app/cbl/COACTUPC.cbl:3723-3733`, `3773-3783`) never equal the 88 `VALUE` literals (grep-verified: no other writer).
- why: dead guards with a live fall-through: when the xref hit is missing from ACCTDAT, control continues into `9400`/`9500-STORE-FETCHED-DATA`, which moves the never-refreshed `ACCOUNT-RECORD` into `ACUP-OLD-*` — the edit screen is served from stale/uninitialized account data for an account that does not exist.

### F06 - D1 - severity: low - ●
- anchor: `app/cbl/COACTVWC.cbl:704` and `app/cbl/COACTVWC.cbl:713` (only SETs commented out at `app/cbl/COACTVWC.cbl:792`, `app/cbl/COACTVWC.cbl:842`)
- what: the same never-true `DID-NOT-FIND-*` guards exist in the view program's `9000-READ-ACCT`.
- why: same dead-condition pattern as F05, but display-level consequences only: after an account-master miss the customer read still executes, so customer data can be rendered while the account fields stay empty; `INPUT-ERROR` (set by `9300`) already keeps the task on the error path.

### F07 - D1 - severity: low - ●
- anchor: `app/cbl/COACTUPC.cbl:2625-2632` (preempting branch `app/cbl/COACTUPC.cbl:979`)
- what: `WHEN ACUP-CHANGES-OKAYED-AND-DONE` inside `2000-DECIDE-ACTION` is unreachable — `2000-DECIDE-ACTION` only runs via the main EVALUATE's `WHEN OTHER` (`app/cbl/COACTUPC.cbl:996`), and the earlier `WHEN ACUP-CHANGES-OKAYED-AND-DONE` (`:979`) intercepts state 'C' first.
- why: dead branch: its key-reset body (MOVE ZEROES/LOW-VALUES to `CDEMO-ACCT-ID`, `CDEMO-CARD-NUM`, `CDEMO-ACCT-STATUS`) never executes there; that behavior is instead covered by the main-EVALUATE branch at `:981-983`.

### F08 - D1 - severity: low - ●
- anchor: `app/cbl/COACTVWC.cbl:385-392`
- what: the post-`END-EVALUATE` error handler (`IF INPUT-ERROR / MOVE WS-RETURN-MSG TO CCARD-ERROR-MSG / PERFORM 1000-SEND-MAP / GO TO COMMON-RETURN`) is unreachable: every branch of the preceding `EVALUATE` (`:323-383`) either XCTLs, `GO TO COMMON-RETURN`, or ends the task inside `SEND-PLAIN-TEXT`'s `EXEC CICS RETURN` (`:885-886`).
- why: dead code — the comment "If we had an error setup error message that slipped through" (`:385-386`) describes a case that cannot occur; the block can be dropped or kept as unreachable parity text.

### F09 - D8 - severity: high - ●
- anchor: `app/cbl/CBACT01C.cbl:236-238` (population paragraph `app/cbl/CBACT01C.cbl:215-240`; loop `app/cbl/CBACT01C.cbl:147-156`)
- what: `1300-POPUL-ACCT-RECORD` moves every `OUT-ACCT-*` field unconditionally except `OUT-ACCT-CURR-CYC-DEBIT`, which is assigned only inside `IF ACCT-CURR-CYC-DEBIT EQUAL TO ZERO` (to the constant 2525.00); `OUT-ACCT-REC` is never initialized per record.
- why: contradictory logic — there is no unconditional `MOVE ACCT-CURR-CYC-DEBIT TO OUT-ACCT-CURR-CYC-DEBIT` anywhere: for every account with a non-zero source debit the OUTFILE record carries the previous account's output value (or uninitialized content for the first record), and zero-debit accounts get the fabricated 2525.00 — systematically wrong financial data in the batch output. The real input value never reaches OUTFILE at all.

### F10 - D8 - severity: low - ●
- anchor: `app/cbl/COACTUPC.cbl:2234-2244` (bugged conjunct `app/cbl/COACTUPC.cbl:2238-2239`; normalizing producers `app/cbl/COACTUPC.cbl:1357-1362`, `app/cbl/COACTUPC.cbl:1378-1397`)
- what: the phone "not supplied" test's third conjunct reads `(WS-EDIT-US-PHONE-NUMA EQUAL SPACES OR WS-EDIT-US-PHONE-NUMC EQUAL LOW-VALUES)` — it re-tests NUMA against SPACES instead of NUMC (copy-paste).
- why: contradictory/duplicated operand, but latent: `WS-EDIT-US-PHONE-NUM` is fed only from `ACUP-NEW-CUST-PHONE-NUM-1/2` (`:1633-1634`, `:1641-1642`), whose only producers turn `'*'`/SPACES screen input into LOW-VALUES, so NUMA is never SPACES at that point and the mis-written test currently behaves exactly as intended; it would misfire (accept a line-number-only phone as blank) if any future caller passed SPACES-filled parts.

### F11 - D8 - severity: low - ●
- anchor: `app/cbl/COACTVWC.cbl:408-413`, `app/cbl/COACTVWC.cbl:53` and `app/cbl/COACTVWC.cbl:57`, `app/cbl/COACTUPC.cbl:174`, `app/cbl/COACTVWC.cbl:841` and `app/cbl/COACTVWC.cbl:860`, `app/cbl/COACTUPC.cbl:3768` and `app/cbl/COACTUPC.cbl:3787`, `app/cbl/COACTUPC.cbl:159`
- what: dead/duplicate declarations and flags set but never read: paragraph `0000-MAIN-EXIT` appears twice in a row in COACTVWC (second copy unreachable, duplicate paragraph name); 88 `INPUT-PENDING` is declared on both `WS-INPUT-FLAG` and `WS-PFK-FLAG` in COACTVWC and once in COACTUPC — referenced nowhere (grep-verified); `FLG-CUSTFILTER-NOT-OK` is SET in both programs' `WHEN OTHER`/NOTFND branches but no statement ever tests it; `WS-CURR-DATE PIC X(21)` in COACTUPC has zero procedure references.
- why: dead logic with duplicate-name hazards (the doubled 88/paragraph names are at minimum a compiler ambiguity); a rewrite must decide which declarations survive and can drop the never-read flag sets.

### F12 - D8 - severity: low - ●
- anchor: `app/cbl/COACTVWC.cbl:546-552`
- what: the cursor-position `EVALUATE TRUE` in `1300-SETUP-SCREEN-ATTRS` gives `WHEN FLG-ACCTFILTER-NOT-OK / WHEN FLG-ACCTFILTER-BLANK` and `WHEN OTHER` the identical body — `MOVE -1 TO ACCTSIDL`.
- why: all branches identical: the discriminating conditions are dead and the EVALUATE is behaviorally a single unconditional MOVE; cosmetic contradiction only (cursor always lands on the account-id field, as intended).

### F13 - S2 - severity: high - ●
- anchor: `app/cbl/COACTUPC.cbl:880-893` (REWRITEs `app/cbl/COACTUPC.cbl:4065-4103`; PII display `app/cbl/COACTVWC.cbl:496-522`; the only user-type reference `app/cbl/COACTUPC.cbl:947`)
- what: transaction CAUP REWRITEs account balances/credit limits and customer SSN/DOB/FICO into ACCTDAT/CUSTDAT, and CAVW displays the same records, with no in-program role, ownership or sign-on validation; a fresh entry with `EIBCALEN IS EQUAL TO 0` is accepted and processed (`:883-886` initializes the commarea instead of bouncing to sign-on), and the only user-type statements are `SET CDEMO-USRTYP-USER TO TRUE` on the XCTL exit path — never tested (grep-verified).
- why: authorization gap in the source: the only user-type gate in the corpus is menu-level (`app/cbl/COMEN01C.cbl:136-143`) and this option is marked 'U' for all users (`app/cpy/COMEN02Y.cpy:31-35`), so no check is applied anywhere — direct tranid invocation of CAUP/CAVW reaches master-file updates and SSN/DOB display unrestricted; whether an external layer (CICS transaction security) gates the tranids is not visible in the source, so the in-code facts are reported `●` and the deployment exposure is left to the security assessment.

## Dismissals

- `app/cbl/CBACT01C.cbl:130`, `app/cbl/CBACT01C.cbl:132`, `app/cbl/CBACT01C.cbl:282` - D5 - 4-digit-year fields (`PIC X(04)`) and their MOVE: `WS-ACCT-REISSUE-YYYY` takes chars 1-4 of the stored `YYYY-MM-DD` reissue date and is copied whole into `VB2-ACCT-REISSUE-YYYY` — the century is preserved end to end, no 2-digit-year handling (family of 3).
- `app/cbl/COACTUPC.cbl:164` - D5 - comment line introducing `COPY 'CSUTLDWY'`; the CCYYMMDD edit variables are 4-digit-year layouts (`app/cpy/CSUTLDWY.cpy:4-36`) — no date logic at the anchor itself.
- `app/cbl/COACTUPC.cbl:452` - D5 - `CUST-UPDATE-DOB-YYYY-MM-DD PIC X(10)` is the 4-digit-year ISO DOB layout declaration; no 2-digit year involved.
- `app/cbl/COACTUPC.cbl:746`-`748`, `app/cbl/COACTUPC.cbl:837`-`839` - D5 - `ACUP-OLD/NEW-CUST-DOB-YYYY-MM-DD PIC X(08)` with parts REDEFINES `YYYY(4)/MM(2)/DD(2)`: packed YYYYMMDD despite the dashed name; century intact, positional layout only (family of 4).
- `app/cbl/COACTUPC.cbl:898`-`899`, `app/cbl/COACTVWC.cbl:299`-`300` - D5 - `PERFORM YYYY-STORE-PFKEY`: 'YYYY-' is the shared-copybook paragraph-name prefix (`app/cpy/CSSTRPFY.cpy:17-82` maps AID to PF keys); no date logic in the routine (family of 4).
- `app/cbl/COACTUPC.cbl:1759`-`1760` - D5 - plain 8-byte equality compare of the two packed DOB copies in `1205-COMPARE-OLD-NEW`; byte comparison, no century arithmetic (family of 2).
- `app/cbl/COACTUPC.cbl:3856`-`3859` - D5 - correct `(1:4)`/`(6:2)`/`(9:2)` slicing of the stored 10-char `YYYY-MM-DD` DOB into the 8-byte OLD parts in `9500-STORE-FETCHED-DATA`; offsets match the dashed layout exactly (family of 4).
- `app/cbl/COACTUPC.cbl:4174`-`4179` - D5 - correct positional equality across the two layouts in `9700-CHECK-CHANGE-IN-REC`: dashed `(1:4)/(6:2)/(9:2)` vs packed `(1:4)/(5:2)/(7:2)` — the offsets pair year/year, month/month, day/day correctly (family of 6).
- `app/cbl/COACTVWC.cbl:507` - D5 - displays the stored 10-char 4-digit-year DOB verbatim into the 10-column `ACSTDOB` field (`app/bms/COACTVW.bms:225-227`); no truncation or century handling.
- `app/cpy/CODATECN.cpy:20`, `:21`, `:24`, `:29`, `:33`, `:37`, `:38`, `:41`, `:48` - D5 - date-conversion record layout declarations only; every year slot is `PIC XXXX` (4-digit). Note: `CODATECN-2YY PIC XX` (`:33`) is misnamed — position 9-10 of the YYYY-MM-DD input redefine is the day slot, not a 2-digit year; no century logic exists anywhere in the copybook (family of 9).
- `app/cbl/COACTUPC.cbl:996` - D7 - `WHEN OTHER` of the main dispatch is the primary input-processing path (details shown, input received → `1000-PROCESS-INPUTS`); it is the expected default branch, not an error swallow.
- `app/cbl/COACTUPC.cbl:2633` - D7 - `WHEN OTHER` routes to `ABEND-ROUTINE` with 'UNEXPECTED DATA SCENARIO' (`:2634-2640`): a loud abend, not a silent fallback.
- `app/cbl/COACTUPC.cbl:2721` - D7 - screen-state fallback reshows the original values; all legal `ACUP-CHANGE-ACTION` values are enumerated by the earlier WHENs (88-guaranteed), so the branch is only reachable via commarea corruption and degrades safely to a reshow.
- `app/cbl/COACTUPC.cbl:3004` - D7 - attribute fallback makes the account-id editable — the same action as the not-fetcheded branch; UI-level default, nothing swallowed.
- `app/cbl/COACTUPC.cbl:3165` - D7 - cursor-positioning fallback (cursor to the account-id field); cosmetic default for an unflagged field.
- `app/cbl/COACTUPC.cbl:3686`, `:3736`, `:3785` - D7 - the CICS READ `WHEN OTHER` branches set `INPUT-ERROR` plus the filter flag and surface `WS-FILE-ERROR-MESSAGE` ("File Error: READ on <file> returned RESP nn RESP2 nn"); the unexpected RESP is reported, not swallowed (family of 3).
- `app/cbl/COACTVWC.cbl:375` - D7 - unexpected-state branch sends 'UNEXPECTED DATA SCENARIO' text and ends the task via `EXEC CICS RETURN` (`:877-886`); an explicit, visible failure path.
- `app/cbl/COACTVWC.cbl:550` - D7 - cursor fallback identical to the enumerated branches (see F12); no value is swallowed.
- `app/cbl/COACTVWC.cbl:759`, `:809`, `:858` - D7 - same RESP-error reporting pattern as COACTUPC: `INPUT-ERROR` + File Error message with RESP/RESP2 displayed to the user (family of 3).

## Manual-class notes

D1 (unreachable/dead paths): traced every guard and EVALUATE branch in both online programs and the batch loop, verifying the writers of each discriminating variable. Four findings: the never-true `DID-NOT-FIND-*` guards in COACTUPC (F05, setters commented out; STRING messages never match the 88 VALUES — grep-verified no other writer) and their COACTVWC twins (F06), the `WHEN ACUP-CHANGES-OKAYED-AND-DONE` branch in `2000-DECIDE-ACTION` preempted by the main EVALUATE's WHEN at `:979` (F07), and COACTVWC's unreachable post-EVALUATE error handler (F08). Below finding threshold: the inner `IF END-OF-FILE = 'N'` at `app/cbl/CBACT01C.cbl:148` can never be false inside `PERFORM UNTIL END-OF-FILE = 'Y'` — a redundant but harmless re-test with no dead branch.

D6 (loop-tail / last-record loss): none found in this packet. The only loop is CBACT01C's copy loop (`app/cbl/CBACT01C.cbl:147-154`): each record read by `1000-ACCTFILE-GET-NEXT` is fully written in the same iteration (`1350`/`1450`/`1550`/`1575`), EOF (file status '10') only sets the UNTIL flag, and no control-break, accumulation or batching state exists to flush — no last-record loss. COACTUPC and COACTVWC are EVALUATE-driven pseudoconversational state machines with no data loops.

D8 (dead or contradictory logic): four findings. The missing unconditional assignment of `ACCT-CURR-CYC-DEBIT` into a never-reinitialized output buffer (F09 — high, systematically wrong financial output), the copy-pasted third conjunct of the phone-blank test (F10 — latent because the producers normalize blanks to LOW-VALUES), the dead/duplicate declarations and the set-but-never-read `FLG-CUSTFILTER-NOT-OK` (F11), and the all-branches-identical cursor EVALUATE (F12). Below threshold: `MOVE WS-RETURN-MSG ... IF WS-RETURN-MSG-OFF` guards make only the first error message win — intended one-message-at-a-time behavior, not a defect.

S2 (authorization gaps): one finding (F13). Both packet transactions act on account and customer master data with no in-program authorization decision: CAUP rewrites balances, limits, SSN, DOB and FICO (`app/cbl/COACTUPC.cbl:4065-4103`), CAVW displays them including SSN (`app/cbl/COACTVWC.cbl:496-522`), and neither validates the commarea's user identity or type — the only user-type statements are exit-path `SET CDEMO-USRTYP-USER` (`app/cbl/COACTUPC.cbl:947`, `app/cbl/COACTVWC.cbl:344`), never tested. Fresh `EIBCALEN = 0` entry is processed without sign-on (`app/cbl/COACTUPC.cbl:880-886`). The menu-level user-type gate (`app/cbl/COMEN01C.cbl:136-143`) marks this option 'U' (`app/cpy/COMEN02Y.cpy:31-35`), so no role check is applied anywhere in the corpus for this function. CBACT01C is batch with no interactive principal — checked, no authorization surface.
