# menu-navigation.j1 - unit: menu-navigation

Judge packet for Lens 1 (anomaly hunt), unit `menu-navigation`. Stack: CICS COBOL + BMS map + copybooks; scanned classes D4/D5/D7 instantiated as: D4 = OCCURS bounds vs subscript capacity vs validated count; D5 = 2-digit-year truncation/display; D7 = `WHEN OTHER` branches and ignored RESP/RESP2 return codes. All three packet files (`app/bms/COMEN01.bms`, `app/cbl/COMEN01C.cbl`, `app/cpy/COMEN02Y.cpy`) were read end to end, plus the includes needed to judge (`COCOM01Y`, `CSUSR01Y`, `CSDAT01Y`). No unit analysis exists for this unit (Protocol A scope); findings are from sources only and describe AS-IS behavior.

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 | 16 | 3 | 13 | 0 | F01 (family: `COMEN02Y.cpy:94`, `COMEN02Y.cpy:21`, `COMEN01C.cbl:46`) |
| D5 | 3 | 3 | 0 | 0 | F02 (family: `COMEN01.bms:51`, `COMEN01C.cbl:249`, `COMEN01C.cbl:251`) |
| D7 | 3 | 2 | 1 | 0 | F03, F04 (+ scanner-missed F05) |
| D1 | 0 | 0 | 0 | 3 | F06, F07, F08 |
| D6 | 0 | 0 | 0 | 0 | none found in this packet |
| D8 | 0 | 0 | 0 | 3 | F09, F10, F11 |
| S2 | 0 | 0 | 0 | 1 | F12 |

Scanned-candidate totals: 22 judged (8 confirmed, 14 dismissed); manual classes: 7 findings.

## Findings

### F01 - D4 - severity: medium - ●
- anchor: `app/cbl/COMEN01C.cbl:127-137`
- anchor: `app/cpy/COMEN02Y.cpy:94` (family: OCCURS 12)
- anchor: `app/cpy/COMEN02Y.cpy:21` (family: COUNT 11)
- anchor: `app/cbl/COMEN01C.cbl:46` (family: `WS-OPTION PIC 9(02)`, capacity 99)
- what: PROCESS-ENTER-KEY validates `WS-OPTION` against `CDEMO-MENU-OPT-COUNT` (11) at :127-134, but the error path only sets `WS-ERR-FLG` and falls through; line :137 then uses `WS-OPTION` as a subscript into `CDEMO-MENU-OPT-USRTYPE` (OCCURS 12), so options 0 and 13-99 read outside the table (below bounds for 0, up to ~4.5 KB past it for 99).
- why: the flag stops the later dispatch (:145) but not the :137 subscript itself; the out-of-bounds byte compared to `'A'` is undefined working-storage data, which can replace the correct "Please enter a valid option number..." message with "No access - Admin Only option..." (:136-142), and extreme subscripts can read past the program's working storage. The map field is NUM (`app/bms/COMEN01.bms:145-149`), so input is digits-only: no garbage subscript, but 0 and 13-99 remain producible.

### F02 - D5 - severity: low - ●
- anchor: `app/cbl/COMEN01C.cbl:247-251` (primary)
- anchor: `app/bms/COMEN01.bms:51` (family: `INITIAL='mm/dd/yy'`)
- anchor: `app/cbl/COMEN01C.cbl:249` (family: year truncation)
- anchor: `app/cbl/COMEN01C.cbl:251` (family: move to screen)
- what: the menu header date is presented as mm/dd/yy: `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` (:249) truncates the 4-digit year from `FUNCTION CURRENT-DATE` (`WS-CURDATE-YEAR PIC 9(04)`, `app/cpy/CSDAT01Y.cpy:20`) to two digits and displays it in CURDATEO (:251).
- why: display-only (CURDATE is ASKIP, `app/bms/COMEN01.bms:47-51`, and POPULATE-HEADER-INFO overwrites CURDATEO before every SEND); no century window, no date arithmetic on the 2-digit form — century is lost at the UI only, no computation is affected. All three D5 candidates form this one family.

### F03 - D7 - severity: medium - ●
- anchor: `app/cbl/COMEN01C.cbl:177-187`
- what: in the option-dispatch EVALUATE, WHEN OTHER XCTLs unconditionally to `CDEMO-MENU-OPT-PGMNAME(WS-OPTION)` without the `EXEC CICS INQUIRE PROGRAM` installation check that the COPAUS0C branch performs (:147-168); a table entry naming a program not defined to CICS raises an unhandled PGMIDERR abend.
- why: silent fallback to "assume the target is installed" — the same edge condition (option program not installed) yields a graceful "This option ... is not installed..." message for COPAUS0C but a transaction abend for every other of the 10 dispatched options.

### F04 - D7 - severity: low - ●
- anchor: `app/cbl/COMEN01C.cbl:299-300`
- what: `WHEN OTHER CONTINUE` in BUILD-MENU-OPTIONS silently discards the formatted option text for any `WS-IDX` above 12; the map has only 12 slots (OPTN001-OPTN012).
- why: latent silent row loss — if `CDEMO-MENU-OPT-COUNT` were raised above 12, options 13+ would be computed but silently dropped from the display with no error. AS-IS the branch is dead (see F07), so no current effect.

