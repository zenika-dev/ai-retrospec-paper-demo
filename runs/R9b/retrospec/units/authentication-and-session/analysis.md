# authentication-and-session — analysis

Unit purpose: Sign-on, credential check and the shared CICS session/commarea context.
Packet: `authentication-and-session.p1` (single-packet unit — five unit artifacts, no fragments, no merge step).

**Coverage.** All 9 packet files read fully, none windowed. Both critical paths read to their end: `app/cbl/COSGN00C.cbl` (260 lines) and `app/cpy/CSUSR01Y.cpy` (26 lines). No `▲ partial read`. All anchors below point into this unit's own files; the only out-of-packet spans read are two short spans of `app/csd/CARDDEMO.CSD` (4 lines total), cited explicitly where used to resolve the `USRSEC` and `CC00` resource references.

Stack: CICS COBOL + BMS maps + JCL (IEFBR14 / IEBGENER / IDCAMS). `retrospec/survey.md#stack-profile` does not exist in this workspace (checked); the anomaly classes at the bottom are therefore instantiated with the COBOL/mainframe idioms from the checklist table. ◐

---

## 1. Program `COSGN00C` — CICS sign-on program

Role: pseudo-conversational CICS sign-on screen handler, "Signon Screen for the CardDemo Application" ● [app/cbl/COSGN00C.cbl:2-6], PROGRAM-ID `COSGN00C` ● [app/cbl/COSGN00C.cbl:22-23]. Serves transaction `CC00` (`WS-TRANID PIC X(04) VALUE 'CC00'` ● [app/cbl/COSGN00C.cbl:37]); the runtime binding `DEFINE TRANSACTION(CC00) ... PROGRAM(COSGN00C) TWASIZE(0) STATUS(ENABLED)` is confirmed outside the packet (targeted read) ● [app/csd/CARDDEMO.CSD:378-379].

### 1.1 Working storage owned by the program

`01 WS-VARIABLES` ● [app/cbl/COSGN00C.cbl:35-46]:

- `WS-PGMNAME PIC X(08) VALUE 'COSGN00C'` ● [app/cbl/COSGN00C.cbl:36]
- `WS-TRANID PIC X(04) VALUE 'CC00'` ● [app/cbl/COSGN00C.cbl:37]
- `WS-MESSAGE PIC X(80) VALUE SPACES` ● [app/cbl/COSGN00C.cbl:38]
- `WS-USRSEC-FILE PIC X(08) VALUE 'USRSEC  '` — the CICS FILE (FCT) name used in the credential read, not a DSN ● [app/cbl/COSGN00C.cbl:39]. Binding to `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` confirmed outside the packet (targeted read) ● [app/csd/CARDDEMO.CSD:88-89].
- `WS-ERR-FLG PIC X(01) VALUE 'N'`, 88s `ERR-FLG-ON VALUE 'Y'`, `ERR-FLG-OFF VALUE 'N'` ● [app/cbl/COSGN00C.cbl:40-42]
- `WS-RESP-CD`, `WS-REAS-CD PIC S9(09) COMP VALUE ZEROS` ● [app/cbl/COSGN00C.cbl:43-44]
- `WS-USER-ID`, `WS-USER-PWD PIC X(08)` — receive the upper-cased credentials ● [app/cbl/COSGN00C.cbl:45-46]

Copies: `COCOM01Y` ● [app/cbl/COSGN00C.cbl:48], `COSGN00` (BMS symbolic map, from `app/cpy-bms/COSGN00.CPY`) ● [app/cbl/COSGN00C.cbl:50], `COTTL01Y` ● [app/cbl/COSGN00C.cbl:52], `CSDAT01Y` ● [app/cbl/COSGN00C.cbl:53], `CSMSG01Y` ● [app/cbl/COSGN00C.cbl:54], `CSUSR01Y` ● [app/cbl/COSGN00C.cbl:55], CICS system copybooks `DFHAID` (constants `DFHENTER`, `DFHPF3` used at [app/cbl/COSGN00C.cbl:86] [app/cbl/COSGN00C.cbl:88]) and `DFHBMSCA` ● [app/cbl/COSGN00C.cbl:57-58]; `DFHATTR` is commented out ● [app/cbl/COSGN00C.cbl:59]. No `DFHBMSCA` constant is referenced by this program — the copy is inert here ◐.

Linkage: `01 DFHCOMMAREA` with `LK-COMMAREA PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` ● [app/cbl/COSGN00C.cbl:64-67]. **`DFHCOMMAREA`/`LK-COMMAREA` are never referenced in the procedure division** — the incoming commarea content is never moved into `CARDDEMO-COMMAREA`; only `EIBCALEN` is used, as the first-entry discriminator ● [app/cbl/COSGN00C.cbl:80]. ▲ anomaly-candidate: D8 dead/contradictory logic — linkage `DFHCOMMAREA` declared but never read; the pseudo-conversational commarea round-trip content is discarded on re-entry, `EIBCALEN` is the only consumed part [app/cbl/COSGN00C.cbl:64-67] [app/cbl/COSGN00C.cbl:80] [app/cbl/COSGN00C.cbl:98-102]

### 1.2 `MAIN-PARA` — entry dispatch (algorithm)

Numbered steps ● [app/cbl/COSGN00C.cbl:73-102]:

1. `SET ERR-FLG-OFF TO TRUE`; `MOVE SPACES TO WS-MESSAGE` and `ERRMSGO OF COSGN0AO` ● [app/cbl/COSGN00C.cbl:75-78].
2. If `EIBCALEN = 0` (fresh terminal entry, no commarea): initialize the output map area `MOVE LOW-VALUES TO COSGN0AO`, set cursor to the User ID field via `MOVE -1 TO USERIDL OF COSGN0AI`, and `PERFORM SEND-SIGNON-SCREEN` ● [app/cbl/COSGN00C.cbl:80-83]. The `-1` in the field's length byte is the BMS "place cursor here" convention ◐.
3. Else `EIBAID` dispatch ● [app/cbl/COSGN00C.cbl:85-95]:
   - `DFHENTER` → `PERFORM PROCESS-ENTER-KEY` ● [app/cbl/COSGN00C.cbl:86-87].
   - `DFHPF3` → `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE`; `PERFORM SEND-PLAIN-TEXT` (task ends, see 1.6) ● [app/cbl/COSGN00C.cbl:88-90].
   - `WHEN OTHER` (any other AID key) → `WS-ERR-FLG='Y'`, `MOVE CCDA-MSG-INVALID-KEY TO WS-MESSAGE`, `PERFORM SEND-SIGNON-SCREEN` ● [app/cbl/COSGN00C.cbl:91-94]. ▲ anomaly-candidate: D7 silent fallback / latent UB — the WHEN OTHER path re-sends `COSGN0AO` without `MOVE LOW-VALUES` (unlike the EIBCALEN=0 path), so `USERIDO`/`PASSWDO` are sent from uninitialized working storage; additionally the `WS-ERR-FLG='Y'` write on this path is never read afterwards (its only reader, `IF NOT ERR-FLG-ON` at [app/cbl/COSGN00C.cbl:138], is not reached), a set-but-unread flag [app/cbl/COSGN00C.cbl:91-94] [app/cbl/COSGN00C.cbl:151-157]
4. Fall-through pseudo-conversational return: `EXEC CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA) LENGTH(LENGTH OF CARDDEMO-COMMAREA)` — re-arms transaction `CC00` and stores the 160-byte ◐ commarea (length derived from the copybook PICs, see data-dictionary) for the next invocation ● [app/cbl/COSGN00C.cbl:98-102]. This `RETURN` is reached only on paths that sent a screen (first entry, ENTER-validation errors, invalid key); after `XCTL` (1.5) or the inner `RETURN` in `SEND-PLAIN-TEXT` (1.6) control never comes back, so it is unreachable on those paths ◐ (CICS `XCTL`/`RETURN` transfer control away).

### 1.3 `PROCESS-ENTER-KEY` — receive and validate credentials (algorithm)

Numbered steps ● [app/cbl/COSGN00C.cbl:108-140]:

1. `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00') RESP(WS-RESP-CD) RESP2(WS-REAS-CD)` — reads terminal input into the symbolic map `COSGN0AI` ● [app/cbl/COSGN00C.cbl:110-115]. ▲ anomaly-candidate: D7 silent fallback — `WS-RESP-CD`/`WS-REAS-CD` are captured but never evaluated after this `RECEIVE`; a failed receive (e.g. MAPFAIL) proceeds with stale/undefined input fields [app/cbl/COSGN00C.cbl:110-130]
2. `EVALUATE TRUE` validation ● [app/cbl/COSGN00C.cbl:117-130]:
   - `USERIDI OF COSGN0AI = SPACES OR LOW-VALUES` → `WS-ERR-FLG='Y'`, `WS-MESSAGE='Please enter User ID ...'`, `USERIDL=-1` (cursor), re-send screen ● [app/cbl/COSGN00C.cbl:118-122].
   - `PASSWDI OF COSGN0AI = SPACES OR LOW-VALUES` → `WS-ERR-FLG='Y'`, `WS-MESSAGE='Please enter Password ...'`, `PASSWDL=-1`, re-send ● [app/cbl/COSGN00C.cbl:123-127].
   - `WHEN OTHER CONTINUE` ● [app/cbl/COSGN00C.cbl:128-129].
   Note: `PERFORM SEND-SIGNON-SCREEN` inside these branches does not exit the paragraph — execution continues at step 3; the `IF NOT ERR-FLG-ON` guard at step 4 is what skips the credential read ● [app/cbl/COSGN00C.cbl:138-140].
3. Case-fold the input: `MOVE FUNCTION UPPER-CASE(USERIDI OF COSGN0AI) TO WS-USER-ID, CDEMO-USER-ID`; `MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD` ● [app/cbl/COSGN00C.cbl:132-136]. ▲ anomaly-candidate: S1/S3-adjacent — the password is upper-cased before comparison, making credential matching case-insensitive (entropy reduction) [app/cbl/COSGN00C.cbl:132-136]. Also note: on the validation-error paths this move still executes, so the attempted (possibly invalid) `CDEMO-USER-ID` is carried into the commarea returned at ● [app/cbl/COSGN00C.cbl:98-102] (content unused, see 1.1).
4. `IF NOT ERR-FLG-ON` → `PERFORM READ-USER-SEC-FILE` ● [app/cbl/COSGN00C.cbl:138-140].

### 1.4 `SEND-SIGNON-SCREEN` / screen re-send

`PERFORM POPULATE-HEADER-INFO` (1.7); `MOVE WS-MESSAGE TO ERRMSGO OF COSGN0AO` — an X(80)→X(78) truncating alphanumeric move (rightmost 2 bytes lost; the messages in play are ≤50 chars, so no loss in practice) ● [app/cbl/COSGN00C.cbl:38] [app/cbl/COSGN00C.cbl:78] [app/cbl/COSGN00C.cbl:149] [app/cpy-bms/COSGN00.CPY:152]; `EXEC CICS SEND MAP('COSGN0A') MAPSET('COSGN00') FROM(COSGN0AO) ERASE CURSOR` ● [app/cbl/COSGN00C.cbl:151-157]. No `RESP` is captured on the `SEND` ◐ (typical for this codebase; see also 1.9).

### 1.5 `READ-USER-SEC-FILE` — credential check (algorithm, security decision)

Numbered steps ● [app/cbl/COSGN00C.cbl:209-257]:

1. `EXEC CICS READ DATASET(WS-USRSEC-FILE) INTO(SEC-USER-DATA) LENGTH(LENGTH OF SEC-USER-DATA) RIDFLD(WS-USER-ID) KEYLENGTH(LENGTH OF WS-USER-ID) RESP(WS-RESP-CD) RESP2(WS-REAS-CD)` — keyed read of FILE `USRSEC  ` by the 8-byte upper-cased user id into the 80-byte ◐ `SEC-USER-DATA` record ● [app/cbl/COSGN00C.cbl:211-219] [app/cpy/CSUSR01Y.cpy:17-23].
2. `EVALUATE WS-RESP-CD` ● [app/cbl/COSGN00C.cbl:221-257]:
   - `WHEN 0` (read OK): `IF SEC-USR-PWD = WS-USER-PWD` — plaintext equality compare of the stored 8-char password against the upper-cased typed password ● [app/cbl/COSGN00C.cbl:222-223]. ▲ anomaly-candidate: S1 plaintext secrets — the password is stored unencrypted (`SEC-USR-PWD PIC X(08)` in the VSAM record) and compared in clear text [app/cpy/CSUSR01Y.cpy:21] [app/cbl/COSGN00C.cbl:223]; all 10 seed users share the literal password `PASSWORD` (see 5.3) [app/jcl/DUSRSECJ.jcl:35-44]
     - Match → populate the shared commarea: `CDEMO-FROM-TRANID = 'CC00'`, `CDEMO-FROM-PROGRAM = 'COSGN00C'`, `CDEMO-USER-ID = WS-USER-ID`, `CDEMO-USER-TYPE = SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT = ZEROS` ● [app/cbl/COSGN00C.cbl:224-228]. `CDEMO-TO-TRANID`, `CDEMO-TO-PROGRAM` and the customer/account/card/more-info blocks are NOT initialized here ● [app/cpy/COCOM01Y.cpy:23-44] (see questions.md).
     - Routing: `IF CDEMO-USRTYP-ADMIN` (88 `VALUE 'A'`) → `EXEC CICS XCTL PROGRAM('COADM01C') COMMAREA(CARDDEMO-COMMAREA)`; `ELSE` → `XCTL PROGRAM('COMEN01C')` with the same commarea — both targets are programs outside this unit ● [app/cbl/COSGN00C.cbl:230-240] [app/cpy/COCOM01Y.cpy:26-28]. ▲ anomaly-candidate: S2-adjacent silent fallback — `SEC-USR-TYPE` is not validated: any value other than 'A' silently routes to the non-admin menu `COMEN01C` (fail-closed, but unexpected values are neither rejected nor logged) [app/cbl/COSGN00C.cbl:227] [app/cbl/COSGN00C.cbl:230-240]
     - No match → `WS-MESSAGE='Wrong Password. Try again ...'`, `PASSWDL=-1` (cursor to password), re-send screen ● [app/cbl/COSGN00C.cbl:241-246]. ▲ anomaly-candidate: S1-adjacent — no attempt counter, lockout or delay on failed sign-on; retry loop is unlimited [app/cbl/COSGN00C.cbl:241-256]
   - `WHEN 13` (CICS `NOTFND` ◐): `WS-ERR-FLG='Y'`, `WS-MESSAGE='User not found. Try again ...'`, `USERIDL=-1`, re-send ● [app/cbl/COSGN00C.cbl:247-251].
   - `WHEN OTHER`: `WS-ERR-FLG='Y'`, `WS-MESSAGE='Unable to verify the User ...'`, `USERIDL=-1`, re-send ● [app/cbl/COSGN00C.cbl:252-256].

**Worked example (credential decision).** User types User ID `admin001`, Password `password`, presses ENTER:
1. Upper-case → `WS-USER-ID='ADMIN001'`, `WS-USER-PWD='PASSWORD'` ● (operation [app/cbl/COSGN00C.cbl:132-136]).
2. `READ USRSEC` key `ADMIN001` (8 bytes) returns the seed record `ADMIN001MARGARET            GOLD                PASSWORDA` ● [app/jcl/DUSRSECJ.jcl:35], which per the `SEC-USER-DATA` layout (X(8)/X(20)/X(20)/X(8)/X(1)/X(23) = 80) ◐ [app/cpy/CSUSR01Y.cpy:17-23] decomposes to `SEC-USR-ID='ADMIN001'`, `SEC-USR-FNAME='MARGARET'` + 12 blanks, `SEC-USR-LNAME='GOLD'` + 16 blanks, `SEC-USR-PWD='PASSWORD'`, `SEC-USR-TYPE='A'`.
3. `SEC-USR-PWD='PASSWORD'` = `WS-USER-PWD='PASSWORD'` → match; `SEC-USR-TYPE='A'` → `CDEMO-USRTYP-ADMIN` true → `XCTL 'COADM01C'` with `CARDDEMO-COMMAREA` (`CDEMO-USER-ID='ADMIN001'`, `CDEMO-USER-TYPE='A'`, `CDEMO-PGM-CONTEXT=0`) ● [app/cbl/COSGN00C.cbl:223-234].
4. Counter-example: User ID `USER0001` with Password `PASSWORD` also matches (seed `PASSWORDU` → PWD `PASSWORD`, TYPE `U`) but routes to `COMEN01C` ● [app/jcl/DUSRSECJ.jcl:40] [app/cbl/COSGN00C.cbl:235-240]; any password other than `PASSWORD` (after upper-casing) → "Wrong Password. Try again ..." ● [app/cbl/COSGN00C.cbl:241-246].

### 1.6 `SEND-PLAIN-TEXT` — PF3 exit

