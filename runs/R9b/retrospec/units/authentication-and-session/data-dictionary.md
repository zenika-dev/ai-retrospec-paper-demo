# authentication-and-session — data dictionary

Every record/structure/dataset this unit's packet files own or write, verbatim names and native type notation, with anchors. Derived byte totals are marked `◐` (the sources state no totals; "never count" applies to file/program counts, not to field sums shown here as derived).

## 1. `SEC-USER-DATA` — user-security VSAM record (copybook `CSUSR01Y`)

Record layout of one `USRSEC` entry; total length 80 bytes ◐ (8+20+20+8+1+23), matching `RECORDSIZE(80,80)` ● [app/jcl/DUSRSECJ.jcl:66] and PS `LRECL=80` ● [app/jcl/DUSRSECJ.jcl:48]. Key: first 8 bytes (`SEC-USR-ID`) per `KEYS(8,0)` ● [app/jcl/DUSRSECJ.jcl:65].

| Level | Name | Type (verbatim) | Notes |
|---|---|---|---|
| 01 | `SEC-USER-DATA` | group | declared ● [app/cpy/CSUSR01Y.cpy:17] |
| 05 | `SEC-USR-ID` | `PIC X(08)` | VSAM prime key ● [app/cpy/CSUSR01Y.cpy:18] |
| 05 | `SEC-USR-FNAME` | `PIC X(20)` | first name ● [app/cpy/CSUSR01Y.cpy:19] |
| 05 | `SEC-USR-LNAME` | `PIC X(20)` | last name ● [app/cpy/CSUSR01Y.cpy:20] |
| 05 | `SEC-USR-PWD` | `PIC X(08)` | plaintext password ● [app/cpy/CSUSR01Y.cpy:21] |
| 05 | `SEC-USR-TYPE` | `PIC X(01)` | no 88s here; observed values 'A' (admin) / 'U' (user) from seed data ◐ [app/cpy/CSUSR01Y.cpy:22] [app/jcl/DUSRSECJ.jcl:35-44] |
| 05 | `SEC-USR-FILLER` | `PIC X(23)` | padding to 80 ● [app/cpy/CSUSR01Y.cpy:23] |

## 2. `CARDDEMO-COMMAREA` — shared session/commarea context (copybook `COCOM01Y`)

The commarea contract carried by `RETURN`/`XCTL` in this program ● [app/cbl/COSGN00C.cbl:98-102] [app/cbl/COSGN00C.cbl:231-239]. Total length 160 bytes ◐ (34+84+12+16+14).

