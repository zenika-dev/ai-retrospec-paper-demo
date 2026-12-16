# Data Dictionary — authentication-and-session

## SEC-USER-DATA (User Security Record)

- **Defining anchor:** [app/cpy/CSUSR01Y.cpy:17]
- **Record length:** 80 bytes. ● [app/jcl/DUSRSECJ.jcl:65-66] (RECORDSIZE(80,80)).
- **File:** USRSEC (CICS resource name `WS-USRSEC-FILE` = `'USRSEC  '`).
  ● [app/cbl/COSGN00C.cbl:39].
- **VSAM DSN:** `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, KSDS, KEYS(8,0),
  REUSE, INDEXED, CISZ(8192). ● [app/jcl/DUSRSECJ.jcl:64-71].
- **Access:** CICS READ by `WS-USER-ID` as RIDFLD, KEYLENGTH = 8.
  ● [app/cbl/COSGN00C.cbl:215-216].
- **Key:** `SEC-USR-ID` (8 bytes at offset 0). ● [app/jcl/DUSRSECJ.jcl:65].

| Field | PIC | Length | Role | Anchor |
|---|---|---|---|---|
| `SEC-USR-ID` | PIC X(08) | 8 | User ID (primary key) | [app/cpy/CSUSR01Y.cpy:18] |
| `SEC-USR-FNAME` | PIC X(20) | 20 | First name | [app/cpy/CSUSR01Y.cpy:19] |
| `SEC-USR-LNAME` | PIC X(20) | 20 | Last name | [app/cpy/CSUSR01Y.cpy:20] |
| `SEC-USR-PWD` | PIC X(08) | 8 | Password (clear text) | [app/cpy/CSUSR01Y.cpy:21] |
| `SEC-USR-TYPE` | PIC X(01) | 1 | User type: `A` = admin, `U` = user | [app/cpy/CSUSR01Y.cpy:22] |
| `SEC-USR-FILLER` | PIC X(23) | 23 | Padding to 80 bytes | [app/cpy/CSUSR01Y.cpy:23] |

### Valid values for SEC-USR-TYPE

- `A` — administrator (maps to 88-level `CDEMO-USRTYP-ADMIN`).
  ● [app/cpy/COCOM01Y.cpy:27], ● [app/cbl/COSGN00C.cbl:230].
- `U` — regular user (maps to 88-level `CDEMO-USRTYP-USER`).
  ● [app/cpy/COCOM01Y.cpy:28], ● [app/cbl/COSGN00C.cbl:235].

## CARDDEMO-COMMAREA (Communication Area)

- **Defining anchor:** [app/cpy/COCOM01Y.cpy:19]
- **Used by COSGN00C as:** the commarea passed to `EXEC CICS RETURN
  TRANSID ... COMMAREA(CARDDEMO-COMMAREA)` and to `XCTL ... COMMAREA(...)`.
  ● [app/cbl/COSGN00C.cbl:100-101, 233, 238].

### CDEMO-GENERAL-INFO

| Field | PIC | Role | Written by COSGN00C? | Anchor |
|---|---|---|---|---|
| `CDEMO-FROM-TRANID` | X(04) | Source transaction ID | Yes — `WS-TRANID` (`CC00`) | [app/cpy/COCOM01Y.cpy:21], [app/cbl/COSGN00C.cbl:224] |
| `CDEMO-FROM-PROGRAM` | X(08) | Source program name | Yes — `WS-PGMNAME` (`COSGN00C`) | [app/cpy/COCOM01Y.cpy:22], [app/cbl/COSGN00C.cbl:225] |
| `CDEMO-TO-TRANID` | X(04) | Target transaction ID | Not set by COSGN00C | [app/cpy/COCOM01Y.cpy:23] |
| `CDEMO-TO-PROGRAM` | X(08) | Target program name | Not set by COSGN00C | [app/cpy/COCOM01Y.cpy:24] |
| `CDEMO-USER-ID` | X(08) | Authenticated user ID | Yes — `WS-USER-ID` (upper-cased) | [app/cpy/COCOM01Y.cpy:25], [app/cbl/COSGN00C.cbl:134, 226] |
| `CDEMO-USER-TYPE` | X(01) | User type | Yes — `SEC-USR-TYPE` | [app/cpy/COCOM01Y.cpy:26], [app/cbl/COSGN00C.cbl:227] |
| `CDEMO-PGM-CONTEXT` | 9(01) | Program context flag | Yes — `ZEROS` (enter) | [app/cpy/COCOM01Y.cpy:29], [app/cbl/COSGN00C.cbl:228] |

88-level conditions on `CDEMO-USER-TYPE`:
- `CDEMO-USRTYP-ADMIN` VALUE `A`. ● [app/cpy/COCOM01Y.cpy:27].
- `CDEMO-USRTYP-USER` VALUE `U`. ● [app/cpy/COCOM01Y.cpy:28].

88-level conditions on `CDEMO-PGM-CONTEXT`:
- `CDEMO-PGM-ENTER` VALUE `0`. ● [app/cpy/COCOM01Y.cpy:30].
- `CDEMO-PGM-REENTER` VALUE `1`. ● [app/cpy/COCOM01Y.cpy:31].

### CDEMO-CUSTOMER-INFO (not populated by COSGN00C)

| Field | PIC | Role | Anchor |
|---|---|---|---|
| `CDEMO-CUST-ID` | 9(09) | Customer ID | [app/cpy/COCOM01Y.cpy:33] |
| `CDEMO-CUST-FNAME` | X(25) | Customer first name | [app/cpy/COCOM01Y.cpy:34] |
| `CDEMO-CUST-MNAME` | X(25) | Customer middle name | [app/cpy/COCOM01Y.cpy:35] |
| `CDEMO-CUST-LNAME` | X(25) | Customer last name | [app/cpy/COCOM01Y.cpy:36] |

### CDEMO-ACCOUNT-INFO (not populated by COSGN00C)

| Field | PIC | Role | Anchor |
|---|---|---|---|
| `CDEMO-ACCT-ID` | 9(11) | Account ID | [app/cpy/COCOM01Y.cpy:38] |
| `CDEMO-ACCT-STATUS` | X(01) | Account status | [app/cpy/COCOM01Y.cpy:39] |

### CDEMO-CARD-INFO (not populated by COSGN00C)

| Field | PIC | Role | Anchor |
|---|---|---|---|
| `CDEMO-CARD-NUM` | 9(16) | Card number | [app/cpy/COCOM01Y.cpy:41] |

### CDEMO-MORE-INFO (not populated by COSGN00C)

| Field | PIC | Role | Anchor |
|---|---|---|---|
| `CDEMO-LAST-MAP` | X(7) | Last map name | [app/cpy/COCOM01Y.cpy:43] |
| `CDEMO-LAST-MAPSET` | X(7) | Last mapset name | [app/cpy/COCOM01Y.cpy:44] |

## WS-VARIABLES (COSGN00C working storage)

| Field | PIC / Value | Role | Anchor |
|---|---|---|---|
| `WS-PGMNAME` | PIC X(08) VALUE `'COSGN00C'` | Program name | [app/cbl/COSGN00C.cbl:36] |
| `WS-TRANID` | PIC X(04) VALUE `'CC00'` | CICS transaction ID | [app/cbl/COSGN00C.cbl:37] |
| `WS-MESSAGE` | PIC X(80) VALUE SPACES | User-facing message text | [app/cbl/COSGN00C.cbl:38] |
| `WS-USRSEC-FILE` | PIC X(08) VALUE `'USRSEC  '` | CICS file resource name | [app/cbl/COSGN00C.cbl:39] |
| `WS-ERR-FLG` | PIC X(01) VALUE `'N'` | Error flag | [app/cbl/COSGN00C.cbl:40] |
| `WS-RESP-CD` | S9(09) COMP | CICS response code | [app/cbl/COSGN00C.cbl:43] |
| `WS-REAS-CD` | S9(09) COMP | CICS response reason code | [app/cbl/COSGN00C.cbl:44] |
| `WS-USER-ID` | PIC X(08) | Normalised (upper-cased) user ID from input | [app/cbl/COSGN00C.cbl:45] |
| `WS-USER-PWD` | PIC X(08) | Normalised (upper-cased) password from input | [app/cbl/COSGN00C.cbl:46] |

88-level conditions on `WS-ERR-FLG`:
- `ERR-FLG-ON` VALUE `Y`. ● [app/cbl/COSGN00C.cbl:41].
- `ERR-FLG-OFF` VALUE `N`. ● [app/cbl/COSGN00C.cbl:42].

## CCDA-SCREEN-TITLE (Screen Titles)

- **Defining anchor:** [app/cpy/COTTL01Y.cpy:17]

| Field | PIC | Value | Role | Anchor |
|---|---|---|---|---|
| `CCDA-TITLE01` | X(40) | `'      AWS Mainframe Modernization       '` | Screen title line 1 | [app/cpy/COTTL01Y.cpy:18-19] |
| `CCDA-TITLE02` | X(40) | `'              CardDemo                  '` | Screen title line 2 | [app/cpy/COTTL01Y.cpy:20-22] |
| `CCDA-THANK-YOU` | X(40) | `'Thank you for using CCDA application... '` | Exit message (unused by COSGN00C directly) | [app/cpy/COTTL01Y.cpy:23-24] |

## CCDA-COMMON-MESSAGES (Common Messages)

- **Defining anchor:** [app/cpy/CSMSG01Y.cpy:17]

| Field | PIC | Value | Role | Anchor |
|---|---|---|---|---|
| `CCDA-MSG-THANK-YOU` | X(50) | `'Thank you for using CardDemo application...      '` | PF3 exit text | [app/cpy/CSMSG01Y.cpy:18-19] |
| `CCDA-MSG-INVALID-KEY` | X(50) | `'Invalid key pressed. Please see below...         '` | Invalid AID message | [app/cpy/CSMSG01Y.cpy:20-21] |

## WS-DATE-TIME (Date/Time Work Area)

- **Defining anchor:** [app/cpy/CSDAT01Y.cpy:17]
- **Populated by:** `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA`.
  ● [app/cbl/COSGN00C.cbl:179].

| Field | PIC | Role | Anchor |
|---|---|---|---|
| `WS-CURDATE-YEAR` | 9(04) | Current year (4 digits) | [app/cpy/CSDAT01Y.cpy:20] |
| `WS-CURDATE-MONTH` | 9(02) | Current month | [app/cpy/CSDAT01Y.cpy:21] |
| `WS-CURDATE-DAY` | 9(02) | Current day | [app/cpy/CSDAT01Y.cpy:22] |
| `WS-CURDATE-N` | 9(08) (REDEFINES) | Numeric date YYYYMMDD | [app/cpy/CSDAT01Y.cpy:23] |
| `WS-CURTIME-HOURS` | 9(02) | Current hour | [app/cpy/CSDAT01Y.cpy:25] |
| `WS-CURTIME-MINUTE` | 9(02) | Current minute | [app/cpy/CSDAT01Y.cpy:26] |
| `WS-CURTIME-SECOND` | 9(02) | Current second | [app/cpy/CSDAT01Y.cpy:27] |
| `WS-CURTIME-MILSEC` | 9(02) | Current hundredths of second | [app/cpy/CSDAT01Y.cpy:28] |
| `WS-CURTIME-N` | 9(08) (REDEFINES) | Numeric time HHMMSSCC | [app/cpy/CSDAT01Y.cpy:29] |
| `WS-CURDATE-MM` | 9(02) | Month for display | [app/cpy/CSDAT01Y.cpy:31] |
| `WS-CURDATE-DD` | 9(02) | Day for display | [app/cpy/CSDAT01Y.cpy:33] |
| `WS-CURDATE-YY` | 9(02) | 2-digit year for display | [app/cpy/CSDAT01Y.cpy:35] |
| `WS-CURDATE-MM-DD-YY` | group | Display date `mm/dd/yy` with `/` separators | [app/cpy/CSDAT01Y.cpy:30-35] |
| `WS-CURTIME-HH` | 9(02) | Hour for display | [app/cpy/CSDAT01Y.cpy:37] |
| `WS-CURTIME-MM` | 9(02) | Minute for display | [app/cpy/CSDAT01Y.cpy:39] |
| `WS-CURTIME-SS` | 9(02) | Second for display | [app/cpy/CSDAT01Y.cpy:41] |
| `WS-CURTIME-HH-MM-SS` | group | Display time `hh:mm:ss` with `:` separators | [app/cpy/CSDAT01Y.cpy:36-41] |
| `WS-TIMESTAMP` | group | Full timestamp `YYYY-MM-DD hh:mm:ss.nnnnnn` | [app/cpy/CSDAT01Y.cpy:42-55] |
| `WS-TIMESTAMP-DT-YYYY` | 9(04) | Timestamp year | [app/cpy/CSDAT01Y.cpy:43] |
| `WS-TIMESTAMP-DT-MM` | 9(02) | Timestamp month | [app/cpy/CSDAT01Y.cpy:45] |
| `WS-TIMESTAMP-DT-DD` | 9(02) | Timestamp day | [app/cpy/CSDAT01Y.cpy:47] |
| `WS-TIMESTAMP-TM-HH` | 9(02) | Timestamp hour | [app/cpy/CSDAT01Y.cpy:49] |
| `WS-TIMESTAMP-TM-MM` | 9(02) | Timestamp minute | [app/cpy/CSDAT01Y.cpy:51] |
| `WS-TIMESTAMP-TM-SS` | 9(02) | Timestamp second | [app/cpy/CSDAT01Y.cpy:53] |
| `WS-TIMESTAMP-TM-MS6` | 9(06) | Timestamp microseconds (6 digits) | [app/cpy/CSDAT01Y.cpy:55] |

Note: `WS-TIMESTAMP` is defined in CSDAT01Y but not used by COSGN00C —
only `WS-CURDATE-DATA`, `WS-CURDATE-MM-DD-YY`, and `WS-CURTIME-HH-MM-SS`
are referenced. ● [app/cbl/COSGN00C.cbl:179-196]. ◐

## COSGN0A — BMS Map (Sign-on Screen)

### Map definition

- **Mapset:** `COSGN00`, **Map:** `COSGN0A`, size 24×80.
  ● [app/bms/COSGN00.bms:19, 26-28].
- **Mapset attributes:** CTRL=(ALARM,FREEKB), EXTATT=YES, LANG=COBOL,
  MODE=INOUT, STORAGE=AUTO, TIOAPFX=YES. ● [app/bms/COSGN00.bms:19-25].

### Input fields (unprotected, user-enterable)

| Field | Length | Position | Attributes | Anchor |
|---|---|---|---|---|
| `USERID` | 8 | (19,43) | FSET, IC (initial cursor), NORM, UNPROT, GREEN | [app/bms/COSGN00.bms:156-160] |
| `PASSWD` | 8 | (20,43) | DRK (dark/non-display), FSET, UNPROT, GREEN | [app/bms/COSGN00.bms:175-180] |

### Output fields (protected, program-written)

| Field | Length | Position | Role | Anchor |
|---|---|---|---|---|
| `TRNNAME` | 4 | (1,8) | Transaction name | [app/bms/COSGN00.bms:34-37] |
| `TITLE01` | 40 | (1,21) | Title line 1 | [app/bms/COSGN00.bms:38-41] |
| `CURDATE` | 8 | (1,71) | Current date `mm/dd/yy` | [app/bms/COSGN00.bms:47-51] |
| `PGMNAME` | 8 | (2,8) | Program name | [app/bms/COSGN00.bms:57-60] |
| `TITLE02` | 40 | (2,21) | Title line 2 | [app/bms/COSGN00.bms:61-64] |
| `CURTIME` | 9 | (2,71) | Current time `Ahh:mm:ss` | [app/bms/COSGN00.bms:70-74] |
| `APPLID` | 8 | (3,8) | CICS application ID | [app/bms/COSGN00.bms:80-83] |
| `SYSID` | 8 | (3,71) | CICS system ID | [app/bms/COSGN00.bms:89-93] |
| `ERRMSG` | 78 | (23,1) | Error message (red, bright) | [app/bms/COSGN00.bms:197-200] |

### Symbolic map structure (COSGN00.CPY)

- `01 COSGN0AI` — input structure, each field has `L` (length, COMP S9(4)),
  `F` (flag), `A` (attribute via REDEFINES), and `I` (input data) sub-fields.
  ● [app/cpy-bms/COSGN00.CPY:17-84].
- `01 COSGN0AO REDEFINES COSGN0AI` — output structure, each field has `C`
  (attribute), `P` (protection), `H` (highlight), `V` (validation), and `O`
  (output data) sub-fields. ● [app/cpy-bms/COSGN00.CPY:85-152].

Cursor positioning: `MOVE -1 TO <field>L` sets the cursor to that field.
● [app/cbl/COSGN00C.cbl:82, 121, 126, 244, 250, 255].

## USRSEC File (User Security VSAM KSDS)

- **CICS resource name:** `USRSEC` (stored as `WS-USRSEC-FILE` =
  `'USRSEC  '`, padded to 8). ● [app/cbl/COSGN00C.cbl:39].
- **VSAM DSN:** `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`.
  ● [app/jcl/DUSRSECJ.jcl:64].
- **Organization:** KSDS (INDEXED). ● [app/jcl/DUSRSECJ.jcl:68].
- **Key:** 8 bytes at offset 0 (`SEC-USR-ID`). ● [app/jcl/DUSRSECJ.jcl:65].
- **Record size:** 80 bytes fixed. ● [app/jcl/DUSRSECJ.jcl:66].
- **CISZ:** 8192. ● [app/jcl/DUSRSECJ.jcl:71].
- **FREESPACE:** (10,15). ● [app/jcl/DUSRSECJ.jcl:70].
- **Build process:** PREDEL (IEFBR14) → IEBGENER from in-stream data to PS
  → IDCAMS DEFINE CLUSTER → IDCAMS REPRO from PS to VSAM.
  ● [app/jcl/DUSRSECJ.jcl:23-88].
- **Source PS file:** `AWS.M2.CARDDEMO.USRSEC.PS`, LRECL=80, RECFM=FB.
  ● [app/jcl/DUSRSECJ.jcl:46-48].
- **Access in COSGN00C:** CICS READ (random access by key), INTO
  `SEC-USER-DATA`. ● [app/cbl/COSGN00C.cbl:211-219].
- **Sample records (10 total):**

| User ID | First Name | Last Name | Password | Type | Anchor |
|---|---|---|---|---|---|
| `ADMIN001` | MARGARET | GOLD | PASSWORDA | A | [app/jcl/DUSRSECJ.jcl:35] |
| `ADMIN002` | RUSSELL | RUSSELL | PASSWORDA | A | [app/jcl/DUSRSECJ.jcl:36] |
| `ADMIN003` | RAYMOND | WHITMORE | PASSWORDA | A | [app/jcl/DUSRSECJ.jcl:37] |
| `ADMIN004` | EMMANUEL | CASGRAIN | PASSWORDA | A | [app/jcl/DUSRSECJ.jcl:38] |
| `ADMIN005` | GRANVILLE | LACHAPELLE | PASSWORDA | A | [app/jcl/DUSRSECJ.jcl:39] |
| `USER0001` | LAWRENCE | THOMAS | PASSWORDU | U | [app/jcl/DUSRSECJ.jcl:40] |
| `USER0002` | AJITH | KUMAR | PASSWORDU | U | [app/jcl/DUSRSECJ.jcl:41] |
| `USER0003` | LAURITZ | ALME | PASSWORDU | U | [app/jcl/DUSRSECJ.jcl:42] |
| `USER0004` | AVERARDO | MAZZI | PASSWORDU | U | [app/jcl/DUSRSECJ.jcl:43] |
| `USER0005` | LEE | TING | PASSWORDU | U | [app/jcl/DUSRSECJ.jcl:44] |

Note: The in-stream data lines are 80 bytes each, matching the record layout:
`SEC-USR-ID` (8) + `SEC-USR-FNAME` (20) + `SEC-USR-LNAME` (20) +
`SEC-USR-PWD` (8) + `SEC-USR-TYPE` (1) + `SEC-USR-FILLER` (23) = 80.
● [app/cpy/CSUSR01Y.cpy:17-23], ● [app/jcl/DUSRSECJ.jcl:35-44].