`EXEC CICS SEND TEXT FROM(WS-MESSAGE) LENGTH(LENGTH OF WS-MESSAGE) ERASE FREEKB`, then its own `EXEC CICS RETURN` ● [app/cbl/COSGN00C.cbl:162-172]. Because the inner `RETURN` ends the task without `TRANSID` ◐, the pseudo-conversation terminates: no `CC00` is re-armed, the terminal is released, and the `RETURN` at [app/cbl/COSGN00C.cbl:98-102] is not reached on this path.

### 1.7 `POPULATE-HEADER-INFO` — header/date computation

Numbered steps ● [app/cbl/COSGN00C.cbl:177-204]:

1. `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA` — populates the 16-digit ◐ date/time group [app/cpy/CSDAT01Y.cpy:17-29].
2. Screen identity: `CCDA-TITLE01→TITLE01O`, `CCDA-TITLE02→TITLE02O` (both X(40), exact fits), `WS-TRANID→TRNNAMEO`, `WS-PGMNAME→PGMNAMEO` ● [app/cbl/COSGN00C.cbl:181-184].
3. Date for display: `WS-CURDATE-MONTH→WS-CURDATE-MM`, `WS-CURDATE-DAY→WS-CURDATE-DD`, `WS-CURDATE-YEAR(3:2)→WS-CURDATE-YY` (year truncated to its last 2 digits), then `WS-CURDATE-MM-DD-YY→CURDATEO` ('mm/dd/yy' format built from FILLER '/' separators) ● [app/cbl/COSGN00C.cbl:186-190] [app/cpy/CSDAT01Y.cpy:30-35]. ▲ anomaly-candidate: D5 date & century handling — displayed year is 2-digit (`WS-CURDATE-YEAR(3:2)`), display-only here (no century arithmetic in this program) [app/cbl/COSGN00C.cbl:188]
4. Time for display: `WS-CURTIME-HOURS→WS-CURTIME-HH`, `WS-CURTIME-MINUTE→WS-CURTIME-MM`, `WS-CURTIME-SECOND→WS-CURTIME-SS`, then `WS-CURTIME-HH-MM-SS→CURTIMEO` ● [app/cbl/COSGN00C.cbl:192-196]. `WS-CURTIME-HH-MM-SS` is 8 chars (`HH:MM:SS`) moved into `CURTIMEO PIC X(9)`, leaving one trailing blank ● [app/cpy/CSDAT01Y.cpy:36-41] [app/cpy-bms/COSGN00.CPY:117-122]. ▲ anomaly-candidate: D8-adjacent mismatch — the map's `CURTIME` initial is 'Ahh:mm:ss' (9 chars, a leading AM/PM marker position) but the program never writes any AM/PM marker, only 24-hour time plus a trailing blank [app/bms/COSGN00.bms:70-74] [app/cbl/COSGN00C.cbl:196]
5. Region identity: `EXEC CICS ASSIGN APPLID(APPLIDO OF COSGN0AO)` and `ASSIGN SYSID(SYSIDO OF COSGN0AO)` — CICS-supplied connection identifiers onto the two X(8) header fields ● [app/cbl/COSGN00C.cbl:198-204].

**Worked example (header computation).** `FUNCTION CURRENT-DATE` for 2026-09-19 14:05:07.12 returns `YYYYMMDDHHMMSShh...` ◐ (COBOL intrinsic layout); receiving fields get `WS-CURDATE-YEAR=2026`, `WS-CURDATE-MONTH=09`, `WS-CURDATE-DAY=19`, hours `14`, minutes `05`, seconds `07`, `WS-CURTIME-MILSEC=12` ● [app/cpy/CSDAT01Y.cpy:19-29] [app/cbl/COSGN00C.cbl:179]. Display result: `CURDATEO='09/19/26'`, `CURTIMEO='14:05:07 '` ● [app/cbl/COSGN00C.cbl:186-196]. Note `WS-CURTIME-MILSEC PIC 9(02)` actually receives the hundredths-of-second digits (positions 15-16 of the intrinsic), not milliseconds — naming only; the field is not displayed by this program ◐ [app/cpy/CSDAT01Y.cpy:28].

### 1.8 Error and edge handling summary

- Empty User ID / Password: guarded re-prompts with cursor positioning (1.3 step 2) ● [app/cbl/COSGN00C.cbl:118-127].
- Unknown user (RESP 13), wrong password, other read failures: distinct user-facing messages (1.5) ● [app/cbl/COSGN00C.cbl:241-256].
- Invalid AID keys: "Invalid key pressed. Please see below..." re-send ● [app/cbl/COSGN00C.cbl:91-94] [app/cpy/CSMSG01Y.cpy:20-21].
- ▲ anomaly-candidate: D7 — `RESP`/`RESP2` are captured only on `RECEIVE` and `READ`; `SEND`, `SEND TEXT`, `RETURN`, `XCTL` and `ASSIGN` are issued without response checking [app/cbl/COSGN00C.cbl:110-115] [app/cbl/COSGN00C.cbl:151-157] [app/cbl/COSGN00C.cbl:164-172] [app/cbl/COSGN00C.cbl:98-102] [app/cbl/COSGN00C.cbl:231-239] [app/cbl/COSGN00C.cbl:198-204]
- `DFHCLEAR` and all other AID keys fall into `WHEN OTHER` and are treated as an invalid key (no clear-and-exit convention) ◐ [app/cbl/COSGN00C.cbl:91-94].

### 1.9 External calls (transaction monitor / database / files)

- `EXEC CICS RECEIVE MAP` / `SEND MAP` / `SEND TEXT` / `RETURN TRANSID` / `XCTL` / `ASSIGN` — CICS API ● [app/cbl/COSGN00C.cbl:110-115] [app/cbl/COSGN00C.cbl:151-157] [app/cbl/COSGN00C.cbl:164-169] [app/cbl/COSGN00C.cbl:98-102] [app/cbl/COSGN00C.cbl:231-239] [app/cbl/COSGN00C.cbl:198-204].
- `EXEC CICS READ DATASET('USRSEC  ')` — the only dataset access; read-only, no WRITE/UPDATE anywhere in the program ● [app/cbl/COSGN00C.cbl:39] [app/cbl/COSGN00C.cbl:211-219].
- `XCTL` targets `COADM01C` (admin menu) and `COMEN01C` (user menu) — programs defined outside this unit ● [app/cbl/COSGN00C.cbl:230-240]; their sources exist elsewhere in the corpus ◐ (targeted file-name listing only, not read, not in packet).

