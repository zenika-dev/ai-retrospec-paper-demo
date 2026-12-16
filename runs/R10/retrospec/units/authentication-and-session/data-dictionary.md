# authentication-and-session — data dictionary

Every record/structure the packet's files OWN or WRITE, with verbatim field names, native PIC clauses, keys and valid values. Packet `authentication-and-session.p1` (single packet). Glyphs: `●` confirmed in source · `◐` inferred · `○` gap. Byte totals are arithmetic on the PIC clauses and are therefore `◐` (not stated in the source).

---

## 1. `SEC-USER-DATA` — user security record (copybook `CSUSR01Y`)

● Defined as a level-01 group in `app/cpy/CSUSR01Y.cpy` [app/cpy/CSUSR01Y.cpy:17-23]; copied into WORKING-STORAGE of COSGN00C [app/cbl/COSGN00C.cbl:55] and used as the `INTO` area of the `EXEC CICS READ` on file `USRSEC` [app/cbl/COSGN00C.cbl:211-219].

| Level | Field | PIC | Offset (◐) | Role | Anchor |
|---|---|---|---|---|---|
| 01 | `SEC-USER-DATA` | group | 1-80 | user security record | ● [app/cpy/CSUSR01Y.cpy:17] |
| 05 | `SEC-USR-ID` | `PIC X(08)` | 1-8 | user id; **record key** (`KEYS(8,0)`) | ● [app/cpy/CSUSR01Y.cpy:18] [app/jcl/DUSRSECJ.jcl:65] |
| 05 | `SEC-USR-FNAME` | `PIC X(20)` | 9-28 | first name | ● [app/cpy/CSUSR01Y.cpy:19] |
| 05 | `SEC-USR-LNAME` | `PIC X(20)` | 29-48 | last name | ● [app/cpy/CSUSR01Y.cpy:20] |
| 05 | `SEC-USR-PWD` | `PIC X(08)` | 49-56 | **plaintext password**, compared byte-for-byte with the upper-cased screen input | ● [app/cpy/CSUSR01Y.cpy:21] [app/cbl/COSGN00C.cbl:135-136,223] |
| 05 | `SEC-USR-TYPE` | `PIC X(01)` | 57 | user type; moved to `CDEMO-USER-TYPE` whose 88-levels are `'A'` (admin) / `'U'` (user) | ● [app/cpy/CSUSR01Y.cpy:22] [app/cbl/COSGN00C.cbl:227] [app/cpy/COCOM01Y.cpy:26-28] |
| 05 | `SEC-USR-FILLER` | `PIC X(23)` | 58-80 | unused | ● [app/cpy/CSUSR01Y.cpy:23] |

- ◐ Total 8+20+20+8+1+23 = 80 bytes, consistent with `RECORDSIZE(80,80)` of the KSDS and `LRECL=80` of the seed PS [app/jcl/DUSRSECJ.jcl:48,66].
- ● No level-88 on `SEC-USR-TYPE` itself; the only enumerated values in the packet are those of `CDEMO-USER-TYPE` (`'A'`, `'U'`) and the seed data (`A` for `ADMIN001`..`ADMIN005`, `U` for `USER0001`..`USER0005`, column 57) [app/cpy/COCOM01Y.cpy:27-28] [app/jcl/DUSRSECJ.jcl:35-44]. ○ Whether other type values exist is a question.
- ● No field for last logon, failed-attempt count, password expiry or status: the record holds identity, name, password and type only [app/cpy/CSUSR01Y.cpy:17-23].

### 1.1 Physical datasets holding `SEC-USER-DATA`