| Level | Name | Type (verbatim) | Notes |
|---|---|---|---|
| 01 | `CARDDEMO-COMMAREA` | group | ● [app/cpy/COCOM01Y.cpy:19] |
| 05 | `CDEMO-GENERAL-INFO` | group | ● [app/cpy/COCOM01Y.cpy:20] |
| 10 | `CDEMO-FROM-TRANID` | `PIC X(04)` | set to 'CC00' at signon ● [app/cpy/COCOM01Y.cpy:21] [app/cbl/COSGN00C.cbl:224] |
| 10 | `CDEMO-FROM-PROGRAM` | `PIC X(08)` | set to 'COSGN00C' at signon ● [app/cpy/COCOM01Y.cpy:22] [app/cbl/COSGN00C.cbl:225] |
| 10 | `CDEMO-TO-TRANID` | `PIC X(04)` | never set by `COSGN00C` ● [app/cpy/COCOM01Y.cpy:23] |
| 10 | `CDEMO-TO-PROGRAM` | `PIC X(08)` | never set by `COSGN00C` ● [app/cpy/COCOM01Y.cpy:24] |
| 10 | `CDEMO-USER-ID` | `PIC X(08)` | authenticated user id ● [app/cpy/COCOM01Y.cpy:25] [app/cbl/COSGN00C.cbl:226] |
| 10 | `CDEMO-USER-TYPE` | `PIC X(01)` | 88 `CDEMO-USRTYP-ADMIN VALUE 'A'`; 88 `CDEMO-USRTYP-USER VALUE 'U'` ● [app/cpy/COCOM01Y.cpy:26-28] |
| 10 | `CDEMO-PGM-CONTEXT` | `PIC 9(01)` | 88 `CDEMO-PGM-ENTER VALUE 0`; 88 `CDEMO-PGM-REENTER VALUE 1`; set `ZEROS` at signon ● [app/cpy/COCOM01Y.cpy:29-31] [app/cbl/COSGN00C.cbl:228] |
| 05 | `CDEMO-CUSTOMER-INFO` | group | unused by this program ● [app/cpy/COCOM01Y.cpy:32] |
| 10 | `CDEMO-CUST-ID` | `PIC 9(09)` | ● [app/cpy/COCOM01Y.cpy:33] |
| 10 | `CDEMO-CUST-FNAME` | `PIC X(25)` | ● [app/cpy/COCOM01Y.cpy:34] |
| 10 | `CDEMO-CUST-MNAME` | `PIC X(25)` | ● [app/cpy/COCOM01Y.cpy:35] |
| 10 | `CDEMO-CUST-LNAME` | `PIC X(25)` | ● [app/cpy/COCOM01Y.cpy:36] |
| 05 | `CDEMO-ACCOUNT-INFO` | group | unused by this program ● [app/cpy/COCOM01Y.cpy:37] |
| 10 | `CDEMO-ACCT-ID` | `PIC 9(11)` | ● [app/cpy/COCOM01Y.cpy:38] |
| 10 | `CDEMO-ACCT-STATUS` | `PIC X(01)` | ● [app/cpy/COCOM01Y.cpy:39] |
| 05 | `CDEMO-CARD-INFO` | group | unused by this program ● [app/cpy/COCOM01Y.cpy:40] |
| 10 | `CDEMO-CARD-NUM` | `PIC 9(16)` | ● [app/cpy/COCOM01Y.cpy:41] |
| 05 | `CDEMO-MORE-INFO` | group | unused by this program ● [app/cpy/COCOM01Y.cpy:42] |
| 10 | `CDEMO-LAST-MAP` | `PIC X(7)` | ● [app/cpy/COCOM01Y.cpy:43] |
| 10 | `CDEMO-LAST-MAPSET` | `PIC X(7)` | ● [app/cpy/COCOM01Y.cpy:44] |

## 3. `COSGN0AI` / `COSGN0AO` — BMS symbolic map (generated copybook `COSGN00.CPY`, mapset `COSGN00`, map `COSGN0A`)

Two 01-level views over the same storage ● [app/cpy-bms/COSGN00.CPY:17] [app/cpy-bms/COSGN00.CPY:85]; both start with `FILLER PIC X(12)` (TIOAPFX terminal-output prefix) ● [app/cpy-bms/COSGN00.CPY:18] [app/cpy-bms/COSGN00.CPY:86].

Input view `COSGN0AI` — per field the BMS pattern `<n>L COMP PIC S9(4)`, `<n>F PICTURE X`, `<n>A PICTURE X REDEFINES <n>F`, `FILLER PICTURE X(4)`, `<n>I` ● [app/cpy-bms/COSGN00.CPY:17-84]:

| Field (`I`) | Data type | Length `L` type | Anchor |
|---|---|---|---|
| `TRNNAMEI` | `PIC X(4)` | `COMP PIC S9(4)` | [app/cpy-bms/COSGN00.CPY:19-24] |
| `TITLE01I` | `PIC X(40)` | `COMP PIC S9(4)` | [app/cpy-bms/COSGN00.CPY:25-30] |
| `CURDATEI` | `PIC X(8)` | `COMP PIC S9(4)` | [app/cpy-bms/COSGN00.CPY:31-36] |
| `PGMNAMEI` | `PIC X(8)` | `COMP PIC S9(4)` | [app/cpy-bms/COSGN00.CPY:37-42] |
| `TITLE02I` | `PIC X(40)` | `COMP PIC S9(4)` | [app/cpy-bms/COSGN00.CPY:43-48] |
| `CURTIMEI` | `PIC X(9)` | `COMP PIC S9(4)` | [app/cpy-bms/COSGN00.CPY:49-54] |
| `APPLIDI` | `PIC X(8)` | `COMP PIC S9(4)` | [app/cpy-bms/COSGN00.CPY:55-60] |
| `SYSIDI` | `PIC X(8)` | `COMP PIC S9(4)` | [app/cpy-bms/COSGN00.CPY:61-66] |
| `USERIDI` | `PIC X(8)` | `COMP PIC S9(4)` | [app/cpy-bms/COSGN00.CPY:67-72] |
| `PASSWDI` | `PIC X(8)` | `COMP PIC S9(4)` | [app/cpy-bms/COSGN00.CPY:73-78] |
| `ERRMSGI` | `PIC X(78)` | `COMP PIC S9(4)` | [app/cpy-bms/COSGN00.CPY:79-84] |

