# authentication-and-session — analysis

Single-packet unit (authentication-and-session.p1): all nine packet files read end to end — `app/cbl/COSGN00C.cbl` (critical, read fully to the end), `app/cpy/CSUSR01Y.cpy` (critical, read fully), `app/bms/COSGN00.bms`, `app/cpy-bms/COSGN00.CPY`, `app/cpy/COCOM01Y.cpy`, `app/cpy/COTTL01Y.cpy`, `app/cpy/CSDAT01Y.cpy`, `app/cpy/CSMSG01Y.cpy`, `app/jcl/DUSRSECJ.jcl`. No windowed or partial reads.

## COSGN00C — sign-on screen program (critical path)

CICS COBOL, `PROGRAM-ID. COSGN00C` ● [app/cbl/COSGN00C.cbl:22-23]; header comment: `Signon Screen for the CardDemo Application` ● [app/cbl/COSGN00C.cbl:5]. Pseudo-conversational sign-on: it sends BMS map `COSGN0A`, validates the entered User ID / Password against the `USRSEC` user-security file, and hands the authenticated session context (the `CARDDEMO-COMMAREA`) to the admin or user menu via `XCTL`. The program itself writes nothing — its only file access is a single `EXEC CICS READ` ● [app/cbl/COSGN00C.cbl:209-257].

### Files in use

One CICS-managed file, read-only; the program has no `SELECT`/`OPEN`/`WRITE` anywhere ● [app/cbl/COSGN00C.cbl:29-72]:

| CICS file | Access | Record | Key | Anchor |
|---|---|---|---|---|
| `USRSEC` (literal `WS-USRSEC-FILE PIC X(08) VALUE 'USRSEC  '`) | `EXEC CICS READ`, `RIDFLD (WS-USER-ID)`, `KEYLENGTH (LENGTH OF WS-USER-ID)` = 8 | `SEC-USER-DATA` (80 bytes) | `SEC-USR-ID` X(08); VSAM cluster `KEYS(8,0)` ● [app/jcl/DUSRSECJ.jcl:65] | ● [app/cbl/COSGN00C.cbl:39] [app/cbl/COSGN00C.cbl:211-219] |

### Main algorithm (numbered)

1. ● Reset per-invocation state: `SET ERR-FLG-OFF TO TRUE`; `MOVE SPACES TO WS-MESSAGE ERRMSGO OF COSGN0AO` [app/cbl/COSGN00C.cbl:75-78].
2. ● First-invocation test: `IF EIBCALEN = 0` → `MOVE LOW-VALUES TO COSGN0AO`, `MOVE -1 TO USERIDL OF COSGN0AI` (BMS cursor-placement convention: `-1` in the length halfword parks the cursor on the User ID field), `PERFORM SEND-SIGNON-SCREEN` [app/cbl/COSGN00C.cbl:80-83]. The incoming commarea **contents** are never read anywhere in the program — only `EIBCALEN` is tested ● [app/cbl/COSGN00C.cbl:80-96].
   ▲ anomaly-candidate: D1 dead declaration — linkage `01 DFHCOMMAREA / 05 LK-COMMAREA PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` is declared but no statement references it; only the EIB field `EIBCALEN` is used ● [app/cbl/COSGN00C.cbl:64-67] [app/cbl/COSGN00C.cbl:80]. Related: `*COPY DFHATTR.` is commented out ● [app/cbl/COSGN00C.cbl:59].