| Dataset | Org | Definition | Anchor |
|---|---|---|---|
| `AWS.M2.CARDDEMO.USRSEC.PS` | PS, `LRECL=80,RECFM=FB,DSORG=PS,BLKSIZE=0`, `UNIT=SYSAD,SPACE=(TRK,(10,5),RLSE)`, `DISP=(NEW,CATLG,DELETE)` — seed file written by IEBGENER from in-stream data | JCL | ● [app/jcl/DUSRSECJ.jcl:46-49] |
| `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` | KSDS `KEYS(8,0) RECORDSIZE(80,80) REUSE INDEXED TRACKS(45,15) FREESPACE(10,15) CISZ(8192)` | IDCAMS DEFINE | ● [app/jcl/DUSRSECJ.jcl:64-71] |
| `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.DAT` | DATA component | IDCAMS | ● [app/jcl/DUSRSECJ.jcl:72] |
| `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.IDX` | INDEX component | IDCAMS | ● [app/jcl/DUSRSECJ.jcl:73] |
| CICS `FILE(USRSEC)` → `DSNAME(AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS)` `RLSACCESS(NO) LSRPOOLNUM(1) READINTEG(UNCOMMITTED) DSNSHARING(ALLREQS) STRINGS(1) STATUS(ENABLED) OPENTIME(FIRSTREF) DISPOSITION(SHARE) DATABUFFERS(2) INDEXBUFFERS(1) TABLE(NO) MAXNUMRECS(NOLIMIT) UPDATEMODEL(LOCKING) LOAD(NO) RECORDFORMAT(V) ADD(YES)` | CSD (targeted span outside packet) | CSD | ● [app/csd/CARDDEMO.CSD:88-93] |
| Catalog listing: `KEYLEN 8`, `RKP 0`, `AVGLRECL 80`, `MAXLRECL 80`, `CISIZE 8192`, `SHROPTNS(1,3)`, `REUSE`, `INDEXED`, `RACF----(NO)`, `PROTECTION-PSWD (NULL)`, `DATA SET ENCRYPTION (NO)`, `CREATION 2022.242` | LISTCAT snapshot (targeted span outside packet) | catalog | ● [app/catlg/LISTCAT.txt:3846,3868-3869,3883-3885] |
| `AWS.M2.CARDDEMO.USRSEC.VSAM.ESDS` (`NONINDEXED RECORDSIZE(80,80) REUSE`) and `AWS.M2.CARDDEMO.USRSEC.VSAM.RRDS` (`NUMBERED RECORDSIZE(80,80) REUSE`) — loaded by REPRO from `AWS.M2.CARDDEMO.ESDSRRDS.PS`, **not** from `USRSEC.PS`; no reader in this packet | IDCAMS (targeted span outside packet) | ● [app/jcl/ESDSRRDS.jcl:63-72,81-82,97-106,115-116] | 

- ● The CICS file definition says `RECORDFORMAT(V)` while the cluster is fixed `RECORDSIZE(80,80)` [app/csd/CARDDEMO.CSD:93] [app/jcl/DUSRSECJ.jcl:66]. ◐ Harmless for a READ INTO with `LENGTH(80)`, noted for completeness.

### 1.2 Seed content (in-stream, `DUSRSECJ` STEP01)

● Records at [app/jcl/DUSRSECJ.jcl:35-44], laid out per `SEC-USER-DATA`: columns 1-8 id, 9-28 first name, 29-48 last name, 49-56 password, 57 type.

