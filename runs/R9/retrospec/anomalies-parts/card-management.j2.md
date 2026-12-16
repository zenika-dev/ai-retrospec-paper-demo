# card-management.j2 - unit: card-management

Stack instantiation used (cobol/cics): D4 = OCCURS/PIC sizes, pagination limits and magic counters; D7 = WHEN OTHER branches, error paths that swallow RESP codes, ignored return codes. Sources read in full: COCRDLIC.cbl (1459 l), COCRDSLC.cbl (887 l), COCRDUPC.cbl (1560 l), CVCRD01Y.cpy (46 l), plus CVACT02Y.cpy / COCOM01Y.cpy for record and commarea layouts. No unit analysis exists for this unit; findings are from sources only.

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 | 30 | 3 | 27 | 0 | F05; F08 (confirms COCRDUPC:94 and :98 as the S3 defect) |
| D7 | 20 | 2 | 18 | 0 | F10 |
| D1 | 0 | - | - | 2 | F11, F12 |
| D6 | 0 | - | - | 1 | F04 |
| D8 | 0 | - | - | 3 | F01, F06, F13 |
| S2 | 0 | - | - | 2 | F03, F07 |
| S3 (scanner-missed extras) | 0 | - | - | 0 | F02, F08, F09 — noticed while judging, no scanner candidates were mine to judge |

Candidate arithmetic: D4 3+27=30, D7 2+18=20, total 50 — every scanned candidate judged below.

## Findings

### F01 - D8 - severity: critical - ●
- anchor: `app/cbl/COCRDUPC.cbl:1461-1475` (update record build), `app/cbl/COCRDUPC.cbl:586` (only writer of CCUP-NEW-CVV-CD), `app/cbl/COCRDUPC.cbl:1477-1483` (REWRITE)
- what: the update REWRITE writes CARD-UPDATE-CVV-CD sourced from CCUP-NEW-CVV-CD, which no screen field ever feeds — its only writer is `INITIALIZE CCUP-NEW-DETAILS` in 1100-RECEIVE-MAP, so it is always spaces (the map has no CVV input: receives at `app/cbl/COCRDUPC.cbl:589-634` cover acct/card/name/status/expday/expmon/expyear only).
- why: every confirmed update stores spaces over the record's `CARD-CVV-CD PIC 9(03)` (`app/cpy/CVACT02Y.cpy:7`), destroying the stored CVV unconditionally; the trailing `FILLER X(59)` is likewise rewritten as spaces — benign only while the layout tail is FILLER. The concurrency check at `app/cbl/COCRDUPC.cbl:1503-1508` compares the OLD CVV and passes, then the rebuild wipes it.

### F02 - S3 - severity: high - ●
- anchor: `app/cbl/COCRDUPC.cbl:1463` (account written into update record), `app/cbl/COCRDUPC.cbl:1376-1390` (fetch keyed on card number only, account move commented at :1379), `app/cbl/COCRDUPC.cbl:1503-1508` (change check omits CARD-ACCT-ID)
- what: `CARD-UPDATE-ACCT-ID` is built from `CC-ACCT-ID-N` — the account echoed from the protected screen field — and REWRITEs it into the record; the fetch is keyed only on the 16-byte card number and nothing anywhere compares the typed account to the record's `CARD-ACCT-ID`.
- why: on the fresh-entry path a user who enters any 11-digit account together with an existing card number and confirms the update silently reassigns the card record to that account; the same-RECORD check at 9300 omits `CARD-ACCT-ID`, so the corruption raises no error.

### F03 - S2 - severity: high - ●
- anchor: `app/cbl/COCRDLIC.cbl:5-7` (header promise), `app/cbl/COCRDLIC.cbl:418-583` (dispatch with no role test), `app/cbl/COCRDSLC.cbl:736-750`, `app/cbl/COCRDUPC.cbl:1420-1483`
- what: COCRDLIC's header claims "All cards if ... admin user / only ones associated with ACCT ... if user is not admin", but none of the three programs tests the role: `CDEMO-USER-TYPE` (`app/cpy/COCOM01Y.cpy:26-28`, 88 ADMIN 'A') is only ever written, never read; list filtering is purely user-supplied.
- why: any user reaching CCLI can list every card including full 16-digit PANs, any user reaching CCDL can view any card's details, and any user reaching CCUP can update any card — the promised scoping exists only in the comment.