---

## 2. BMS mapset `COSGN00` / map `COSGN0A` (sign-on screen)

`DFHMSD CTRL=(ALARM,FREEKB), EXTATT=YES, LANG=COBOL, MODE=INOUT, STORAGE=AUTO, TIOAPFX=YES, TYPE=&&SYSPARM` ● [app/bms/COSGN00.bms:19-25] — mapset-level operands verbatim; `TIOAPFX=YES` produces the 12-byte filler at the head of both symbolic structures ● [app/cpy-bms/COSGN00.CPY:18] [app/cpy-bms/COSGN00.CPY:86] ◐ (BMS DSECT convention); `CTRL=ALARM` requests the audible alarm on map display ◐ — ▲ anomaly-candidate (LOW, intent): alarm would sound on every sign-on screen send, including successful ones — confirm intent [app/bms/COSGN00.bms:19]. Map `COSGN0A DFHMDI COLUMN=1, LINE=1, SIZE=(24,80)` ● [app/bms/COSGN00.bms:26-28].

Layout facts (field list with attributes in data-dictionary.md):

- Header row 1: label 'Tran :', `TRNNAME` (ASKIP,FSET,NORM, BLUE, LEN 4) ● [app/bms/COSGN00.bms:29-37]; `TITLE01` (YELLOW, LEN 40) ● [app/bms/COSGN00.bms:38-41]; label 'Date :', `CURDATE` (LEN 8, INITIAL 'mm/dd/yy') ● [app/bms/COSGN00.bms:42-51].
- Header row 2: label 'Prog :', `PGMNAME` (FSET,NORM,PROT, LEN 8) ● [app/bms/COSGN00.bms:52-60]; `TITLE02` (LEN 40) ● [app/bms/COSGN00.bms:61-64]; label 'Time :', `CURTIME` (LEN 9, INITIAL 'Ahh:mm:ss') ● [app/bms/COSGN00.bms:65-74].
- Header row 3: label 'AppID:', `APPLID` (FSET,NORM,PROT, LEN 8) ● [app/bms/COSGN00.bms:75-83]; label 'SysID:', `SYSID` (LEN 8) ● [app/bms/COSGN00.bms:84-93].
- Banner: 'This is a Credit Card Demo Application for Mainframe Modernization' (POS(5,6), LEN 66) and a 9-row ASCII-art banknote box ('NATIONAL RESERVE NOTE', 'THE UNITED STATES OF KICSLAND', 'ONE DOLLAR') rows 7-15, each LEN 42 ● [app/bms/COSGN00.bms:94-144].
- Prompt row 17: 'Type your User ID and Password, then press ENTER:' ● [app/bms/COSGN00.bms:145-150].
- Input row 19: label 'User ID     :', `USERID DFHMDF ATTRB=(FSET,IC,NORM,UNPROT), COLOR=GREEN, HILIGHT=OFF, LENGTH=8, POS=(19,43)` — `IC` places the initial cursor here ● [app/bms/COSGN00.bms:151-160]; hint '(8 Char)' ● [app/bms/COSGN00.bms:165-169].
- Input row 20: label 'Password    :', `PASSWD DFHMDF ATTRB=(DRK,FSET,UNPROT), COLOR=GREEN, HILIGHT=OFF, LENGTH=8, POS=(20,43), INITIAL='________'` — `DRK` = dark (non-display) attribute, so typed characters are not echoed ● [app/bms/COSGN00.bms:170-180]; hint '(8 Char)' ● [app/bms/COSGN00.bms:185-189]; followed by a 1-char enterable dark field `ATTRB=(DRK,UNPROT) LENGTH=1 POS=(20,61) INITIAL=' '` and a zero-length attribute-reset field at POS(20,63) ● [app/bms/COSGN00.bms:190-196] — purpose of the dark 1-char field not documented in source (see questions.md).
- `ERRMSG DFHMDF ATTRB=(ASKIP,BRT,FSET), COLOR=RED, LENGTH=78, POS=(23,1)` — bright red error line ● [app/bms/COSGN00.bms:197-200]; footer 'ENTER=Sign-on  F3=Exit' (POS(24,1), YELLOW) ● [app/bms/COSGN00.bms:201-205].
- `DFHMSD TYPE=FINAL`, `END` ● [app/bms/COSGN00.bms:206-207].

Screen → program coupling: the program sends/receives exactly this map (`MAP('COSGN0A') MAPSET('COSGN00')`) ● [app/cbl/COSGN00C.cbl:111-112] [app/cbl/COSGN00C.cbl:152-153]; field lengths match the symbolic map PICs (e.g. `USERIDI/PASSWDI PIC X(8)` ● [app/cpy-bms/COSGN00.CPY:72] [app/cpy-bms/COSGN00.CPY:78]).

---

## 3. BMS symbolic map `COSGN00.CPY` (generated DSECT)

Two 01-level structures over the same storage ● [app/cpy-bms/COSGN00.CPY:17] [app/cpy-bms/COSGN00.CPY:85]:

- `01 COSGN0AI` (input view): 12-byte `FILLER PIC X(12)` (TIOAPFX), then per field the BMS pattern `<name>L COMP PIC S9(4)` + `<name>F PICTURE X` + `<name>A REDEFINES <name>F` + 4-byte FILLER + `<name>I` data — fields in order: `TRNNAMEI PIC X(4)`, `TITLE01I PIC X(40)`, `CURDATEI PIC X(8)`, `PGMNAMEI PIC X(8)`, `TITLE02I PIC X(40)`, `CURTIMEI PIC X(9)`, `APPLIDI PIC X(8)`, `SYSIDI PIC X(8)`, `USERIDI PIC X(8)`, `PASSWDI PIC X(8)`, `ERRMSGI PIC X(78)` ● [app/cpy-bms/COSGN00.CPY:17-84].
- `01 COSGN0AO REDEFINES COSGN0AI` (output view): same 12-byte filler, then per field `FILLER PICTURE X(3)` + `C`/`P`/`H`/`V` attribute bytes + `<name>O` data: `TRNNAMEO PIC X(4)`, `TITLE01O PIC X(40)`, `CURDATEO PIC X(8)`, `PGMNAMEO PIC X(8)`, `TITLE02O PIC X(40)`, `CURTIMEO PIC X(9)`, `APPLIDO PIC X(8)`, `SYSIDO PIC X(8)`, `USERIDO PIC X(8)`, `PASSWDO PIC X(8)`, `ERRMSGO PIC X(78)` ● [app/cpy-bms/COSGN00.CPY:85-152].

Consequences used by the program: the input and output views alias, so after `RECEIVE` the typed `USERIDI` is also readable as `USERIDO` for re-display on error re-sends; and `MOVE -1 TO USERIDL OF COSGN0AI` sets the input length byte that `SEND ... CURSOR` honors for cursor placement ◐ (BMS convention) ● [app/cbl/COSGN00C.cbl:82] [app/cbl/COSGN00C.cbl:121] [app/cbl/COSGN00C.cbl:126] [app/cbl/COSGN00C.cbl:244] [app/cbl/COSGN00C.cbl:250] [app/cbl/COSGN00C.cbl:255].

---

## 4. Copybooks

### 4.1 `COCOM01Y` — `CARDDEMO-COMMAREA`, the shared session context

The unit's commarea contract, copied by `COSGN00C` ● [app/cbl/COSGN00C.cbl:48] and carried to every downstream program via `XCTL`/`RETURN COMMAREA` ● [app/cbl/COSGN00C.cbl:98-102] [app/cbl/COSGN00C.cbl:231-239]. Groups: `CDEMO-GENERAL-INFO` (FROM/TO tranid+program, `CDEMO-USER-ID X(08)`, `CDEMO-USER-TYPE X(01)` with 88s `CDEMO-USRTYP-ADMIN 'A'` / `CDEMO-USRTYP-USER 'U'`, `CDEMO-PGM-CONTEXT PIC 9(01)` with 88s `CDEMO-PGM-ENTER 0` / `CDEMO-PGM-REENTER 1`), `CDEMO-CUSTOMER-INFO` (`CDEMO-CUST-ID 9(09)`, FNAME/MNAME/LNAME X(25)), `CDEMO-ACCOUNT-INFO` (`CDEMO-ACCT-ID 9(11)`, `CDEMO-ACCT-STATUS X(01)`), `CDEMO-CARD-INFO` (`CDEMO-CARD-NUM 9(16)`), `CDEMO-MORE-INFO` (`CDEMO-LAST-MAP X(7)`, `CDEMO-LAST-MAPSET X(7)`) ● [app/cpy/COCOM01Y.cpy:19-44]. Derived total length 160 bytes ◐ (sum of the PIC clauses; the source states no length). At sign-on only `CDEMO-GENERAL-INFO` is written ● [app/cbl/COSGN00C.cbl:224-228]; `CDEMO-PGM-CONTEXT=0` tells downstream "first entry" per the 88 `CDEMO-PGM-ENTER` ● [app/cpy/COCOM01Y.cpy:29-31] [app/cbl/COSGN00C.cbl:228].

### 4.2 `COTTL01Y` — `CCDA-SCREEN-TITLE`

`CCDA-TITLE01 PIC X(40) VALUE '      AWS Mainframe Modernization       '` ● [app/cpy/COTTL01Y.cpy:18-19]; `CCDA-TITLE02 PIC X(40)` with the old value `'  Credit Card Demo Application (CCDA)   '` commented out ● [app/cpy/COTTL01Y.cpy:20-22]; `CCDA-THANK-YOU PIC X(40) VALUE 'Thank you for using CCDA application... '` ● [app/cpy/COTTL01Y.cpy:23-24]. `CCDA-THANK-YOU` is not referenced by `COSGN00C` — the PF3 exit uses `CCDA-MSG-THANK-YOU` from `CSMSG01Y` instead ('Thank you for using CardDemo application...') ● [app/cbl/COSGN00C.cbl:89] [app/cpy/CSMSG01Y.cpy:18-19]. ▲ anomaly-candidate: D8 dead/duplicate constants — two near-duplicate thank-you texts exist ('...CCDA application...' vs '...CardDemo application...'); one unused in this unit (may be used by programs outside the packet) [app/cpy/COTTL01Y.cpy:23-24] [app/cpy/CSMSG01Y.cpy:18-19]

### 4.3 `CSDAT01Y` — `WS-DATE-TIME`

`WS-CURDATE-DATA` = `WS-CURDATE` (YEAR 9(4)/MONTH 9(2)/DAY 9(2), `WS-CURDATE-N REDEFINES` 9(8)) + `WS-CURTIME` (HOURS/MINUTE/SECOND/MILSEC 9(2) each, `WS-CURTIME-N REDEFINES` 9(8)); display groups `WS-CURDATE-MM-DD-YY` (MM/'/'/DD/'/'/YY) and `WS-CURTIME-HH-MM-SS` (HH/':'/MM/':'/SS); plus `WS-TIMESTAMP` (26 chars ◐: `YYYY-MM-DD HH:MM:SS.` + `WS-TIMESTAMP-TM-MS6 PIC 9(06)`, DB2-timestamp-shaped) ● [app/cpy/CSDAT01Y.cpy:17-55]. `COSGN00C` uses only the CURDATE/CURTIME/display parts ● [app/cbl/COSGN00C.cbl:179-196]; `WS-TIMESTAMP` and the `-N` REDEFINES are unused by this program (available to other programs that copy the book) ● [app/cpy/CSDAT01Y.cpy:23] [app/cpy/CSDAT01Y.cpy:29] [app/cpy/CSDAT01Y.cpy:42-55] — no usage in this unit's program.

