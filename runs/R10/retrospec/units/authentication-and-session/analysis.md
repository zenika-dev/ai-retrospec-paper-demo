# authentication-and-session — analysis

Unit purpose (ledger): sign-on, credential check and the shared CICS session/commarea context.
Packet: `authentication-and-session.p1` (single packet; five artifacts written directly). Critical paths `app/cbl/COSGN00C.cbl` (lines 1-261) and `app/cpy/CSUSR01Y.cpy` (lines 1-27) read in full; every other packet file (`COSGN00.bms`, `COSGN00.CPY`, `COCOM01Y.cpy`, `COTTL01Y.cpy`, `CSDAT01Y.cpy`, `CSMSG01Y.cpy`, `DUSRSECJ.jcl`) read in full. No windowing, no partial read. Targeted spans outside the packet were opened only to resolve references: `app/csd/CARDDEMO.CSD` (FILE/MAPSET/PROGRAM/TRANSACTION entries), `app/jcl/CBADMCDJ.jcl:98-99`, `app/catlg/LISTCAT.txt:3846-3885`, `app/jcl/ESDSRRDS.jcl:63-120`, and the sign-off / commarea-handling paragraphs of `COMEN01C`, `COADM01C`, `COUSR01C`.

Glyphs: `●` confirmed in source (anchor proves it) · `◐` inferred · `○` gap (see `questions.md`).

---

## 1. Program COSGN00C — sign-on screen and credential check (the security path)

### 1.1 Role and entry point

- ● CICS COBOL program, `PROGRAM-ID. COSGN00C`, self-described "Signon Screen for the CardDemo Application" [app/cbl/COSGN00C.cbl:2-5,23].
- ● Runs under transaction `CC00` (`WS-TRANID PIC X(04) VALUE 'CC00'`), program name `WS-PGMNAME VALUE 'COSGN00C'` [app/cbl/COSGN00C.cbl:36-37]. ● CSD: `DEFINE TRANSACTION(CC00) GROUP(CARDDEMO) PROGRAM(COSGN00C) ... RESSEC(NO) CMDSEC(NO)`; `DEFINE PROGRAM(COSGN00C) GROUP(CARDDEMO) DESCRIPTION(LOGIN) ... TRANSID(CC00)`; `DEFINE MAPSET(COSGN00) GROUP(CARDDEMO)` [app/csd/CARDDEMO.CSD:378-385,249-253,141]. ● The same program definition (`DA(ANY) TRANSID(CC00) DESCRIPTION(LOGIN)`) is issued by the DFHCSDUP job `CBADMCDJ` ("Create Resources for Card Demo application") [app/jcl/CBADMCDJ.jcl:1,22,98-99].
- ● Other CSD attributes of the sign-on resources: `TRANSACTION(CC00)` carries `TWASIZE(0) PROFILE(DFHCICST) TASKDATALOC(ANY) TASKDATAKEY(USER) STORAGECLEAR(NO) ... DTIMOUT(NO) RESTART(NO) SPURGE(YES) TPURGE(YES) DUMP(YES) TRACE(YES) CONFDATA(NO)`; `PROGRAM(COSGN00C)` carries `CEDF(YES) DATALOCATION(ANY) EXECKEY(USER) CONCURRENCY(QUASIRENT) API(CICSAPI)` [app/csd/CARDDEMO.CSD:379-383,251-253]. ◐ `CONFDATA(NO)` leaves the terminal input of `CC00` (user id and clear-text password, `RECEIVE MAP` at lines 110-115) unmarked as confidential for CICS trace and transaction dumps, and `CEDF(YES)` lets an EDF session display the received map; whether traces actually show the data also depends on the region SIT `CONFDATA` parameter, which is outside this packet. ▲ anomaly-candidate (◐): sign-on transaction not `CONFDATA(YES)`, EDF enabled on the login program [app/csd/CARDDEMO.CSD:252,382-383] [app/cbl/COSGN00C.cbl:110-115]. ○ Question.
- ● Pseudo-conversational: every path except PF3 ends with `EXEC CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA) LENGTH(LENGTH OF CARDDEMO-COMMAREA)` [app/cbl/COSGN00C.cbl:98-102].
- ● Entry with `EIBCALEN = 0` is the fresh sign-on screen; any other length is treated as "user pressed a key on the sign-on screen" [app/cbl/COSGN00C.cbl:80-96]. ● The menus re-enter COSGN00C for sign-off by `EXEC CICS XCTL PROGRAM(CDEMO-TO-PROGRAM)` **without** `COMMAREA` (`CDEMO-TO-PROGRAM` defaulted to `'COSGN00C'`), which produces exactly the `EIBCALEN = 0` case [app/cbl/COMEN01C.cbl:96-98,196-203] [app/cbl/COADM01C.cbl:100-102,163-170].
- ● No `EXEC CICS SIGNON`/`SIGNOFF`, no `VERIFY PASSWORD`, no `QUERY SECURITY`: authentication is entirely a VSAM record comparison performed by the program; CICS resource/command security is off for the transaction (`RESSEC(NO) CMDSEC(NO)`) [app/cbl/COSGN00C.cbl:72-257] [app/csd/CARDDEMO.CSD:385].

### 1.2 Copybooks and storage