Output view `COSGN0AO REDEFINES COSGN0AI` — per field `FILLER PICTURE X(3)`, `<n>C`, `<n>P`, `<n>H`, `<n>V` (each `PICTURE X`), `<n>O` ● [app/cpy-bms/COSGN00.CPY:85-152]:

| Field (`O`) | Data type | Anchor |
|---|---|---|
| `TRNNAMEO` | `PIC X(4)` | [app/cpy-bms/COSGN00.CPY:88-92] |
| `TITLE01O` | `PIC X(40)` | [app/cpy-bms/COSGN00.CPY:93-98] |
| `CURDATEO` | `PIC X(8)` | [app/cpy-bms/COSGN00.CPY:99-104] |
| `PGMNAMEO` | `PIC X(8)` | [app/cpy-bms/COSGN00.CPY:105-110] |
| `TITLE02O` | `PIC X(40)` | [app/cpy-bms/COSGN00.CPY:111-116] |
| `CURTIMEO` | `PIC X(9)` | [app/cpy-bms/COSGN00.CPY:117-122] |
| `APPLIDO` | `PIC X(8)` | [app/cpy-bms/COSGN00.CPY:123-128] |
| `SYSIDO` | `PIC X(8)` | [app/cpy-bms/COSGN00.CPY:129-134] |
| `USERIDO` | `PIC X(8)` | [app/cpy-bms/COSGN00.CPY:135-140] |
| `PASSWDO` | `PIC X(8)` | [app/cpy-bms/COSGN00.CPY:141-146] |
| `ERRMSGO` | `PIC X(78)` | [app/cpy-bms/COSGN00.CPY:147-152] |

## 4. BMS map `COSGN0A` — screen field definitions (source `COSGN00.bms`)

Mapset operands: `CTRL=(ALARM,FREEKB)`, `EXTATT=YES`, `LANG=COBOL`, `MODE=INOUT`, `STORAGE=AUTO`, `TIOAPFX=YES`, `TYPE=&&SYSPARM` ● [app/bms/COSGN00.bms:19-25]; map `SIZE=(24,80)` at `COLUMN=1, LINE=1` ● [app/bms/COSGN00.bms:26-28].