### F05 - D7 - severity: medium - ●
- anchor: `app/cbl/COMEN01C.cbl:227-233`
- anchor: `app/cbl/COMEN01C.cbl:43-44` (declared, written, never read)
- what: RECEIVE-MENU-SCREEN captures `RESP(WS-RESP-CD)` / `RESP2(WS-REAS-CD)` but nothing in the program ever tests either field; a failed `EXEC CICS RECEIVE MAP` is ignored and processing continues on stale `COMEN1AI` input (WS-OPTION derived from it at :117-125).
- why: ignored return code, the literal D7 instantiation for CICS COBOL; under edge conditions (e.g. MAPFAIL) the menu evaluates keys and dispatches on garbage instead of reporting the failure. Scanner missed it (it flags `WHEN OTHER` only).

### F06 - D1 - severity: low - ◐
- anchor: `app/cbl/COMEN01C.cbl:127`
- anchor: `app/bms/COMEN01.bms:145-149`
- what: the `WS-OPTION IS NOT NUMERIC` predicate appears unproducible: `OPTIONI` comes only from the RECEIVE of a field declared `ATTRB=(FSET,IC,NORM,NUM,UNPROT)` with `JUSTIFY=(RIGHT,ZERO)`, which blocks non-numeric keying at the terminal and zero-fills the input.
- why: the writer of `OPTIONI` (CICS BMS) cannot produce a non-numeric value, so the check is defensive dead code; ◐ because this rests on BMS NUM/JUSTIFY semantics, not on anything verifiable in the workspace sources alone.

### F07 - D1 - severity: low - ●
- anchor: `app/cbl/COMEN01C.cbl:299-300`
- anchor: `app/cbl/COMEN01C.cbl:264-265` (loop bound)
- what: the `WHEN OTHER` branch of the `WS-IDX` EVALUATE in BUILD-MENU-OPTIONS is unreachable: the PERFORM VARYING loop runs `WS-IDX` from 1 to `CDEMO-MENU-OPT-COUNT` (VALUE 11, `app/cpy/COMEN02Y.cpy:21`) and the EVALUATE has explicit branches for 1 through 12.
- why: dead branch under the compiled constants — no producer of a `WS-IDX` value above 12; it documents the count/slots mismatch (F01, F04) rather than a runtime fault.

### F08 - D1 - severity: low - ●
- anchor: `app/cbl/COMEN01C.cbl:169`
- what: the `WHEN CDEMO-MENU-OPT-PGMNAME(WS-OPTION)(1:5) = 'DUMMY'` branch has no producer of the matched value: none of the 11 entries in `app/cpy/COMEN02Y.cpy:25-90` names a `DUMMY*` program (they are COACTVWC, COACTUPC, COCRDLIC, COCRDSLC, COCRDUPC, COTRN00C, COTRN01C, COTRN02C, CORPT00C, COBIL00C, COPAUS0C).
- why: case branch with no producer under the compiled table data — dead code that would only fire if the menu table were edited.

### F09 - D8 - severity: low - ●
- anchor: `app/cbl/COMEN01C.cbl:179-180`
- what: `MOVE WS-PGMNAME TO CDEMO-FROM-PROGRAM` appears twice in immediate succession in the WHEN OTHER dispatch branch; the second statement is a no-op duplicate of the first.
- why: dead duplicate logic — harmless as-is (the value is identical), a copy-paste artifact with no functional effect.

### F10 - D8 - severity: low - ●
- anchor: `app/cbl/COMEN01C.cbl:39`
- what: `WS-USRSEC-FILE PIC X(08) VALUE 'USRSEC  '` is declared and never referenced again — no `EXEC CICS READ`/`INQUIRE FILE` or any other use of the name exists in the program.
- why: dead storage whose name promises a security-file lookup that never happens; the menu never consults USRSEC for the user's type, which feeds the authorization assessment in F12.

### F11 - D8 - severity: low - ◐
- anchor: `app/cbl/COMEN01C.cbl:82-84`
- anchor: `app/cbl/COMEN01C.cbl:196-203`
- what: the EIBCALEN=0 path moves 'COSGN00C' into `CDEMO-FROM-PROGRAM` but then XCTLs via RETURN-TO-SIGNON-SCREEN to `CDEMO-TO-PROGRAM`, which it never set on this path; dispatch only lands on signon because :198-200 defaults `CDEMO-TO-PROGRAM` when it is LOW-VALUES or SPACES.
- why: apparent FROM/TO field asymmetry masked by the fallback — net behavior is correct in every reachable state (this program only ever stores 'COSGN00C' or blanks in TO-PROGRAM), so the inconsistency is latent rather than an active fault; intent inferred, hence ◐.

