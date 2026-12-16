# Data dictionary — authentication-and-session

Every data structure, field, map field, file, and constant owned or
referenced by this unit, with anchors. All anchors point into this unit's
9 source files.

---

## COBOL records (level-01)

### WS-VARIABLES — COSGN00C local work area

Defined in `COSGN00C.cbl` (program-local, not a copybook).

| Field | PIC | Value | 88-levels | Anchor |
|---|---|---|---|---|
| `WS-PGMNAME` | `X(08)` | `'COSGN00C'` | — | [app/cbl/COSGN00C.cbl:36] |
| `WS-TRANID` | `X(04)` | `'CC00'` | — | [app/cbl/COSGN00C.cbl:37] |
| `WS-MESSAGE` | `X(80)` | `SPACES` | — | [app/cbl/COSGN00C.cbl:38] |
| `WS-USRSEC-FILE` | `X(08)` | `'USRSEC  '` | — | [app/cbl/COSGN00C.cbl:39] |
| `WS-ERR-FLG` | `X(01)` | `'N'` | `ERR-FLG-ON` = `'Y'`; `ERR-FLG-OFF` = `'N'` | [app/cbl/COSGN00C.cbl:40-42] |
| `WS-RESP-CD` | `S9(09) COMP` | `ZEROS` | — | [app/cbl/COSGN00C.cbl:43] |
| `WS-REAS-CD` | `S9(09) COMP` | `ZEROS` | — | [app/cbl/COSGN00C.cbl:44] |
| `WS-USER-ID` | `X(08)` | — | — | [app/cbl/COSGN00C.cbl:45] |
| `WS-USER-PWD` | `X(08)` | — | — | [app/cbl/COSGN00C.cbl:46] |

● [app/cbl/COSGN00C.cbl:35-46]

### DFHCOMMAREA — CICS linkage commarea

| Field | PIC | Notes | Anchor |
|---|---|---|---|
| `LK-COMMAREA` | `X(01)` | `OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` | [app/cbl/COSGN00C.cbl:66-67] |

● [app/cbl/COSGN00C.cbl:65-67]

### CARDDEMO-COMMAREA — session commarea (from COCOM01Y)

| Sub-group | Field | PIC | 88-levels | Anchor |
|---|---|---|---|---|
| **CDEMO-GENERAL-INFO** | `CDEMO-FROM-TRANID` | `X(04)` | — | [app/cpy/COCOM01Y.cpy:21] |
| | `CDEMO-FROM-PROGRAM` | `X(08)` | — | [app/cpy/COCOM01Y.cpy:22] |
| | `CDEMO-TO-TRANID` | `X(04)` | — | [app/cpy/COCOM01Y.cpy:23] |
| | `CDEMO-TO-PROGRAM` | `X(08)` | — | [app/cpy/COCOM01Y.cpy:24] |
| | `CDEMO-USER-ID` | `X(08)` | — | [app/cpy/COCOM01Y.cpy:25] |
| | `CDEMO-USER-TYPE` | `X(01)` | `CDEMO-USRTYP-ADMIN` = `'A'`; `CDEMO-USRTYP-USER` = `'U'` | [app/cpy/COCOM01Y.cpy:26-28] |
| | `CDEMO-PGM-CONTEXT` | `9(01)` | `CDEMO-PGM-ENTER` = `0`; `CDEMO-PGM-REENTER` = `1` | [app/cpy/COCOM01Y.cpy:29-31] |
| **CDEMO-CUSTOMER-INFO** | `CDEMO-CUST-ID` | `9(09)` | — | [app/cpy/COCOM01Y.cpy:33] |
| | `CDEMO-CUST-FNAME` | `X(25)` | — | [app/cpy/COCOM01Y.cpy:34] |
| | `CDEMO-CUST-MNAME` | `X(25)` | — | [app/cpy/COCOM01Y.cpy:35] |
| | `CDEMO-CUST-LNAME` | `X(25)` | — | [app/cpy/COCOM01Y.cpy:36] |
| **CDEMO-ACCOUNT-INFO** | `CDEMO-ACCT-ID` | `9(11)` | — | [app/cpy/COCOM01Y.cpy:38] |
| | `CDEMO-ACCT-STATUS` | `X(01)` | — | [app/cpy/COCOM01Y.cpy:39] |
| **CDEMO-CARD-INFO** | `CDEMO-CARD-NUM` | `9(16)` | — | [app/cpy/COCOM01Y.cpy:41] |
| **CDEMO-MORE-INFO** | `CDEMO-LAST-MAP` | `X(7)` | — | [app/cpy/COCOM01Y.cpy:43] |
| | `CDEMO-LAST-MAPSET` | `X(7)` | — | [app/cpy/COCOM01Y.cpy:44] |

