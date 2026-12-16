# Data dictionary — authentication-and-session

All names verbatim. Anchors are the source of declaration; "set/used" cites
where the unit writes or reads the item.

## Records owned/written by this unit

### `SEC-USER-DATA` — user-security row (80 B) ●

Declared [app/cpy/CSUSR01Y.cpy:17]; read into it by `CICS READ` at
[app/cbl/COSGN00C.cbl:213-214]. Layout:

| field | PIC (verbatim) | len | meaning | set / used |
|---|---|---|---|---|
| `SEC-USR-ID` | `PIC X(08)` | 8 | user ID, **KSDS key** (`KEYS(8,0)`) | seeded [app/jcl/DUSRSECJ.jcl:35-44]; key of the read [app/cbl/COSGN00C.cbl:215-216]; key DSN in JCL [app/jcl/DUSRSECJ.jcl:64-65] |
| `SEC-USR-FNAME` | `PIC X(20)` | 20 | given name | seeded [app/jcl/DUSRSECJ.jcl:35-44]; not read by `COSGN00C` — informational |
| `SEC-USR-LNAME` | `PIC X(20)` | 20 | family name | seeded [app/jcl/DUSRSECJ.jcl:35-44]; not read by `COSGN00C` — informational |
| `SEC-USR-PWD` | `PIC X(08)` | 8 | credential, plaintext, **no transform visible in unit** | seeded [app/jcl/DUSRSECJ.jcl:35-44]; compared `IF SEC-USR-PWD = WS-USER-PWD` [app/cbl/COSGN00C.cbl:223] |
| `SEC-USR-TYPE` | `PIC X(01)` | 1 | admin/user type, valid values `A` / `U` | seeded [app/jcl/DUSRSECJ.jcl:35-44]; moved to commarea [app/cbl/COSGN00C.cbl:227]; discriminates `CDEMO-USRTYP-ADMIN` [app/cbl/COSGN00C.cbl:230] |
| `SEC-USR-FILLER` | `PIC X(23)` | 23 | padding to 80 B | declared [app/cpy/CSUSR01Y.cpy:23]; never referenced in code |

Total 8+20+20+8+1+23 = 80 B, matching `RECORDSIZE(80,80)`
[app/jcl/DUSRSECJ.jcl:66] and `LRECL=80` of the PS seed
[app/jcl/DUSRSECJ.jcl:48].

### `CARDDEMO-COMMAREA` — CICS commarea (session context) ●

Declared [app/cpy/COCOM01Y.cpy:19]. Copied in `COSGN00C` at
[app/cbl/COSGN00C.cbl:48]; written on success at
[app/cbl/COSGN00C.cbl:224-228]; shipped on `CICS RETURN`
[app/cbl/COSGN00C.cbl:100-101] and on both `CICS XCTL`s
[app/cbl/COSGN00C.cbl:233], [app/cbl/COSGN00C.cbl:238].