### F04 - D6 - severity: medium - ●
- anchor: `app/cbl/COCRDLIC.cbl:1294-1318` (first READPREV and its EVALUATE), `app/cbl/COCRDLIC.cbl:1284-1286` (counter set to WS-MAX-SCREEN-LINES + 1)
- what: 9100-READ-BACKWARDS issues one extra READPREV before the display loop and discards its record — the EVALUATE at :1304-1318 only does `SUBTRACT 1 FROM WS-SCRN-COUNTER` (8→7); nothing stores the fetched record into any row.
- why: the first READPREV after `STARTBR GTEQ` returns the record immediately preceding the current page's first card — exactly the last row of the previous page — so every page-up shifts the window back one record too far and that record never appears on any page.

### F05 - D4 - severity: medium - ●
- anchor: `app/cbl/COCRDLIC.cbl:237` (WS-CA-SCREEN-NUM PIC 9(1)), `app/cbl/COCRDLIC.cbl:492` (ADD +1), `app/cbl/COCRDLIC.cbl:508` (SUBTRACT 1)
- what: the page counter is one digit; the 10th page-down wraps `ADD +1 TO WS-CA-SCREEN-NUM` from 9 to 0 (no ON SIZE ERROR), and `88 CA-FIRST-PAGE VALUE 1` stops matching.
- why: with more than 63 cards (10+ pages) the screen shows page number 0 and PF7 no longer routes to the already-on-first-page branch — it pages backwards off page "0" from the stored first-card key, compounding into the F10 ENDFILE path; `SUBTRACT 1` likewise wraps 0→9.

### F06 - D8 - severity: medium - ●
- anchor: `app/cbl/COCRDSLC.cbl:736-750` (read keyed on WS-CARD-RID-CARDNUM, account move commented at :739), `app/cbl/COCRDSLC.cbl:465` (screen echoes user-typed CC-ACCT-ID)
- what: 2210-EDIT-ACCOUNT requires and validates an 11-digit account, but 9100-GETCARD-BYACCTCARD reads CARDDAT by card number only — the validated account plays no part in the retrieval.
- why: the detail screen displays the user-typed account next to card data that may belong to a different account; the account edit is dead logic with respect to the read.

### F07 - S2 - severity: medium - ●
- anchor: `app/cbl/COCRDLIC.cbl:320`, `app/cbl/COCRDLIC.cbl:388`, `app/cbl/COCRDLIC.cbl:466`, `app/cbl/COCRDLIC.cbl:522`, `app/cbl/COCRDLIC.cbl:550`, `app/cbl/COCRDSLC.cbl:326`, `app/cbl/COCRDUPC.cbl:464`
- what: every exit/transfer path does `SET CDEMO-USRTYP-USER TO TRUE` unconditionally, overwriting whatever role the caller placed in the commarea.
- why: an ADMIN session ('A') is demoted to 'U' for every downstream program on any path through these three; persisted role state diverges from the signed-on role.

### F08 - S3 - severity: medium - ●
- anchor: `app/cbl/COCRDUPC.cbl:883-907` (1250-EDIT-EXPIRY-MON), `app/cbl/COCRDUPC.cbl:916-943` (1260-EDIT-EXPIRY-YEAR), `app/cbl/COCRDUPC.cbl:92-99` (numeric redefines and 88 ranges)
- what: after the blank test, month/year are tested only via `88 VALID-MONTH (1 THRU 12)` / `88 VALID-YEAR (1950 THRU 2099)` on the `PIC 9(2)`/`9(4)` redefines — no `IS NOT NUMERIC` test precedes them, unlike the account/card/name edits (:740, :784, :824).
- why: non-numeric input (e.g. '3A') leaves invalid data in the numeric redefines, making the range 88 an undefined-behavior comparison — a garbage month/year can slip through and be STRINGed into the card record on update. Confirms D4 candidates COCRDUPC:94 and :98; the validation gap itself is scanner-missed.

### F09 - S3 - severity: medium - ●
- anchor: `app/cbl/COCRDLIC.cbl:327-331`, `app/cbl/COCRDSLC.cbl:274-278`, `app/cbl/COCRDUPC.cbl:396-400`
- what: for any `EIBCALEN > 0` the programs `MOVE DFHCOMMAREA(1:LENGTH OF CARDDEMO-COMMAREA)` plus the prologue slice without ever comparing EIBCALEN to the expected length.
- why: a short commarea delivered by any transferring program makes these fixed-length reference-modified reads run past the actual DFHCOMMAREA (`OCCURS 1 TO 32767 DEPENDING ON EIBCALEN`), ingesting adjacent storage as routing/filter context. Scanner-missed.