- ● Copies: `COCOM01Y` (commarea), `COSGN00` (symbolic map), `COTTL01Y` (titles), `CSDAT01Y` (date/time work area), `CSMSG01Y` (common messages), `CSUSR01Y` (user record), `DFHAID`, `DFHBMSCA`; `COPY DFHATTR` is commented out [app/cbl/COSGN00C.cbl:48-59]. ● `DFHBMSCA` is copied but none of its symbols is referenced, and the program never writes any attribute, colour or highlight byte of the symbolic map (`<field>A`, `<field>C`, `<field>H`, `<field>P`, `<field>V`): the erroneous field is never highlighted, every attribute comes from the BMS `ATTRB`/`COLOR`, and each `SEND MAP` (no `DATAONLY`/`MAPONLY`) re-sends the full map [app/cbl/COSGN00C.cbl:58,72-257,151-157] [app/cpy-bms/COSGN00.CPY:19-152].
- ● `WS-VARIABLES`: `WS-PGMNAME`, `WS-TRANID`, `WS-MESSAGE PIC X(80)`, `WS-USRSEC-FILE PIC X(08) VALUE 'USRSEC  '`, `WS-ERR-FLG` (88 `ERR-FLG-ON`/`ERR-FLG-OFF`), `WS-RESP-CD`/`WS-REAS-CD PIC S9(09) COMP`, `WS-USER-ID PIC X(08)`, `WS-USER-PWD PIC X(08)` [app/cbl/COSGN00C.cbl:35-46] (details in `data-dictionary.md` §4).
- ● LINKAGE: `01 DFHCOMMAREA` / `05 LK-COMMAREA PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` [app/cbl/COSGN00C.cbl:64-67]. ● **Neither `DFHCOMMAREA` nor `LK-COMMAREA` is referenced anywhere in the PROCEDURE DIVISION**: `EIBCALEN` is used only as a first-entry flag and the inbound commarea content is never copied into `CARDDEMO-COMMAREA` [app/cbl/COSGN00C.cbl:72-257]. Contrast the menus, which do `MOVE DFHCOMMAREA(1:EIBCALEN) TO CARDDEMO-COMMAREA` [app/cbl/COMEN01C.cbl:86] [app/cbl/COADM01C.cbl:90]. ◐ Consequence: on the second leg of the pseudo-conversation, `CARDDEMO-COMMAREA` in working storage is whatever fresh task storage contains (the copybook has no `VALUE` clauses and the program never `INITIALIZE`s it [app/cpy/COCOM01Y.cpy:19-44]); the fields the program fills before XCTL (§1.6 step 3) are therefore the only defined content handed to the menus. ▲ anomaly-candidate: commarea returned to CICS on `RETURN` (lines 98-102) is never consumed on re-entry, and on the very first entry it is sent uninitialised [app/cbl/COSGN00C.cbl:65-67,80-83,98-102].

### 1.3 MAIN-PARA — dispatch (numbered)

1. ● `SET ERR-FLG-OFF TO TRUE`; `MOVE SPACES TO WS-MESSAGE, ERRMSGO OF COSGN0AO` [app/cbl/COSGN00C.cbl:75-78].
2. ● `IF EIBCALEN = 0`: `MOVE LOW-VALUES TO COSGN0AO`, `MOVE -1 TO USERIDL OF COSGN0AI` (cursor on the user-id field), `PERFORM SEND-SIGNON-SCREEN` [app/cbl/COSGN00C.cbl:80-83].
3. ● `ELSE EVALUATE EIBAID`:
   - `DFHENTER` → `PERFORM PROCESS-ENTER-KEY` (§1.4) [app/cbl/COSGN00C.cbl:86-87];
   - `DFHPF3` → `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE`, `PERFORM SEND-PLAIN-TEXT` (§1.8: ends the pseudo-conversation, never returns to step 4) [app/cbl/COSGN00C.cbl:88-90];
   - `OTHER` → `MOVE 'Y' TO WS-ERR-FLG`, `MOVE CCDA-MSG-INVALID-KEY TO WS-MESSAGE`, `PERFORM SEND-SIGNON-SCREEN` [app/cbl/COSGN00C.cbl:91-94]. ● Unlike the first-entry branch, this path issues no `MOVE LOW-VALUES TO COSGN0AO`, no `RECEIVE` and no `-1` into any `<field>L` before `SEND MAP ... FROM(COSGN0AO) ERASE CURSOR` [app/cbl/COSGN00C.cbl:80-83,91-94,151-157]. ◐ `USERIDO`/`PASSWDO` are therefore transmitted with whatever the task's fresh working storage holds (`COSGN0AI` has no `VALUE` clause; the transaction is `STORAGECLEAR(NO)`; no compiler-option member such as `WSCLEAR` exists under `app/` — grep), and `CURSOR` with no `-1` falls back to the BMS default, the `IC` attribute on `USERID` [app/cpy-bms/COSGN00.CPY:17-84] [app/csd/CARDDEMO.CSD:380] [app/bms/COSGN00.bms:156]. ▲ anomaly-candidate (◐): un-cleared symbolic map sent on the invalid-key path. ○ Question.
4. ● `EXEC CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA) LENGTH(LENGTH OF CARDDEMO-COMMAREA)` — next attention key on the terminal restarts `CC00` with `EIBCALEN > 0` [app/cbl/COSGN00C.cbl:98-102].

### 1.4 PROCESS-ENTER-KEY — input validation