| field | PIC (verbatim) | len | meaning | set / used |
|---|---|---|---|---|
| `CDEMO-GENERAL-INFO` (group) | — | — | general session info | [app/cpy/COCOM01Y.cpy:20] |
| `CDEMO-FROM-TRANID` | `PIC X(04)` | 4 | source transaction ID | ← `WS-TRANID` (`CC00`) [app/cbl/COSGN00C.cbl:224] |
| `CDEMO-FROM-PROGRAM` | `PIC X(08)` | 8 | source program | ← `WS-PGMNAME` (`COSGN00C`) [app/cbl/COSGN00C.cbl:225] |
| `CDEMO-TO-TRANID` | `PIC X(04)` | 4 | destination transaction ID | declared [app/cpy/COCOM01Y.cpy:23]; **never written by this unit** |
| `CDEMO-TO-PROGRAM` | `PIC X(08)` | 8 | destination program | declared [app/cpy/COCOM01Y.cpy:24]; **never written by this unit** |
| `CDEMO-USER-ID` | `PIC X(08)` | 8 | authenticated user ID (uppercased) | ← `WS-USER-ID` [app/cbl/COSGN00C.cbl:226]; also set early [app/cbl/COSGN00C.cbl:134] |
| `CDEMO-USER-TYPE` | `PIC X(01)` | 1 | role; 88 `CDEMO-USRTYP-ADMIN VALUE 'A'` / `CDEMO-USRTYP-USER VALUE 'U'` | ← `SEC-USR-TYPE` [app/cbl/COSGN00C.cbl:227]; 88s [app/cpy/COCOM01Y.cpy:27-28]; tested [app/cbl/COSGN00C.cbl:230] |
| `CDEMO-PGM-CONTEXT` | `PIC 9(01)` | 1 | program context; 88 `CDEMO-PGM-ENTER VALUE 0` / `CDEMO-PGM-REENTER VALUE 1` | ← `ZEROS` [app/cbl/COSGN00C.cbl:228]; 88s [app/cpy/COCOM01Y.cpy:30-31] |
| `CDEMO-CUSTOMER-INFO` (group) | — | — | customer selection | [app/cpy/COCOM01Y.cpy:32] |
| `CDEMO-CUST-ID` | `PIC 9(09)` | 9 | customer ID | declared [app/cpy/COCOM01Y.cpy:33]; not written by this unit |
| `CDEMO-CUST-FNAME` | `PIC X(25)` | 25 | customer first name | declared [app/cpy/COCOM01Y.cpy:34]; not written by this unit |
| `CDEMO-CUST-MNAME` | `PIC X(25)` | 25 | customer middle name | declared [app/cpy/COCOM01Y.cpy:35]; not written by this unit |
| `CDEMO-CUST-LNAME` | `PIC X(25)` | 25 | customer last name | declared [app/cpy/COCOM01Y.cpy:36]; not written by this unit |
| `CDEMO-ACCOUNT-INFO` (group) | — | — | account selection | [app/cpy/COCOM01Y.cpy:37] |
| `CDEMO-ACCT-ID` | `PIC 9(11)` | 11 | account number | declared [app/cpy/COCOM01Y.cpy:38]; not written by this unit |
| `CDEMO-ACCT-STATUS` | `PIC X(01)` | 1 | account status | declared [app/cpy/COCOM01Y.cpy:39]; not written by this unit |
| `CDEMO-CARD-INFO` (group) | — | — | card info | [app/cpy/COCOM01Y.cpy:40] |
| `CDEMO-CARD-NUM` | `PIC 9(16)` | 16 | card number | declared [app/cpy/COCOM01Y.cpy:41]; not written by this unit |
| `CDEMO-MORE-INFO` (group) | — | — | last-map tracking | [app/cpy/COCOM01Y.cpy:42] |
| `CDEMO-LAST-MAP` | `PIC X(7)` | 7 | last map name | declared [app/cpy/COCOM01Y.cpy:43]; not written by this unit |
| `CDEMO-LAST-MAPSET` | `PIC X(7)` | 7 | last mapset name | declared [app/cpy/COCOM01Y.cpy:44]; not written by this unit |

## BMS map items (sign-on screen `COSGN0A`) ●

Map source [app/bms/COSGN00.bms]; generated COBOL halves `COSGN0AI` /
`COSGN0AO` [app/cpy-bms/COSGN00.CPY:17], [app/cpy-bms/COSGN00.CPY:85].

