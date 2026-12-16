# user-administration.j1 - unit: user-administration

Judge packet for Lens 1 (anomaly hunt), unit `user-administration`. Stack profile: cobol, jcl, sql — this unit's packet files are all CICS COBOL + BMS maps + copybooks, so the classes instantiate as: D4 = OCCURS bounds vs subscript capacity vs validated count; D5 = 2-digit-year truncation/display; D7 = `WHEN OTHER` branches and ignored RESP/RESP2 return codes; S1 = plaintext credentials in source/screens/storage; S2 = user-administration transactions reachable without any role check. All eleven packet files were read end to end (COADM01C.cbl, COUSR00C.cbl–COUSR03C.cbl, COADM02Y.cpy, COADM01.bms, COUSR00.bms–COUSR03.bms; 3,233 lines), plus the includes needed to judge (`COCOM01Y`, `CSUSR01Y`, `CSDAT01Y`). No unit analysis exists for this unit (Protocol A scope); findings are from sources only and describe AS-IS behavior.

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 | 20 | 2 | 18 | 0 | F01 (family: `COADM02Y.cpy:22`, `COADM02Y.cpy:56`) |
| D5 | 15 | 15 | 0 | 0 | F02 (15-member family) |
| D7 | 23 | 1 | 22 | 0 | F06 (+ scanner-missed F03, F04, F05, F07) |
| S1 | 2 | 1 | 1 | 0 | F09 (+ scanner-missed F08) |
| D1 | 0 | 0 | 0 | 1 | F12 |
| D6 | 0 | 0 | 0 | 1 | F13 |
| D8 | 0 | 0 | 0 | 5 | F14, F15, F16, F17, F18 |
| S2 | 0 | 0 | 0 | 2 | F10, F11 |

Scanned-candidate totals: 60 judged (19 confirmed, 41 dismissed); manual classes: 9 findings. 18 findings total.

## Findings

### F01 - D4 - severity: low - ●
- anchor: `app/cpy/COADM02Y.cpy:56` (family: `CDEMO-ADMIN-OPT OCCURS 9 TIMES`)
- anchor: `app/cpy/COADM02Y.cpy:22` (family: `CDEMO-ADMIN-OPT-COUNT PIC 9(02) VALUE 6`)
- anchor: `app/cbl/COADM01C.cbl:254-263` (EVALUATE tops out at WHEN 10, `WHEN OTHER` at :262)
- anchor: `app/bms/COADM01.bms:80-139` (map defines 12 slots, OPTN001–OPTN012)
- what: the admin-menu option stack has three disagreeing capacities: the table holds `OCCURS 9` (:56) with `COUNT 6` (:22), the map reserves 12 option rows, and BUILD-MENU-OPTIONS' EVALUATE handles only WS-IDX 1–10 (:254-261).
- why: latent, not live: WS-OPTION is validated (numeric, ≤ COUNT, ≠ ZEROS) at `app/cbl/COADM01C.cbl:131-138` and the ERR-FLG gate at :140 precedes the :141 subscript, and the build loop is bounded by COUNT (:231-232), so nothing overflows at COUNT=6. Raising COUNT to 10 makes :238 read `CDEMO-ADMIN-OPT-NAME(10)` past `OCCURS 9` (out-of-bounds read); raising it to 11–12 leaves map rows dead (F12). Documented limit for parity: table capacity 9, displayable 10, reserved 12.