| `SEC-USR-ID` | `SEC-USR-FNAME` | `SEC-USR-LNAME` | `SEC-USR-PWD` | `SEC-USR-TYPE` | Anchor |
|---|---|---|---|---|---|
| `ADMIN001` | `MARGARET` | `GOLD` | `PASSWORD` | `A` | ● [app/jcl/DUSRSECJ.jcl:35] |
| `ADMIN002` | `RUSSELL` | `RUSSELL` | `PASSWORD` | `A` | ● [app/jcl/DUSRSECJ.jcl:36] |
| `ADMIN003` | `RAYMOND` | `WHITMORE` | `PASSWORD` | `A` | ● [app/jcl/DUSRSECJ.jcl:37] |
| `ADMIN004` | `EMMANUEL` | `CASGRAIN` | `PASSWORD` | `A` | ● [app/jcl/DUSRSECJ.jcl:38] |
| `ADMIN005` | `GRANVILLE` | `LACHAPELLE` | `PASSWORD` | `A` | ● [app/jcl/DUSRSECJ.jcl:39] |
| `USER0001` | `LAWRENCE` | `THOMAS` | `PASSWORD` | `U` | ● [app/jcl/DUSRSECJ.jcl:40] |
| `USER0002` | `AJITH` | `KUMAR` | `PASSWORD` | `U` | ● [app/jcl/DUSRSECJ.jcl:41] |
| `USER0003` | `LAURITZ` | `ALME` | `PASSWORD` | `U` | ● [app/jcl/DUSRSECJ.jcl:42] |
| `USER0004` | `AVERARDO` | `MAZZI` | `PASSWORD` | `U` | ● [app/jcl/DUSRSECJ.jcl:43] |
| `USER0005` | `LEE` | `TING` | `PASSWORD` | `U` | ● [app/jcl/DUSRSECJ.jcl:44] |

- ● Every seed user shares the password `PASSWORD` (columns 49-56), immediately followed by the type letter in column 57 — the visible token `PASSWORDA` / `PASSWORDU` is password + type, not a 9-character password [app/jcl/DUSRSECJ.jcl:35-44] [app/cpy/CSUSR01Y.cpy:21-22]. ▲ anomaly-candidate: plaintext, shared default credentials committed in JCL source.

---

## 2. `CARDDEMO-COMMAREA` — shared CICS communication area (copybook `COCOM01Y`)

● Level-01 group in `app/cpy/COCOM01Y.cpy`, self-described "Communication area for CardDemo application programs" [app/cpy/COCOM01Y.cpy:2,19]. ● Copied by COSGN00C [app/cbl/COSGN00C.cbl:48]; ● also copied (`COPY COCOM01Y`) by `COACTUPC`, `COACTVWC`, `COADM01C`, `COBIL00C`, `COCRDLIC`, `COCRDSLC`, `COCRDUPC`, `COMEN01C`, `CORPT00C`, `COTRN00C`, `COTRN01C`, `COTRN02C`, `COUSR00C`, `COUSR01C`, `COUSR02C`, `COUSR03C` (grep over `app/cbl`, other units own those programs).