### F10 - D7 - severity: low - ●
- anchor: `app/cbl/COCRDLIC.cbl:1304-1318`, `app/cbl/COCRDLIC.cbl:1361-1369`
- what: both backward-browse EVALUATEs branch only WHEN NORMAL/DUPREC vs WHEN OTHER — the forward loop has a dedicated `DFHRESP(ENDFILE)` branch (`app/cbl/COCRDLIC.cbl:1233-1245`), the backward loop has none.
- why: paging up when the window extends past the file's first record raises ENDFILE, which is reported as `File Error: READ on CARDDAT returned RESP ...` instead of a graceful end-of-list message — the user sees a file error on a normal paging operation. Confirms D7 candidates COCRDLIC:1308 and :1361.

### F11 - D1 - severity: low - ●
- anchor: `app/cbl/COCRDSLC.cbl:779-812`
- what: paragraph 9150-GETCARD-BYACCT (read via alternate index CARDAIX) and its EXIT are referenced nowhere — 9000-READ-DATA (:726-730) performs only 9100.
- why: dead routine; also the only user of the DID-NOT-FIND-ACCT-IN-CARDXREF message 88 (`app/cbl/COCRDSLC.cbl:151-152`).

### F12 - D1 - severity: low - ●
- anchor: `app/cbl/COCRDLIC.cbl:1422-1435`, `app/cbl/COCRDLIC.cbl:1441-1454`
- what: SEND-PLAIN-TEXT and SEND-LONG-TEXT in COCRDLIC are performed nowhere (unlike COCRDSLC/COCRDUPC, where SEND-PLAIN-TEXT is reached from their catch-alls).
- why: unreachable debug exits — dead paragraphs.

### F13 - D8 - severity: low - ◐
- anchor: `app/cbl/COCRDLIC.cbl:789-791`
- what: a lone token `I` sits on its own line between `MOVE DFHBMPRO TO CRDSEL4A OF CCRDLIAI` and `ELSE` (verified byte-exact with od).
- why: depending on how the compiler parses it, it either gives the MOVE a second receiver `I` — clobbering the S9(4) COMP subscript variable with an attribute byte — or fails to compile; the effect is not determinable from source alone (presence of the stray token itself is ●), hence ◐.

## Dismissals