● [app/cpy/COCOM01Y.cpy:19-44]

### SEC-USER-DATA — user-security record (from CSUSR01Y)

| Field | PIC | Purpose | Anchor |
|---|---|---|---|
| `SEC-USR-ID` | `X(08)` | User-id (VSAM key, 8 bytes at offset 0) | [app/cpy/CSUSR01Y.cpy:18] |
| `SEC-USR-FNAME` | `X(20)` | First name | [app/cpy/CSUSR01Y.cpy:19] |
| `SEC-USR-LNAME` | `X(20)` | Last name | [app/cpy/CSUSR01Y.cpy:20] |
| `SEC-USR-PWD` | `X(08)` | Password (clear text) | [app/cpy/CSUSR01Y.cpy:21] |
| `SEC-USR-TYPE` | `X(01)` | Role: `'A'`=admin, `'U'`=user | [app/cpy/CSUSR01Y.cpy:22] |
| `SEC-USR-FILLER` | `X(23)` | Padding (total record = 80 bytes) | [app/cpy/CSUSR01Y.cpy:23] |

● [app/cpy/CSUSR01Y.cpy:17-23]

### CCDA-SCREEN-TITLE — title constants (from COTTL01Y)

| Field | PIC | Value | Anchor |
|---|---|---|---|
| `CCDA-TITLE01` | `X(40)` | `'      AWS Mainframe Modernization       '` | [app/cpy/COTTL01Y.cpy:18-19] |
| `CCDA-TITLE02` | `X(40)` | `'              CardDemo                  '` | [app/cpy/COTTL01Y.cpy:20-22] |
| `CCDA-THANK-YOU` | `X(40)` | `'Thank you for using CCDA application... '` | [app/cpy/COTTL01Y.cpy:23-24] |

● [app/cpy/COTTL01Y.cpy:17-24]

### CCDA-COMMON-MESSAGES — message constants (from CSMSG01Y)

| Field | PIC | Value | Anchor |
|---|---|---|---|
| `CCDA-MSG-THANK-YOU` | `X(50)` | `'Thank you for using CardDemo application...      '` | [app/cpy/CSMSG01Y.cpy:18-19] |
| `CCDA-MSG-INVALID-KEY` | `X(50)` | `'Invalid key pressed. Please see below...         '` | [app/cpy/CSMSG01Y.cpy:20-21] |

● [app/cpy/CSMSG01Y.cpy:17-21]

### WS-DATE-TIME — date/time staging (from CSDAT01Y)

