# authentication-and-session — data dictionary

Records, fields, and files these files OWN or WRITE. Field names verbatim; types in
native COBOL notation. Anchors point into this unit's packet files.

## `SEC-USER-DATA` (level-01) — the user-security record

Defined by `CSUSR01Y.cpy` [app/cpy/CSUSR01Y.cpy:17-23]. Total 80 bytes, matching the
KSDS `RECORDSIZE(80,80)` [app/jcl/DUSRSECJ.jcl:66] and the PS `LRECL=80, RECFM=FB`
[app/jcl/DUSRSECJ.jcl:48]. Key = first 8 bytes = `KEYS(8,0)` [app/jcl/DUSRSECJ.jcl:65].

| field | PIC | notes |
|---|---|---|
| `SEC-USR-ID` | PIC X(08) | RIDF key, upper-cased user-id [app/cpy/CSUSR01Y.cpy:18][app/cbl/COSGN00C.cbl:215] |
| `SEC-USR-FNAME` | PIC X(20) | first name [app/cpy/CSUSR01Y.cpy:19] |
| `SEC-USR-LNAME` | PIC X(20) | last name [app/cpy/CSUSR01Y.cpy:20] |
| `SEC-USR-PWD` | PIC X(08) | clear-text credential, compared to `WS-USER-PWD` [app/cpy/CSUSR01Y.cpy:21][app/cbl/COSGN00C.cbl:223] |
| `SEC-USR-TYPE` | PIC X(01) | role: `'A'` (admin) / `'U'` (user) [app/cpy/CSUSR01Y.cpy:22][app/jcl/DUSRSECJ.jcl:35-44] |
| `SEC-USR-FILLER` | PIC X(23) | pad to 80 [app/cpy/CSUSR01Y.cpy:23] |

Seed values (from the JCL in-stream, rows at [app/jcl/DUSRSECJ.jcl:35-44]):
ids `ADMIN001`…`ADMIN005` (type `A`), `USER0001`…`USER0005` (type `U`); every row has
`SEC-USR-PWD = 'PASSWORD'` [app/jcl/DUSRSECJ.jcl:35-44].

## `CARDDEMO-COMMAREA` (level-01) — shared inter-program commarea

Defined by `COCOM01Y.cpy` [app/cpy/COCOM01Y.cpy:19-44]. This unit WRITES only the
identity fields in `CDEMO-GENERAL-INFO` (lines 224-228 of the program); every other
field is defined for the shared layout and populated by downstream programs (out of this
packet).

| field | PIC | set by COSGN00C? | anchor |
|---|---|---|---|
| `CDEMO-FROM-TRANID` | PIC X(04) | yes (`WS-TRANID`='CC00') | [app/cpy/COCOM01Y.cpy:21][app/cbl/COSGN00C.cbl:224] |
| `CDEMO-FROM-PROGRAM` | PIC X(08) | yes (`WS-PGMNAME`='COSGN00C') | [app/cpy/COCOM01Y.cpy:22][app/cbl/COSGN00C.cbl:225] |
| `CDEMO-TO-TRANID` | PIC X(04) | no (○ by downstream) | [app/cpy/COCOM01Y.cpy:23] |
| `CDEMO-TO-PROGRAM` | PIC X(08) | no (○ by downstream) | [app/cpy/COCOM01Y.cpy:24] |
| `CDEMO-USER-ID` | PIC X(08) | yes (upper-cased user-id) | [app/cpy/COCOM01Y.cpy:25][app/cbl/COSGN00C.cbl:134, 226] |
| `CDEMO-USER-TYPE` | PIC X(01) | yes (`SEC-USR-TYPE`) | [app/cpy/COCOM01Y.cpy:26][app/cbl/COSGN00C.cbl:227] |
| — `88 CDEMO-USRTYP-ADMIN` | — VALUE 'A' | — | [app/cpy/COCOM01Y.cpy:27] |
| — `88 CDEMO-USRTYP-USER` | — VALUE 'U' | — | [app/cpy/COCOM01Y.cpy:28] |
| `CDEMO-PGM-CONTEXT` | PIC 9(01) | yes (`ZEROS` → ENTER) | [app/cpy/COCOM01Y.cpy:29][app/cbl/COSGN00C.cbl:228] |
| — `88 CDEMO-PGM-ENTER` | — VALUE 0 | — | [app/cpy/COCOM01Y.cpy:30] |
| — `88 CDEMO-PGM-REENTER` | — VALUE 1 | — | [app/cpy/COCOM01Y.cpy:31] |
| `CDEMO-CUST-ID` | PIC 9(09) | no (○ by downstream) | [app/cpy/COCOM01Y.cpy:33] |
| `CDEMO-CUST-FNAME` | PIC X(25) | no (○ by downstream) | [app/cpy/COCOM01Y.cpy:34] |
| `CDEMO-CUST-MNAME` | PIC X(25) | no (○ by downstream) | [app/cpy/COCOM01Y.cpy:35] |
| `CDEMO-CUST-LNAME` | PIC X(25) | no (○ by downstream) | [app/cpy/COCOM01Y.cpy:36] |
| `CDEMO-ACCT-ID` | PIC 9(11) | no (○ by downstream) | [app/cpy/COCOM01Y.cpy:38] |
| `CDEMO-ACCT-STATUS` | PIC X(01) | no (○ by downstream) | [app/cpy/COCOM01Y.cpy:39] |
| `CDEMO-CARD-NUM` | PIC 9(16) | no (○ by downstream) | [app/cpy/COCOM01Y.cpy:41] |
| `CDEMO-LAST-MAP` | PIC X(7) | no (○ by downstream) | [app/cpy/COCOM01Y.cpy:43] |
| `CDEMO-LAST-MAPSET` | PIC X(7) | no (○ by downstream) | [app/cpy/COCOM01Y.cpy:44] |

