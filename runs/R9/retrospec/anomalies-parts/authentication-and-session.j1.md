# authentication-and-session.j1 - unit: authentication-and-session

Stack instantiation used (cobol, jcl, sql): D4 = PIC clause / OCCURS bounds in copybooks and BMS map field lengths; D5 = 2-digit-year assembly for display; D7 = RESP/RESP2 captured after EXEC CICS commands but never tested; S1 = cleartext credential fields and literals in COBOL copybooks / JCL plus plaintext comparison; D1 = dead declarations and commented COPY; D6 = control-break / EOF flush (absent here — the program has no loops); D8 = flags set but never read, dead data; S2 = role carried in trusted inter-program state (XCTL commarea).

## Coverage

| class | candidates | confirmed | dismissed | manual findings | verdict |
|---|---|---|---|---|---|
| D4 | 27 | 0 | 27 | 1 (scanner-missed) | F02 |
| D5 | 6 | 5 | 1 | 0 | F03 (family) |
| D7 | 3 | 0 | 3 | 1 (excavation marker) | F04 |
| S1 | 2 | 1 | 1 | 1 (excavation marker) | F05, F06 |
| D1 | 0 | - | - | 1 | F01 |
| D6 | 0 | - | - | 0 | none found in this packet |
| D8 | 0 | - | - | 2 | F08, F09 |
| S2 | 0 | - | - | 1 | F07 |

Scanned candidates: 38 judged (6 confirmed, 32 dismissed — D5's 5 confirmed candidates collapse into the single family finding F03; S1's 1 confirmed candidate anchors F05). Excavation `▲ anomaly-candidate:` markers judged: 7 (analysis.md ×6, flows.md ×1), all confirmed and folded into F01, F04, F05, F06, F07, F08.

## Findings

### F01 - D1 - severity: low - ●
- anchor: `app/cbl/COSGN00C.cbl:64-67` (also `app/cbl/COSGN00C.cbl:80`, `app/cbl/COSGN00C.cbl:59`)
- what: the linkage declaration `01 DFHCOMMAREA / 05 LK-COMMAREA PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` is never referenced — the program tests only the EIB field `EIBCALEN`; `*COPY DFHATTR.` is commented out.
- why: dead declaration / dead code with no runtime effect; the linkage section is the canonical CICS commarea template, so a rewrite must keep the boilerplate (or consciously drop it), and no statement ever reads incoming commarea contents.

### F02 - D4 - severity: low - ●
- anchor: `app/bms/COSGN00.bms:156-160` (also `app/bms/COSGN00.bms:175-180`, `app/cbl/COSGN00C.cbl:45-46`, `app/cpy/CSUSR01Y.cpy:21`, `app/cpy/COCOM01Y.cpy:25`)
- what: every credential field in the unit is capped at 8 characters — map input fields `USERID`/`PASSWD` `LENGTH=8`, working storage `WS-USER-ID`/`WS-USER-PWD` `PIC X(08)`, stored `SEC-USR-PWD PIC X(08)`, commarea `CDEMO-USER-ID PIC X(08)`.
- why: nothing overflows (BMS bounds typing to the 8-char field, so a longer password cannot even be entered), but the cap bounds the effective credential space at 8 characters — a limit the security assessment and any bug-for-bug rewrite must preserve; scanner missed it because it is a map attribute, not a PIC literal.

### F03 - D5 - severity: low - ●
- what: the sign-on screen date is assembled as `mm/dd/yy` — the century is dropped by `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY` and the 8-byte group moved to `CURDATEO`.
- why: display-only 2-digit year; no century window, pivot or date arithmetic anywhere in the unit (the 4-digit `WS-CURDATE-YEAR` exists but is discarded for the screen) — cosmetic century ambiguity on screen, and a rewrite must reproduce `mm/dd/yy` for parity.
- family (5 candidates confirmed here): `app/bms/COSGN00.bms:51`, `app/cbl/COSGN00C.cbl:188`, `app/cbl/COSGN00C.cbl:190`, `app/cpy/CSDAT01Y.cpy:30`, `app/cpy/CSDAT01Y.cpy:35` (member `app/cbl/COSGN00C.cbl:186-190` is the assembly block).

### F04 - D7 - severity: medium - ●
- anchor: `app/cbl/COSGN00C.cbl:110-115` (also `app/cbl/COSGN00C.cbl:117-130`, `app/cbl/COSGN00C.cbl:198-204`)
- what: `EXEC CICS RECEIVE MAP` captures `RESP(WS-RESP-CD) RESP2(WS-REAS-CD)` but no statement tests them; no EXEC CICS command in the program checks RESP at all (`SEND`, `ASSIGN`, `XCTL` neither capture nor test).
- why: on a failed RECEIVE (e.g. `MAPFAIL` when ENTER arrives with no modified data) validation silently proceeds on stale/low-value map contents and the user sees `'Please enter User ID ...'` instead of the real condition — a silent fallback onto an assumption; correctness risk under edge conditions, recoverable by re-entry. (Excavation marker, scanner-missed by the WHEN-OTHER scan.)