3. ● Subsequent invocations (`EIBCALEN ≠ 0`): `EVALUATE EIBAID` — `DFHENTER` → `PERFORM PROCESS-ENTER-KEY`; `DFHPF3` → `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE`, `PERFORM SEND-PLAIN-TEXT` (exit path); `WHEN OTHER` → `WS-ERR-FLG 'Y'`, `CCDA-MSG-INVALID-KEY` message, re-send the sign-on screen ● [app/cbl/COSGN00C.cbl:85-95].
4. ● Quasi-conversational park: `EXEC CICS RETURN TRANSID (WS-TRANID) COMMAREA (CARDDEMO-COMMAREA) LENGTH(LENGTH OF CARDDEMO-COMMAREA)` — every path that has neither `XCTL`ed nor issued its own `RETURN` reaches this, parking the terminal on transaction `CC00` with the 160-byte commarea (◐ size = sum of the `COCOM01Y` PICs, [app/cpy/COCOM01Y.cpy:19-44]) ● [app/cbl/COSGN00C.cbl:98-102].
5. ● `PROCESS-ENTER-KEY` [app/cbl/COSGN00C.cbl:108-140]:
   1. ● `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00') RESP(WS-RESP-CD) RESP2(WS-REAS-CD)` [app/cbl/COSGN00C.cbl:110-115].
   2. ● Presence checks (`EVALUATE TRUE`): `USERIDI OF COSGN0AI = SPACES OR LOW-VALUES` → error flag, message `'Please enter User ID ...'`, cursor `-1` on `USERIDL`, re-send; `PASSWDI OF COSGN0AI = SPACES OR LOW-VALUES` → `'Please enter Password ...'`, cursor on `PASSWDL`, re-send [app/cbl/COSGN00C.cbl:117-130].
   3. ● `MOVE FUNCTION UPPER-CASE(USERIDI OF COSGN0AI) TO WS-USER-ID CDEMO-USER-ID`; `MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD` — both credential halves are case-folded before use, and the user id is written into the commarea even when validation already failed [app/cbl/COSGN00C.cbl:132-136].
   4. ● `IF NOT ERR-FLG-ON PERFORM READ-USER-SEC-FILE` [app/cbl/COSGN00C.cbl:138-140].
6. ● `POPULATE-HEADER-INFO` [app/cbl/COSGN00C.cbl:177-204]: `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA`; `CCDA-TITLE01/CCDA-TITLE02 → TITLE01O/TITLE02O`; `WS-TRANID → TRNNAMEO`; `WS-PGMNAME → PGMNAMEO`; screen date assembled into `WS-CURDATE-MM-DD-YY` (`mm/dd/yy`) with the 2-digit year taken as `WS-CURDATE-YEAR(3:2)`; time into `WS-CURTIME-HH-MM-SS` (`hh:mm:ss`); `EXEC CICS ASSIGN APPLID(APPLIDO OF COSGN0AO)` and `EXEC CICS ASSIGN SYSID(SYSIDO OF COSGN0AO)` fill the header row [app/cbl/COSGN00C.cbl:179-204].
7. ● `SEND-SIGNON-SCREEN`: `PERFORM POPULATE-HEADER-INFO`; `MOVE WS-MESSAGE TO ERRMSGO OF COSGN0AO`; `EXEC CICS SEND MAP('COSGN0A') MAPSET('COSGN00') FROM(COSGN0AO) ERASE CURSOR` [app/cbl/COSGN00C.cbl:145-157].
8. ● `READ-USER-SEC-FILE` [app/cbl/COSGN00C.cbl:209-257]: `EXEC CICS READ DATASET (WS-USRSEC-FILE) INTO (SEC-USER-DATA) LENGTH (LENGTH OF SEC-USER-DATA) RIDFLD (WS-USER-ID) KEYLENGTH (LENGTH OF WS-USER-ID) RESP (WS-RESP-CD) RESP2 (WS-REAS-CD)`; then `EVALUATE WS-RESP-CD`:
   - `WHEN 0`: `IF SEC-USR-PWD = WS-USER-PWD` — direct string equality of cleartext values ● [app/cbl/COSGN00C.cbl:222-223].
     - Match → build the session context in the commarea [app/cbl/COSGN00C.cbl:224-228]: `CDEMO-FROM-TRANID = WS-TRANID ('CC00')`, `CDEMO-FROM-PROGRAM = WS-PGMNAME ('COSGN00C')`, `CDEMO-USER-ID = WS-USER-ID`, `CDEMO-USER-TYPE = SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT = ZEROS` (sets 88 `CDEMO-PGM-ENTER`). Then `IF CDEMO-USRTYP-ADMIN` → `EXEC CICS XCTL PROGRAM ('COADM01C') COMMAREA (CARDDEMO-COMMAREA)`; else → `EXEC CICS XCTL PROGRAM ('COMEN01C') COMMAREA (CARDDEMO-COMMAREA)` ● [app/cbl/COSGN00C.cbl:230-240]. `XCTL` transfers control within the same task (still transaction `CC00`); the commarea is the session token handed to the menu.
     - Mismatch → `'Wrong Password. Try again ...'`, cursor `-1` on `PASSWDL`, re-send sign-on screen ● [app/cbl/COSGN00C.cbl:241-246].
   - `WHEN 13` (CICS `NOTFND`): `'User not found. Try again ...'`, cursor on `USERIDL`, re-send ● [app/cbl/COSGN00C.cbl:247-251].
   - `WHEN OTHER`: `'Unable to verify the User ...'`, cursor on `USERIDL`, re-send ● [app/cbl/COSGN00C.cbl:252-256].