### F02 - D5 - severity: low - ●
- anchor: `app/cbl/COADM01C.cbl:216` (primary, year truncation)
- anchor: `app/cbl/COADM01C.cbl:218` (family: move to screen)
- anchor: `app/cbl/COUSR00C.cbl:573-575` (family, same two-step pattern)
- anchor: `app/cbl/COUSR01C.cbl:225-227` (family)
- anchor: `app/cbl/COUSR02C.cbl:307-309` (family)
- anchor: `app/cbl/COUSR03C.cbl:254-256` (family)
- anchor: `app/bms/COADM01.bms:51` (family: `INITIAL='mm/dd/yy'`)
- anchor: `app/bms/COUSR00.bms:51` (family)
- anchor: `app/bms/COUSR01.bms:51` (family)
- anchor: `app/bms/COUSR02.bms:51` (family)
- anchor: `app/bms/COUSR03.bms:51` (family)
- what: every screen header date is presented as mm/dd/yy: each POPULATE-HEADER-INFO truncates the 4-digit year from `FUNCTION CURRENT-DATE` (`WS-CURDATE-YEAR PIC 9(04)`, `app/cpy/CSDAT01Y.cpy:20`) via `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` and moves the 2-digit form to CURDATEO; the CURDATE map fields are 8 bytes with INITIAL='mm/dd/yy'.
- why: display-only: CURDATE is ASKIP/protected on all five maps and CURDATEO is rewritten before every SEND; the 2-digit form never enters storage, comparison, or arithmetic, so there is no century-window defect — the century is lost at the UI only. All 15 candidates form this one family (identical verdict to menu-navigation F02 for the same pattern in COMEN01C).

### F03 - D7 - severity: medium - ●
- anchor: `app/cbl/COADM01C.cbl:194-200`
- anchor: `app/cbl/COUSR00C.cbl:551-557`
- anchor: `app/cbl/COUSR01C.cbl:203-209`
- anchor: `app/cbl/COUSR02C.cbl:285-291`
- anchor: `app/cbl/COUSR03C.cbl:232-238`
- what: all five `EXEC CICS RECEIVE ... MAP` commands capture `RESP(WS-RESP-CD)` / `RESP2(WS-REAS-CD)` and no program ever tests those values for the RECEIVE; processing continues on the received AI map regardless of the command's outcome.
- why: ignored return code — the literal D7 instantiation for CICS COBOL. Under edge conditions (e.g. MAPFAIL) the programs evaluate EIBAID and the AI fields on stale/garbage input instead of reporting the failure. In COADM01C `WS-RESP-CD`/`WS-REAS-CD` are never read at all; in the CU* programs the next file command simply overwrites them. Scanner missed it (it flags `WHEN OTHER` only); same class as menu-navigation F05 for COMEN01C.

### F04 - D7 - severity: medium - ◐
- anchor: `app/cbl/COUSR00C.cbl:592` (primary: `* GTEQ` commented out)
- anchor: `app/cbl/COUSR00C.cbl:586-595` (STARTBR)
- anchor: `app/cbl/COUSR00C.cbl:600-606` (NOTFND reported as top-of-page)
- anchor: `app/cbl/COUSR00C.cbl:218-222` (LOW-VALUES browse key on empty search)
- what: STARTBR-USER-SEC-FILE positions the USRSEC browse with the GTEQ option commented out (:592); PROCESS-ENTER-KEY seeds SEC-USR-ID with LOW-VALUES when the search field is empty (:218-222), and the STARTBR NOTFND branch (:600-606) reports any miss as the benign "You are at the top of the page..." and sends an empty list.
- why: the pagination code is written as if GTEQ were active (it repositions on USRID-FIRST/LAST and skips one record at :288-290), but under the CICS default (no GTEQ) a browse is positioned only by an equal key; no USRSEC record has key X'00'×8, so first entry, empty search, and prefix searches can yield NOTFND — misreported as top-of-page with no rows shown instead of a list. ◐: the consequence depends on CICS STARTBR default-match semantics, which are not verifiable from the workspace sources; needs a runtime check.