### F05 - S1 - severity: critical - ●
- anchor: `app/cbl/COSGN00C.cbl:223` (also `app/cpy/CSUSR01Y.cpy:21`, `app/jcl/DUSRSECJ.jcl:35-44`, `app/cbl/COSGN00C.cbl:241-246`)
- what: passwords are stored cleartext (`SEC-USR-PWD PIC X(08)`), seeded as string literals in JCL, and authenticated by direct string equality (`IF SEC-USR-PWD = WS-USER-PWD`); every one of the ten seeded accounts carries the literal password `PASSWORD` (admin records `PASSWORD`+`A`, user records `PASSWORD`+`U`), and a wrong password merely re-prompts — no failure counter, delay or lockout exists.
- why: security exposure — anyone reading `USRSEC` (or the JCL in source control) knows every account's password, and unlimited retries make the scheme brute-forceable; combined with F02 (8-char cap) and F06 (case folding) the credential scheme offers effectively no password strength.

### F06 - S1 - severity: medium - ●
- anchor: `app/cbl/COSGN00C.cbl:132-136`
- what: both credentials are folded with `FUNCTION UPPER-CASE` before comparison — `MOVE FUNCTION UPPER-CASE(USERIDI OF COSGN0AI) TO WS-USER-ID CDEMO-USER-ID` and `MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD`.
- why: authentication is case-insensitive: any case permutation of a stored password is accepted, shrinking the effective password keyspace (with the 8-char cap, ≤ 8 characters of a folded alphabet). (Excavation marker, classed S1/S3-adjacent.)

### F07 - S2 - severity: medium - ◐
- anchor: `app/cbl/COSGN00C.cbl:224-240` (also `app/cpy/COCOM01Y.cpy:26-28`, `app/cpy/CSUSR01Y.cpy:22`)
- what: the admin-vs-user routing decision is the single record byte `SEC-USR-TYPE` copied into `CDEMO-USER-TYPE` and handed onward via `XCTL ... COMMAREA(CARDDEMO-COMMAREA)` as the sole session credential; nothing in this unit re-validates the role after the initial password check.
- why: the role is inter-program trust with no second factor — if the downstream menus (`COADM01C`/`COMEN01C`, outside this packet — ○ open question Q2 per the excavation) trust `CDEMO-USER-TYPE` without re-reading `USRSEC`, any program able to reach them with a forged commarea gains admin reach; the within-unit facts are ●, the cross-boundary consequence is ◐.

### F08 - D8 - severity: low - ●
- anchor: `app/cpy/COTTL01Y.cpy:23-24` (also `app/cbl/COSGN00C.cbl:88-90`, `app/cpy/CSMSG01Y.cpy:18-19`)
- what: `CCDA-THANK-YOU PIC X(40) VALUE 'Thank you for using CCDA application... '` is defined in `COTTL01Y` but referenced nowhere; the PF3 exit path uses `CCDA-MSG-THANK-YOU` from `CSMSG01Y` instead.
- why: dead data — two near-duplicate thank-you literals with the `COTTL01Y` one orphaned; rewrite parity: the screen shows the `CSMSG01Y` string. (Excavation marker.)

### F09 - D8 - severity: low - ●
- anchor: `app/cbl/COSGN00C.cbl:43-44` (also `app/cbl/COSGN00C.cbl:110-115`, `app/cbl/COSGN00C.cbl:211-219`)
- what: `WS-REAS-CD` (RESP2) is declared and written by both the `RECEIVE MAP` and the `READ USRSEC` commands but read by no statement.
- why: flag set but never read — dead data; the RESP2 diagnostic is discarded, pairing with F04 (the RESP it accompanies is the one never tested).

## Dismissals