## `WS-VARIABLES` (level-01) — `COSGN00C` working storage

Defined [app/cbl/COSGN00C.cbl:35-46]. Written/read fields as listed.

| field | PIC | role |
|---|---|---|
| `WS-PGMNAME` | PIC X(08) VALUE 'COSGN00C' | program name, header + commarea [app/cbl/COSGN00C.cbl:36] |
| `WS-TRANID` | PIC X(04) VALUE 'CC00' | transaction id, header + `RETURN TRANSID` + commarea [app/cbl/COSGN00C.cbl:37, 99, 224] |
| `WS-MESSAGE` | PIC X(80) VALUE SPACES | error/info message, moved to map `ERRMSGO` / `SEND TEXT` [app/cbl/COSGN00C.cbl:38, 149, 165] |
| `WS-USRSEC-FILE` | PIC X(08) VALUE 'USRSEC  ' | CICS file name for `CICS READ` [app/cbl/COSGN00C.cbl:39, 212] |
| `WS-ERR-FLG` | PIC X(01) VALUE 'N' | error flag with `88 ERR-FLG-ON`/'Y', `88 ERR-FLG-OFF`/'N' [app/cbl/COSGN00C.cbl:40-42] |
| `WS-RESP-CD` | PIC S9(09) COMP | `CICS RECEIVE`/`READ` RESP [app/cbl/COSGN00C.cbl:43, 113, 217] |
| `WS-REAS-CD` | PIC S9(09) COMP | RESP2 (never inspected, see analysis D7) [app/cbl/COSGN00C.cbl:44, 114, 218] |
| `WS-USER-ID` | PIC X(08) | upper-cased user-id, READ RIDFLD [app/cbl/COSGN00C.cbl:45, 133, 215] |
| `WS-USER-PWD` | PIC X(08) | upper-cased password, compared to `SEC-USR-PWD` [app/cbl/COSGN00C.cbl:46, 136, 223] |

## `DFHCOMMAREA` (level-01) — CICS linkage commarea

`LK-COMMAREA PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN`
[app/cbl/COSGN00C.cbl:65-67]. The program's own LINKAGE buffer; `CARDDEMO-COMMAREA` is
the meaningful payload passed to `RETURN`/`XCTL`
[app/cbl/COSGN00C.cbl:100-101, 233, 238]. ●

## BMS input-area record `COSGN0AI`

The `RECEIVE` target / input fields, generated by `cpy-bms/COSGN00.CPY`
[app/cpy-bms/COSGN00.CPY:17-84]. Fields used by the program: `USERIDI` PIC X(8)
[app/cpy-bms/COSGN00.CPY:72][app/cbl/COSGN00C.cbl:118, 132], `PASSWDI` PIC X(8)
[app/cpy-bms/COSGN00.CPY:78][app/cbl/COSGN00C.cbl:123, 135], plus length/count pairs
(`USERIDL`, `PASSWDL`) used for cursor re-focus (`MOVE -1`), and `ERRMSGI` PIC X(78)
[app/cpy-bms/COSGN00.CPY:79-84]. Every field of the map carries a `*L` (COMP S9(4)
length), `*F` (1-byte flag), `*I` (data) triple — the standard BMS input-area pattern
[app/cpy-bms/COSGN00.CPY:18-84]. ●

## BMS output-area record `COSGN0AO`