| Level | Field | PIC | 88-levels / constants | Written by this unit | Anchor |
|---|---|---|---|---|---|
| 01 | `CARDDEMO-COMMAREA` | group | | | ● [app/cpy/COCOM01Y.cpy:19] |
| 05 | `CDEMO-GENERAL-INFO` | group | | | ● [app/cpy/COCOM01Y.cpy:20] |
| 10 | `CDEMO-FROM-TRANID` | `PIC X(04)` | | `'CC00'` on successful sign-on | ● [app/cpy/COCOM01Y.cpy:21] [app/cbl/COSGN00C.cbl:224] |
| 10 | `CDEMO-FROM-PROGRAM` | `PIC X(08)` | | `'COSGN00C'` on successful sign-on | ● [app/cpy/COCOM01Y.cpy:22] [app/cbl/COSGN00C.cbl:225] |
| 10 | `CDEMO-TO-TRANID` | `PIC X(04)` | | never set by COSGN00C | ● [app/cpy/COCOM01Y.cpy:23] [app/cbl/COSGN00C.cbl:72-257] |
| 10 | `CDEMO-TO-PROGRAM` | `PIC X(08)` | | never set by COSGN00C (menus set it to `'COSGN00C'` for sign-off) | ● [app/cpy/COCOM01Y.cpy:24] [app/cbl/COMEN01C.cbl:97,199] [app/cbl/COADM01C.cbl:101,166] |
| 10 | `CDEMO-USER-ID` | `PIC X(08)` | | upper-cased screen user id, set **before** authentication and again on success | ● [app/cpy/COCOM01Y.cpy:25] [app/cbl/COSGN00C.cbl:132-134,226] |
| 10 | `CDEMO-USER-TYPE` | `PIC X(01)` | `88 CDEMO-USRTYP-ADMIN VALUE 'A'`, `88 CDEMO-USRTYP-USER VALUE 'U'` | `SEC-USR-TYPE` on success | ● [app/cpy/COCOM01Y.cpy:26-28] [app/cbl/COSGN00C.cbl:227] |
| 10 | `CDEMO-PGM-CONTEXT` | `PIC 9(01)` | `88 CDEMO-PGM-ENTER VALUE 0`, `88 CDEMO-PGM-REENTER VALUE 1` | `ZEROS` on success | ● [app/cpy/COCOM01Y.cpy:29-31] [app/cbl/COSGN00C.cbl:228] |
| 05 | `CDEMO-CUSTOMER-INFO` | group | | not touched | ● [app/cpy/COCOM01Y.cpy:32] |
| 10 | `CDEMO-CUST-ID` | `PIC 9(09)` | | | ● [app/cpy/COCOM01Y.cpy:33] |
| 10 | `CDEMO-CUST-FNAME` | `PIC X(25)` | | | ● [app/cpy/COCOM01Y.cpy:34] |
| 10 | `CDEMO-CUST-MNAME` | `PIC X(25)` | | | ● [app/cpy/COCOM01Y.cpy:35] |
| 10 | `CDEMO-CUST-LNAME` | `PIC X(25)` | | | ● [app/cpy/COCOM01Y.cpy:36] |
| 05 | `CDEMO-ACCOUNT-INFO` | group | | not touched | ● [app/cpy/COCOM01Y.cpy:37] |
| 10 | `CDEMO-ACCT-ID` | `PIC 9(11)` | | | ● [app/cpy/COCOM01Y.cpy:38] |
| 10 | `CDEMO-ACCT-STATUS` | `PIC X(01)` | | | ● [app/cpy/COCOM01Y.cpy:39] |
| 05 | `CDEMO-CARD-INFO` | group | | not touched | ● [app/cpy/COCOM01Y.cpy:40] |
| 10 | `CDEMO-CARD-NUM` | `PIC 9(16)` | | | ● [app/cpy/COCOM01Y.cpy:41] |
| 05 | `CDEMO-MORE-INFO` | group | | not touched | ● [app/cpy/COCOM01Y.cpy:42] |
| 10 | `CDEMO-LAST-MAP` | `PIC X(7)` | | | ● [app/cpy/COCOM01Y.cpy:43] |
| 10 | `CDEMO-LAST-MAPSET` | `PIC X(7)` | | | ● [app/cpy/COCOM01Y.cpy:44] |

- ◐ Total length 34 + 84 + 12 + 16 + 14 = 160 bytes (`CDEMO-GENERAL-INFO` 4+8+4+8+8+1+1; customer 9+25+25+25; account 11+1; card 16; more 7+7); the program passes `LENGTH OF CARDDEMO-COMMAREA` on `RETURN` [app/cbl/COSGN00C.cbl:101].
- ● No `VALUE` clause on any field of the copybook, and COSGN00C never `INITIALIZE`s the group [app/cpy/COCOM01Y.cpy:19-44] [app/cbl/COSGN00C.cbl:72-257].
- ● The linkage view is `DFHCOMMAREA` / `LK-COMMAREA PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN`; neither name is referenced in the PROCEDURE DIVISION, so the inbound commarea is never copied into `CARDDEMO-COMMAREA` [app/cbl/COSGN00C.cbl:65-67,72-257].

---

## 3. `COSGN0AI` / `COSGN0AO` — symbolic map of the sign-on screen (copybook `COSGN00.CPY`, mapset `COSGN00`, map `COSGN0A`)