1. ● `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00') RESP(WS-RESP-CD) RESP2(WS-REAS-CD)` [app/cbl/COSGN00C.cbl:110-115]. ● `WS-RESP-CD` is **not tested** after the RECEIVE; the program proceeds with whatever `COSGN0AI` holds [app/cbl/COSGN00C.cbl:116-140]. ▲ anomaly-candidate: RECEIVE MAP response ignored (a `MAPFAIL` is processed as if data had arrived) [app/cbl/COSGN00C.cbl:110-118].
2. ● `EVALUATE TRUE`:
   - `WHEN USERIDI OF COSGN0AI = SPACES OR LOW-VALUES` → `WS-ERR-FLG = 'Y'`, message `'Please enter User ID ...'`, `-1` to `USERIDL`, `PERFORM SEND-SIGNON-SCREEN` [app/cbl/COSGN00C.cbl:118-122];
   - `WHEN PASSWDI OF COSGN0AI = SPACES OR LOW-VALUES` → `WS-ERR-FLG = 'Y'`, `'Please enter Password ...'`, `-1` to `PASSWDL`, `PERFORM SEND-SIGNON-SCREEN` [app/cbl/COSGN00C.cbl:123-127];
   - `WHEN OTHER CONTINUE` [app/cbl/COSGN00C.cbl:128-129].
   ● The password field is defined `ATTRB=(DRK,FSET,UNPROT)` with `INITIAL='________'` [app/bms/COSGN00.bms:175-180]. ◐ Because the field is `FSET` (MDT on) and pre-filled with underscores, a user who leaves it untouched transmits `'________'`, which is neither SPACES nor LOW-VALUES; the "Please enter Password" branch is then unreachable and the underscores are compared as the password (→ "Wrong Password"). ▲ anomaly-candidate: pre-filled FSET password field defeats the empty-password check [app/bms/COSGN00.bms:175-180] [app/cbl/COSGN00C.cbl:123-127]. ○ Actual terminal behaviour is a question.
3. ● `MOVE FUNCTION UPPER-CASE(USERIDI OF COSGN0AI) TO WS-USER-ID, CDEMO-USER-ID`; `MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD` [app/cbl/COSGN00C.cbl:132-136]. These moves run **even when an error was just flagged** (no exit after `SEND-SIGNON-SCREEN`), and `CDEMO-USER-ID` is set **before** authentication [app/cbl/COSGN00C.cbl:117-136]. ● **Both the user id and the password are upper-cased before comparison** — the password check is case-insensitive [app/cbl/COSGN00C.cbl:135-136,223]. ▲ anomaly-candidate: password case-folding reduces the effective key space (a password `PassWord` and `PASSWORD` are equivalent) [app/cbl/COSGN00C.cbl:135-136].
4. ● `IF NOT ERR-FLG-ON PERFORM READ-USER-SEC-FILE` (§1.6); the paragraph then falls through to MAIN-PARA step 4 [app/cbl/COSGN00C.cbl:138-140].

### 1.5 SEND-SIGNON-SCREEN / POPULATE-HEADER-INFO — screen build

1. ● `PERFORM POPULATE-HEADER-INFO`; `MOVE WS-MESSAGE TO ERRMSGO OF COSGN0AO`; `EXEC CICS SEND MAP('COSGN0A') MAPSET('COSGN00') FROM(COSGN0AO) ERASE CURSOR` [app/cbl/COSGN00C.cbl:147-157]. ◐ `CURSOR` without an argument uses the `-1` placed in a `<field>L` (symbolic cursor positioning), which is why every error branch moves `-1` to `USERIDL` or `PASSWDL` [app/cbl/COSGN00C.cbl:82,121,126,244,250,255].
2. ● `ERRMSGO` is `PIC X(78)` while `WS-MESSAGE` is `PIC X(80)`; the MOVE truncates two bytes — all message literals in the packet are 50 bytes or shorter, so nothing is lost in practice [app/cpy-bms/COSGN00.CPY:152] [app/cbl/COSGN00C.cbl:38,120,125,242,249,254] [app/cpy/CSMSG01Y.cpy:18-21].
3. ◐ `COSGN0AO REDEFINES COSGN0AI`: on an error re-display within the same task the `SEND ... FROM(COSGN0AO)` transmits back the bytes just received in `USERIDI`/`PASSWDI` (the `O` fields overlay the `I` fields) — the typed password travels back to the terminal into the `DRK` field [app/cpy-bms/COSGN00.CPY:17,72,78,85,140,146] [app/cbl/COSGN00C.cbl:151-157]. ▲ anomaly-candidate (◐): password echoed back to the terminal on failed attempts.
4. ● POPULATE-HEADER-INFO: `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA`; titles `CCDA-TITLE01`/`CCDA-TITLE02` → `TITLE01O`/`TITLE02O`; `WS-TRANID` → `TRNNAMEO`; `WS-PGMNAME` → `PGMNAMEO` [app/cbl/COSGN00C.cbl:179-184].
5. ● Date: `WS-CURDATE-MONTH → WS-CURDATE-MM`, `WS-CURDATE-DAY → WS-CURDATE-DD`, `WS-CURDATE-YEAR(3:2) → WS-CURDATE-YY`, then `WS-CURDATE-MM-DD-YY → CURDATEO` (format `mm/dd/yy`, two-digit year) [app/cbl/COSGN00C.cbl:186-190] [app/cpy/CSDAT01Y.cpy:30-35]. Worked example: `CURRENT-DATE` = `2026092014253012+0000` → `WS-CURDATE-YEAR=2026`, `MONTH=09`, `DAY=20` → `CURDATEO = '09/20/26'`.
6. ● Time: `WS-CURTIME-HOURS → WS-CURTIME-HH`, `WS-CURTIME-MINUTE → WS-CURTIME-MM`, `WS-CURTIME-SECOND → WS-CURTIME-SS`, then `WS-CURTIME-HH-MM-SS → CURTIMEO` [app/cbl/COSGN00C.cbl:192-196] [app/cpy/CSDAT01Y.cpy:36-41]. Same example → `CURTIMEO = '14:25:30 '` (8 characters into a `PIC X(9)` field, right-padded) [app/cpy-bms/COSGN00.CPY:122].
7. ● `EXEC CICS ASSIGN APPLID(APPLIDO OF COSGN0AO)`; `EXEC CICS ASSIGN SYSID(SYSIDO OF COSGN0AO)` — region applid and sysid shown on row 3 [app/cbl/COSGN00C.cbl:198-204] [app/bms/COSGN00.bms:80-93].