`REDEFINES COSGN0AI` — the `SEND` source / O-fields
[app/cpy-bms/COSGN00.CPY:85-152]. Fields used by the program: `TRNNAMEO`
[app/cpy-bms/COSGN00.CPY:92][app/cbl/COSGN00C.cbl:183], `TITLE01O`/`TITLE02O`
[app/cpy-bms/COSGN00.CPY:98, 116], `CURDATEO` [app/cpy-bms/COSGN00.CPY:104][190],
`PGMNAMEO` [app/cpy-bms/COSGN00.CPY:110][184], `CURTIMEO`
[app/cpy-bms/COSGN00.CPY:122][196], `APPLIDO`/`SYSIDO`
[app/cpy-bms/COSGN00.CPY:128, 134][199, 203], `ERRMSGO` PIC X(78)
[app/cpy-bms/COSGN00.CPY:152][149]. ●

## BMS map `COSGN0A` — source-level field definitions

From `app/bms/COSGN00.bms`. The two credential input fields:
- `USERID` — `ATTRB=(FSET,IC,NORM,UNPROT)`, LENGTH=8, POS=(19,43)
  [app/bms/COSGN00.bms:156-160]. ●
- `PASSWD` — `ATTRB=(DRK,FSET,UNPROT)`, LENGTH=8, POS=(20,43),
  INITIAL='________' [app/bms/COSGN00.bms:175-180]. ● (`DRK` = display/keyboard
  input; the field is not masked in this map, so typed characters are visible — ◐)
Header/status O-ish fields: `TRNNAME` [app/bms/COSGN00.bms:34-37], `TITLE01`
[38-41], `CURDATE` [47-51], `PGMNAME` [57-60], `TITLE02` [61-64], `CURTIME`
[70-74], `APPLID` [80-83], `SYSID` [89-93], `ERRMSG` (LENGTH=78, POS=(23,1))
[197-200]. Map header `COSGN00 DFHMSD ... MODE=INOUT STORAGE=AUTO TYPE=&&SYSPARM`
[19-25]; map `COSGN0A` SIZE=(24,80) [26-28]. ●

## Constant tables

- `CCDA-SCREEN-TITLE`: `CCDA-TITLE01` '      AWS Mainframe Modernization       '
  [app/cpy/COTTL01Y.cpy:18-19]; `CCDA-TITLE02` '              CardDemo  '
  [20-22]; `CCDA-THANK-YOU` 'Thank you for using CCDA application... ' [23-24]. ●
- `CCDA-COMMON-MESSAGES`: `CCDA-MSG-THANK-YOU` PIC X(50)
  'Thank you for using CardDemo application...      ' [app/cpy/CSMSG01Y.cpy:18-19];
  `CCDA-MSG-INVALID-KEY` PIC X(50) 'Invalid key pressed. Please see below...         '
  [20-21]. ●
- `WS-DATE-TIME`: `WS-CURDATE-DATA` (redefines `CURRENT-DATE` into YEAR/MONTH/DAY +
  time fields, 14 digits) [app/cpy/CSDAT01Y.cpy:18-29]; `WS-CURDATE-MM-DD-YY`
  (MM '/' DD '/' YY) [30-35]; `WS-CURTIME-HH-MM-SS` (HH ':' MM ':' SS) [36-41];
  `WS-TIMESTAMP` (YYYY-MM-DD HH:MM:SS.mmmmmm) [42-55]. ●

## Files

- `AWS.M2.CARDDEMO.USRSEC.PS` — PS seed, `LRECL=80 RECFM=FB DSORG=PS BLKSIZE=0`,
  UNIT=SYSAD `SPACE=(TRK,(10,5),RLSE)` [app/jcl/DUSRSECJ.jcl:46-49]. ●
- `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`(+`.DAT`/`.IDX`) — KSDS
  `KEYS(8,0) RECORDSIZE(80,80) REUSE INDEXED TRACKS(45,15) FREESPACE(10,15) CISZ(8192)`
  [app/jcl/DUSRSECJ.jcl:64-73]; PS→VSAM via `REPRO INFILE(IN) OUTFILE(OUT)`
  [80-88]. ●
- CICS file name `USRSEC` — the logical name in `WS-USRSEC-FILE`, the `DATASET` of
  `CICS READ` [app/cbl/COSGN00C.cbl:39, 212]. The CSD entry that binds `USRSEC` to the
  KSDS is not present in this packet (○). ●

## Programs referenced (targets outside this packet)

- `COADM01C` — admin menu, `XCTL` target when `CDEMO-USRTYP-ADMIN`
  [app/cbl/COSGN00C.cbl:231-234]. ●
- `COMEN01C` — user menu, `XCTL` target otherwise
  [app/cbl/COSGN00C.cbl:236-239]. ●