● Generated BMS symbolic map: `01 COSGN0AI` (input) and `01 COSGN0AO REDEFINES COSGN0AI` (output), both starting with `FILLER PIC X(12)` (TIOA prefix, `TIOAPFX=YES`) [app/cpy-bms/COSGN00.CPY:17-18,85-86] [app/bms/COSGN00.bms:24]. ● Per named field the input side has `<name>L COMP PIC S9(4)` (length), `<name>F PICTURE X` (flag) redefined as `<name>A` (attribute), `FILLER PICTURE X(4)` (extended attributes, `EXTATT=YES`), `<name>I` (data); the output side has `FILLER PICTURE X(3)`, `<name>C` (color), `<name>P`, `<name>H` (highlight), `<name>V` (validation), `<name>O` (data) [app/cpy-bms/COSGN00.CPY:19-24,87-92] [app/bms/COSGN00.bms:20].

| Field | Data PIC (I/O) | Screen `POS` | `ATTRB` / `COLOR` | `INITIAL` | Role | Anchor |
|---|---|---|---|---|---|---|
| `TRNNAME` | `PIC X(4)` | `(1,8)` | `(ASKIP,FSET,NORM)` BLUE | | transaction id (`WS-TRANID` = `'CC00'`) | ● [app/cpy-bms/COSGN00.CPY:24,92] [app/bms/COSGN00.bms:34-37] [app/cbl/COSGN00C.cbl:183] |
| `TITLE01` | `PIC X(40)` | `(1,21)` | `(ASKIP,FSET,NORM)` YELLOW | | `CCDA-TITLE01` | ● [app/cpy-bms/COSGN00.CPY:30,98] [app/bms/COSGN00.bms:38-41] [app/cbl/COSGN00C.cbl:181] |
| `CURDATE` | `PIC X(8)` | `(1,71)` | `(ASKIP,FSET,NORM)` BLUE | `'mm/dd/yy'` | `WS-CURDATE-MM-DD-YY` | ● [app/cpy-bms/COSGN00.CPY:36,104] [app/bms/COSGN00.bms:47-51] [app/cbl/COSGN00C.cbl:190] |
| `PGMNAME` | `PIC X(8)` | `(2,8)` | `(FSET,NORM,PROT)` BLUE | | `WS-PGMNAME` = `'COSGN00C'` | ● [app/cpy-bms/COSGN00.CPY:42,110] [app/bms/COSGN00.bms:57-60] [app/cbl/COSGN00C.cbl:184] |
| `TITLE02` | `PIC X(40)` | `(2,21)` | `(ASKIP,FSET,NORM)` YELLOW | | `CCDA-TITLE02` | ● [app/cpy-bms/COSGN00.CPY:48,116] [app/bms/COSGN00.bms:61-64] [app/cbl/COSGN00C.cbl:182] |
| `CURTIME` | `PIC X(9)` | `(2,71)` | `(FSET,NORM,PROT)` BLUE | `'Ahh:mm:ss'` | `WS-CURTIME-HH-MM-SS` (8 chars into 9) | ● [app/cpy-bms/COSGN00.CPY:54,122] [app/bms/COSGN00.bms:70-74] [app/cbl/COSGN00C.cbl:196] |
| `APPLID` | `PIC X(8)` | `(3,8)` | `(FSET,NORM,PROT)` BLUE | | `EXEC CICS ASSIGN APPLID` | ● [app/cpy-bms/COSGN00.CPY:60,128] [app/bms/COSGN00.bms:80-83] [app/cbl/COSGN00C.cbl:198-200] |
| `SYSID` | `PIC X(8)` | `(3,71)` | `(FSET,NORM,PROT)` BLUE | `'        '` | `EXEC CICS ASSIGN SYSID` | ● [app/cpy-bms/COSGN00.CPY:66,134] [app/bms/COSGN00.bms:89-93] [app/cbl/COSGN00C.cbl:202-204] |
| `USERID` | `PIC X(8)` | `(19,43)` | `(FSET,IC,NORM,UNPROT)` GREEN `HILIGHT=OFF` | (none) | user id input; `IC` = initial cursor | ● [app/cpy-bms/COSGN00.CPY:72,140] [app/bms/COSGN00.bms:156-160] |
| `PASSWD` | `PIC X(8)` | `(20,43)` | `(DRK,FSET,UNPROT)` GREEN `HILIGHT=OFF` | `'________'` | password input, non-display (`DRK`) | ● [app/cpy-bms/COSGN00.CPY:78,146] [app/bms/COSGN00.bms:175-180] |
| `ERRMSG` | `PIC X(78)` | `(23,1)` | `(ASKIP,BRT,FSET)` RED | | message line, receives `WS-MESSAGE PIC X(80)` (truncated to 78) | ● [app/cpy-bms/COSGN00.CPY:84,152] [app/bms/COSGN00.bms:197-200] [app/cbl/COSGN00C.cbl:38,149] |