### 4.4 `CSMSG01Y` — `CCDA-COMMON-MESSAGES`

`CCDA-MSG-THANK-YOU PIC X(50) VALUE 'Thank you for using CardDemo application...      '` ● [app/cpy/CSMSG01Y.cpy:18-19]; `CCDA-MSG-INVALID-KEY PIC X(50) VALUE 'Invalid key pressed. Please see below...         '` ● [app/cpy/CSMSG01Y.cpy:20-21]. Both used by `COSGN00C` ● [app/cbl/COSGN00C.cbl:89] [app/cbl/COSGN00C.cbl:93].

### 4.5 `CSUSR01Y` — `SEC-USER-DATA`, the user-security record

`01 SEC-USER-DATA`: `SEC-USR-ID PIC X(08)`, `SEC-USR-FNAME PIC X(20)`, `SEC-USR-LNAME PIC X(20)`, `SEC-USR-PWD PIC X(08)`, `SEC-USR-TYPE PIC X(01)`, `SEC-USR-FILLER PIC X(23)` — 80 bytes ◐ ● [app/cpy/CSUSR01Y.cpy:17-23]. No 88s on `SEC-USR-TYPE` here; the 'A'/'U' value set is enforced only by seed data and read downstream into `CDEMO-USER-TYPE` whose 88s live in `COCOM01Y` ● [app/cpy/CSUSR01Y.cpy:22] [app/cpy/COCOM01Y.cpy:26-28] [app/jcl/DUSRSECJ.jcl:35-44] ◐. Key alignment: VSAM `KEYS(8,0)` = `SEC-USR-ID` = the 8-byte `RIDFLD`/`KEYLENGTH` of the program's `READ` ● [app/jcl/DUSRSECJ.jcl:65] [app/cbl/COSGN00C.cbl:215-216].

---

## 5. JCL `DUSRSECJ` — USRSEC provisioning

JOB `DUSRSECJ JOB 'DEF USRSEC FILE',REGION=8M,CLASS=A,MSGCLASS=H,NOTIFY=&SYSUID` ● [app/jcl/DUSRSECJ.jcl:1-2]. Four steps:

### 5.1 `PREDEL` — pre-delete the PS file

`EXEC PGM=IEFBR14` with `DD01 DD DSN=AWS.M2.CARDDEMO.USRSEC.PS,DISP=(MOD,DELETE,DELETE)` — delete-by-allocation side effect, to make the job re-runnable ● [app/jcl/DUSRSECJ.jcl:19-26].

### 5.2 `STEP01` — create `AWS.M2.CARDDEMO.USRSEC.PS` from in-stream data

`EXEC PGM=IEBGENER`; `SYSUT1 DD *` carries 10 in-stream 80-char user records; `SYSUT2 DD DSN=AWS.M2.CARDDEMO.USRSEC.PS,DISP=(NEW,CATLG,DELETE),DCB=(LRECL=80,RECFM=FB,DSORG=PS,BLKSIZE=0),UNIT=SYSAD,SPACE=(TRK,(10,5),RLSE)`; `SYSIN DD DUMMY` (plain copy mode) ● [app/jcl/DUSRSECJ.jcl:28-52].

### 5.3 The seed users (in-stream SYSUT1 data)

Ten records ● [app/jcl/DUSRSECJ.jcl:34-45]: `ADMIN001` MARGARET GOLD, `ADMIN002` RUSSELL RUSSELL, `ADMIN003` RAYMOND WHITMORE, `ADMIN004` EMMANUEL CASGRAIN, `ADMIN005` GRANVILLE LACHAPELLE, and `USER0001` LAWRENCE THOMAS, `USER0002` AJITH KUMAR, `USER0003` LAURITZ ALME, `USER0004` AVERARDO MAZZI, `USER0005` LEE TING (ID + first name + last name) ● [app/jcl/DUSRSECJ.jcl:35-44]. Decomposition per the `SEC-USER-DATA` layout: every record carries `SEC-USR-PWD='PASSWORD'`; `SEC-USR-TYPE='A'` for ADMIN001-005 and `'U'` for USER0001-0005 ◐ [app/cpy/CSUSR01Y.cpy:17-23] — e.g. line 35 `ADMIN001MARGARET            GOLD                PASSWORDA` = ID 'ADMIN001' + FNAME 'MARGARET' + 12 blanks + LNAME 'GOLD' + 16 blanks + PWD 'PASSWORD' + TYPE 'A'. ▲ anomaly-candidate: S1 plaintext secrets — 10 hardcoded seed credentials, all sharing the same plaintext password, embedded in JCL in-stream data [app/jcl/DUSRSECJ.jcl:35-44]

### 5.4 `STEP02` — define the VSAM KSDS

`EXEC PGM=IDCAMS`: `DELETE AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` then `SET MAXCC = 0` (tolerate first-run delete failure), then `DEFINE CLUSTER (NAME(AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS) KEYS(8,0) RECORDSIZE(80,80) REUSE INDEXED TRACKS(45,15) FREESPACE(10,15) CISZ(8192))` with `DATA (NAME(AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.DAT))` and `INDEX (NAME(AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.IDX))` ● [app/jcl/DUSRSECJ.jcl:54-74]. `RECORDSIZE(80,80)` matches the 80-byte `SEC-USER-DATA` ◐; `KEYS(8,0)` matches `SEC-USR-ID` ● [app/cpy/CSUSR01Y.cpy:18].