▲ anomaly-candidate: S1 plaintext secrets — passwords are stored cleartext (`SEC-USR-PWD PIC X(08)` ● [app/cpy/CSUSR01Y.cpy:21]), seeded as string literals in JCL [app/jcl/DUSRSECJ.jcl:35-44], and compared by plain equality ● [app/cbl/COSGN00C.cbl:223]; every seeded account shares the literal password `PASSWORD` (admins `'PASSWORD'+'A'`, users `'PASSWORD'+'U'` — ◐ byte positions derived in data-dictionary §1) [app/jcl/DUSRSECJ.jcl:35-44].

▲ anomaly-candidate: S1/S3-adjacent — both user id and password are case-folded with `FUNCTION UPPER-CASE` before comparison, making credentials case-insensitive and shrinking the effective password keyspace ● [app/cbl/COSGN00C.cbl:132-136].

▲ anomaly-candidate: S2 authorization gap — the admin/user routing decision rests solely on the record byte `SEC-USR-TYPE` copied into `CDEMO-USER-TYPE`; the `XCTL` targets receive the commarea with no re-validation in this packet, and the commarea is inter-transaction state that downstream code could trust ● [app/cbl/COSGN00C.cbl:224-239] (○ whether `COADM01C`/`COMEN01C` re-check anything, Q2).

▲ anomaly-candidate: D7 silent fallback — the `RECEIVE MAP` captures `RESP(WS-RESP-CD) RESP2(WS-REAS-CD)` but never tests them; a failed receive (e.g. `MAPFAIL`) falls through into validation on stale/low-value input and surfaces as `'Please enter User ID ...'` rather than the real error ● [app/cbl/COSGN00C.cbl:110-115] [app/cbl/COSGN00C.cbl:117-130] (`WS-RESP-CD` is next written by the `READ` at [app/cbl/COSGN00C.cbl:217]).

▲ anomaly-candidate: D8 dead data — `CCDA-THANK-YOU` is defined in `COTTL01Y` but referenced nowhere; the PF3 path uses `CCDA-MSG-THANK-YOU` from `CSMSG01Y` instead ● [app/cpy/COTTL01Y.cpy:23-24] [app/cbl/COSGN00C.cbl:89] [app/cpy/CSMSG01Y.cpy:18-19].

- Note ● no sign-on failure counter, delay or lockout exists anywhere in the source read — a wrong password simply re-prompts ● [app/cbl/COSGN00C.cbl:241-246] (○ intended external control?, Q4).

### Worked example (credential check)

Operator types `ADMIN001` / `password` and presses ENTER (seed record [app/jcl/DUSRSECJ.jcl:35]):