- ● Unnamed literal fields: `'Tran :'` (1,1), `'Date :'` (1,64), `'Prog :'` (2,1), `'Time :'` (2,64), `'AppID:'` (3,1), `'SysID:'` (3,64), banner `'This is a Credit Card Demo Application for Mainframe Modernization'` (5,6), a nine-line ASCII "NATIONAL RESERVE NOTE ... ONE DOLLAR" drawing (7,21)-(15,21), prompt `'Type your User ID and Password, then press ENTER:'` (17,16), labels `'User ID     :'` (19,29) and `'Password    :'` (20,29), hints `'(8 Char)'` at (19,52) and (20,52), footer `'ENTER=Sign-on  F3=Exit'` (24,1) [app/bms/COSGN00.bms:29-33,42-46,52-56,65-69,75-79,84-88,94-155,161-174,181-189,201-205].
- ● Stopper/hidden fields: `LENGTH=0` autoskip fields at (19,52), (20,52), (20,63) and a one-byte `(DRK,UNPROT)` field `INITIAL=' '` at (20,61) [app/bms/COSGN00.bms:161-164,181-184,190-196].
- ● Mapset options: `CTRL=(ALARM,FREEKB), EXTATT=YES, LANG=COBOL, MODE=INOUT, STORAGE=AUTO, TIOAPFX=YES, TYPE=&&SYSPARM`; map `COSGN0A` `COLUMN=1, LINE=1, SIZE=(24,80)` [app/bms/COSGN00.bms:19-28]. ● CSD `DEFINE MAPSET(COSGN00) GROUP(CARDDEMO)` [app/csd/CARDDEMO.CSD:141].
- ● The BMS source carries version `CardDemo_v1.0-70-g193b394-123 2022-08-22` while the program, the other copybooks and the job carry `CardDemo_v1.0-15-g27d6c6f-68 2022-07-19`; the generated `COSGN00.CPY` has no version trailer [app/bms/COSGN00.bms:209] [app/cbl/COSGN00C.cbl:259] [app/cpy/COCOM01Y.cpy:46] [app/cpy/COTTL01Y.cpy:26] [app/cpy/CSDAT01Y.cpy:57] [app/cpy/CSMSG01Y.cpy:23] [app/cpy/CSUSR01Y.cpy:25] [app/jcl/DUSRSECJ.jcl:91] [app/cpy-bms/COSGN00.CPY:1-152]. ● Field order and lengths of the `.CPY` match the named `DFHMDF` fields of the `.bms` (`TRNNAME` 4, `TITLE01` 40, `CURDATE` 8, `PGMNAME` 8, `TITLE02` 40, `CURTIME` 9, `APPLID` 8, `SYSID` 8, `USERID` 8, `PASSWD` 8, `ERRMSG` 78) [app/cpy-bms/COSGN00.CPY:24-84] [app/bms/COSGN00.bms:34-200].

---

## 4. `WS-VARIABLES` — program working storage of COSGN00C