| Field | POS | LENGTH | ATTRB (verbatim) | COLOR / other | INITIAL | Anchor |
|---|---|---|---|---|---|---|
| (label 'Tran :') | (1,1) | 6 | `ASKIP,NORM` | BLUE | 'Tran :' | [app/bms/COSGN00.bms:29-33] |
| `TRNNAME` | (1,8) | 4 | `ASKIP,FSET,NORM` | BLUE | — | [app/bms/COSGN00.bms:34-37] |
| `TITLE01` | (1,21) | 40 | `ASKIP,FSET,NORM` | YELLOW | — | [app/bms/COSGN00.bms:38-41] |
| (label 'Date :') | (1,64) | 6 | `ASKIP,NORM` | BLUE | 'Date :' | [app/bms/COSGN00.bms:42-46] |
| `CURDATE` | (1,71) | 8 | `ASKIP,FSET,NORM` | BLUE | 'mm/dd/yy' | [app/bms/COSGN00.bms:47-51] |
| (label 'Prog :') | (2,1) | 6 | `ASKIP,NORM` | BLUE | 'Prog :' | [app/bms/COSGN00.bms:52-56] |
| `PGMNAME` | (2,8) | 8 | `FSET,NORM,PROT` | BLUE | — | [app/bms/COSGN00.bms:57-60] |
| `TITLE02` | (2,21) | 40 | `ASKIP,FSET,NORM` | YELLOW | — | [app/bms/COSGN00.bms:61-64] |
| (label 'Time :') | (2,64) | 6 | `ASKIP,NORM` | BLUE | 'Time :' | [app/bms/COSGN00.bms:65-69] |
| `CURTIME` | (2,71) | 9 | `FSET,NORM,PROT` | BLUE | 'Ahh:mm:ss' | [app/bms/COSGN00.bms:70-74] |
| (label 'AppID:') | (3,1) | 6 | `FSET,NORM,PROT` | BLUE | 'AppID:' | [app/bms/COSGN00.bms:75-79] |
| `APPLID` | (3,8) | 8 | `FSET,NORM,PROT` | BLUE | — | [app/bms/COSGN00.bms:80-83] |
| (label 'SysID:') | (3,64) | 6 | `ASKIP,NORM` | BLUE | 'SysID:' | [app/bms/COSGN00.bms:84-88] |
| `SYSID` | (3,71) | 8 | `FSET,NORM,PROT` | BLUE | spaces | [app/bms/COSGN00.bms:89-93] |
| (banner text) | (5,6) | 66 | `ASKIP,NORM` | NEUTRAL | 'This is a Credit Card Demo Application for Mainframe Modernization' | [app/bms/COSGN00.bms:94-99] |
| (banknote art rows 7-15) | (7-15,21) | 42 each | `ASKIP,NORM` | BLUE | box art incl. 'NATIONAL RESERVE NOTE', 'THE UNITED STATES OF KICSLAND', 'ONE DOLLAR' | [app/bms/COSGN00.bms:100-144] |
| (prompt) | (17,16) | 49 | `ASKIP,NORM` | TURQUOISE | 'Type your User ID and Password, then press ENTER:' | [app/bms/COSGN00.bms:145-150] |
| (label 'User ID     :') | (19,29) | 13 | `ASKIP,NORM` | TURQUOISE | 'User ID     :' | [app/bms/COSGN00.bms:151-155] |
| `USERID` | (19,43) | 8 | `FSET,IC,NORM,UNPROT` | GREEN, `HILIGHT=OFF` | — (IC = initial cursor) | [app/bms/COSGN00.bms:156-160] |
| (attr-only, ends `USERID`) | (19,52) | 0 | `ASKIP,NORM` | GREEN | — | [app/bms/COSGN00.bms:161-164] |
| (hint) | (19,52) | 8 | `ASKIP,NORM` | BLUE | '(8 Char)' | [app/bms/COSGN00.bms:165-169] |
| (label 'Password    :') | (20,29) | 13 | `ASKIP,NORM` | TURQUOISE | 'Password    :' | [app/bms/COSGN00.bms:170-174] |
| `PASSWD` | (20,43) | 8 | `DRK,FSET,UNPROT` | GREEN, `HILIGHT=OFF` | '________' (DRK = non-display) | [app/bms/COSGN00.bms:175-180] |
| (attr-only) | (20,52) | 0 | `ASKIP,NORM` | GREEN | — | [app/bms/COSGN00.bms:181-184] |
| (hint) | (20,52) | 8 | `ASKIP,NORM` | BLUE | '(8 Char)' | [app/bms/COSGN00.bms:185-189] |
| (unnamed dark field) | (20,61) | 1 | `DRK,UNPROT` | — | ' ' (purpose not stated in source; see questions.md) | [app/bms/COSGN00.bms:190-193] |
| (attr reset) | (20,63) | 0 | `ASKIP,NORM` | — | — | [app/bms/COSGN00.bms:194-196] |
| `ERRMSG` | (23,1) | 78 | `ASKIP,BRT,FSET` | RED | — | [app/bms/COSGN00.bms:197-200] |
| (footer) | (24,1) | 22 | `ASKIP,NORM` | YELLOW | 'ENTER=Sign-on  F3=Exit' | [app/bms/COSGN00.bms:201-205] |

End of mapset: `DFHMSD TYPE=FINAL`, `END` ● [app/bms/COSGN00.bms:206-207].

## 5. `WS-VARIABLES` — program working storage (owned by `COSGN00C`)