- `app/cbl/COCRDLIC.cbl:76`, `app/cbl/COCRDLIC.cbl:86`, `app/cbl/COCRDLIC.cbl:255` - D4 - 7-row screen-limit family (3 members): all OCCURS 7 agree with WS-MAX-SCREEN-LINES VALUE 7 (`app/cbl/COCRDLIC.cbl:177-178`), PERFORM VARYING UNTIL I > 7 (:1099) and both read loops; no overflow path.
- `app/cbl/COCRDLIC.cbl:295`, `app/cbl/COCRDSLC.cbl:245`, `app/cbl/COCRDUPC.cbl:364` - D4 - 3-member family: standard CICS linkage idiom (OCCURS 1 TO 32767 DEPENDING ON EIBCALEN); bounds enforced by CICS, not a loop limit (the adjacent length-check gap is reported as F09).
- `app/cbl/COCRDLIC.cbl:101`, `app/cbl/COCRDLIC.cbl:104` - D4 - unused output-edit declarations (no procedure-division reference; dead storage, noted under D1).
- `app/cbl/COCRDLIC.cbl:139` - D4 - key component never used: the browse passes the 16-byte WS-CARD-RID-CARDNUM with KEYLENGTH 16; the 9(11) acct component is dead.
- `app/cbl/COCRDLIC.cbl:232`, `app/cbl/COCRDLIC.cbl:235` - D4 - 2-member family: WS-CA-FIRST/LAST-CARD-ACCT-ID are written (:1174, :1194, :1213, :1236, :1351) but every read is commented out (:448, :475, :490, :506, :576); dead stores, noted under D8.
- `app/cbl/COCRDLIC.cbl:239` - D4 - 9(1) flag encoding 0/9 for CA-LAST-PAGE-SHOWN/NOT-SHOWN; only ever SET, no arithmetic, cannot overflow.
- `app/cbl/COCRDSLC.cbl:75`, `app/cbl/COCRDSLC.cbl:78`, `app/cbl/COCRDSLC.cbl:81`, `app/cbl/COCRDSLC.cbl:99` - D4 - 4-member family: field-size declarations unused in COCRDSLC logic (reads use the copybook CC-* fields).
- `app/cbl/COCRDSLC.cbl:92` - D4 - CARD-EXPIRAION-DATE-N, a PIC 9(10) redefine of a 'YYYY-MM-DD' string (inherently non-numeric), is never referenced.
- `app/cbl/COCRDUPC.cbl:106`, `app/cbl/COCRDUPC.cbl:112` - D4 - unused output-edit declarations (CARD-ACCT-ID-N, CARD-CARD-NUM-X/N never referenced).
- `app/cbl/COCRDUPC.cbl:109` - D4 - CVV edit fields mirror the record layout (`app/cpy/CVACT02Y.cpy:7`); the defect flowing through them is F01, not the size.
- `app/cbl/COCRDUPC.cbl:123` - D4 - unused numeric redefine of the dashed date, same as COCRDSLC:92.
- `app/cbl/COCRDUPC.cbl:130` - D4 - key component unused: update reads key on card number only (account move commented at :1379).
- `app/cbl/COCRDUPC.cbl:316`, `app/cbl/COCRDUPC.cbl:317` - D4 - CARD-UPDATE-RECORD mirrors CVACT02Y exactly (16/11/3/50/10/1/59 = 150 bytes); the defects are in what gets moved into it (F01, F02), not the limits.
- `app/cpy/CVCRD01Y.cpy:36`, `app/cpy/CVCRD01Y.cpy:39`, `app/cpy/CVCRD01Y.cpy:42` - D4 - 3-member family: numeric redefines used for ZEROS/numeric tests (e.g. `app/cbl/COCRDLIC.cbl:1009`); sizes follow the 11/16/9-digit domain keys, no loop or array bound.
- `app/cbl/COCRDLIC.cbl:572` - D7 - intended default: re-reads forward from WS-CA-FIRST-CARD-NUM and re-sends the map (default refresh for unmatched AID combos); no value swallowed.
- `app/cbl/COCRDLIC.cbl:851`, `app/cbl/COCRDLIC.cbl:863` - D7 - 2-member family: display defaults echoing CDEMO-ACCT-ID/CDEMO-CARD-NUM when no edit flag and value ≠ 0; intended screen-restore.
- `app/cbl/COCRDLIC.cbl:920` - D7 - default message suppression (SET WS-NO-INFO-MESSAGE); cosmetic, no wrong continuation.
- `app/cbl/COCRDLIC.cbl:1108` - D7 - WHEN OTHER for invalid row-select codes sets INPUT-ERROR, flags the row and 'INVALID ACTION CODE'; errors surfaced, opposite of silent.
- `app/cbl/COCRDLIC.cbl:1222` - D7 - lookahead-read WHEN OTHER exits the loop and surfaces WS-FILE-ERROR-MESSAGE; loud.
- `app/cbl/COCRDLIC.cbl:1246` - D7 - main READNEXT error path: ENDFILE handled separately at :1233, errors surfaced via WS-FILE-ERROR-MESSAGE.
- `app/cbl/COCRDSLC.cbl:373` - D7 - catch-all for corrupted context (both defined CDEMO-PGM-CONTEXT values 0/1 covered by earlier WHENs) terminates loudly with 'UNEXPECTED DATA SCENARIO' plain text; the abend fields it sets are dead stores (D8 note).
- `app/cbl/COCRDSLC.cbl:522` - D7 - cursor-position default (-1 to ACCTSIDL); UI default.
- `app/cbl/COCRDSLC.cbl:762` - D7 - read error path sets INPUT-ERROR + DID-NOT-FIND-ACCTCARD-COMBO / WS-FILE-ERROR-MESSAGE; surfaced.
- `app/cbl/COCRDSLC.cbl:800` - D7 - error-surfacing branch, but the whole routine 9150 is dead code (F11).
- `app/cbl/COCRDUPC.cbl:535` - D7 - WHEN OTHER is the intended main processing path (1000-PROCESS-INPUTS / 2000-DECIDE-ACTION / 3000-SEND-MAP).
- `app/cbl/COCRDUPC.cbl:999` - D7 - WHEN OTHER = none of the three failure 88s set, i.e. update succeeded → OKAYED-AND-DONE; correct success default after 9200's explicit RESP checks (:1441, :1488).
- `app/cbl/COCRDUPC.cbl:1019` - D7 - catch-all abends loudly (ABEND-ROUTINE, ABCODE '9999', message sent first); not a silent swallow.
- `app/cbl/COCRDUPC.cbl:1124` - D7 - defensive default echoing OLD details for any state byte not in {LOW,SPACES,S,E,N,C,L,F}; unreachable in normal flow.
- `app/cbl/COCRDUPC.cbl:1200` - D7 - defensive field-attribute default for unknown state; all defined states hit earlier WHENs.
- `app/cbl/COCRDUPC.cbl:1233` - D7 - cursor-position default (-1 to ACCTSIDL); UI default.
- `app/cbl/COCRDUPC.cbl:1402` - D7 - read error path sets INPUT-ERROR + WS-FILE-ERROR-MESSAGE; surfaced.