| Sub-group | Field | PIC | Notes | Anchor |
|---|---|---|---|---|
| **WS-CURDATE-DATA** | `WS-CURDATE` | group | `WS-CURDATE-YEAR` `9(04)`, `WS-CURDATE-MONTH` `9(02)`, `WS-CURDATE-DAY` `9(02)` | [app/cpy/CSDAT01Y.cpy:18-22] |
| | `WS-CURDATE-N` | `9(08)` | REDEFINES `WS-CURDATE` | [app/cpy/CSDAT01Y.cpy:23] |
| | `WS-CURTIME` | group | `WS-CURTIME-HOURS` `9(02)`, `WS-CURTIME-MINUTE` `9(02)`, `WS-CURTIME-SECOND` `9(02)`, `WS-CURTIME-MILSEC` `9(02)` | [app/cpy/CSDAT01Y.cpy:24-28] |
| | `WS-CURTIME-N` | `9(08)` | REDEFINES `WS-CURTIME` | [app/cpy/CSDAT01Y.cpy:29] |
| **WS-CURDATE-MM-DD-YY** | `WS-CURDATE-MM` | `9(02)` | | [app/cpy/CSDAT01Y.cpy:31] |
| | (FILLER) | `X(01)` | `'/'` | [app/cpy/CSDAT01Y.cpy:32] |
| | `WS-CURDATE-DD` | `9(02)` | | [app/cpy/CSDAT01Y.cpy:33] |
| | (FILLER) | `X(01)` | `'/'` | [app/cpy/CSDAT01Y.cpy:34] |
| | `WS-CURDATE-YY` | `9(02)` | | [app/cpy/CSDAT01Y.cpy:35] |
| **WS-CURTIME-HH-MM-SS** | `WS-CURTIME-HH` | `9(02)` | | [app/cpy/CSDAT01Y.cpy:37] |
| | (FILLER) | `X(01)` | `':'` | [app/cpy/CSDAT01Y.cpy:38] |
| | `WS-CURTIME-MM` | `9(02)` | | [app/cpy/CSDAT01Y.cpy:39] |
| | (FILLER) | `X(01)` | `':'` | [app/cpy/CSDAT01Y.cpy:40] |
| | `WS-CURTIME-SS` | `9(02)` | | [app/cpy/CSDAT01Y.cpy:41] |
| **WS-TIMESTAMP** | `WS-TIMESTAMP-DT-YYYY` | `9(04)` | | [app/cpy/CSDAT01Y.cpy:43] |
| | (FILLER) | `X(01)` | `'-'` | [app/cpy/CSDAT01Y.cpy:44] |
| | `WS-TIMESTAMP-DT-MM` | `9(02)` | | [app/cpy/CSDAT01Y.cpy:45] |
| | (FILLER) | `X(01)` | `'-'` | [app/cpy/CSDAT01Y.cpy:46] |
| | `WS-TIMESTAMP-DT-DD` | `9(02)` | | [app/cpy/CSDAT01Y.cpy:47] |
| | (FILLER) | `X(01)` | `' '` | [app/cpy/CSDAT01Y.cpy:48] |
| | `WS-TIMESTAMP-TM-HH` | `9(02)` | | [app/cpy/CSDAT01Y.cpy:49] |
| | (FILLER) | `X(01)` | `':'` | [app/cpy/CSDAT01Y.cpy:50] |
| | `WS-TIMESTAMP-TM-MM` | `9(02)` | | [app/cpy/CSDAT01Y.cpy:51] |
| | (FILLER) | `X(01)` | `':'` | [app/cpy/CSDAT01Y.cpy:52] |
| | `WS-TIMESTAMP-TM-SS` | `9(02)` | | [app/cpy/CSDAT01Y.cpy:53] |
| | (FILLER) | `X(01)` | `'.'` | [app/cpy/CSDAT01Y.cpy:54] |
| | `WS-TIMESTAMP-TM-MS6` | `9(06)` | | [app/cpy/CSDAT01Y.cpy:55] |

● [app/cpy/CSDAT01Y.cpy:17-55]

---

## BMS map fields (map `COSGN0A`, mapset `COSGN00`)

### Input fields (unprotected, user can type)

| Field | ATTRB | LENGTH | POS | INITIAL | Anchor |
|---|---|---|---|---|---|
| `USERID` | `FSET,IC,NORM,UNPROT` | 8 | (19,43) | — | [app/bms/COSGN00.bms:156-160] |
| `PASSWD` | `DRK,FSET,UNPROT` | 8 | (20,43) | `'________'` | [app/bms/COSGN00.bms:175-180] |

### Protected display fields

| Field | ATTRB | LENGTH | POS | INITIAL | Anchor |
|---|---|---|---|---|---|
| `TRNNAME` | `ASKIP,FSET,NORM` | 4 | (1,8) | — | [app/bms/COSGN00.bms:34-37] |
| `TITLE01` | `ASKIP,FSET,NORM` | 40 | (1,21) | — | [app/bms/COSGN00.bms:38-41] |
| `CURDATE` | `ASKIP,FSET,NORM` | 8 | (1,71) | `'mm/dd/yy'` | [app/bms/COSGN00.bms:47-51] |
| `PGMNAME` | `FSET,NORM,PROT` | 8 | (2,8) | — | [app/bms/COSGN00.bms:57-60] |
| `TITLE02` | `ASKIP,FSET,NORM` | 40 | (2,21) | — | [app/bms/COSGN00.bms:61-64] |
| `CURTIME` | `FSET,NORM,PROT` | 9 | (2,71) | `'Ahh:mm:ss'` | [app/bms/COSGN00.bms:70-74] |
| `APPLID` | `FSET,NORM,PROT` | 8 | (3,8) | — | [app/bms/COSGN00.bms:80-83] |
| `SYSID` | `FSET,NORM,PROT` | 8 | (3,71) | `'        '` | [app/bms/COSGN00.bms:89-93] |
| `ERRMSG` | `ASKIP,BRT,FSET` | 78 | (23,1) | — | [app/bms/COSGN00.bms:197-200] |

### Static text fields (no field name, display-only)