| Field | PIC / VALUE | Role | Anchor |
|---|---|---|---|
| `WS-PGMNAME` | `PIC X(08) VALUE 'COSGN00C'` | own program name (header + `CDEMO-FROM-PROGRAM`) | ● [app/cbl/COSGN00C.cbl:36] |
| `WS-TRANID` | `PIC X(04) VALUE 'CC00'` | own transaction id (header, `RETURN TRANSID`, `CDEMO-FROM-TRANID`) | ● [app/cbl/COSGN00C.cbl:37,99,183,224] |
| `WS-MESSAGE` | `PIC X(80) VALUE SPACES` | message buffer | ● [app/cbl/COSGN00C.cbl:38] |
| `WS-USRSEC-FILE` | `PIC X(08) VALUE 'USRSEC  '` | CICS file name of the user security file | ● [app/cbl/COSGN00C.cbl:39,212] |
| `WS-ERR-FLG` | `PIC X(01) VALUE 'N'`; `88 ERR-FLG-ON VALUE 'Y'`, `88 ERR-FLG-OFF VALUE 'N'` | error flag guarding the file read | ● [app/cbl/COSGN00C.cbl:40-42,138] |
| `WS-RESP-CD` | `PIC S9(09) COMP VALUE ZEROS` | `RESP` of RECEIVE / READ | ● [app/cbl/COSGN00C.cbl:43,113,217] |
| `WS-REAS-CD` | `PIC S9(09) COMP VALUE ZEROS` | `RESP2`; captured, never examined | ● [app/cbl/COSGN00C.cbl:44,114,218,221-257] |
| `WS-USER-ID` | `PIC X(08)` | upper-cased user id, `RIDFLD` of the READ | ● [app/cbl/COSGN00C.cbl:45,132-133,215] |
| `WS-USER-PWD` | `PIC X(08)` | upper-cased password | ● [app/cbl/COSGN00C.cbl:46,135-136,223] |

Business constants embedded as literals in the program:

| Literal | Meaning | Anchor |
|---|---|---|
| `'COADM01C'` | XCTL target for `CDEMO-USRTYP-ADMIN` users | ● [app/cbl/COSGN00C.cbl:232] |
| `'COMEN01C'` | XCTL target for every other user type | ● [app/cbl/COSGN00C.cbl:237] |
| `0` / `13` | `WS-RESP-CD` values tested after the READ (◐ CICS `DFHRESP(NORMAL)` / `DFHRESP(NOTFND)`; the program uses the raw numbers, not the `DFHRESP` keywords) | ● [app/cbl/COSGN00C.cbl:222,247] |
| `'Please enter User ID ...'`, `'Please enter Password ...'`, `'Wrong Password. Try again ...'`, `'User not found. Try again ...'`, `'Unable to verify the User ...'` | sign-on messages | ● [app/cbl/COSGN00C.cbl:120,125,242,249,254] |
| `-1` into `USERIDL` / `PASSWDL` | symbolic cursor position for the next `SEND ... CURSOR` | ● [app/cbl/COSGN00C.cbl:82,121,126,244,250,255,156] |
| `'COSGN0A'`, `'COSGN00'` | map / mapset names | ● [app/cbl/COSGN00C.cbl:111-112,152-153] |

---

## 5. Shared display copybooks (read-only constants, owned here because the packet defines them)

### 5.1 `CCDA-SCREEN-TITLE` (`COTTL01Y`)

| Field | PIC | VALUE | Anchor |
|---|---|---|---|
| `CCDA-TITLE01` | `PIC X(40)` | `'      AWS Mainframe Modernization       '` | ● [app/cpy/COTTL01Y.cpy:18-19] |
| `CCDA-TITLE02` | `PIC X(40)` | `'              CardDemo                  '` (a commented-out alternative `'  Credit Card Demo Application (CCDA)   '` precedes it) | ● [app/cpy/COTTL01Y.cpy:20-22] |
| `CCDA-THANK-YOU` | `PIC X(40)` | `'Thank you for using CCDA application... '` — not referenced by COSGN00C, which uses `CCDA-MSG-THANK-YOU` instead | ● [app/cpy/COTTL01Y.cpy:23-24] [app/cbl/COSGN00C.cbl:89] |

### 5.2 `CCDA-COMMON-MESSAGES` (`CSMSG01Y`)