| Level | Name | Type (verbatim) | Valid values / init | Anchor |
|---|---|---|---|---|
| 01 | `WS-VARIABLES` | group | | [app/cbl/COSGN00C.cbl:35] |
| 05 | `WS-PGMNAME` | `PIC X(08)` | `VALUE 'COSGN00C'` | [app/cbl/COSGN00C.cbl:36] |
| 05 | `WS-TRANID` | `PIC X(04)` | `VALUE 'CC00'` | [app/cbl/COSGN00C.cbl:37] |
| 05 | `WS-MESSAGE` | `PIC X(80)` | `VALUE SPACES` | [app/cbl/COSGN00C.cbl:38] |
| 05 | `WS-USRSEC-FILE` | `PIC X(08)` | `VALUE 'USRSEC  '` (CICS FILE name) | [app/cbl/COSGN00C.cbl:39] |
| 05 | `WS-ERR-FLG` | `PIC X(01)` | `VALUE 'N'`; 88s `ERR-FLG-ON VALUE 'Y'`, `ERR-FLG-OFF VALUE 'N'` | [app/cbl/COSGN00C.cbl:40-42] |
| 05 | `WS-RESP-CD` | `PIC S9(09) COMP` | `VALUE ZEROS`; CICS RESP codes observed: 0, 13 | [app/cbl/COSGN00C.cbl:43] [app/cbl/COSGN00C.cbl:222] [app/cbl/COSGN00C.cbl:247] |
| 05 | `WS-REAS-CD` | `PIC S9(09) COMP` | `VALUE ZEROS` | [app/cbl/COSGN00C.cbl:44] |
| 05 | `WS-USER-ID` | `PIC X(08)` | upper-cased User ID | [app/cbl/COSGN00C.cbl:45] [app/cbl/COSGN00C.cbl:132-134] |
| 05 | `WS-USER-PWD` | `PIC X(08)` | upper-cased Password | [app/cbl/COSGN00C.cbl:46] [app/cbl/COSGN00C.cbl:135-136] |

Linkage (declared, never referenced by this program ●): `01 DFHCOMMAREA` with `05 LK-COMMAREA PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` ● [app/cbl/COSGN00C.cbl:64-67].

## 6. `WS-DATE-TIME` — date/time group (copybook `CSDAT01Y`)

| Level | Name | Type (verbatim) | Notes | Anchor |
|---|---|---|---|---|
| 01 | `WS-DATE-TIME` | group | | [app/cpy/CSDAT01Y.cpy:17] |
| 05 | `WS-CURDATE-DATA` | group | receives `FUNCTION CURRENT-DATE` | [app/cpy/CSDAT01Y.cpy:18] [app/cbl/COSGN00C.cbl:179] |
| 10 | `WS-CURDATE` | group | | [app/cpy/CSDAT01Y.cpy:19] |
| 15 | `WS-CURDATE-YEAR` | `PIC 9(04)` | sliced `(3:2)` for display | [app/cpy/CSDAT01Y.cpy:20] [app/cbl/COSGN00C.cbl:188] |
| 15 | `WS-CURDATE-MONTH` | `PIC 9(02)` | | [app/cpy/CSDAT01Y.cpy:21] |
| 15 | `WS-CURDATE-DAY` | `PIC 9(02)` | | [app/cpy/CSDAT01Y.cpy:22] |
| 10 | `WS-CURDATE-N` | `REDEFINES WS-CURDATE PIC 9(08)` | numeric view; unused by `COSGN00C` | [app/cpy/CSDAT01Y.cpy:23] |
| 10 | `WS-CURTIME` | group | | [app/cpy/CSDAT01Y.cpy:24] |
| 15 | `WS-CURTIME-HOURS` | `PIC 9(02)` | | [app/cpy/CSDAT01Y.cpy:25] |
| 15 | `WS-CURTIME-MINUTE` | `PIC 9(02)` | | [app/cpy/CSDAT01Y.cpy:26] |
| 15 | `WS-CURTIME-SECOND` | `PIC 9(02)` | | [app/cpy/CSDAT01Y.cpy:27] |
| 15 | `WS-CURTIME-MILSEC` | `PIC 9(02)` | receives hundredths-of-second (naming ◐); unused by `COSGN00C` | [app/cpy/CSDAT01Y.cpy:28] |
| 10 | `WS-CURTIME-N` | `REDEFINES WS-CURTIME PIC 9(08)` | unused by `COSGN00C` | [app/cpy/CSDAT01Y.cpy:29] |
| 05 | `WS-CURDATE-MM-DD-YY` | group | 'mm/dd/yy' via `FILLER PIC X(01) VALUE '/'` | [app/cpy/CSDAT01Y.cpy:30-35] |
| 05 | `WS-CURTIME-HH-MM-SS` | group | 'HH:MM:SS' (8 chars) via `FILLER PIC X(01) VALUE ':'` | [app/cpy/CSDAT01Y.cpy:36-41] |
| 05 | `WS-TIMESTAMP` | group | 26 chars ◐ (YYYY-MM-DD HH:MM:SS.ffffff shape); unused by `COSGN00C` | [app/cpy/CSDAT01Y.cpy:42-55] |
| 10 | `WS-TIMESTAMP-DT-YYYY` … `WS-TIMESTAMP-TM-MS6` | `PIC 9(04)`, `PIC 9(02)` ×4, `PIC 9(06)` with `'-'`,`' '`,`':'`,`'.'` fillers | | [app/cpy/CSDAT01Y.cpy:43-55] |