### 1.6 READ-USER-SEC-FILE — the credential decision

1. ● `EXEC CICS READ DATASET(WS-USRSEC-FILE) INTO(SEC-USER-DATA) LENGTH(LENGTH OF SEC-USER-DATA) RIDFLD(WS-USER-ID) KEYLENGTH(LENGTH OF WS-USER-ID) RESP(WS-RESP-CD) RESP2(WS-REAS-CD)` — a full-key (8 byte) equal read of CICS file `USRSEC`, no `UPDATE`, no `GENERIC`, no `GTEQ` [app/cbl/COSGN00C.cbl:211-219]. ● `USRSEC` maps to `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (`KEYS(8,0)`) [app/csd/CARDDEMO.CSD:88-89] [app/jcl/DUSRSECJ.jcl:64-65]. ● The key is the screen user id upper-cased, `PIC X(08)` to `PIC X(08)`, so a shorter id is space-padded (`'admin1'` → `'ADMIN1  '`, which does not match `'ADMIN001'`) [app/cbl/COSGN00C.cbl:45,132-133] [app/cpy-bms/COSGN00.CPY:72].
2. ● `EVALUATE WS-RESP-CD` on raw numbers, not `DFHRESP(...)` keywords [app/cbl/COSGN00C.cbl:221]:
   - `WHEN 0` (◐ `DFHRESP(NORMAL)`): `IF SEC-USR-PWD = WS-USER-PWD` — **plaintext, byte-for-byte, 8-character comparison of the stored password with the upper-cased input** [app/cbl/COSGN00C.cbl:222-223]. ▲ anomaly-candidate: passwords stored and compared in clear text; no hashing, salting or CICS/ESM verification [app/cpy/CSUSR01Y.cpy:21] [app/cbl/COSGN00C.cbl:223].
   - `WHEN 13` (◐ `DFHRESP(NOTFND)`): `WS-ERR-FLG = 'Y'`, `'User not found. Try again ...'`, cursor to `USERIDL`, `SEND-SIGNON-SCREEN` [app/cbl/COSGN00C.cbl:247-251].
   - `WHEN OTHER`: `WS-ERR-FLG = 'Y'`, `'Unable to verify the User ...'`, cursor to `USERIDL`, `SEND-SIGNON-SCREEN`; `WS-REAS-CD` (RESP2) is never examined or displayed [app/cbl/COSGN00C.cbl:252-256,44].
   ▲ anomaly-candidate: distinct messages for "user not found" and "wrong password" allow user-id enumeration [app/cbl/COSGN00C.cbl:242,249].
3. ● Password match → session context is written into the commarea: `CDEMO-FROM-TRANID ← WS-TRANID ('CC00')`, `CDEMO-FROM-PROGRAM ← WS-PGMNAME ('COSGN00C')`, `CDEMO-USER-ID ← WS-USER-ID`, `CDEMO-USER-TYPE ← SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT ← ZEROS` (= `CDEMO-PGM-ENTER`) [app/cbl/COSGN00C.cbl:224-228] [app/cpy/COCOM01Y.cpy:29-30]. ● `CDEMO-TO-TRANID`, `CDEMO-TO-PROGRAM` and every field outside `CDEMO-GENERAL-INFO` are left untouched [app/cbl/COSGN00C.cbl:224-240] [app/cpy/COCOM01Y.cpy:23-24,32-44].
4. ● Routing: `IF CDEMO-USRTYP-ADMIN` (`CDEMO-USER-TYPE = 'A'`) → `EXEC CICS XCTL PROGRAM('COADM01C') COMMAREA(CARDDEMO-COMMAREA)`; `ELSE` → `EXEC CICS XCTL PROGRAM('COMEN01C') COMMAREA(CARDDEMO-COMMAREA)` [app/cbl/COSGN00C.cbl:230-240] [app/cpy/COCOM01Y.cpy:27]. ● The `ELSE` branch takes **every** non-`'A'` value — `'U'`, blank, or anything else — to the user menu; `CDEMO-USRTYP-USER` (`'U'`) is never tested [app/cbl/COSGN00C.cbl:230-240] [app/cpy/COCOM01Y.cpy:28]. ▲ anomaly-candidate: user type not validated against the known set; unknown types silently get standard-user access [app/cbl/COSGN00C.cbl:235-239]. ● No `LENGTH` on the XCTL (◐ translator default = length of `CARDDEMO-COMMAREA`) [app/cbl/COSGN00C.cbl:231-239].
5. ● Password mismatch → `'Wrong Password. Try again ...'`, cursor to `PASSWDL`, `SEND-SIGNON-SCREEN`; this branch **does not** set `WS-ERR-FLG` (the other three error branches do) — no functional effect because nothing tests the flag afterwards [app/cbl/COSGN00C.cbl:241-246,138-140].
6. ● Worked example (seed data): input `admin001` / `password` → upper-cased `ADMIN001` / `PASSWORD` → READ key `ADMIN001` → RESP 0, record `ADMIN001MARGARET            GOLD                PASSWORDA` → `SEC-USR-PWD = 'PASSWORD'` equals `WS-USER-PWD` → `SEC-USR-TYPE = 'A'` → XCTL `COADM01C` [app/jcl/DUSRSECJ.jcl:35] [app/cpy/CSUSR01Y.cpy:18-22] [app/cbl/COSGN00C.cbl:223-234]. Input `USER0001` / `Password` → `PASSWORD` matches, type `'U'` → XCTL `COMEN01C` [app/jcl/DUSRSECJ.jcl:40] [app/cbl/COSGN00C.cbl:236-239]. Input `ADMIN001` / `passwor` → `'PASSWOR '` ≠ `'PASSWORD'` → "Wrong Password" [app/cbl/COSGN00C.cbl:223,242].
7. ● What is **absent** from the decision: no failed-attempt counter, no lockout, no last-logon update (the READ is not `UPDATE` and the record has no such fields), no audit record (no `WRITEQ`, `WRITE`, `SYNCPOINT` or journal call anywhere), no password expiry, no minimum length beyond the 8-byte field [app/cbl/COSGN00C.cbl:72-257] [app/cpy/CSUSR01Y.cpy:17-23]. ▲ anomaly-candidate: no brute-force protection and no authentication audit trail.

### 1.7 Session context after sign-on (how "session" works in this system)

- ● The only "session" is the commarea: `CDEMO-USER-ID` and `CDEMO-USER-TYPE` are written by COSGN00C at sign-on and carried by every subsequent `XCTL ... COMMAREA(CARDDEMO-COMMAREA)` / `RETURN ... COMMAREA` [app/cbl/COSGN00C.cbl:224-240] [app/cbl/COMEN01C.cbl:178-187] [app/cbl/COUSR01C.cbl:170-178].
- ● In the two downstream programs where a re-derivation of the type exists, it is commented out: `*              MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` [app/cbl/COMEN01C.cbl:181-182] and `*    MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` [app/cbl/COUSR01C.cbl:172-173] (targeted spans; programs owned by other units). ◐ The privilege established at sign-on is therefore trusted for the rest of the pseudo-conversation without re-verification. ○ Whether that was a deliberate design decision is a question.
- ● Sign-off = PF3 in a menu → `RETURN-TO-SIGNON-SCREEN` → `XCTL PROGRAM('COSGN00C')` with no commarea → COSGN00C `EIBCALEN = 0` → blank sign-on screen; nothing is written or cleared server-side because nothing was stored server-side [app/cbl/COMEN01C.cbl:96-98,196-203] [app/cbl/COADM01C.cbl:100-102,163-170] [app/cbl/COSGN00C.cbl:80-83].
- ● Downstream enforcement of the session: both menus test only `IF EIBCALEN = 0` → `MOVE 'COSGN00C' TO CDEMO-FROM-PROGRAM`, `PERFORM RETURN-TO-SIGNON-SCREEN` (XCTL to COSGN00C without commarea); a non-empty commarea of any content passes, and `CDEMO-USER-ID`/`CDEMO-USER-TYPE` are never checked for being non-blank or for matching a `USRSEC` record [app/cbl/COMEN01C.cbl:82-90] [app/cbl/COADM01C.cbl:86-94] (targeted spans, other units). ▲ anomaly-candidate (◐): the presence of a commarea is the only proof of sign-on the menus require. ○ Question.
- ● PF3 **on the sign-on screen itself** → `SEND TEXT` of `CCDA-MSG-THANK-YOU` and `EXEC CICS RETURN` without `TRANSID`: the pseudo-conversation ends and the terminal is left at the native CICS screen [app/cbl/COSGN00C.cbl:88-90,164-172].
- ● `COUSR01C.RETURN-TO-PREV-SCREEN` XCTLs to `CDEMO-TO-PROGRAM` (defaulted to `'COSGN00C'`) **with** `COMMAREA(CARDDEMO-COMMAREA)` [app/cbl/COUSR01C.cbl:165-178]. ◐ If that path ever reaches COSGN00C, `EIBCALEN > 0` and the program evaluates the `EIBAID` of the *previous* screen: PF3 → thank-you and end of conversation; ENTER → `RECEIVE MAP COSGN0A` against a screen that is not the sign-on map (RESP ignored, §1.4 step 1). ○ Reachability depends on the caller's `CDEMO-TO-PROGRAM` handling (other unit) — question.

### 1.8 SEND-PLAIN-TEXT — exit

- ● `EXEC CICS SEND TEXT FROM(WS-MESSAGE) LENGTH(LENGTH OF WS-MESSAGE) ERASE FREEKB`, then `EXEC CICS RETURN` (no TRANSID, no COMMAREA) [app/cbl/COSGN00C.cbl:164-172]. ● The message used is `CCDA-MSG-THANK-YOU PIC X(50)` from `CSMSG01Y`, not `CCDA-THANK-YOU` from `COTTL01Y` (the latter is unused by this program) [app/cbl/COSGN00C.cbl:89] [app/cpy/CSMSG01Y.cpy:18-19] [app/cpy/COTTL01Y.cpy:23-24].

### 1.9 External calls (complete list)

| Call | Target / resource | Anchor |
|---|---|---|
| `EXEC CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA) LENGTH(LENGTH OF CARDDEMO-COMMAREA)` | transaction `CC00` (self) | ● [app/cbl/COSGN00C.cbl:98-102] |
| `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00') RESP RESP2` | sign-on map | ● [app/cbl/COSGN00C.cbl:110-115] |
| `EXEC CICS SEND MAP('COSGN0A') MAPSET('COSGN00') FROM(COSGN0AO) ERASE CURSOR` | sign-on map | ● [app/cbl/COSGN00C.cbl:151-157] |
| `EXEC CICS SEND TEXT FROM(WS-MESSAGE) LENGTH(LENGTH OF WS-MESSAGE) ERASE FREEKB` | terminal | ● [app/cbl/COSGN00C.cbl:164-169] |
| `EXEC CICS RETURN` (no TRANSID) | end of pseudo-conversation | ● [app/cbl/COSGN00C.cbl:171-172] |
| `EXEC CICS ASSIGN APPLID(...)`, `EXEC CICS ASSIGN SYSID(...)` | region attributes | ● [app/cbl/COSGN00C.cbl:198-204] |
| `EXEC CICS READ DATASET(WS-USRSEC-FILE) INTO(SEC-USER-DATA) LENGTH(...) RIDFLD(WS-USER-ID) KEYLENGTH(...) RESP RESP2` | CICS file `USRSEC` → `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` | ● [app/cbl/COSGN00C.cbl:211-219] [app/csd/CARDDEMO.CSD:88-89] |
| `EXEC CICS XCTL PROGRAM('COADM01C') COMMAREA(CARDDEMO-COMMAREA)` | admin menu (other unit) | ● [app/cbl/COSGN00C.cbl:231-234] |
| `EXEC CICS XCTL PROGRAM('COMEN01C') COMMAREA(CARDDEMO-COMMAREA)` | user menu (other unit) | ● [app/cbl/COSGN00C.cbl:236-239] |
| `FUNCTION CURRENT-DATE`, `FUNCTION UPPER-CASE` | COBOL intrinsics | ● [app/cbl/COSGN00C.cbl:132,135,179] |