### F05 - D7 - severity: medium - ●
- anchor: `app/cbl/COUSR03C.cbl:188-192` (primary: READ at :190, unconditional DELETE at :191)
- anchor: `app/cbl/COUSR03C.cbl:305-311` (DELETE without RIDFLD)
- anchor: `app/cbl/COUSR03C.cbl:329-336` (resulting WHEN OTHER path)
- what: DELETE-USER-INFO performs READ-USER-SEC-FILE and then unconditionally PERFORMs DELETE-USER-SEC-FILE — there is no `IF NOT ERR-FLG-ON` recheck between the two, although the READ's failure branch sets the flag; the DELETE itself omits RIDFLD, so it deletes "the record read for update in this task".
- why: ignored return code: when the READ fails (NOTFND for a typed-in unknown ID), the handler has already sent "User ID NOT found..." and set ERR-FLG, but the delete still runs; with no successfully-read record in the task the RIDFLD-less DELETE fails and surfaces as the contradictory "Unable to Update User..." message (F06) — the program relies on CICS to stop it instead of on its own flag. Contrast: PROCESS-ENTER-KEY in the same file does recheck at `app/cbl/COUSR03C.cbl:164`.

### F06 - D7 - severity: low - ●
- anchor: `app/cbl/COUSR03C.cbl:329-336`
- what: the WHEN OTHER branch of DELETE-USER-SEC-FILE reports "Unable to Update User..." on the delete screen.
- why: contradictory message text on the error path of a DELETE (sibling branches say "has been deleted ..." / "User ID NOT found..."); the user-facing diagnostic names the wrong operation. Cosmetic but user-visible on any delete failure, so it stays a finding rather than a dismissal.

### F07 - D7 - severity: medium - ●
- anchor: `app/cbl/COUSR02C.cbl:215-237` (primary: no recheck between READ at :217 and comparisons at :219-234)
- anchor: `app/cbl/COUSR02C.cbl:360-366` (the REWRITE that follows)
- anchor: `app/cbl/COUSR02C.cbl:166` (contrast: PROCESS-ENTER-KEY rechecks ERR-FLG after its READ)
- what: UPDATE-USER-INFO performs READ-USER-SEC-FILE and continues straight into the four field comparisons and the REWRITE dispatch with no ERR-FLG recheck after the READ.
- why: after a NOTFND read (unknown user ID typed after a successful fetch), the handler has sent "User ID NOT found..." and set the flag, yet the program diffs the screen fields against the stale SEC-USER-DATA (spaces on a fresh pseudo-conversational task, so every edited field flags USR-MODIFIED-YES at :219-234) and attempts the REWRITE; the same-task read-for-update rule turns this into a failed REWRITE surfaced as "Unable to Update User..." rather than corruption — but the flag is computed and then ignored on this path, which is the D7 defect. The PF3 path at :111-112 additionally discards that outcome (F18).

### F08 - S1 - severity: critical - ●
- anchor: `app/cbl/COUSR01C.cbl:154-159` (primary: `MOVE PASSWDI OF COUSR1AI TO SEC-USR-PWD` at :157)
- anchor: `app/cbl/COUSR01C.cbl:240-248` (WRITE to USRSEC)
- anchor: `app/cbl/COUSR02C.cbl:227-230` (plaintext compare and copy-back)
- anchor: `app/cbl/COUSR02C.cbl:360-366` (REWRITE)
- anchor: `app/cpy/CSUSR01Y.cpy:21` (`SEC-USR-PWD PIC X(08)`)
- what: user administration stores and compares passwords in plaintext: COUSR01C moves PASSWDI unchanged into SEC-USR-PWD and WRITEs it to USRSEC; COUSR02C diffs `PASSWDI OF COUSR2AI NOT = SEC-USR-PWD` and REWRITEs the same plaintext field.
- why: credentials stored unencrypted — the S1 definition; no hashing/encoding exists anywhere in the unit, so the USRSEC KSDS (seeded by `app/jcl/DUSRSECJ.jcl:35-44`, anchored by authentication-and-session.j1) yields every password to anyone who can dump the file. The scanner flagged only the BMS "Password:" labels; the storage/compare path is the real exposure.