1. ● `RECEIVE MAP` returns `USERIDI='ADMIN001'`, `PASSWDI='password'` [app/cbl/COSGN00C.cbl:110-115].
2. ● Upper-case fold: `WS-USER-ID='ADMIN001'`, `WS-USER-PWD='PASSWORD'` (also `CDEMO-USER-ID='ADMIN001'`) [app/cbl/COSGN00C.cbl:132-136].
3. ● `READ USRSEC RIDFLD 'ADMIN001'` → RESP 0; seed record bytes give `SEC-USR-PWD='PASSWORD'` (positions 49–56 ◐) and `SEC-USR-TYPE='A'` (position 57 ◐) [app/cbl/COSGN00C.cbl:211-223] [app/jcl/DUSRSECJ.jcl:35].
4. ● `'PASSWORD' = 'PASSWORD'` holds → commarea becomes `{CDEMO-FROM-TRANID:'CC00', CDEMO-FROM-PROGRAM:'COSGN00C', CDEMO-USER-ID:'ADMIN001', CDEMO-USER-TYPE:'A', CDEMO-PGM-CONTEXT:0}`; `CDEMO-USRTYP-ADMIN` (88 on `'A'`, [app/cpy/COCOM01Y.cpy:27]) is true → `XCTL COADM01C` with `CARDDEMO-COMMAREA` [app/cbl/COSGN00C.cbl:223-234].
5. Non-admin variant: `USER0001` / `PASSWORD` → seed record [app/jcl/DUSRSECJ.jcl:40] has `SEC-USR-TYPE='U'` → `CDEMO-USRTYP-USER` branch → `XCTL COMEN01C` ● [app/cbl/COSGN00C.cbl:235-239].
6. Failure variants: `ADMIN001` / `WRONGPWD` → `'Wrong Password. Try again ...'` with cursor on the password field ● [app/cbl/COSGN00C.cbl:241-246]; unknown id `NOUSER01` → RESP 13 → `'User not found. Try again ...'` ● [app/cbl/COSGN00C.cbl:247-251].

### Error and edge handling

- ● Blank User ID / blank Password → field-specific message plus cursor repositioned to the offending field [app/cbl/COSGN00C.cbl:118-127].
- ● Wrong password, unknown user (RESP 13), any other read failure (RESP other) each produce a distinct message and a re-send [app/cbl/COSGN00C.cbl:241-256]; all three then fall through to the quasi-conversational `RETURN`, so the retry loop is the sign-on screen itself.
- ● Unrecognized attention keys (any `EIBAID` other than ENTER/PF3, e.g. CLEAR or PF1) → `'Invalid key pressed. Please see below...'` (`CCDA-MSG-INVALID-KEY`) and re-send [app/cbl/COSGN00C.cbl:91-94] [app/cpy/CSMSG01Y.cpy:20-21].
- ● Input length is bounded by the map fields themselves (`USERID`/`PASSWD` are `LENGTH=8` on the map, with `(8 Char)` hints rendered next to both) [app/bms/COSGN00.bms:156-160] [app/bms/COSGN00.bms:175-180] [app/bms/COSGN00.bms:165-169] — a longer entry cannot exceed the BMS field.
- ● The password field renders dark (`ATTRB=(DRK,FSET,UNPROT)`, `INITIAL='________'`) so the typed password is not echoed to the screen [app/bms/COSGN00.bms:175-180].
- ◐ After a failed attempt, `CDEMO-USER-ID` has already been stamped (step 5.3) before the read is skipped, so the commarea returned by the error `RETURN` carries the attempted id; nothing in this unit reads it back (the incoming commarea is ignored, step 2).
- ◐ On the success path the program initializes only `CDEMO-GENERAL-INFO` (`CDEMO-PGM-CONTEXT = ZEROS`); no statement assigns `CDEMO-CUSTOMER-INFO`, `CDEMO-ACCOUNT-INFO`, `CDEMO-CARD-INFO` or `CDEMO-MORE-INFO` before the `XCTL` (● absence of any such `MOVE` in the fully read source) — those subgroups cross the boundary in their task-initial working-storage state (○ what values the menus assume, Q6).