| Description | LENGTH | POS | INITIAL | Anchor |
|---|---|---|---|---|
| `'Tran :'` label | 6 | (1,1) | `'Tran :'` | [app/bms/COSGN00.bms:29-33] |
| `'Date :'` label | 6 | (1,64) | `'Date :'` | [app/bms/COSGN00.bms:42-46] |
| `'Prog :'` label | 6 | (2,1) | `'Prog :'` | [app/bms/COSGN00.bms:52-56] |
| `'Time :'` label | 6 | (2,64) | `'Time :'` | [app/bms/COSGN00.bms:65-69] |
| `'AppID:'` label | 6 | (3,1) | `'AppID:'` | [app/bms/COSGN00.bms:75-79] |
| `'SysID:'` label | 6 | (3,64) | `'SysID:'` | [app/bms/COSGN00.bms:84-88] |
| Demo description | 66 | (5,6) | `'This is a Credit Card Demo Application for Mainframe Modernization'` | [app/bms/COSGN00.bms:94-99] |
| Dollar bill art (8 rows) | 42 | (7-14,21) | Various ASCII art | [app/bms/COSGN00.bms:100-144] |
| Instruction text | 49 | (17,16) | `'Type your User ID and Password, then press ENTER:'` | [app/bms/COSGN00.bms:145-150] |
| `'User ID     :'` label | 13 | (19,29) | `'User ID     :'` | [app/bms/COSGN00.bms:151-155] |
| `'(8 Char)'` hint (USERID) | 8 | (19,52) | `'(8 Char)'` | [app/bms/COSGN00.bms:165-169] |
| `'Password    :'` label | 13 | (20,29) | `'Password    :'` | [app/bms/COSGN00.bms:170-174] |
| `'(8 Char)'` hint (PASSWD) | 8 | (20,52) | `'(8 Char)'` | [app/bms/COSGN00.bms:185-189] |
| Hidden cursor field | 1 | (20,61) | `' '` | [app/bms/COSGN00.bms:190-193] |
| `'ENTER=Sign-on  F3=Exit'` | 22 | (24,1) | `'ENTER=Sign-on  F3=Exit'` | [app/bms/COSGN00.bms:201-205] |

● [app/bms/COSGN00.bms:19-206]

---

## BMS symbolic map (COSGN00.CPY)

### COSGN0AI — input area (level-01)

Standard BMS field structure per field: `*L` (length, `COMP S9(4)`), `*F`
(flag, `PICTURE X`), `*A` (REDEFINES `*F`), 4-byte FILLER, `*I` (data).

| Field group | Length field | Flag field | Data field | Data PIC | Anchor |
|---|---|---|---|---|---|
| `TRNNAME` | `TRNNAMEL` | `TRNNAMEF`/`TRNNAMEA` | `TRNNAMEI` | `X(4)` | [app/cpy-bms/COSGN00.CPY:19-24] |
| `TITLE01` | `TITLE01L` | `TITLE01F`/`TITLE01A` | `TITLE01I` | `X(40)` | [app/cpy-bms/COSGN00.CPY:25-30] |
| `CURDATE` | `CURDATEL` | `CURDATEF`/`CURDATEA` | `CURDATEI` | `X(8)` | [app/cpy-bms/COSGN00.CPY:31-36] |
| `PGMNAME` | `PGMNAMEL` | `PGMNAMEF`/`PGMNAMEA` | `PGMNAMEI` | `X(8)` | [app/cpy-bms/COSGN00.CPY:37-42] |
| `TITLE02` | `TITLE02L` | `TITLE02F`/`TITLE02A` | `TITLE02I` | `X(40)` | [app/cpy-bms/COSGN00.CPY:43-48] |
| `CURTIME` | `CURTIMEL` | `CURTIMEF`/`CURTIMEA` | `CURTIMEI` | `X(9)` | [app/cpy-bms/COSGN00.CPY:49-54] |
| `APPLID` | `APPLIDL` | `APPLIDF`/`APPLIDA` | `APPLIDI` | `X(8)` | [app/cpy-bms/COSGN00.CPY:55-60] |
| `SYSID` | `SYSIDL` | `SYSIDF`/`SYSIDA` | `SYSIDI` | `X(8)` | [app/cpy-bms/COSGN00.CPY:61-66] |
| `USERID` | `USERIDL` | `USERIDF`/`USERIDA` | `USERIDI` | `X(8)` | [app/cpy-bms/COSGN00.CPY:67-72] |
| `PASSWD` | `PASSWDL` | `PASSWDF`/`PASSWDA` | `PASSWDI` | `X(8)` | [app/cpy-bms/COSGN00.CPY:73-78] |
| `ERRMSG` | `ERRMSGL` | `ERRMSGF`/`ERRMSGA` | `ERRMSGI` | `X(78)` | [app/cpy-bms/COSGN00.CPY:79-84] |