### F09 - S1 - severity: high - ●
- anchor: `app/cbl/COUSR02C.cbl:169-171` (primary: `MOVE SEC-USR-PWD TO PASSWDI OF COUSR2AI` then SEND)
- anchor: `app/bms/COUSR02.bms:129-134` (PASSWD field: `ATTRB=(DRK,FSET,UNPROT)`, LENGTH=8)
- anchor: `app/cbl/COUSR02C.cbl:272-278` (the SEND of the populated map)
- what: the update screen pre-populates the password field with the stored plaintext password and sends it to the terminal; the field is DRK (dark), so it is not visually displayed.
- why: DRK suppresses display but does not suppress transmission: the stored secret is written to the 3270 buffer on every fetch and echoed back in the inbound data stream on the next key press, so it is recoverable from a session trace/capture — the update screen round-trips a credential that should never leave the file, and shows the plaintext password to the operator's terminal.

### F10 - S2 - severity: critical - ●
- anchor: `app/cbl/COADM01C.cbl:5` (the claim: "Admin Menu for Admin users")
- anchor: `app/cbl/COADM01C.cbl:86-109` (entry decision tests only EIBCALEN and CDEMO-PGM-REENTER)
- anchor: `app/cbl/COUSR00C.cbl:110-139` (same shape, user list)
- anchor: `app/cbl/COUSR01C.cbl:78-105` (same shape, user add)
- anchor: `app/cbl/COUSR02C.cbl:90-133` (same shape, user update)
- anchor: `app/cbl/COUSR03C.cbl:90-132` (same shape, user delete)
- anchor: `app/cbl/COUSR01C.cbl:173` (the unit's only mention of the role field — a comment: `* MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE`)
- what: none of the five user-administration programs contains any role/privilege check: the commarea carries `CDEMO-USER-TYPE` with 88s `CDEMO-USRTYP-ADMIN`/'U' (`app/cpy/COCOM01Y.cpy:26-28`, COPY'd by all five), and it is referenced zero times — grep over the packet shows the sole occurrence is the commented-out move at COUSR01C.cbl:173.
- why: whatever routing the signon/menu layer performs, nothing here re-validates the role: the admin menu, user list, user add, user update, and user delete all admit any task that arrives with any commarea (the only gate is EIBCALEN ≠ 0), so any path that reaches CA00/CU00–CU03 with a commarea can enumerate users and add/update/delete USRSEC records — including changing SEC-USR-TYPE to 'A' (privilege escalation). The customer menu at least attempts a type gate (menu-navigation F12); this unit, whose entire purpose is privilege administration, has none.

### F11 - S2 - severity: high - ●
- anchor: `app/cbl/COUSR01C.cbl:142-158` (primary: user type validated only as non-empty, then stored)
- anchor: `app/cbl/COUSR02C.cbl:204-234` (same on update)
- anchor: `app/bms/COUSR01.bms:146-150` (hint: '(A=Admin, U=User)')
- anchor: `app/bms/COUSR02.bms:150-154` (same hint)
- what: the user-type field — the byte that decides ADMIN ('A') vs USER ('U') in USRSEC — is validated only as "not empty" on both the add (:142-147) and update (:204-209) screens; any single character is stored into SEC-USR-TYPE / REWRITEd.
- why: the '(A=Admin, U=User)' text is a map hint, not a check: add/update will store arbitrary type values or mint a new 'A' admin, so the privilege marker's integrity depends entirely on who can reach the screen (F10) — the privilege-assignment path has neither a role check nor a value check.

### F12 - D1 - severity: low - ●
- anchor: `app/bms/COADM01.bms:130-139` (primary: OPTN011 and OPTN012)
- anchor: `app/cbl/COADM01C.cbl:254-263` (EVALUATE has no branch above WHEN 10)
- anchor: `app/cbl/COADM01C.cbl:231-232` (loop bounded by CDEMO-ADMIN-OPT-COUNT)
- what: the admin-menu map defines 12 option slots, but BUILD-MENU-OPTIONS' EVALUATE has no producer above WHEN 10 and the loop is bounded by COUNT (6), so OPTN011/OPTN012 can never display anything.
- why: dead map fields — two screen rows reserved with no code path that can write them; documents the count/slots/OCCURS disagreement (F01) for parity.

### F13 - D6 - severity: medium - ●
- anchor: `app/cbl/COUSR00C.cbl:354-372` (primary: the page-number adjustment at :362-372 sits inside `IF USER-SEC-NOT-EOF`)
- anchor: `app/cbl/COUSR00C.cbl:245` (NEXT-PAGE-YES set before the call, never cleared on the EOF path)
- anchor: `app/cbl/COUSR00C.cbl:248-255` (the "already at the top" guard that becomes unreachable)
- anchor: `app/cbl/COUSR00C.cbl:388-389` (USRID-FIRST refreshed only when row 1 populates)
- anchor: `app/cbl/COUSR00C.cbl:434-435` (USRID-LAST refreshed only when row 10 populates)
- what: in PROCESS-PAGE-BACKWARD, when the fill loop hits top-of-file (READPREV ENDFILE), the :362-372 block is skipped entirely, so CDEMO-CU00-PAGE-NUM is never decremented (never reaches 1), NEXT-PAGE-YES stays set, and USRID-FIRST/LAST keep their stale values on partial pages.
- why: first-record edge of the browse loop, asymmetric with the forward tail (:317-323, which does adjust on EOF): once PAGE-NUM > 1, repeated PF7 re-browses from the stale USRID-FIRST and re-displays the same top-of-file records under a frozen page number, the "You are already at the top of the page..." message is unreachable, and the user can land on an entirely empty list labeled with the old page number. No record data is lost or skipped, but the pagination state is wrong at the loop's first-record boundary.

### F14 - D8 - severity: medium - ●
- anchor: `app/cbl/COUSR01C.cbl:90-103` (primary: EIBAID EVALUATE handles only DFHENTER/DFHPF3/DFHPF4)
- anchor: `app/bms/COUSR01.bms:159` (footer: 'ENTER=Add User  F3=Back  F4=Clear  F12=Exit')
- what: COUSR01C has no DFHPF12 handler while its own screen footer advertises F12=Exit.
- why: advertised function with no handler: pressing F12 falls into WHEN OTHER and produces "Invalid key..." instead of exiting — the operator must exit via F3 (Back). Contradiction between the map's documented keys and the program's key handling (the sibling screens COUSR02C/COUSR03C do implement DFHPF12 at `app/cbl/COUSR02C.cbl:124-126` and `app/cbl/COUSR03C.cbl:123-125`).

### F15 - D8 - severity: low - ●
- anchor: `app/cbl/COUSR00C.cbl:52` (`WS-REC-COUNT`)
- anchor: `app/cbl/COUSR00C.cbl:54` (`WS-PAGE-NUM`)
- anchor: `app/cbl/COUSR00C.cbl:56-64` (`WS-USER-DATA` / `USER-REC OCCURS 10 TIMES` and subfields)
- what: WS-REC-COUNT, WS-PAGE-NUM, and the whole WS-USER-DATA/USER-REC array (USER-SEL/USER-ID/USER-NAME/USER-TYPE) are declared and never referenced.
- why: dead storage (grep-verified: only the declarations exist); the live pagination state is CDEMO-CU00-PAGE-NUM and the map fields — POPULATE-USER-DATA/INITIALIZE-USER-DATA write the map rows directly, never the array.

### F16 - D8 - severity: low - ●
- anchor: `app/cbl/COADM01C.cbl:39`
- what: `WS-USRSEC-FILE PIC X(08) VALUE 'USRSEC  '` is declared and never referenced — COADM01C performs no file access at all.
- why: dead storage whose name promises a security-file lookup that never happens: the admin menu never consults USRSEC for the signed-on user's type (same pattern as menu-navigation F10 for COMEN01C), which is what makes the missing role check (F10) total rather than partial.

### F17 - D8 - severity: low - ●
- anchor: `app/cbl/COUSR03C.cbl:45-47` (`WS-USR-MODIFIED` + 88s)
- anchor: `app/cbl/COUSR03C.cbl:85` (`SET USR-MODIFIED-NO TO TRUE`, its only write)
- what: WS-USR-MODIFIED and its 88s are declared and set to NO at MAIN-PARA, then never read and never set YES — the delete flow (READ then DELETE) contains no modified-detection logic at all.
- why: dead flag carried over from COUSR02C (where the twin flag is live at `app/cbl/COUSR02C.cbl:215-243`); copy-paste residue with no functional effect.

### F18 - D8 - severity: low - ●
- anchor: `app/cbl/COUSR02C.cbl:111-119` (primary: PF3 performs UPDATE-USER-INFO then XCTLs with no ERR-FLG check)
- anchor: `app/cbl/COUSR02C.cbl:179-213` (UPDATE-USER-INFO's validation branches set the flag and send)
- what: the PF3 branch performs UPDATE-USER-INFO and then unconditionally XCTLs back to the menu without checking WS-ERR-FLG, although a failed validation inside UPDATE-USER-INFO has already set the flag and sent an error screen.
- why: flag set but its result ignored on the exit path: a rejected save (e.g. a blanked field) flashes the validation message and immediately lands on the admin menu (which sends with ERASE, `app/cbl/COADM01C.cbl:182-187`), so the user never learns why the save was rejected and the pending changes are silently dropped.

## Dismissals

- `app/cbl/COADM01C.cbl:69`, `app/cbl/COUSR00C.cbl:92`, `app/cbl/COUSR01C.cbl:65`, `app/cbl/COUSR02C.cbl:76`, `app/cbl/COUSR03C.cbl:76` - D4 - family of 5: canonical CICS `DFHCOMMAREA` declaration (`OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN`), the standard maximum-commarea idiom; its only use is guarded by an `EIBCALEN = 0` test in each program, not a program-imposed limit with an overflow.
- `app/cbl/COADM01C.cbl:46` - D4 - `WS-OPTION PIC 9(02)`: bounded by the :131-138 validation (numeric, ≤ CDEMO-ADMIN-OPT-COUNT, ≠ ZEROS) before the :141 subscript, with the :140 ERR-FLG gate re-checking — unlike COMEN01C (menu-navigation F01), there is no unguarded subscript here.
- `app/cbl/COUSR00C.cbl:57` - D4 - the `USER-REC OCCURS 10 TIMES` array is never referenced (dead storage, F15); the live page limit is the literal 10 at :293/:300/:352 matching the map's 10 rows (`app/bms/COUSR00.bms:153-442`) — a consistent pagination bound, no overflow.
- `app/cbl/COUSR00C.cbl:70`, `app/cbl/COUSR02C.cbl:53`, `app/cbl/COUSR03C.cbl:53` - D4 - family of 3: `CDEMO-CU00/CU02/CU03-PAGE-NUM PIC 9(08)` — page counter incremented once per page view; overflow (10^8 pages) unreachable; nothing bounds a loop or array on it.
- `app/cpy/COADM02Y.cpy:21` - D4 - commented-out prior `VALUE 4` (`*` in column 7); a comment, not code — evidence of the 4→6 evolution already folded into F01's context.
- `app/cpy/COADM02Y.cpy:26`, `app/cpy/COADM02Y.cpy:31`, `app/cpy/COADM02Y.cpy:36`, `app/cpy/COADM02Y.cpy:41`, `app/cpy/COADM02Y.cpy:46`, `app/cpy/COADM02Y.cpy:50` - D4 - family of 6: `FILLER PIC 9(02) VALUE 1..6` are the positional row numbers of the option-table data, not bounds (same verdict as menu-navigation's COMEN02Y FILLER family).
- `app/cpy/COADM02Y.cpy:57` - D4 - `CDEMO-ADMIN-OPT-NUM PIC 9(02)` is the per-row display number consumed by the STRING at `app/cbl/COADM01C.cbl:236`; a data field, not a limit.
- `app/cbl/COADM01C.cbl:103` - D7 - `WHEN OTHER` on EIBAID is explicit handling: unexpected AID keys produce the invalid-key message and a resend (:104-106), not a silent guess.
- `app/cbl/COADM01C.cbl:262` - D7 - `WHEN OTHER CONTINUE` is unreachable (loop bounded by COUNT 6, EVALUATE covers 1–10); a defensive no-op that swallows nothing — recorded under D1/F12 context instead.
- `app/cbl/COUSR00C.cbl:132` - D7 - invalid AID key handled with message + resend (:133-136).
- `app/cbl/COUSR00C.cbl:182` - D7 - `WHEN OTHER` is the legitimate "no row selected" default of the selection scan (:183-184 set SPACES and the refresh continues); the expected case, not a fallback guess.
- `app/cbl/COUSR00C.cbl:210` - D7 - invalid selection character explicitly reported ("Invalid selection. Valid values are U and D", :211-214).
- `app/cbl/COUSR00C.cbl:439`, `app/cbl/COUSR00C.cbl:499` - D7 - family of 2: `WHEN OTHER CONTINUE` in POPULATE/INITIALIZE-USER-DATA; WS-IDX is constrained to 1–10 by the calling loops (:293/:300/:347/:352), so the branch is unreachable defensive code.
- `app/cbl/COUSR00C.cbl:607`, `app/cbl/COUSR00C.cbl:641`, `app/cbl/COUSR00C.cbl:675` - D7 - family of 3: `WHEN OTHER` on STARTBR/READNEXT/READPREV sets WS-ERR-FLG, a user message, and a screen send (:608-613, :642-647, :676-681) — explicit error handling, not silent (the NOTFND mapping beside them is judged separately as F04).
- `app/cbl/COUSR01C.cbl:98` - D7 - invalid AID key handled (:99-102).
- `app/cbl/COUSR01C.cbl:148` - D7 - `WHEN OTHER` of the validation EVALUATE TRUE is the all-fields-valid fall-through (:149-150 sets the length modifier and continues); the expected path, not a swallowed value.
- `app/cbl/COUSR01C.cbl:267` - D7 - WRITE failure handled with the user-facing "Unable to Add User..." (:269-273); only the DISPLAY diagnostic is commented out at :268, which weakens ops visibility but is not a silent swallow.
- `app/cbl/COUSR02C.cbl:127` - D7 - invalid AID key handled (:128-130).
- `app/cbl/COUSR02C.cbl:152`, `app/cbl/COUSR02C.cbl:210` - D7 - family of 2: validation fall-through branches (input-accepted path), same pattern as COUSR01C:148.
- `app/cbl/COUSR02C.cbl:346`, `app/cbl/COUSR02C.cbl:383` - D7 - family of 2: READ/REWRITE `WHEN OTHER` branches DISPLAY and set an explicit error + message (:347-352, :384-389).
- `app/cbl/COUSR03C.cbl:126` - D7 - invalid AID key handled (:127-129).
- `app/cbl/COUSR03C.cbl:151`, `app/cbl/COUSR03C.cbl:183` - D7 - family of 2: validation fall-through branches (input-accepted path).
- `app/cbl/COUSR03C.cbl:293` - D7 - READ `WHEN OTHER` handled (DISPLAY + message + send, :294-299).
- `app/bms/COUSR01.bms:125` - S1 - `INITIAL='Password:'` is a prompt label over a DRK (dark) entry field (:126-130); nothing secret is stored in the map — the plaintext exposure of the add flow lives in COUSR01C.cbl:157 and is reported as F08.

## Manual-class notes

**D1 (unreachable/dead paths):** every branch of the five programs' EVALUATEs and IF chains was traced to its writers. One finding: F12 (OPTN011/OPTN012 map slots with no producer). Unreachable-but-defensive, recorded rather than re-filed: the `WHEN OTHER CONTINUE` branches at `app/cbl/COADM01C.cbl:262-263` and `app/cbl/COUSR00C.cbl:439-441`/:499-501 (loop bounds make them dead). Verified reachable: PGMIDERR-ERR-PARA via the HANDLE CONDITION at `app/cbl/COADM01C.cbl:77-79` (XCTL to an undefined program); the `'DUMMY'` guard at `app/cbl/COADM01C.cbl:141` has no producer in the current table but is a deliberate dormant "not installed" fallback (same verdict as menu-navigation F08); the commented-out moves at `app/cbl/COUSR01C.cbl:172-173` are comments, not dead code.

**D6 (loop-tail / last-record loss):** COUSR00C holds the unit's only browse/pagination loops; both directions were read end to end. One finding: F13 (backward first-record edge: page counter/flags not flushed when READPREV hits top-of-file). The forward tail is safe: rows are written straight into map fields as read, the EOF/last-page branches (:308-323) always run ENDBR and the final send (:325-329), and the 11th-record probe (:311) discards only a record that PF8 refetches by USRID-LAST — no last-record loss. Also examined, no loss: on EOF the READNEXT/READPREV handlers send the screen (:640, :674) and the callers send again (:329, :377) — a double send where the second wins, cosmetic; USRID-LAST goes stale on partial pages (:434-435 fires only for row 10) but NEXT-PAGE-NO (:315/:318) blocks PF8, so the stale key is never consumed on the observed paths.

**D8 (dead or contradictory logic):** five findings: F14 (COUSR01C: advertised F12 with no handler), F15 (COUSR00C dead storage: WS-REC-COUNT, WS-PAGE-NUM, USER-REC array), F16 (COADM01C dead WS-USRSEC-FILE), F17 (COUSR03C dead WS-USR-MODIFIED flag), F18 (COUSR02C PF3 ignores the save-failure flag). Also examined and NOT defects: the trailing commarea groups `CDEMO-CU02/CU03-USRID-FIRST/LAST/PAGE-NUM/NEXT-PAGE-FLG` (`app/cbl/COUSR02C.cbl:50-58`, `app/cbl/COUSR03C.cbl:50-58`) are unread alignment placeholders aliasing COUSR00C's CDEMO-CU00-INFO at identical offsets so `CDEMO-CU02/CU03-USR-SELECTED` lines up with `CDEMO-CU00-USR-SELECTED` — layout, not dead logic; PF3 = "Save&&Exit" on COUSR02 matches its footer (`app/bms/COUSR02.bms:163`) — as-is design; COUSR03C's PF3 is plain "Back" and deletes nothing, matching its footer (`app/bms/COUSR03.bms:148`).

**S2 (authorization gaps):** two findings: F10 (no role check anywhere in the unit) and F11 (privilege byte written without value validation). Entry paths were checked in all five programs: EIBCALEN=0 bounces to signon (`app/cbl/COADM01C.cbl:86-88` with the :165-167 default; `app/cbl/COUSR00C.cbl:110-112`; `app/cbl/COUSR01C.cbl:78-80`; `app/cbl/COUSR02C.cbl:90-92`; `app/cbl/COUSR03C.cbl:90-92`), so a bare transid entry cannot reach the screens without a commarea; but with any commarea present nothing re-checks the role: `CDEMO-USER-TYPE`/`CDEMO-USRTYP-ADMIN` is COPY'd into every program and never referenced (grep: the packet's only occurrence is the comment at `app/cbl/COUSR01C.cbl:173`). The unit relies entirely on upstream routing for its privilege boundary, and the add/update screens additionally accept any value into the privilege byte — the two findings compound: reach the screen, set type 'A'.