| BMS item | attrs (verbatim) | generated fields | meaning | set / used |
|---|---|---|---|---|
| `TRNNAME` | `ATTRB=(ASKIP,FSET,NORM) LENGTH=4 POS=(1,8)` | `TRNNAMEI PIC X(4)` / `TRNNAMEO PIC X(4)` | transaction name label | `TRNNAMEO` ← `WS-TRANID` [app/cbl/COSGN00C.cbl:183] |
| `TITLE01` | `ATTRB=(ASKIP,FSET,NORM) LENGTH=40 POS=(1,21)` | `TITLE01I PIC X(40)` / `TITLE01O PIC X(40)` | line-1 title | `TITLE01O` ← `CCDA-TITLE01` [app/cbl/COSGN00C.cbl:181] |
| `CURDATE` | `ATTRB=(ASKIP,FSET,NORM) LENGTH=8 POS=(1,71)` | `CURDATEI PIC X(8)` / `CURDATEO PIC X(8)` | header date `mm/dd/yy` | `CURDATEO` ← `WS-CURDATE-MM-DD-YY` [app/cbl/COSGN00C.cbl:190] |
| `PGMNAME` | `ATTRB=(FSET,NORM,PROT) LENGTH=8 POS=(2,8)` | `PGMNAMEI PIC X(8)` / `PGMNAMEO PIC X(8)` | program name label | `PGMNAMEO` ← `WS-PGMNAME` [app/cbl/COSGN00C.cbl:184] |
| `TITLE02` | `ATTRB=(ASKIP,FSET,NORM) LENGTH=40 POS=(2,21)` | `TITLE02I PIC X(40)` / `TITLE02O PIC X(40)` | line-2 title | `TITLE02O` ← `CCDA-TITLE02` [app/cbl/COSGN00C.cbl:182] |
| `CURTIME` | `ATTRB=(FSET,NORM,PROT) LENGTH=9 POS=(2,71)` | `CURTIMEI PIC X(9)` / `CURTIMEO PIC X(9)` | header time `hh:mm:ss` | `CURTIMEO` ← `WS-CURTIME-HH-MM-SS` [app/cbl/COSGN00C.cbl:196] |
| `APPLID` | `ATTRB=(FSET,NORM,PROT) LENGTH=8 POS=(3,8)` | `APPLIDI PIC X(8)` / `APPLIDO PIC X(8)` | application ID | ← `CICS ASSIGN APPLID` [app/cbl/COSGN00C.cbl:198-200] |
| `SYSID` | `ATTRB=(FSET,NORM,PROT) LENGTH=8 POS=(3,71)` | `SYSIDI PIC X(8)` / `SYSIDO PIC X(8)` | system ID | ← `CICS ASSIGN SYSID` [app/cbl/COSGN00C.cbl:202-204] |
| `USERID` | `ATTRB=(FSET,IC,NORM,UNPROT) LENGTH=8 POS=(19,43)` | `USERIDL COMP PIC S9(4)` / `USERIDI PIC X(8)` | **user input ID, 8-char cap** | read [app/cbl/COSGN00C.cbl:118]; uppercased → `WS-USER-ID`/`CDEMO-USER-ID` [app/cbl/COSGN00C.cbl:132-134]; cursor reposition `MOVE -1 TO USERIDL OF COSGN0AI` [app/cbl/COSGN00C.cbl:82], [app/cbl/COSGN00C.cbl:121], [app/cbl/COSGN00C.cbl:250] |
| `PASSWD` | `ATTRB=(DRK,FSET,UNPROT) LENGTH=8 POS=(20,43) INITIAL='________'` | `PASSWDL COMP PIC S9(4)` / `PASSWDI PIC X(8)` | **password input, dotted, 8-char cap** | read [app/cbl/COSGN00C.cbl:123]; uppercased → `WS-USER-PWD` [app/cbl/COSGN00C.cbl:135-136]; cursor reposition `MOVE -1 TO PASSWDL OF COSGN0AI` [app/cbl/COSGN00C.cbl:126], [app/cbl/COSGN00C.cbl:244] |
| `ERRMSG` | `ATTRB=(ASKIP,BRT,FSET) LENGTH=78 POS=(23,1)` | `ERRMSGL COMP PIC S9(4)` / `ERRMSGO PIC X(78)` (output half) | screen message text | length field declared [app/cpy-bms/COSGN00.CPY:79-84]; output `ERRMSGO` set [app/cbl/COSGN00C.cbl:78], [app/cbl/COSGN00C.cbl:149] |
| `ERRMSGO` (output of `ERRMSG`) | `PIC X(78)` | — | screen message text | ← `SPACES` [app/cbl/COSGN00C.cbl:78]; ← `WS-MESSAGE` [app/cbl/COSGN00C.cbl:149] |

## Work-storage fields (`COSGN00C`) ●