Leading FILLER: `PIC X(12)` (TIOAPFX = 12-byte prefix). ● [app/cpy-bms/COSGN00.CPY:18]

### COSGN0AO — output area (REDEFINES COSGN0AI, level-01)

Standard BMS output field structure per field: 3-byte FILLER (C/P/H/V
attribute bytes), then `*O` (data).

| Field group | Attr bytes | Data field | Data PIC | Anchor |
|---|---|---|---|---|
| `TRNNAME` | `TRNNAMEC/P/H/V` | `TRNNAMEO` | `X(4)` | [app/cpy-bms/COSGN00.CPY:87-92] |
| `TITLE01` | `TITLE01C/P/H/V` | `TITLE01O` | `X(40)` | [app/cpy-bms/COSGN00.CPY:93-98] |
| `CURDATE` | `CURDATEC/P/H/V` | `CURDATEO` | `X(8)` | [app/cpy-bms/COSGN00.CPY:99-104] |
| `PGMNAME` | `PGMNAMEC/P/H/V` | `PGMNAMEO` | `X(8)` | [app/cpy-bms/COSGN00.CPY:105-110] |
| `TITLE02` | `TITLE02C/P/H/V` | `TITLE02O` | `X(40)` | [app/cpy-bms/COSGN00.CPY:111-116] |
| `CURTIME` | `CURTIMEC/P/H/V` | `CURTIMEO` | `X(9)` | [app/cpy-bms/COSGN00.CPY:117-122] |
| `APPLID` | `APPLIDC/P/H/V` | `APPLIDO` | `X(8)` | [app/cpy-bms/COSGN00.CPY:123-128] |
| `SYSID` | `SYSIDC/P/H/V` | `SYSIDO` | `X(8)` | [app/cpy-bms/COSGN00.CPY:129-134] |
| `USERID` | `USERIDC/P/H/V` | `USERIDO` | `X(8)` | [app/cpy-bms/COSGN00.CPY:135-140] |
| `PASSWD` | `PASSWDC/P/H/V` | `PASSWDO` | `X(8)` | [app/cpy-bms/COSGN00.CPY:141-146] |
| `ERRMSG` | `ERRMSGC/P/H/V` | `ERRMSGO` | `X(78)` | [app/cpy-bms/COSGN00.CPY:147-152] |

Leading FILLER: `PIC X(12)`. ● [app/cpy-bms/COSGN00.CPY:86]

---

## Files

### USRSEC VSAM KSDS

