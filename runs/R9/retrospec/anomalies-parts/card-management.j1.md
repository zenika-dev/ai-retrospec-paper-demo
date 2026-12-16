# card-management.j1 - unit: card-management

Judge packet card-management.j1 (Lens 1 anomaly hunt, class D5 scanned + manual classes D1/D6/D8/S2). All six packet files read end to end (app/bms/COCRDLI.bms, app/bms/COCRDSL.bms, app/bms/COCRDUP.bms, app/cbl/COCRDLIC.cbl, app/cbl/COCRDSLC.cbl, app/cbl/COCRDUPC.cbl); no windowed read. Stack instantiation judged: COBOL/CICS/BMS (VSAM via EXEC CICS READ/STARTBR/READNEXT/READPREV/REWRITE).

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D5 | 15 | 9 | 6 | - | F01 (9-member family: 3 BMS map placeholders + 6 COBOL date-truncation lines) |
| D1 | 0 | - | - | 3 | F02, F03, F04 |
| D6 | 0 | - | - | 2 | F05, F06 |
| D8 | 0 | - | - | 5 | F07, F08, F09, F10, F11 |
| S2 | 0 | - | - | 3 | F12, F13, F14 |

## Findings

### F01 - D5 - severity: low - ●
- anchor: `app/cbl/COCRDLIC.cbl:654-658`, `app/cbl/COCRDSLC.cbl:439-443`, `app/cbl/COCRDUPC.cbl:1064-1068`, `app/bms/COCRDLI.bms:51`, `app/bms/COCRDSL.bms:51`, `app/bms/COCRDUP.bms:51`
- what: the screen header date is displayed as mm/dd/yy with a 2-digit year: `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` truncates the 4-digit current year to its last two digits and the result is sent to the 8-character CURDATE field, whose BMS INITIAL is 'mm/dd/yy'.
- why: display-only 2-digit year (class D5 instantiated for COBOL); every use of WS-CURDATE-YY / WS-CURDATE-MM-DD-YY was traced and none feeds a comparison or arithmetic, and no century window/pivot exists anywhere in the unit - cosmetic, but a rewrite must reproduce the ambiguous on-screen century. Family: 9 candidate members confirmed (COCRDLIC:656,658; COCRDSLC:441,443; COCRDUPC:1066,1068; COCRDLI.bms:51; COCRDSL.bms:51; COCRDUP.bms:51). Note the card expiry year is a separate, correctly-handled 4-digit field (edit range 1950-2099 at `app/cbl/COCRDUPC.cbl:96-99`).

### F02 - D1 - severity: low - ●
- anchor: `app/cbl/COCRDLIC.cbl:585-601`, `app/cbl/COCRDSLC.cbl:384-391`
- what: the code after the main EVALUATE TRUE is unreachable: in both programs every WHEN branch ends in `GO TO COMMON-RETURN` or an `EXEC CICS XCTL` (which never returns), so the trailing INPUT-ERROR re-display blocks in 0000-MAIN never execute.
- why: dead error-handling path; INPUT-ERROR is fully dealt with inside the branches, so these blocks are dead code with no behavioral effect.

### F03 - D1 - severity: low - ●
- anchor: `app/cbl/COCRDLIC.cbl:444-445`
- what: `WHEN CCARD-AID-PFK07 AND CA-FIRST-PAGE` appears twice with identical condition (lines 439-440 and 444-445) in the same EVALUATE; the first matching WHEN wins, so the second clause can never be selected as a distinct branch.
- why: dead duplicate WHEN clause - an editing leftover (the comment at 441-443 marks the intended "PF7 on first page" case, whose behavior actually lives in 1400-SETUP-MESSAGE at 901-904); behavior unaffected.

### F04 - D1 - severity: low - ●
- anchor: `app/cbl/COCRDLIC.cbl:1422-1454`, `app/cbl/COCRDSLC.cbl:779-812`, `app/cbl/COCRDSLC.cbl:820-833`
- what: three paragraphs are never PERFORMed or GO TO'd by any code: SEND-PLAIN-TEXT and SEND-LONG-TEXT in COCRDLIC (1422-1435, 1441-1454), and in COCRDSLC the alternate-index read path 9150-GETCARD-BYACCT (779-812) plus SEND-LONG-TEXT (820-833).
- why: unreachable dead code; the 9150 path is the only code that would exercise the account-keyed CARDAIX read in the detail program, and it is orphaned (its DID-NOT-FIND-ACCT-IN-CARDXREF message at 151 is never set).