### External calls

- ● `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00') RESP RESP2` [app/cbl/COSGN00C.cbl:110-115].
- ● `EXEC CICS SEND MAP('COSGN0A') MAPSET('COSGN00') FROM(COSGN0AO) ERASE CURSOR` [app/cbl/COSGN00C.cbl:151-157].
- ● `EXEC CICS SEND TEXT FROM(WS-MESSAGE) LENGTH(LENGTH OF WS-MESSAGE) ERASE FREEKB` followed immediately by a bare `EXEC CICS RETURN` (no `TRANSID` — the terminal is released from `CC00` and the pseudo-conversation ends) [app/cbl/COSGN00C.cbl:164-172].
- ● `EXEC CICS RETURN TRANSID (WS-TRANID) COMMAREA (CARDDEMO-COMMAREA) LENGTH(LENGTH OF CARDDEMO-COMMAREA)` [app/cbl/COSGN00C.cbl:98-102].
- ● `EXEC CICS READ DATASET (WS-USRSEC-FILE) INTO (SEC-USER-DATA) ... RIDFLD (WS-USER-ID) KEYLENGTH ... RESP RESP2` [app/cbl/COSGN00C.cbl:211-219].
- ● `EXEC CICS XCTL PROGRAM ('COADM01C'|'COMEN01C') COMMAREA (CARDDEMO-COMMAREA)` [app/cbl/COSGN00C.cbl:230-239].
- ● `EXEC CICS ASSIGN APPLID(...)` and `SYSID(...)` [app/cbl/COSGN00C.cbl:198-204].
- ● `COPY DFHAID` (source of the `DFHENTER`/`DFHPF3` constants used at [app/cbl/COSGN00C.cbl:86-88]) and `COPY DFHBMSCA` [app/cbl/COSGN00C.cbl:57-58] — CICS system copybooks, not owned by this unit.
- ● No `CALL` statements, no DL/I, DB2 or MQ anywhere in the program (read end to end) [app/cbl/COSGN00C.cbl:72-257].

## COSGN00 / COSGN0A — sign-on BMS mapset and map

- ● Mapset `COSGN00`: `DFHMSD CTRL=(ALARM,FREEKB), EXTATT=YES, LANG=COBOL, MODE=INOUT, STORAGE=AUTO, TIOAPFX=YES, TYPE=&&SYSPARM` — `TIOAPFX=YES` explains the 12-byte filler at the head of `COSGN0AI` [app/bms/COSGN00.bms:19-25] [app/cpy-bms/COSGN00.CPY:18]; `EXTATT=YES` explains the extended attribute bytes (C/P/H/V and A/F/L) in the generated copybook ◐ [app/bms/COSGN00.bms:20] [app/cpy-bms/COSGN00.CPY:17-152].
- ● Map `COSGN0A`: `DFHMDI COLUMN=1, LINE=1, SIZE=(24,80)` — a full 24×80 screen [app/bms/COSGN00.bms:26-28].
- ● Input fields: `USERID` at (19,43), `LENGTH=8`, `ATTRB=(FSET,IC,NORM,UNPROT)`, green — cursor lands here first (`IC`) [app/bms/COSGN00.bms:156-160]; `PASSWD` at (20,43), `LENGTH=8`, `ATTRB=(DRK,FSET,UNPROT)` — dark so keystrokes are invisible, `INITIAL='________'` [app/bms/COSGN00.bms:175-180]. Both are followed by a dark 1-char attribute field and `LENGTH=0` continuation fields (standard BMS attribute handling for trailing unprotect fields) ● [app/bms/COSGN00.bms:161-196].
- ● Header/output fields: `TRNNAME` (1,8) len 4, `TITLE01` (1,21) len 40, `CURDATE` (1,71) len 8 `INITIAL='mm/dd/yy'`, `PGMNAME` (2,8) len 8, `TITLE02` (2,21) len 40, `CURTIME` (2,71) len 9 `INITIAL='Ahh:mm:ss'`, `APPLID` (3,8) len 8, `SYSID` (3,71) len 8 ● [app/bms/COSGN00.bms:34-93].
- ● `ERRMSG` at (23,1), `LENGTH=78`, `ATTRB=(ASKIP,BRT,FSET)`, red — the error line the program drives through `ERRMSGO` [app/bms/COSGN00.bms:197-200] [app/cbl/COSGN00C.cbl:149].
- ● Function-key legend rendered on the map: `ENTER=Sign-on  F3=Exit` at (24,1) ● [app/bms/COSGN00.bms:201-205]; banner art (a banknote drawing and `This is a Credit Card Demo Application for Mainframe Modernization`) occupies rows 5–15 ● [app/bms/COSGN00.bms:94-144]; the prompt `Type your User ID and Password, then press ENTER:` at (17,16) ● [app/bms/COSGN00.bms:145-150].