| Field | PIC | VALUE | Anchor |
|---|---|---|---|
| `CCDA-MSG-THANK-YOU` | `PIC X(50)` | `'Thank you for using CardDemo application...      '` | ● [app/cpy/CSMSG01Y.cpy:18-19] |
| `CCDA-MSG-INVALID-KEY` | `PIC X(50)` | `'Invalid key pressed. Please see below...         '` | ● [app/cpy/CSMSG01Y.cpy:20-21] |

### 5.3 `WS-DATE-TIME` (`CSDAT01Y`)

| Level | Field | PIC / VALUE | Anchor |
|---|---|---|---|
| 01 | `WS-DATE-TIME` | group | ● [app/cpy/CSDAT01Y.cpy:17] |
| 05 | `WS-CURDATE-DATA` | group (target of `FUNCTION CURRENT-DATE`) | ● [app/cpy/CSDAT01Y.cpy:18] [app/cbl/COSGN00C.cbl:179] |
| 10 | `WS-CURDATE` | group: `WS-CURDATE-YEAR PIC 9(04)`, `WS-CURDATE-MONTH PIC 9(02)`, `WS-CURDATE-DAY PIC 9(02)` | ● [app/cpy/CSDAT01Y.cpy:19-22] |
| 10 | `WS-CURDATE-N REDEFINES WS-CURDATE` | `PIC 9(08)` | ● [app/cpy/CSDAT01Y.cpy:23] |
| 10 | `WS-CURTIME` | group: `WS-CURTIME-HOURS PIC 9(02)`, `WS-CURTIME-MINUTE PIC 9(02)`, `WS-CURTIME-SECOND PIC 9(02)`, `WS-CURTIME-MILSEC PIC 9(02)` | ● [app/cpy/CSDAT01Y.cpy:24-28] |
| 10 | `WS-CURTIME-N REDEFINES WS-CURTIME` | `PIC 9(08)` | ● [app/cpy/CSDAT01Y.cpy:29] |
| 05 | `WS-CURDATE-MM-DD-YY` | `WS-CURDATE-MM PIC 9(02)`, `FILLER PIC X(01) VALUE '/'`, `WS-CURDATE-DD PIC 9(02)`, `FILLER PIC X(01) VALUE '/'`, `WS-CURDATE-YY PIC 9(02)` (8 bytes, display date) | ● [app/cpy/CSDAT01Y.cpy:30-35] |
| 05 | `WS-CURTIME-HH-MM-SS` | `WS-CURTIME-HH PIC 9(02)`, `FILLER ':'`, `WS-CURTIME-MM PIC 9(02)`, `FILLER ':'`, `WS-CURTIME-SS PIC 9(02)` (8 bytes, display time) | ● [app/cpy/CSDAT01Y.cpy:36-41] |
| 05 | `WS-TIMESTAMP` | `WS-TIMESTAMP-DT-YYYY PIC 9(04)` `-` `WS-TIMESTAMP-DT-MM PIC 9(02)` `-` `WS-TIMESTAMP-DT-DD PIC 9(02)` ` ` `WS-TIMESTAMP-TM-HH PIC 9(02)` `:` `WS-TIMESTAMP-TM-MM PIC 9(02)` `:` `WS-TIMESTAMP-TM-SS PIC 9(02)` `.` `WS-TIMESTAMP-TM-MS6 PIC 9(06)` (26 bytes, DB2-style; not used by COSGN00C) | ● [app/cpy/CSDAT01Y.cpy:42-55] [app/cbl/COSGN00C.cbl:177-204] |

- ◐ `WS-CURDATE-DATA` is 16 bytes (8 + 8) while `FUNCTION CURRENT-DATE` returns 21 characters; the MOVE keeps `YYYYMMDDhhmmsshh` and drops the trailing UTC-offset characters — display-only, no functional effect [app/cpy/CSDAT01Y.cpy:18-29] [app/cbl/COSGN00C.cbl:179].