- ● No `HANDLE CONDITION`/`HANDLE ABEND`, no DB2, no MQ, no TS/TD queues, no `SYNCPOINT` [app/cbl/COSGN00C.cbl:72-257].

### 1.10 Error and edge handling summary

| Situation | Behaviour | Anchor |
|---|---|---|
| First entry (`EIBCALEN = 0`) | blank screen, cursor on user id | ● [app/cbl/COSGN00C.cbl:80-83] |
| Key other than ENTER/PF3 | `'Invalid key pressed. Please see below...'`, screen re-sent | ● [app/cbl/COSGN00C.cbl:91-94] [app/cpy/CSMSG01Y.cpy:20-21] |
| Empty user id | `'Please enter User ID ...'`, cursor user id | ● [app/cbl/COSGN00C.cbl:118-122] |
| Empty password (see §1.4 step 2 caveat) | `'Please enter Password ...'`, cursor password | ● [app/cbl/COSGN00C.cbl:123-127] |
| `RECEIVE MAP` failure | undetected, processing continues | ● [app/cbl/COSGN00C.cbl:110-118] |
| User id not on file (`RESP 13`) | `'User not found. Try again ...'` | ● [app/cbl/COSGN00C.cbl:247-251] |
| Any other READ response | `'Unable to verify the User ...'`; RESP2 dropped | ● [app/cbl/COSGN00C.cbl:252-256] |
| Password mismatch | `'Wrong Password. Try again ...'`, flag not set, cursor password | ● [app/cbl/COSGN00C.cbl:241-246] |
| PF3 on sign-on | `'Thank you for using CardDemo application...'` as plain text; conversation ends | ● [app/cbl/COSGN00C.cbl:88-90,164-172] |
| Lower-case input | folded to upper case for both id and password | ● [app/cbl/COSGN00C.cbl:132-136] |
| Field lengths | user id and password capped at 8 by the map (`LENGTH=8`, hint `'(8 Char)'`) | ● [app/bms/COSGN00.bms:156-160,165-169,175-180,185-189] |