## Manual-class notes

**D1 unreachable / dead paths.** Traced every paragraph name against its call sites. Found the dead routine F11 (9150-GETCARD-BYACCT, COCRDSLC) and the dead paragraphs F12 (SEND-PLAIN-TEXT, SEND-LONG-TEXT, COCRDLIC). Below finding threshold, dead storage noted: WS-UCTRANS (`app/cbl/COCRDUPC.cbl:47-48`, never referenced); unused output-edit declarations — CARD-ACCT-ID-X/N and CARD-CVV-CD-X/N in `app/cbl/COCRDLIC.cbl:99-104`, the full CICS-OUTPUT-EDIT-VARS block in `app/cbl/COCRDSLC.cbl:73-92` except CARD-EXPIRAION-DATE-X (used at :477-478), and CARD-ACCT-ID-N/CARD-CARD-NUM-X/N/CARD-NAME-EMBOSSED-X/CARD-STATUS-X in `app/cbl/COCRDUPC.cbl:104-114` (CARD-CVV-CD-X/N excepted — used by F01's chain). COCRDSLC's WHEN OTHER is reachable only via a corrupted CDEMO-PGM-CONTEXT byte (both defined values covered). No other unreachable branch found in this packet.

**D6 loop-tail / last-record loss.** Examined both browse loops in COCRDLIC end to end. Found F04: the backward browse discards the first READPREV record (off-by-one on the first iteration) — the only loop-tail defect. The forward loop tails correctly: ENDFILE handled in-loop (:1233-1245), partial pages display all fetched rows, and the lookahead record is retained as the next-page start key (:1197-1214). Secondary observation, below threshold and ◐: after a lookahead-read error (:1222-1231), CA-NEXT-PAGE-EXISTS stays TRUE while WS-CA-LAST-CARD-NUM still points at the 7th (already-displayed) row, so a later PF8 would page down and re-show that row as the first of the next page — requires a transient file error first. No control-break/aggregation logic exists in this unit (detail/update programs read single records).

**D8 dead or contradictory logic.** Found F01 (update rebuilds the record from a partial copy instead of updating the fetched one — CVV wiped), F06 (account filter validated but dead with respect to the read), F13 (stray `I` token). Below threshold, also noted: duplicate WHEN `CCARD-AID-PFK07 AND CA-FIRST-PAGE` (`app/cbl/COCRDLIC.cbl:439-445` — both WHENs share the same statement block, harmless redundancy); duplicate operand `CRDNAMEO OF CCRDUPAO` twice in one MOVE (`app/cbl/COCRDUPC.cbl:1101-1102`); dead stores WS-CA-FIRST/LAST-CARD-ACCT-ID (see D4 dismissal); row-1 attribute inconsistencies vs rows 2-7 in 1250-SETUP-ARRAY-ATTRIBS (DFHBMPRF vs DFHBMPRO and the missing `MOVE -1 TO CRDSEL1L`, `app/cbl/COCRDLIC.cbl:751-762`); copy-paste comment "Must be 1 to 12" in the year edit (`app/cbl/COCRDUPC.cbl:927-928`); dead abend-field stores in COCRDSLC's catch-all (:374-376); and the `GO TO 9200-WRITE-PROCESSING-EXIT` out of the inner PERFORM range plus double EXIT at `app/cbl/COCRDUPC.cbl:1518-1522` — control lands on the outer paragraph's EXIT (functional, but fragile).

**S2 actions with no authorization check.** Found F03 (no role check anywhere: COCRDLIC's header promises admin-scoped listing, but CDEMO-USER-TYPE is never read; list exposes full PANs, detail and update have no check at all) and F07 (the role flag is actively clobbered to 'U' on all seven exit/transfer paths). Also examined CDEMO-USER-ID (`app/cpy/COCOM01Y.cpy:25`) — never referenced by any of the three programs; the CSUSR01Y user data copied in (:285, :227, :346) feeds no authorization decision in this unit.