| Property | Value | Anchor |
|---|---|---|
| CICS file name | `USRSEC` (stored in `WS-USRSEC-FILE = 'USRSEC  '`) | [app/cbl/COSGN00C.cbl:39, 212] |
| VSAM cluster DSN | `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` | [app/jcl/DUSRSECJ.jcl:64] |
| Data component DSN | `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.DAT` | [app/jcl/DUSRSECJ.jcl:72] |
| Index component DSN | `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.IDX` | [app/jcl/DUSRSECJ.jcl:73] |
| Organization | `INDEXED` (KSDS) | [app/jcl/DUSRSECJ.jcl:68] |
| Key | `KEYS(8,0)` — 8-byte key at offset 0 | [app/jcl/DUSRSECJ.jcl:65] |
| Record size | `RECORDSIZE(80,80)` — fixed 80 bytes | [app/jcl/DUSRSECJ.jcl:66] |
| Space | `TRACKS(45,15)`, `FREESPACE(10,15)`, `CISZ(8192)` | [app/jcl/DUSRSECJ.jcl:69-71] |
| Access | `CICS READ` (direct read by key) | [app/cbl/COSGN00C.cbl:211-219] |
| CSD binding | ○ (CICS file `USRSEC` → VSAM DSN binding not in this unit's files) | — |

### USRSEC PS seed file

| Property | Value | Anchor |
|---|---|---|
| DSN | `AWS.M2.CARDDEMO.USRSEC.PS` | [app/jcl/DUSRSECJ.jcl:46] |
| DCB | `LRECL=80, RECFM=FB, DSORG=PS, BLKSIZE=0` | [app/jcl/DUSRSECJ.jcl:48] |
| Purpose | Sequential seed file, REPRO'd into the KSDS | [app/jcl/DUSRSECJ.jcl:80-88] |

---

## Constants and literals

### Program literals (hard-coded messages in COSGN00C)

| Literal | Context | Anchor |
|---|---|---|
| `'Please enter User ID ...'` | Empty user-id validation message | [app/cbl/COSGN00C.cbl:120] |
| `'Please enter Password ...'` | Empty password validation message | [app/cbl/COSGN00C.cbl:125] |
| `'Wrong Password. Try again ...'` | Password mismatch message | [app/cbl/COSGN00C.cbl:242-243] |
| `'User not found. Try again ...'` | User-id not found (RESP=13) message | [app/cbl/COSGN00C.cbl:249] |
| `'Unable to verify the User ...'` | Other CICS READ error message | [app/cbl/COSGN00C.cbl:254] |

### Program literals (XCTL targets)

| Literal | Context | Anchor |
|---|---|---|
| `'COADM01C'` | Admin menu program (XCTL target when admin) | [app/cbl/COSGN00C.cbl:232] |
| `'COMEN01C'` | User menu program (XCTL target when not admin) | [app/cbl/COSGN00C.cbl:237] |
| `'COSGN0A'` | BMS map name (CICS SEND/RECEIVE) | [app/cbl/COSGN00C.cbl:111, 152] |
| `'COSGN00'` | BMS mapset name (CICS SEND/RECEIVE) | [app/cbl/COSGN00C.cbl:112, 153] |

### Copybook constants

| Constant | Value | Source | Anchor |
|---|---|---|---|
| `CCDA-TITLE01` | `'      AWS Mainframe Modernization       '` | COTTL01Y | [app/cpy/COTTL01Y.cpy:18-19] |
| `CCDA-TITLE02` | `'              CardDemo                  '` | COTTL01Y | [app/cpy/COTTL01Y.cpy:20-22] |
| `CCDA-THANK-YOU` | `'Thank you for using CCDA application... '` | COTTL01Y | [app/cpy/COTTL01Y.cpy:23-24] |
| `CCDA-MSG-THANK-YOU` | `'Thank you for using CardDemo application...      '` | CSMSG01Y | [app/cpy/CSMSG01Y.cpy:18-19] |
| `CCDA-MSG-INVALID-KEY` | `'Invalid key pressed. Please see below...         '` | CSMSG01Y | [app/cpy/CSMSG01Y.cpy:20-21] |

### AID key constants (from DFHAID, IBM-provided)

| Constant | Usage | Anchor |
|---|---|---|
| `DFHENTER` | ENTER key — triggers `PROCESS-ENTER-KEY` | [app/cbl/COSGN00C.cbl:86] |
| `DFHPF3` | PF3 key — triggers thank-you text exit | [app/cbl/COSGN00C.cbl:88] |

● (definitions are in the IBM-provided `DFHAID` copybook, not in this unit's files; usage anchors are in `COSGN00C.cbl`)

### CICS RESP code values used

| Code | Meaning | Context | Anchor |
|---|---|---|---|
| `0` | Read successful | `EVALUATE WS-RESP-CD WHEN 0` | [app/cbl/COSGN00C.cbl:222] |
| `13` | Record not found | `EVALUATE WS-RESP-CD WHEN 13` | [app/cbl/COSGN00C.cbl:247] |

### User type values (domain enums)

| Value | Meaning | 88-level | Anchor |
|---|---|---|---|
| `'A'` | Administrator | `CDEMO-USRTYP-ADMIN` / checked in `SEC-USR-TYPE` | [app/cpy/COCOM01Y.cpy:27] |
| `'U'` | Regular user | `CDEMO-USRTYP-USER` / expected in `SEC-USR-TYPE` | [app/cpy/COCOM01Y.cpy:28] |

### Program context values

| Value | Meaning | 88-level | Anchor |
|---|---|---|---|
| `0` | First entry (enter) | `CDEMO-PGM-ENTER` | [app/cpy/COCOM01Y.cpy:30] |
| `1` | Re-entry (reenter) | `CDEMO-PGM-REENTER` | [app/cpy/COCOM01Y.cpy:31] |

`COSGN00C` only sets `CDEMO-PGM-CONTEXT = ZEROS` (0 = enter) at line 228.
● [app/cbl/COSGN00C.cbl:228]