## Copybooks pulled in by COSGN00C

- ● `COPY COCOM01Y` (commarea), `COPY COSGN00` (compiled map structures), `COPY COTTL01Y`, `COPY CSDAT01Y`, `COPY CSMSG01Y`, `COPY CSUSR01Y` [app/cbl/COSGN00C.cbl:48-55]. `COPY COSGN00` resolves to the compiled map copybook `app/cpy-bms/COSGN00.CPY` ◐ (packet-declared pairing; field names `COSGN0AI`/`COSGN0AO` match the map exactly ● [app/cpy-bms/COSGN00.CPY:17,85]).
- ● `COTTL01Y` supplies the two screen titles actually used (`CCDA-TITLE01`, `CCDA-TITLE02` at [app/cbl/COSGN00C.cbl:181-182]); its third item `CCDA-THANK-YOU` is unused (▲ D8 above).
- ● `CSDAT01Y` supplies the current-date/time staging used by `POPULATE-HEADER-INFO`; only the `WS-CURDATE-DATA`, `WS-CURDATE-MM-DD-YY` and `WS-CURTIME-HH-MM-SS` subgroups are referenced — `WS-TIMESTAMP` is unused by this program ● [app/cbl/COSGN00C.cbl:179-196] (● absence of any `WS-TIMESTAMP` reference in the fully read source).
- ● `CSMSG01Y` supplies `CCDA-MSG-THANK-YOU` (PF3) and `CCDA-MSG-INVALID-KEY` (other keys) [app/cbl/COSGN00C.cbl:89,93] [app/cpy/CSMSG01Y.cpy:18-21].

## CSUSR01Y — user/security record layout

- ● `01 SEC-USER-DATA`: `SEC-USR-ID X(08)`, `SEC-USR-FNAME X(20)`, `SEC-USR-LNAME X(20)`, `SEC-USR-PWD X(08)`, `SEC-USR-TYPE X(01)`, `SEC-USR-FILLER X(23)` [app/cpy/CSUSR01Y.cpy:17-23]. Total 80 bytes ◐ (sum of PICs), matching the seed file `LRECL=80` ● [app/jcl/DUSRSECJ.jcl:48], the cluster `RECORDSIZE(80,80)` and key `KEYS(8,0)` ● [app/jcl/DUSRSECJ.jcl:65-66], and the program's `LENGTH (LENGTH OF SEC-USER-DATA)` read ● [app/cbl/COSGN00C.cbl:214].
- ◐ `SEC-USR-TYPE` valid values are `'A'` (admin) and `'U'` (user): seeded as the 57th byte of each JCL record (data-dictionary §9) and consumed through the 88 levels `CDEMO-USRTYP-ADMIN VALUE 'A'` / `CDEMO-USRTYP-USER VALUE 'U'` ● [app/cpy/COCOM01Y.cpy:26-28].
- ● The first and last names are read into the record area but never used by `COSGN00C` — only `SEC-USR-PWD` and `SEC-USR-TYPE` participate in the sign-on decision ● [app/cbl/COSGN00C.cbl:223-227].