- `app/cbl/COSGN00C.cbl:67` - D4 - canonical CICS commarea linkage template: `EIBCALEN` is CICS-supplied and cannot exceed the commarea actually passed; the array is never referenced (judged as D1 dead code in F01); bounds no loop, array or amount that can overflow.
- `app/cpy/COCOM01Y.cpy:29,33,38,41` - D4 - (4 members) declarative PIC widths of the shared commarea contract, not executable bounds; this unit writes only `CDEMO-USER-ID` (8 bytes from the 8-char map field) and `CDEMO-PGM-CONTEXT` (`MOVE ZEROS`), both within width — nothing overflows.
- `app/cpy/CSDAT01Y.cpy:20-55` - D4 - (22 members: 20,21,22,23,25,26,27,28,29,31,33,35,37,39,41,43,45,47,49,51,53,55) date/time staging field widths; they bound no loop, array or amount, and the `WS-CURDATE-DATA` group (16 bytes) exactly fits the leading 16 bytes of `FUNCTION CURRENT-DATE` (YYYYMMDDHHMMSShh), so the `MOVE` at `app/cbl/COSGN00C.cbl:179` truncates nothing.
- `app/cpy/CSDAT01Y.cpy:43` - D5 - `WS-TIMESTAMP-DT-YYYY` is a 4-digit-year staging field in a group never referenced by `COSGN00C`; no 2-digit handling, no date arithmetic, no defect.
- `app/cbl/COSGN00C.cbl:91` - D7 - `WHEN OTHER` on `EIBAID` sets the error flag, shows `'Invalid key pressed. Please see below...'` (`CCDA-MSG-INVALID-KEY`) and re-sends: explicit user-visible handling, not a silent swallow.
- `app/cbl/COSGN00C.cbl:128` - D7 - `WHEN OTHER CONTINUE` in the `EVALUATE TRUE` guard ladder is the intended pass-through when both fields are non-blank; it is not an error branch and swallows nothing unexpected.
- `app/cbl/COSGN00C.cbl:252` - D7 - `WHEN OTHER` on the READ response sets the error flag and shows `'Unable to verify the User ...'`: explicit error reporting, not a silent fallback.
- `app/bms/COSGN00.bms:174` - S1 - the literal is the on-screen prompt label `'Password    :'`, not a credential value (the field's `INITIAL='________'` at line 180 is an input placeholder, likewise not a secret).

## Manual-class notes

**D1 (unreachable/dead paths).** Verified every discriminating variable and its writers: `EIBAID` is CICS-supplied (ENTER/PF3/other all producible from a 3270 terminal — all three branches of `app/cbl/COSGN00C.cbl:85-95` reachable); the blank-field tests read `USERIDI`/`PASSWDI` fresh from the RECEIVE, so both guard branches at `app/cbl/COSGN00C.cbl:117-130` are reachable; `WS-RESP-CD` is written by the READ at `app/cbl/COSGN00C.cbl:217` before the EVALUATE at 221, so `WHEN 0` and `WHEN 13` are both producible; `IF EIBCALEN = 0` and `IF NOT ERR-FLG-ON` are both satisfiable. One finding: F01 — the linkage commarea declaration is dead (only `EIBCALEN` consumed) and `*COPY DFHATTR.` is commented out.

**D6 (loop-tail / last-record loss).** None found in this packet. `COSGN00C` is pseudo-conversational and contains no iteration of any kind — no `PERFORM UNTIL`/`VARYING`, no read loop, no control-break or aggregation (read end to end; the only file access is one keyed `READ` per task at `app/cbl/COSGN00C.cbl:209-219`), so there is no final group to flush and no off-by-one tail. The JCL steps in `DUSRSECJ` are one-shot batch utilities (`IEFGENER` copy, `IDCAMS` DELETE/DEFINE/REPRO) with no packet-side loop whose tail could be lost.

**D8 (dead or contradictory logic).** Examined every flag and condition pair: `WS-ERR-FLG`/88s are set and read consistently; `WS-RESP-CD` set and read; no duplicate conditions with differing outcomes; no double condition making a branch impossible. Two findings: F08 (`CCDA-THANK-YOU` dead data) and F09 (`WS-REAS-CD` set but never read). Noted, not defects: shared-layout declarations unused *by this program* — `WS-CURDATE-N`/`WS-CURTIME-N`/`WS-TIMESTAMP` (`app/cpy/CSDAT01Y.cpy:23,29,42-55`), the 88s `CDEMO-PGM-ENTER`/`CDEMO-PGM-REENTER` (`app/cpy/COCOM01Y.cpy:30-31`, set implicitly by `MOVE ZEROS TO CDEMO-PGM-CONTEXT` at `app/cbl/COSGN00C.cbl:228`, never tested here) — they are other units' contract data.

**S2 (authorization gaps).** The unit is itself the authentication gate — no `XCTL` happens without the password check at `app/cbl/COSGN00C.cbl:223-240`, and the PF3/invalid-key paths perform no privileged action; the `USRSEC` read leaks nothing to the screen (only password equality is decided, record fields are never displayed). The parked `RETURN ... COMMAREA` cannot be used to inject state: incoming commarea contents are ignored on re-entry (only `EIBCALEN` is tested, `app/cbl/COSGN00C.cbl:80`), so no forged `CDEMO-*` reaches this program's decisions. One finding: F07 — the role is a single type byte handed onward as trusted commarea state with no in-unit re-validation; whether the downstream menus re-check is outside this packet (○, excavation Q2).