## 7. `CCDA-SCREEN-TITLE` (copybook `COTTL01Y`)

| Level | Name | Type (verbatim) | VALUE (verbatim) | Anchor |
|---|---|---|---|---|
| 01 | `CCDA-SCREEN-TITLE` | group | | [app/cpy/COTTL01Y.cpy:17] |
| 05 | `CCDA-TITLE01` | `PIC X(40)` | `'      AWS Mainframe Modernization       '` | [app/cpy/COTTL01Y.cpy:18-19] |
| 05 | `CCDA-TITLE02` | `PIC X(40)` | `'              CardDemo                  '` (older value `'  Credit Card Demo Application (CCDA)   '` commented out at [app/cpy/COTTL01Y.cpy:21]) | [app/cpy/COTTL01Y.cpy:20-22] |
| 05 | `CCDA-THANK-YOU` | `PIC X(40)` | `'Thank you for using CCDA application... '`; not referenced by `COSGN00C` | [app/cpy/COTTL01Y.cpy:23-24] |

## 8. `CCDA-COMMON-MESSAGES` (copybook `CSMSG01Y`)

| Level | Name | Type (verbatim) | VALUE (verbatim) | Anchor |
|---|---|---|---|---|
| 01 | `CCDA-COMMON-MESSAGES` | group | | [app/cpy/CSMSG01Y.cpy:17] |
| 05 | `CCDA-MSG-THANK-YOU` | `PIC X(50)` | `'Thank you for using CardDemo application...      '` | [app/cpy/CSMSG01Y.cpy:18-19] |
| 05 | `CCDA-MSG-INVALID-KEY` | `PIC X(50)` | `'Invalid key pressed. Please see below...         '` | [app/cpy/CSMSG01Y.cpy:20-21] |

## 9. Datasets / files owned or used by this unit

- `AWS.M2.CARDDEMO.USRSEC.PS` — physical sequential user-security source, `DCB=(LRECL=80,RECFM=FB,DSORG=PS,BLKSIZE=0)`, `UNIT=SYSAD`, `SPACE=(TRK,(10,5),RLSE)`; created by `DUSRSECJ` STEP01 (IEBGENER from in-stream data), pre-deleted by PREDEL (IEFBR14) ● [app/jcl/DUSRSECJ.jcl:25-26] [app/jcl/DUSRSECJ.jcl:46-49].
- `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` — VSAM KSDS cluster holding `SEC-USER-DATA` records: `KEYS(8,0)`, `RECORDSIZE(80,80)`, `REUSE`, `INDEXED`, `TRACKS(45,15)`, `FREESPACE(10,15)`, `CISZ(8192)`; deleted/redefined by STEP02 (IDCAMS) and loaded by STEP03 (REPRO) ● [app/jcl/DUSRSECJ.jcl:62-73] [app/jcl/DUSRSECJ.jcl:82-83] [app/jcl/DUSRSECJ.jcl:87].
  - `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.DAT` — DATA component ● [app/jcl/DUSRSECJ.jcl:72]
  - `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.IDX` — INDEX component ● [app/jcl/DUSRSECJ.jcl:73]
- `USRSEC` (8-char name `'USRSEC  '`) — CICS FILE resource name through which `COSGN00C` reads the KSDS ● [app/cbl/COSGN00C.cbl:39] [app/cbl/COSGN00C.cbl:212]; its DSN binding is defined outside the packet (targeted read) ● [app/csd/CARDDEMO.CSD:88-89].

Key relationships: `SEC-USR-ID` (first 8 bytes of the 80-byte record) = KSDS prime key `KEYS(8,0)` = `RIDFLD(WS-USER-ID)` / `KEYLENGTH(8)` of the program's `READ` ● [app/cpy/CSUSR01Y.cpy:18] [app/jcl/DUSRSECJ.jcl:65-66] [app/cbl/COSGN00C.cbl:215-216].