## DUSRSECJ — user-security provisioning job

JCL job `//DUSRSECJ JOB 'DEF USRSEC FILE',REGION=8M,CLASS=A,MSGCLASS=H,NOTIFY=&SYSUID` ● [app/jcl/DUSRSECJ.jcl:1-2]. Four steps:

1. ● `PREDEL EXEC PGM=IEFBR14` deletes any prior `AWS.M2.CARDDEMO.USRSEC.PS` (`DD01 DD DSN=..., DISP=(MOD,DELETE,DELETE)`) [app/jcl/DUSRSECJ.jcl:23-26].
2. ● `STEP01 EXEC PGM=IEBGENER` generates the sequential seed file from ten in-stream 80-byte records (`SYSUT1 DD *` → `SYSUT2 DD DSN=AWS.M2.CARDDEMO.USRSEC.PS, DISP=(NEW,CATLG,DELETE), DCB=(LRECL=80,RECFM=FB,DSORG=PS,BLKSIZE=0), UNIT=SYSAD,SPACE=(TRK,(10,5),RLSE)`) [app/jcl/DUSRSECJ.jcl:32-52]; the ten records are `ADMIN001`–`ADMIN005` and `USER0001`–`USER0005` [app/jcl/DUSRSECJ.jcl:35-44].
3. ● `STEP02 EXEC PGM=IDCAMS`: `DELETE AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (with `SET MAXCC = 0` to tolerate absence), then `DEFINE CLUSTER (NAME(AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS) KEYS(8,0) RECORDSIZE(80,80) REUSE INDEXED TRACKS(45,15) FREESPACE(10,15) CISZ(8192))` with `DATA(...USRSEC.VSAM.KSDS.DAT)` and `INDEX(...USRSEC.VSAM.KSDS.IDX)` components [app/jcl/DUSRSECJ.jcl:58-74].
4. ● `STEP03 EXEC PGM=IDCAMS`: `REPRO INFILE(IN) OUTFILE(OUT)` copies `AWS.M2.CARDDEMO.USRSEC.PS` (DD `IN`, `DISP=SHR`) into `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (DD `OUT`, `DISP=SHR`) [app/jcl/DUSRSECJ.jcl:80-88].

Worked example (seed record → VSAM row): in-stream line `ADMIN001MARGARET            GOLD                PASSWORDA` [app/jcl/DUSRSECJ.jcl:35] lands as one 80-byte record whose `SEC-USR-ID='ADMIN001'` (bytes 1–8 ◐) becomes the KSDS key (`KEYS(8,0)` ● [app/jcl/DUSRSECJ.jcl:65]) that `COSGN00C` later reads with `RIDFLD 'ADMIN001'` ● [app/cbl/COSGN00C.cbl:215].

Anomaly-class coverage noted in passing for this unit (full hunt is a later phase): D1 ▲ (dead linkage declaration, commented `DFHATTR`); D2 — no counters or id generators in this unit, none found ● [app/cbl/COSGN00C.cbl:72-257]; D3 — no stub bodies, every paragraph has a body, none found ●; D4 — credential fields bounded at 8 chars by the map ● [app/bms/COSGN00.bms:156-160] [app/bms/COSGN00.bms:175-180]; D5 — the only 2-digit-year use is display-only (`WS-CURDATE-YEAR(3:2)` → `mm/dd/yy`), no date arithmetic ● [app/cbl/COSGN00C.cbl:186-190]; D6 — no loops/aggregations, none found ●; D7 ▲ (untested `RECEIVE` RESP); D8 ▲ (`CCDA-THANK-YOU` dead); D9 — no program-managed resources (CICS owns file/session lifetimes), none found ●; S1 ▲ (cleartext, seeded, shared passwords); S2 ▲ (type-byte-only authorization, trusted commarea); S3 — inputs are BMS length-bounded and upper-cased, no command/SQL concatenation, none found beyond the case-folding note ●.