### F05 - D6 - severity: high - ●
- anchor: `app/cbl/COCRDLIC.cbl:1294-1307`
- what: in 9100-READ-BACKWARDS the initial READPREV (after STARTBR GTEQ on the page's first card) reads the record immediately preceding the current page and discards it - only `SUBTRACT 1 FROM WS-SCRN-COUNTER` happens; the record is never stored, filtered, or counted.
- why: STARTBR GTEQ positions at the page's first record, so that first READPREV returns the last record of the previous page; discarding it means every page-up skips exactly one record (page-up from [F..F+6] displays [F-8..F-2], never F-1). The record skipped per page is real data the user can no longer reach by paging; because the loop must then store 7 rows from one record further back, a full previous page also drives the browse past the file start into the error path (F06) - F7 from page 2 shows only 6 of the 7 previous records.

### F06 - D6 - severity: medium - ●
- anchor: `app/cbl/COCRDLIC.cbl:1361-1370`, `app/cbl/COCRDLIC.cbl:1304-1318`
- what: the backward browse loop handles only DFHRESP(NORMAL)/DUPREC; any other response - including the ENDFILE that legitimately occurs when READPREV moves before the file's first record - falls into WHEN OTHER, sets the generic file-error message and exits.
- why: reaching the top of the file is normal end-of-pages, yet the user gets "File Error: READ on CARDDAT returned RESP ..." with a partially-filled page instead of the graceful ENDFILE treatment the forward loop gives at `app/cbl/COCRDLIC.cbl:1233-1245`; combined with F05's off-by-one this fires on an ordinary page-2-to-page-1 page-up.

### F07 - D8 - severity: low - ●
- anchor: `app/cbl/COCRDLIC.cbl:790`, `app/cbl/COCRDUPC.cbl:1101-1102`, `app/cbl/COCRDUPC.cbl:1519`, `app/cbl/COCRDUPC.cbl:1530`
- what: four editing artifacts: a lone `I` token in 1250-SETUP-ARRAY-ATTRIBS (no verb, not a continuation line); `MOVE LOW-VALUES TO CRDNAMEO ... CRDNAMEO` naming the same field twice in one statement; `END-IF EXIT` - a stray EXIT appended after END-IF in 9300-CHECK-CHANGE-IN-REC; and stray `340000` digits in the ignored sequence-number area (column 73+).
- why: dead/contradictory source text with no functional intent; the first three are accepted or tolerated by Enterprise COBOL at most with diagnostics (compiler tolerance inferred, not verifiable from sources), the fourth is invisible to the compiler - flagged for bug-for-bug parity of the source text.

### F08 - D8 - severity: low - ●
- anchor: `app/cbl/COCRDLIC.cbl:1142`, `app/cbl/COCRDLIC.cbl:1288`, `app/cbl/COCRDLIC.cbl:645-652`, `app/cbl/COCRDSLC.cbl:430-437`, `app/cbl/COCRDUPC.cbl:1055-1062`
- what: `SET MORE-RECORDS-TO-READ TO TRUE` is executed before both browse loops but the flag is never evaluated - both loops test READ-LOOP-EXIT only; and in all three programs `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA` appears twice back-to-back in the same screen-init paragraph, the second store being redundant.
- why: flag set but never read plus duplicate dead stores - contradictory leftover state logic with no runtime effect.

### F09 - D8 - severity: medium - ●
- anchor: `app/cbl/COCRDSLC.cbl:736-750`
- what: 9100-GETCARD-BYACCTCARD reads CARDDAT keyed by card number alone - the `MOVE CC-ACCT-ID-N TO WS-CARD-RID-ACCT-ID` line is commented out (line 739) - and the fetched record's CARD-ACCT-ID is never compared with the requested account; 1200-SETUP-SCREEN-VARS then displays the user-typed CC-ACCT-ID, not the record's account (`app/cbl/COCRDSLC.cbl:462-471`).
- why: the account-card combination promised by the paragraph name is not enforced: typing any account number with a valid card number shows that card's details under the typed account, presenting an unvalidated pairing as a match.

### F10 - D8 - severity: high - ●
- anchor: `app/cbl/COCRDUPC.cbl:1463`
- what: the update path fetches the card by card number only (the account-to-key move is commented out at `app/cbl/COCRDUPC.cbl:1379`), then writes the user-typed account id into the record: `MOVE CC-ACCT-ID-N TO CARD-UPDATE-ACCT-ID` (1463) is REWRITEen over the whole 150-byte record (`app/cbl/COCRDUPC.cbl:1477-1483`).
- why: on the direct-CCUP entry path the search fields are unprotected (`app/cbl/COCRDUPC.cbl:1201-1202`), so entering an account that does not match the card and pressing F5 silently persists the card's account association as the typed account; the 9300 concurrency check (`app/cbl/COCRDUPC.cbl:1498-1519`) does not compare account ids, so nothing catches it - wrong account-card linkage written to the database.

### F11 - D8 - severity: critical - ●
- anchor: `app/cbl/COCRDUPC.cbl:1464-1465`
- what: every save wipes the stored CVV: CARD-UPDATE-CVV-CD is sourced from `MOVE CCUP-NEW-CVV-CD TO CARD-CVV-CD-X / MOVE CARD-CVV-CD-N TO CARD-UPDATE-CVV-CD`, but CCUP-NEW-CVV-CD is never populated - there is no CVV field on map COCRDUP and 1100-RECEIVE-MAP never moves one - so it is always spaces after `INITIALIZE CCUP-NEW-DETAILS` (`app/cbl/COCRDUPC.cbl:586`).
- why: CARD-UPDATE-RECORD has exactly the CARD-RECORD layout (16+11+3+50+10+1+59 = 150, CVV at bytes 28-30), so the REWRITE replaces the record with a blank/invalid CVV on every successful F5 save; the original value is read into CCUP-OLD-CVV-CD (`app/cbl/COCRDUPC.cbl:1354`) only for the change comparison at 1503 and is never written back - permanent, silent loss of stored data.

### F12 - S2 - severity: high - ●
- anchor: `app/cbl/COCRDLIC.cbl:1382-1405`
- what: the card-listing transaction enforces no role or ownership scoping: 9500-FILTER-RECORDS filters only on the user-supplied account/card filter fields, and CDEMO-USRTYP is only ever SET (lines 320, 388, 466, 522, 550), never tested - despite the program header promising "only the ones associated with ACCT in COMMAREA if user is not admin" (`app/cbl/COCRDLIC.cbl:4-7`).
- why: a non-admin user can clear or replace the prefilled account filter (ACCTSID is an unprotected overtypeable field, `app/bms/COCRDLI.bms:89-93`) and enumerate every card number and active status in the file - the documented admin/non-admin split is not implemented in this read path.

### F13 - S2 - severity: high - ●
- anchor: `app/cbl/COCRDSLC.cbl:736-772`
- what: the card-detail screen displays embossed name, expiry date and active status for whatever account/card pair is typed on the reenter path (`app/cbl/COCRDSLC.cbl:357-369` -> 9000-READ-DATA), with no role or ownership check - CDEMO-USRTYP is only SET (line 326), never tested.
- why: any user able to invoke transaction CCDL gets protected PII (name on card, expiry, status) of any card in the file, compounded by F09 (the account is not even validated against the record).

### F14 - S2 - severity: high - ●
- anchor: `app/cbl/COCRDUPC.cbl:1420-1496`
- what: the update path (READ UPDATE at 1427-1436, REWRITE at 1477-1483) executes for whatever account/card pair the user supplies, with no role or ownership check - CDEMO-USRTYP is only SET (line 464), never tested.
- why: any user able to invoke transaction CCUP can alter or deactivate any card record in the file (name, expiry, active status - and via F10, its account association); the F5 confirmation gate (`app/cbl/COCRDUPC.cbl:413-420`) is a double-check on changes, not an authorization check.

## Dismissals

- `app/cbl/COCRDLIC.cbl:349-350` - D5 - false positive: `YYYY-STORE-PFKEY` is the PF-key/AID mapping paragraph supplied by copybook CSSTRPFY (`app/cpy/CSSTRPFY.cpy:17-81`); "YYYY" is a paragraph-name prefix, not a two-digit year - no date logic in the paragraph (2 candidate members).
- `app/cbl/COCRDSLC.cbl:284-285` - D5 - same false positive, same copied paragraph (2 candidate members).
- `app/cbl/COCRDUPC.cbl:406-407` - D5 - same false positive, same copied paragraph (2 candidate members).

## Manual-class notes

**D1 unreachable/dead paths.** Traced every EVALUATE/IF branch and every PERFORM/GO TO target in all three programs. Found: the unreachable post-EVALUATE blocks (F02, where every branch exits), the duplicate WHEN clause (F03), and three never-performed paragraphs (F04). COCRDUPC's 2000-DECIDE-ACTION WHEN OTHER abend (`app/cbl/COCRDUPC.cbl:1019-1026`) is a defensive path reachable only for an out-of-range CCUP-CHANGE-ACTION, since states 'C'/'L'/'F' are routed away by 0000-MAIN's EVALUATE (435-476, 517-528); similarly COCRDSLC's WHEN OTHER (`app/cbl/COCRDSLC.cbl:373-380`) abends only on out-of-range commarea state - both are intentional guards, not defects. No other unreachable paths found in this packet.

**D6 loop-tail / last-record loss.** Examined all loops. COCRDLIC 9000-READ-FORWARD is correct at the tail: ENDFILE exits with the partial page intact (`app/cbl/COCRDLIC.cbl:1233-1245`) and the next-page existence lookahead (1197-1216) keeps WS-CA-LAST-CARD-NUM at the first undisplayed record, so no record is shown twice going forward. The backward browse is defective: F05 (off-by-one discard of the first READPREV record) and F06 (ENDFILE at top-of-file handled as a file error). COCRDSLC and COCRDUPC perform single keyed reads only - no browse loops, no control-break logic, so no tail-loss possible there.

**D8 dead or contradictory logic.** Found the editing artifacts (F07), the set-but-never-read flag and duplicate CURRENT-DATE stores (F08), the commented-out account key with its display consequence in COCRDSLC (F09) and its data-write consequence in COCRDUPC (F10), and the CVV wipe on every save (F11, critical). Also noted, below finding threshold (unused declarations, cosmetic): never-SET 88-level message literals in COCRDSLC (`app/cbl/COCRDSLC.cbl:144-157`: SEARCHED-ACCT-ZEROES, SEARCHED-ACCT-NOT-NUMERIC, SEARCHED-CARD-NOT-NUMERIC, XREF-READ-ERROR, CODING-TO-BE-DONE); unused literals LIT-MENUTRANID/LIT-CARDDTLTRANID/LIT-CARDUPDTRANID in COCRDLIC (`app/cbl/COCRDLIC.cbl:189-205`) and LIT-CCLISTMAP in COCRDSLC (`app/cbl/COCRDSLC.cbl:177`); unused CICS-OUTPUT-EDIT-VARS members CARD-CVV-CD-X/N in COCRDLIC and COCRDSLC (`app/cbl/COCRDLIC.cbl:102-104`, `app/cbl/COCRDSLC.cbl:76-78`) and CARD-ACCT-ID-X/N, CARD-CARD-NUM-X/N, CARD-NAME-EMBOSSED-X, CARD-STATUS-X, CARD-EXPIRAION-DATE-N in COCRDSLC/COCRDUPC (`app/cbl/COCRDSLC.cbl:73-92`, `app/cbl/COCRDUPC.cbl:104-123`).

**S2 authorization gaps.** All three card transactions enforce nothing: CDEMO-USRTYP is written (SET ... TO TRUE) in every program (COCRDLIC 320/388/466/522/550; COCRDSLC 326; COCRDUPC 464) and never tested in any of them. The only user-type test in the read corpus is the menu gating options for non-admin users (`app/cbl/COMEN01C.cbl:136-137`, context anchor outside the packet), so the role model is UI-side only and CCLI/CCDL/CCUP are each directly reachable with no role or ownership check: card enumeration (F12), card detail exposure (F13), arbitrary card update (F14). All three programs also set CDEMO-USRTYP-USER unconditionally on exit paths, so even the persisted user-type field carries no decision made here.