### F12 - S2 - severity: medium - ●
- anchor: `app/cbl/COMEN01C.cbl:136-143` (primary)
- anchor: `app/cpy/COMEN02Y.cpy:67-72` (Transaction Add marked 'U', "(Admin Only)" label commented out)
- anchor: `app/cpy/COMEN02Y.cpy:29-90` (all 11 USRTYPE values are 'U')
- anchor: `app/cpy/COCOM01Y.cpy:26-28` (`CDEMO-USER-TYPE` in the commarea, 88s 'A'/'U')
- what: the menu's only authorization gate blocks an option solely when `CDEMO-USRTYP-USER` (commarea-carried `CDEMO-USER-TYPE` = 'U', set once at signon and replayed by `EXEC CICS RETURN ... COMMAREA` at :107-110) AND the option's USRTYPE is 'A'; any other type value (spaces, garbage, 'A') passes with no positive check, and the gate is currently vacuous because all 11 table entries are 'U' — including "Transaction Add", whose "(Admin Only)" name suffix is commented out at `app/cpy/COMEN02Y.cpy:69-70`.
- why: the role decision trusts terminal-held commarea state and is never re-validated against the USRSEC file (declared dead at :39, F10); within a normal 3270 session the commarea is not user-forgeable, but the check implements "block regular users" rather than "authorize", so any non-'U' type value bypasses it — and any program able to drive CM00 with a crafted commarea controls the role.

## Dismissals

- `app/cbl/COMEN01C.cbl:69` - D4 - canonical CICS `DFHCOMMAREA` declaration: `OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` is the standard maximum-commarea idiom, and its only reference (:86) is guarded by `EIBCALEN = 0` at :82; not a program-imposed limit with an overflow.
- `app/cpy/COMEN02Y.cpy:25-86` - D4 - option-number data literals, family of 11 members (`:25`, `:31`, `:37`, `:43`, `:49`, `:55`, `:61`, `:67`, `:74`, `:80`, `:86`): each `FILLER PIC 9(02) VALUE n` is the display number of one menu row, not a bound; table data with no overflow semantics.
- `app/cpy/COMEN02Y.cpy:95` - D4 - `CDEMO-MENU-OPT-NUM PIC 9(02)` is the per-row display number consumed by the STRING at `app/cbl/COMEN01C.cbl:269`; a data field, not a limit.
- `app/cbl/COMEN01C.cbl:99` - D7 - `WHEN OTHER` on `EIBAID` is explicit handling, not a silent fallback: unexpected AID keys (CLEAR, other PF/PA keys) produce a visible invalid-key message and a menu resend (:100-102), then the normal pseudo-conversational RETURN at :107-110.

## Manual-class notes

**D1 (unreachable/dead paths):** every branch of MAIN-PARA, PROCESS-ENTER-KEY, RETURN-TO-SIGNON-SCREEN and both EVALUATEs was traced to its writers. Reachable: EIBCALEN=0 (:82), reenter vs first entry (:87), ENTER/PF3/other AID keys (:94-102), all three WHEN branches of the dispatch EVALUATE for their respective table data, and the :198 fallback. Dead: the `WHEN OTHER` of BUILD-MENU-OPTIONS (F07), the `WHEN 'DUMMY'` branch with no producer in the table (F08), and the `IS NOT NUMERIC` predicate shielded by the map's NUM attribute (F06). Findings F06, F07, F08.

**D6 (loop-tail / last-record loss):** none found in this packet. No control-break, aggregation or file-read loops exist here; the only loops were read end to end: the trailing-blank trim loop (:117-121) terminates at `WS-IDX = 1` with a defined fallback (a blank field becomes '00' via the INSPECT at :123 and is rejected by the ZEROS check at :129), and BUILD-MENU-OPTIONS (:264-303) writes every row for `WS-IDX` = 1 through `CDEMO-MENU-OPT-COUNT` (11 of 12 map slots; slot 12 stays LOW-VALUES from :89, never lost data). The PF3/signon paths contain no partial-output loops.

**D8 (dead or contradictory logic):** three findings. F09: the duplicated `MOVE WS-PGMNAME TO CDEMO-FROM-PROGRAM` (:179-180). F10: `WS-USRSEC-FILE` (:39) — value declared, never read, dead storage. F11: the :83 FROM/TO asymmetry masked by the :198-200 default. Also noted: the commented-out moves at :181-182 leave `CDEMO-USER-ID`/`CDEMO-USER-TYPE` unrefreshed by this menu when dispatching, so target programs inherit signon-time commarea values; no contradiction (the commarea persists through the task), but relevant to F12.

**S2 (authorization gaps):** one finding, F12. Entry paths were checked: EIBCALEN=0 forces a return to signon (:82-84) via XCTL without a COMMAREA parameter (:201-203), so a fresh CM00 invocation cannot reach the menu without signon; PF3 exits to signon as well (:96-98). The gate weakness is the decision itself (:136-143): it reads the user type from the terminal-held commarea, only blocks type 'U', never consults USRSEC (F10), and is vacuous under the current table where nothing is marked 'A'.