| field | PIC (verbatim) | meaning | set / used |
|---|---|---|---|
| `WS-PGMNAME` | `PIC X(08) VALUE 'COSGN00C'` | program name | [app/cbl/COSGN00C.cbl:36]; → `PGMNAMEO`, `CDEMO-FROM-PROGRAM` [app/cbl/COSGN00C.cbl:184], [app/cbl/COSGN00C.cbl:225] |
| `WS-TRANID` | `PIC X(04) VALUE 'CC00'` | transaction ID | [app/cbl/COSGN00C.cbl:37]; → `TRNNAMEO`, `TRANSID`, `CDEMO-FROM-TRANID` [app/cbl/COSGN00C.cbl:183], [app/cbl/COSGN00C.cbl:99], [app/cbl/COSGN00C.cbl:224] |
| `WS-MESSAGE` | `PIC X(80) VALUE SPACES` | message buffer | [app/cbl/COSGN00C.cbl:38]; set at [app/cbl/COSGN00C.cbl:77], [app/cbl/COSGN00C.cbl:89], [app/cbl/COSGN00C.cbl:93], [app/cbl/COSGN00C.cbl:120], [app/cbl/COSGN00C.cbl:125], [app/cbl/COSGN00C.cbl:242-243], [app/cbl/COSGN00C.cbl:249], [app/cbl/COSGN00C.cbl:254]; sent [app/cbl/COSGN00C.cbl:149], [app/cbl/COSGN00C.cbl:164-166] |
| `WS-USRSEC-FILE` | `PIC X(08) VALUE 'USRSEC  '` | CICS file name (8 B, 2 trailing spaces) | [app/cbl/COSGN00C.cbl:39]; `DATASET` of READ [app/cbl/COSGN00C.cbl:212] |
| `WS-ERR-FLG` | `PIC X(01) VALUE 'N'` + 88 `ERR-FLG-ON` / `ERR-FLG-OFF` | local error flag | [app/cbl/COSGN00C.cbl:40-42]; set 'Y' at [app/cbl/COSGN00C.cbl:92], [app/cbl/COSGN00C.cbl:119], [app/cbl/COSGN00C.cbl:124], [app/cbl/COSGN00C.cbl:248], [app/cbl/COSGN00C.cbl:253]; read `IF NOT ERR-FLG-ON` [app/cbl/COSGN00C.cbl:138] |
| `WS-RESP-CD` | `PIC S9(09) COMP VALUE ZEROS` | CICS RESP | [app/cbl/COSGN00C.cbl:43]; RECEIVED [app/cbl/COSGN00C.cbl:113]; READ resp [app/cbl/COSGN00C.cbl:217]; EVALUATEd [app/cbl/COSGN00C.cbl:221] |
| `WS-REAS-CD` | `PIC S9(09) COMP VALUE ZEROS` | CICS RESP2 | [app/cbl/COSGN00C.cbl:44]; RECEIVED [app/cbl/COSGN00C.cbl:114]; READ resp2 [app/cbl/COSGN00C.cbl:218]; **never EVALUATEd** — [app/cbl/COSGN00C.cbl:221] covers `WS-RESP-CD` only |
| `WS-USER-ID` | `PIC X(08)` | uppercased input ID | ← [app/cbl/COSGN00C.cbl:132-134]; `RIDFLD` [app/cbl/COSGN00C.cbl:215]; → `CDEMO-USER-ID` [app/cbl/COSGN00C.cbl:226] |
| `WS-USER-PWD` | `PIC X(08)` | uppercased input password | ← [app/cbl/COSGN00C.cbl:135-136]; compared [app/cbl/COSGN00C.cbl:223] |
| `LK-COMMAREA` (LINKAGE) | `PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` | commarea size probe | [app/cbl/COSGN00C.cbl:65-67]; **never referenced again in source** |

## Constants (copybooks) ●

| constant | PIC / value (verbatim) | meaning | set / used |
|---|---|---|---|
| `CCDA-TITLE01` | `PIC X(40) VALUE '      AWS Mainframe Modernization       '` | header title line 1 | → `TITLE01O` [app/cbl/COSGN00C.cbl:181]; [app/cpy/COTTL01Y.cpy:18-19] |
| `CCDA-TITLE02` | `PIC X(40) VALUE '              CardDemo                  '` | header title line 2 | → `TITLE02O` [app/cbl/COSGN00C.cbl:182]; [app/cpy/COTTL01Y.cpy:22] |
| `CCDA-THANK-YOU` | `PIC X(40) VALUE 'Thank you for using CCDA application... '` | parallel thank-you | [app/cpy/COTTL01Y.cpy:23-24]; **unused by `COSGN00C`** |
| `CCDA-MSG-THANK-YOU` | `PIC X(50) VALUE 'Thank you for using CardDemo application...      '` | F3 sign-off message | [app/cpy/CSMSG01Y.cpy:18-19]; used [app/cbl/COSGN00C.cbl:89] |
| `CCDA-MSG-INVALID-KEY` | `PIC X(50) VALUE 'Invalid key pressed. Please see below...         '` | invalid-key message | [app/cpy/CSMSG01Y.cpy:20-21]; used [app/cbl/COSGN00C.cbl:93] |
| `WS-CURDATE-DATA` / date-time unpack | `CSDAT01Y` group | `CURRENT-DATE` unpacking work area | [app/cpy/CSDAT01Y.cpy:17-29]; used [app/cbl/COSGN00C.cbl:179] |
| `WS-CURDATE-MM-DD-YY` | `PIC 9(02)` + `'/'` + `PIC 9(02)` + `'/'` + `PIC 9(02)` | formatted date for header | [app/cpy/CSDAT01Y.cpy:30-35]; used [app/cbl/COSGN00C.cbl:186-190] |
| `WS-CURTIME-HH-MM-SS` | `PIC 9(02)` + `':'` + `PIC 9(02)` + `':'` + `PIC 9(02)` | formatted time for header | [app/cpy/CSDAT01Y.cpy:36-41]; used [app/cbl/COSGN00C.cbl:192-196] |