---

## 2. Copybook CSUSR01Y — user security record (critical path)

- ● `01 SEC-USER-DATA` with `SEC-USR-ID X(08)`, `SEC-USR-FNAME X(20)`, `SEC-USR-LNAME X(20)`, `SEC-USR-PWD X(08)`, `SEC-USR-TYPE X(01)`, `SEC-USR-FILLER X(23)` [app/cpy/CSUSR01Y.cpy:17-23] (full dictionary in `data-dictionary.md` §1).
- ● The copybook defines no level-88 for `SEC-USR-TYPE`; the valid values `'A'`/`'U'` exist only on the commarea mirror `CDEMO-USER-TYPE` [app/cpy/CSUSR01Y.cpy:22] [app/cpy/COCOM01Y.cpy:26-28].
- ● Read here by COSGN00C only; the name `USRSEC` also appears in `COADM01C`, `COMEN01C`, `COUSR00C`, `COUSR01C`, `COUSR02C`, `COUSR03C` (grep, programs owned by other units — user maintenance is not in this packet) [app/cbl/COSGN00C.cbl:55].

---

## 3. Job DUSRSECJ — build and load the user security file

- ● Job card `DUSRSECJ JOB 'DEF USRSEC FILE',REGION=8M,CLASS=A,MSGCLASS=H,NOTIFY=&SYSUID`; STEP01/02/03 route `SYSPRINT` (STEP03 also `SYSOUT`) to `SYSOUT=*`; STEP03 allocates `IN`/`OUT` with `DISP=SHR`; the version trailer `CardDemo_v1.0-15-g27d6c6f-68 Date: 2022-07-19` follows the null statement `//` [app/jcl/DUSRSECJ.jcl:1-2,51,60,82-85,89-91].
1. ● `PREDEL`: `IEFBR14`, `DD01 DSN=AWS.M2.CARDDEMO.USRSEC.PS DISP=(MOD,DELETE,DELETE)` — drop any previous seed file [app/jcl/DUSRSECJ.jcl:23-26].
2. ● `STEP01`: `IEBGENER`, `SYSUT1 DD *` in-stream user records (ids `ADMIN001`..`ADMIN005` type `A`, `USER0001`..`USER0005` type `U`, all password `PASSWORD`), `SYSUT2 DSN=AWS.M2.CARDDEMO.USRSEC.PS DISP=(NEW,CATLG,DELETE) DCB=(LRECL=80,RECFM=FB,DSORG=PS,BLKSIZE=0) UNIT=SYSAD SPACE=(TRK,(10,5),RLSE)`, `SYSIN DD DUMMY` [app/jcl/DUSRSECJ.jcl:32-52]. ▲ anomaly-candidate: clear-text credentials in JCL and a shared default password; the seed PS stays catalogued after the load (no post-delete step) [app/jcl/DUSRSECJ.jcl:35-47,54-89]. ● The catalog listing confirms `NONVSAM AWS.M2.CARDDEMO.USRSEC.PS` exists alongside the KSDS [app/catlg/LISTCAT.txt:3831,3846].
3. ● `STEP02`: `IDCAMS` — `DELETE AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, `SET MAXCC = 0`, `DEFINE CLUSTER (NAME(AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS) KEYS(8,0) RECORDSIZE(80,80) REUSE INDEXED TRACKS(45,15) FREESPACE(10,15) CISZ(8192)) DATA (NAME(...KSDS.DAT)) INDEX (NAME(...KSDS.IDX))` [app/jcl/DUSRSECJ.jcl:58-73]. ● No `SHAREOPTIONS` given (catalog shows the default `SHROPTNS(1,3)`), no RACF/encryption attributes (`RACF (NO)`, `DATA SET ENCRYPTION (NO)` in the catalog snapshot) [app/catlg/LISTCAT.txt:3868-3869,3885]. ▲ anomaly-candidate: credential store defined without dataset-level protection (as far as the listing shows).
4. ● `STEP03`: `IDCAMS REPRO INFILE(IN) OUTFILE(OUT)` from `USRSEC.PS` into the KSDS [app/jcl/DUSRSECJ.jcl:80-87]. ◐ Running this job in a live region wipes every user added online (the KSDS is deleted and redefined) and restores the default credentials; the job has no CICS close/open step around it, unlike `TRANFILE`, and the job comment does not restrict it to initial setup [app/jcl/DUSRSECJ.jcl:19-89]. ● No scheduler or JCL under `app/` references `DUSRSECJ` (grep). ○ Intended use (one-time seed vs. reset procedure) is a question.
5. ● Sibling job `ESDSRRDS` defines `AWS.M2.CARDDEMO.USRSEC.VSAM.ESDS` (`NONINDEXED`) and `AWS.M2.CARDDEMO.USRSEC.VSAM.RRDS` (`NUMBERED`), both `RECORDSIZE(80,80) REUSE`, loaded from a different PS `AWS.M2.CARDDEMO.ESDSRRDS.PS` [app/jcl/ESDSRRDS.jcl:1,63-72,81-82,97-106,115-116]. ● Neither is the CICS `USRSEC` file [app/csd/CARDDEMO.CSD:88-89]. ○ Whether anything reads these copies is a question.
6. ● Operational context (from unit transaction-posting, ledger): CICS file `USRSEC` is closed by `CLOSEFIL` and reopened by `OPENFIL` around the batch posting chain [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/OPENFIL.jcl:26-30]. ◐ During that window every sign-on attempt hits the `WHEN OTHER` branch ("Unable to verify the User ...") [app/cbl/COSGN00C.cbl:252-256].

---

## 4. Screen definition COSGN00.bms / COSGN00.CPY

- ● Mapset `COSGN00`, map `COSGN0A`, 24x80, `MODE=INOUT`, `EXTATT=YES`, `TIOAPFX=YES`, `CTRL=(ALARM,FREEKB)` (alarm sounds on every SEND) [app/bms/COSGN00.bms:19-28].
- ● Input fields: `USERID` `(19,43)` `ATTRB=(FSET,IC,NORM,UNPROT) LENGTH=8` — cursor lands here by default; `PASSWD` `(20,43)` `ATTRB=(DRK,FSET,UNPROT) LENGTH=8 INITIAL='________'` — non-display [app/bms/COSGN00.bms:156-160,175-180]. Only two enterable fields exist; every other field is `ASKIP`/`PROT` [app/bms/COSGN00.bms:29-205].
- ● Message field `ERRMSG` `(23,1)` `ATTRB=(ASKIP,BRT,FSET) COLOR=RED LENGTH=78`; footer `'ENTER=Sign-on  F3=Exit'` documents the only two keys handled [app/bms/COSGN00.bms:197-205] [app/cbl/COSGN00C.cbl:85-95].
- ● Header fields `TRNNAME`, `TITLE01`, `CURDATE`, `PGMNAME`, `TITLE02`, `CURTIME`, `APPLID`, `SYSID` are all protected and filled by `POPULATE-HEADER-INFO` [app/bms/COSGN00.bms:34-93] [app/cbl/COSGN00C.cbl:177-204].
- ● Decorative content: banner line 5 and the nine-line "NATIONAL RESERVE NOTE ... THE UNITED STATES OF KICSLAND ... ONE DOLLAR" drawing on rows 7-15 [app/bms/COSGN00.bms:94-144].
- ● The symbolic map copybook `COSGN00.CPY` is the generated `COSGN0AI`/`COSGN0AO` pair; field order and lengths match the `.bms` (see `data-dictionary.md` §3). The `.bms` version trailer (`v1.0-70`, 2022-08-22) is newer than the program's (`v1.0-15`, 2022-07-19); the `.CPY` carries none [app/bms/COSGN00.bms:209] [app/cbl/COSGN00C.cbl:259] [app/cpy-bms/COSGN00.CPY:1-152]. ◐ Since lengths and order agree, the regenerated copybook is consistent with the newer BMS.

---

## 5. Shared copybooks COCOM01Y, COTTL01Y, CSDAT01Y, CSMSG01Y

- ● `COCOM01Y` (`CARDDEMO-COMMAREA`) is the cross-transaction context shared by every online program (list in `data-dictionary.md` §2); this unit writes only `CDEMO-FROM-TRANID`, `CDEMO-FROM-PROGRAM`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE`, `CDEMO-PGM-CONTEXT` [app/cpy/COCOM01Y.cpy:19-44] [app/cbl/COSGN00C.cbl:134,224-228].
- ● `COTTL01Y`, `CSMSG01Y`: display constants (titles, thank-you, invalid-key) [app/cpy/COTTL01Y.cpy:17-24] [app/cpy/CSMSG01Y.cpy:17-21].
- ● `CSDAT01Y`: `WS-DATE-TIME` work area; COSGN00C uses `WS-CURDATE-DATA`, `WS-CURDATE-MM-DD-YY`, `WS-CURTIME-HH-MM-SS` and leaves `WS-TIMESTAMP` and `WS-CURTIME-MILSEC` unused [app/cpy/CSDAT01Y.cpy:17-55] [app/cbl/COSGN00C.cbl:179-196].