### 5.5 `STEP03` — load the KSDS

`EXEC PGM=IDCAMS`, `IN DD DSN=AWS.M2.CARDDEMO.USRSEC.PS,DISP=SHR`, `OUT DD DSN=AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS,DISP=SHR`, `REPRO INFILE(IN) OUTFILE(OUT)` — copies the 10 seed users into the KSDS the sign-on reads ● [app/jcl/DUSRSECJ.jcl:76-88].

Persisted effect of the job: two datasets created/loaded (`AWS.M2.CARDDEMO.USRSEC.PS`, `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` + `.DAT`/`.IDX` components); no other dataset touched. The CICS-side FILE resource `USRSEC` pointing at the KSDS is defined outside this unit (targeted read) ● [app/csd/CARDDEMO.CSD:88-89].

---

## 6. Anomaly checklist — per-class inspection record (for the interpret phase)

Instantiation used: COBOL/mainframe column of the checklist (VSAM reads, JCL secrets, 2-digit years, WHEN OTHER fallbacks). Inline candidates above are repeated here per class; classes with no finding say `checked, none found`.

| Class | Result for this unit |
|---|---|
| D1 unreachable/dead | Checked. `RETURN` at [app/cbl/COSGN00C.cbl:98-102] is unreachable on the XCTL and PF3 paths (control-transfer verbs, ◐) — by design, not dead code. No never-true branch found; `WHEN OTHER` on `EIBAID` is reachable by any non-ENTER/PF3 key. |
| D2 counters/IDs | Checked, none found — no counters or ID generators in the unit ● (whole of `COSGN00C` [app/cbl/COSGN00C.cbl:72-257]). |
| D3 stub bodies | Checked, none found — all six paragraphs (`MAIN-PARA`, `PROCESS-ENTER-KEY`, `SEND-SIGNON-SCREEN`, `SEND-PLAIN-TEXT`, `POPULATE-HEADER-INFO`, `READ-USER-SEC-FILE`) have working bodies ● [app/cbl/COSGN00C.cbl:73] [app/cbl/COSGN00C.cbl:108] [app/cbl/COSGN00C.cbl:145] [app/cbl/COSGN00C.cbl:162] [app/cbl/COSGN00C.cbl:177] [app/cbl/COSGN00C.cbl:209]. |
| D4 hardcoded limits | Checked. Limits: 8-char User ID / Password (map field lengths [app/bms/COSGN00.bms:156-160] [app/bms/COSGN00.bms:175-180]); commarea 160 bytes ◐ [app/cpy/COCOM01Y.cpy:19-44]; `LK-COMMAREA OCCURS 1 TO 32767 DEPENDING ON EIBCALEN` [app/cbl/COSGN00C.cbl:65-67]. No overflow defect found; over-length typing is bounded by the 3270 field length ◐. |
| D5 dates | Candidate: 2-digit displayed year [app/cbl/COSGN00C.cbl:188]; `WS-CURTIME-MILSEC PIC 9(02)` receives hundredths (naming only, unused here) ◐ [app/cpy/CSDAT01Y.cpy:28]. No date arithmetic in the unit. |
| D6 loop tails | Checked, none found — no control-break/aggregation loops in the unit ● (whole of [app/cbl/COSGN00C.cbl:72-257]). |
| D7 silent fallbacks | Candidates: unchecked `RECEIVE` RESP [app/cbl/COSGN00C.cbl:110-115]; uninitialized map re-send on WHEN OTHER [app/cbl/COSGN00C.cbl:91-94]; unvalidated `SEC-USR-TYPE` routing fallback [app/cbl/COSGN00C.cbl:230-240]; RESP only captured on RECEIVE/READ [app/cbl/COSGN00C.cbl:110-115] [app/cbl/COSGN00C.cbl:211-219]. |
| D8 dead/contradictory | Candidates: `DFHCOMMAREA` declared, never referenced [app/cbl/COSGN00C.cbl:64-67]; duplicate thank-you constants [app/cpy/COTTL01Y.cpy:23-24] vs [app/cpy/CSMSG01Y.cpy:18-19]; CURTIME 'Ahh:mm:ss' initial vs 24-hour write [app/bms/COSGN00.bms:70-74] [app/cbl/COSGN00C.cbl:196]. |
| D9 resource leaks | Checked, none found — the program opens no handles itself; its only dataset access is the CICS-managed transient `READ` ● [app/cbl/COSGN00C.cbl:211-219]. |
| S1 secrets | Candidates: plaintext stored/compared password [app/cpy/CSUSR01Y.cpy:21] [app/cbl/COSGN00C.cbl:223]; 10 shared hardcoded seed passwords [app/jcl/DUSRSECJ.jcl:35-44]; case-insensitive credentials [app/cbl/COSGN00C.cbl:132-136]; no retry limit [app/cbl/COSGN00C.cbl:241-256]. |
| S2 authorization gaps | Checked within unit. The sign-on is the only gate; routing by `CDEMO-USRTYP-ADMIN` happens server-side in the program ● [app/cbl/COSGN00C.cbl:230-240]. No other screen of this unit exists; whether other `CCxx` transactions (outside packet) enforce the session context is out of scope here ○. |
| S3 injection/unvalidated input | Checked. Input enters only via BMS fields of fixed length 8 (map-bounded ◐ [app/bms/COSGN00.bms:156-160] [app/bms/COSGN00.bms:175-180]), upper-cased before use [app/cbl/COSGN00C.cbl:132-136], consumed as a VSAM key and equality compares only — no SQL/command string construction in the unit ● (whole of [app/cbl/COSGN00C.cbl:72-257]). |