---

## 6. Anomaly candidates (collected)

- ▲ anomaly-candidate: plaintext password storage and comparison (`SEC-USR-PWD = WS-USER-PWD`) [app/cpy/CSUSR01Y.cpy:21] [app/cbl/COSGN00C.cbl:223].
- ▲ anomaly-candidate: password upper-cased before comparison — case-insensitive passwords [app/cbl/COSGN00C.cbl:135-136].
- ▲ anomaly-candidate: user-enumeration via distinct "User not found" / "Wrong Password" messages [app/cbl/COSGN00C.cbl:242,249].
- ▲ anomaly-candidate: no lockout, attempt counter, or authentication audit [app/cbl/COSGN00C.cbl:209-257] [app/cpy/CSUSR01Y.cpy:17-23].
- ▲ anomaly-candidate: user type not validated; any non-`'A'` value routes to the user menu [app/cbl/COSGN00C.cbl:230-240].
- ▲ anomaly-candidate: `RECEIVE MAP` RESP ignored; RESP2 never examined [app/cbl/COSGN00C.cbl:110-118,252-256].
- ▲ anomaly-candidate: inbound commarea never consumed; first-entry RETURN sends an uninitialised commarea [app/cbl/COSGN00C.cbl:65-67,80-83,98-102] [app/cpy/COCOM01Y.cpy:19-44].
- ▲ anomaly-candidate (◐): FSET password field pre-filled with `'________'` defeats the empty-password check [app/bms/COSGN00.bms:175-180] [app/cbl/COSGN00C.cbl:123-127].
- ▲ anomaly-candidate (◐): typed password echoed back to the terminal on error re-display through the `I`/`O` overlay [app/cpy-bms/COSGN00.CPY:78,146] [app/cbl/COSGN00C.cbl:151-157].
- ▲ anomaly-candidate: `CDEMO-USER-ID` set before authentication succeeds [app/cbl/COSGN00C.cbl:132-134].
- ▲ anomaly-candidate: seed credentials in clear text in JCL, shared default password, seed PS left catalogued, credential KSDS without RACF/encryption in the catalog snapshot [app/jcl/DUSRSECJ.jcl:35-47] [app/catlg/LISTCAT.txt:3831,3868-3869].
- ▲ anomaly-candidate: `DUSRSECJ` deletes/redefines the live credential file with no CICS close/open and no scheduler guard [app/jcl/DUSRSECJ.jcl:58-87].
- ▲ anomaly-candidate: raw response codes `0`/`13` instead of `DFHRESP(NORMAL)`/`DFHRESP(NOTFND)` [app/cbl/COSGN00C.cbl:222,247].
- ▲ anomaly-candidate: `CDEMO-USER-TYPE` re-derivation commented out downstream; privilege trusted from the commarea for the whole conversation [app/cbl/COMEN01C.cbl:181-182] [app/cbl/COUSR01C.cbl:172-173].
- ▲ anomaly-candidate (◐): `TRANSACTION(CC00)` defined `CONFDATA(NO) TRACE(YES) DUMP(YES)` and `PROGRAM(COSGN00C)` `CEDF(YES)` — clear-text password in terminal input not marked confidential for trace/dump/EDF [app/csd/CARDDEMO.CSD:252,382-383] [app/cbl/COSGN00C.cbl:110-115].
- ▲ anomaly-candidate (◐): invalid-key path sends `COSGN0AO` without `LOW-VALUES` clear, without `RECEIVE` and without a `-1` cursor mark; transaction is `STORAGECLEAR(NO)` [app/cbl/COSGN00C.cbl:80-83,91-94,151-157] [app/csd/CARDDEMO.CSD:380].
- ▲ anomaly-candidate (◐): menus accept any non-empty commarea as proof of sign-on (`IF EIBCALEN = 0` is the only guard; `CDEMO-USER-ID`/`CDEMO-USER-TYPE` never validated) [app/cbl/COMEN01C.cbl:82-90] [app/cbl/COADM01C.cbl:86-94].
