# Unit `authentication-and-session` — data dictionary

Every field, record, file, dataset and map field the packet's nine files own,
read or write. Types are VERBATIM in their native notation. All nine files were
read end to end.

---

## 1. `SEC-USER-DATA` — the user security record (`app/cpy/CSUSR01Y.cpy`)

The record the credential check reads. Fixed 80 bytes.
Defining anchor: [app/cpy/CSUSR01Y.cpy:17-23].

| Field | Picture | Len | Off | Meaning | Valid values | Stored / computed |
|---|---|---|---|---|---|---|
| `SEC-USER-DATA` | group | 80 | 0 | the whole security record | — | stored; `RECORDSIZE(80,80)` [app/jcl/DUSRSECJ.jcl:66] |
| `SEC-USR-ID` | `PIC X(08)` | 8 | 0 | user id; **the VSAM primary key** | `ADMIN001`-`ADMIN005`, `USER0001`-`USER0005` in the seed [app/jcl/DUSRSECJ.jcl:35-44] | stored; `KEYS(8,0)` [app/jcl/DUSRSECJ.jcl:65] |
| `SEC-USR-FNAME` | `PIC X(20)` | 20 | 8 | first name | free text | stored [app/cpy/CSUSR01Y.cpy:19] |
| `SEC-USR-LNAME` | `PIC X(20)` | 20 | 28 | last name | free text | stored [app/cpy/CSUSR01Y.cpy:20] |
| `SEC-USR-PWD` | `PIC X(08)` | 8 | 48 | **clear-text password**; the right operand of the credential compare | `PASSWORD` for every seeded row [app/jcl/DUSRSECJ.jcl:35-44] | stored, NOT hashed [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:223] |
| `SEC-USR-TYPE` | `PIC X(01)` | 1 | 56 | role discriminator | `A` / `U` observed in the seed [app/jcl/DUSRSECJ.jcl:35-44]; **no level-88 on the field itself** [app/cpy/CSUSR01Y.cpy:22] | stored; copied to `CDEMO-USER-TYPE` [app/cbl/COSGN00C.cbl:227] |
| `SEC-USR-FILLER` | `PIC X(23)` | 23 | 57 | unused tail; blanks after IEBGENER pads to LRECL 80 | spaces | stored [app/cpy/CSUSR01Y.cpy:23], [app/jcl/DUSRSECJ.jcl:48] |

`●` Absent by design: no hash, no salt, no expiry date, no failed-attempt
counter, no lock flag, no last-sign-on timestamp, no status flag
[app/cpy/CSUSR01Y.cpy:17-23].

---

## 2. `CARDDEMO-COMMAREA` — the shared session context (`app/cpy/COCOM01Y.cpy`)

The pseudo-conversational session context; declared here in WORKING-STORAGE
[app/cbl/COSGN00C.cbl:48] and passed on `RETURN TRANSID` and on both `XCTL`s
[app/cbl/COSGN00C.cbl:100-101], [app/cbl/COSGN00C.cbl:233],
[app/cbl/COSGN00C.cbl:238]. Defining anchor: [app/cpy/COCOM01Y.cpy:19-44].
`◐` Total length 160 bytes, summed from the PIC clauses below; the program never
states a literal length [app/cbl/COSGN00C.cbl:101].
`●` **No field in the copybook carries a `VALUE` clause**
[app/cpy/COCOM01Y.cpy:19-44].

| Field | Picture | Len | Meaning | Set by this unit? |
|---|---|---|---|---|
| `CARDDEMO-COMMAREA` | group | 160 `◐` | the whole session context | — [app/cpy/COCOM01Y.cpy:19] |
| `CDEMO-GENERAL-INFO` | group | 34 `◐` | navigation + identity | partly [app/cpy/COCOM01Y.cpy:20] |
| `CDEMO-FROM-TRANID` | `PIC X(04)` | 4 | transaction handing over | `●` yes — `'CC00'` on success only [app/cbl/COSGN00C.cbl:224] |
| `CDEMO-FROM-PROGRAM` | `PIC X(08)` | 8 | program handing over | `●` yes — `'COSGN00C'` on success only [app/cbl/COSGN00C.cbl:225] |
| `CDEMO-TO-TRANID` | `PIC X(04)` | 4 | intended next transaction | `●` **never set here** [app/cpy/COCOM01Y.cpy:23] |
| `CDEMO-TO-PROGRAM` | `PIC X(08)` | 8 | intended next program | `●` **never set here** [app/cpy/COCOM01Y.cpy:24] |
| `CDEMO-USER-ID` | `PIC X(08)` | 8 | the signed-on identity | `●` yes — set from raw screen input at [app/cbl/COSGN00C.cbl:132-134] BEFORE verification, re-set from `WS-USER-ID` after a successful compare [app/cbl/COSGN00C.cbl:226] |
| `CDEMO-USER-TYPE` | `PIC X(01)` | 1 | the authorisation role | `●` yes — from `SEC-USR-TYPE`, success path only [app/cbl/COSGN00C.cbl:227] |
| `CDEMO-USRTYP-ADMIN` | `88 … VALUE 'A'` | — | admin role test | `●` tested at [app/cbl/COSGN00C.cbl:230]; defined [app/cpy/COCOM01Y.cpy:27] |
| `CDEMO-USRTYP-USER` | `88 … VALUE 'U'` | — | regular role | `●` **declared, never referenced** in this program [app/cpy/COCOM01Y.cpy:28] |
| `CDEMO-PGM-CONTEXT` | `PIC 9(01)` | 1 | first-entry / re-entry flag | `●` yes — `MOVE ZEROS`, success path only [app/cbl/COSGN00C.cbl:228]; never tested here |
| `CDEMO-PGM-ENTER` | `88 … VALUE 0` | — | first entry | `●` declared, never used [app/cpy/COCOM01Y.cpy:30] |
| `CDEMO-PGM-REENTER` | `88 … VALUE 1` | — | re-entry | `●` declared, never used [app/cpy/COCOM01Y.cpy:31] |
| `CDEMO-CUSTOMER-INFO` | group | 84 `◐` | customer context | `●` never set here [app/cpy/COCOM01Y.cpy:32] |
| `CDEMO-CUST-ID` | `PIC 9(09)` | 9 | customer identifier | `●` never set here [app/cpy/COCOM01Y.cpy:33] |
| `CDEMO-CUST-FNAME` | `PIC X(25)` | 25 | customer first name | `●` never set here [app/cpy/COCOM01Y.cpy:34] |
| `CDEMO-CUST-MNAME` | `PIC X(25)` | 25 | customer middle name | `●` never set here [app/cpy/COCOM01Y.cpy:35] |
| `CDEMO-CUST-LNAME` | `PIC X(25)` | 25 | customer last name | `●` never set here [app/cpy/COCOM01Y.cpy:36] |
| `CDEMO-ACCOUNT-INFO` | group | 12 `◐` | account context | `●` never set here [app/cpy/COCOM01Y.cpy:37] |
| `CDEMO-ACCT-ID` | `PIC 9(11)` | 11 | account identifier | `●` never set here [app/cpy/COCOM01Y.cpy:38] |
| `CDEMO-ACCT-STATUS` | `PIC X(01)` | 1 | account status | `●` never set here [app/cpy/COCOM01Y.cpy:39] |
| `CDEMO-CARD-INFO` | group | 16 `◐` | card context | `●` never set here [app/cpy/COCOM01Y.cpy:40] |
| `CDEMO-CARD-NUM` | `PIC 9(16)` | 16 | card number | `●` never set here [app/cpy/COCOM01Y.cpy:41] |
| `CDEMO-MORE-INFO` | group | 14 `◐` | screen-return context | `●` never set here [app/cpy/COCOM01Y.cpy:42] |
| `CDEMO-LAST-MAP` | `PIC X(7)` | 7 | last BMS map name | `●` never set here [app/cpy/COCOM01Y.cpy:43] |
| `CDEMO-LAST-MAPSET` | `PIC X(7)` | 7 | last BMS mapset name | `●` never set here [app/cpy/COCOM01Y.cpy:44] |

`●` `CDEMO-ACCT-ID PIC 9(11)` is the same account identifier the ledger already
holds as `ACCT-ID` / `TRANCAT-ACCT-ID` / `XREF-ACCT-ID` (`9(11)`); `CDEMO-CARD-NUM
PIC 9(16)` is the same card number the ledger holds as `XREF-CARD-NUM` /
`TRAN-CARD-NUM`, but declared **numeric** here versus `PIC X(16)` there
[app/cpy/COCOM01Y.cpy:38], [app/cpy/COCOM01Y.cpy:41]. Flagged in `entities.md`.

---

## 3. `WS-VARIABLES` — the program's own working storage (`app/cbl/COSGN00C.cbl`)

Defining anchor: [app/cbl/COSGN00C.cbl:35-46].

| Field | Picture | Value | Meaning |
|---|---|---|---|
| `WS-VARIABLES` | group | — | the program's scratch area [app/cbl/COSGN00C.cbl:35] |
| `WS-PGMNAME` | `PIC X(08)` | `'COSGN00C'` | own program name, shown on screen and put in the commarea [app/cbl/COSGN00C.cbl:36] |
| `WS-TRANID` | `PIC X(04)` | `'CC00'` | own transaction id, re-armed on `RETURN TRANSID` [app/cbl/COSGN00C.cbl:37] |
| `WS-MESSAGE` | `PIC X(80)` | `SPACES` | the message line fed to `ERRMSGO` (78) and to `SEND TEXT` [app/cbl/COSGN00C.cbl:38] |
| `WS-USRSEC-FILE` | `PIC X(08)` | `'USRSEC  '` | the CICS `DATASET` name of the security file [app/cbl/COSGN00C.cbl:39] |
| `WS-ERR-FLG` | `PIC X(01)` | `'N'` | error flag gating the file read [app/cbl/COSGN00C.cbl:40] |
| `ERR-FLG-ON` | `88 … VALUE 'Y'` | — | error raised [app/cbl/COSGN00C.cbl:41] |
| `ERR-FLG-OFF` | `88 … VALUE 'N'` | — | no error [app/cbl/COSGN00C.cbl:42] |
| `WS-RESP-CD` | `PIC S9(09) COMP` | `ZEROS` | `RESP` from `RECEIVE` and `READ`; only the READ value is tested [app/cbl/COSGN00C.cbl:43], [app/cbl/COSGN00C.cbl:221] |
| `WS-REAS-CD` | `PIC S9(09) COMP` | `ZEROS` | `RESP2`; captured twice, **never read** [app/cbl/COSGN00C.cbl:44] |
| `WS-USER-ID` | `PIC X(08)` | none | upper-cased submitted user id; also the READ `RIDFLD`/key [app/cbl/COSGN00C.cbl:45], [app/cbl/COSGN00C.cbl:215] |
| `WS-USER-PWD` | `PIC X(08)` | none | upper-cased submitted password, clear text; left operand of the compare [app/cbl/COSGN00C.cbl:46], [app/cbl/COSGN00C.cbl:223] |

`●` `WS-RESP-CD` values the program decodes: `0` = success, `13` = record not
found, anything else = the catch-all branch
[app/cbl/COSGN00C.cbl:221-257].

### LINKAGE

| Field | Picture | Meaning |
|---|---|---|
| `DFHCOMMAREA` | `01` group | the inbound commarea; **content never referenced** [app/cbl/COSGN00C.cbl:65] |
| `LK-COMMAREA` | `PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` | byte view of the inbound commarea; never referenced in the PROCEDURE DIVISION [app/cbl/COSGN00C.cbl:66-67] |

---

## 4. BMS map `COSGN0A` of mapset `COSGN00` (`app/bms/COSGN00.bms`)

Mapset options: `CTRL=(ALARM,FREEKB)`, `EXTATT=YES`, `LANG=COBOL`,
`MODE=INOUT`, `STORAGE=AUTO`, `TIOAPFX=YES`, `TYPE=&&SYSPARM`
[app/bms/COSGN00.bms:19-25]. Map: `COLUMN=1, LINE=1, SIZE=(24,80)`
[app/bms/COSGN00.bms:26-28].

Named fields only (unnamed literal/decoration fields are excluded except where
noted):

| Field | `ATTRB` | Colour | Len | `POS` | `INITIAL` | Role |
|---|---|---|---|---|---|---|
| `TRNNAME` | `(ASKIP,FSET,NORM)` | BLUE | 4 | (1,8) | — | transaction id shown [app/bms/COSGN00.bms:34-37] |
| `TITLE01` | `(ASKIP,FSET,NORM)` | YELLOW | 40 | (1,21) | — | title line 1 [app/bms/COSGN00.bms:38-41] |
| `CURDATE` | `(ASKIP,FSET,NORM)` | BLUE | 8 | (1,71) | `'mm/dd/yy'` | current date [app/bms/COSGN00.bms:47-51] |
| `PGMNAME` | `(FSET,NORM,PROT)` | BLUE | 8 | (2,8) | — | program name shown [app/bms/COSGN00.bms:57-60] |
| `TITLE02` | `(ASKIP,FSET,NORM)` | YELLOW | 40 | (2,21) | — | title line 2 [app/bms/COSGN00.bms:61-64] |
| `CURTIME` | `(FSET,NORM,PROT)` | BLUE | 9 | (2,71) | `'Ahh:mm:ss'` | current time [app/bms/COSGN00.bms:70-74] |
| `APPLID` | `(FSET,NORM,PROT)` | BLUE | 8 | (3,8) | — | CICS APPLID, filled by `EXEC CICS ASSIGN` [app/bms/COSGN00.bms:80-83], [app/cbl/COSGN00C.cbl:198-200] |
| `SYSID` | `(FSET,NORM,PROT)` | BLUE | 8 | (3,71) | `'        '` | CICS SYSID, filled by `EXEC CICS ASSIGN` [app/bms/COSGN00.bms:89-93], [app/cbl/COSGN00C.cbl:202-204] |
| `USERID` | `(FSET,IC,NORM,UNPROT)` | GREEN, `HILIGHT=OFF` | 8 | (19,43) | — | **user id input; NORM = displayed**; `IC` = initial cursor [app/bms/COSGN00.bms:156-160] |
| `PASSWD` | `(DRK,FSET,UNPROT)` | GREEN, `HILIGHT=OFF` | 8 | (20,43) | `'________'` | **password input; `DRK` = non-display**; `FSET` pre-sets the MDT; pre-filled with 8 underscores [app/bms/COSGN00.bms:175-180] |
| (unnamed) | `(DRK,UNPROT)` | — | 1 | (20,61) | `' '` | an unnamed dark unprotected byte; absent from the symbolic map, so its content is discarded [app/bms/COSGN00.bms:190-193] |
| `ERRMSG` | `(ASKIP,BRT,FSET)` | RED | 78 | (23,1) | — | the message line [app/bms/COSGN00.bms:197-200] |

`●` **Every one of the eleven named fields carries `FSET`** — `TRNNAME`
[app/bms/COSGN00.bms:34], `TITLE01` [app/bms/COSGN00.bms:38], `CURDATE`
[app/bms/COSGN00.bms:47], `PGMNAME` [app/bms/COSGN00.bms:57], `TITLE02`
[app/bms/COSGN00.bms:61], `CURTIME` [app/bms/COSGN00.bms:70], `APPLID`
[app/bms/COSGN00.bms:80], `SYSID` [app/bms/COSGN00.bms:89], `USERID`
[app/bms/COSGN00.bms:156], `PASSWD` [app/bms/COSGN00.bms:175], `ERRMSG`
[app/bms/COSGN00.bms:197]. The attribute is recorded per row above; the
cross-cutting consequences are two.
`◐` (a) On the standard 3270 rule that a set modified-data tag puts a field in
the inbound data stream, the stream following any `SEND MAP` of this map
[app/cbl/COSGN00C.cbl:151-157] is never empty, so the `RECEIVE`
[app/cbl/COSGN00C.cbl:110-115] cannot raise `MAPFAIL` on that path — which
bounds the untested-RESP anomaly recorded in `analysis.md` §1.4.
`◐` (b) The same rule means the values the terminal received on an error resend
come straight back on the next AID, including `USERID` and `PASSWD`, without the
operator retyping them [app/bms/COSGN00.bms:156], [app/bms/COSGN00.bms:175],
[app/cpy-bms/COSGN00.CPY:85].

`●` Static captions that define the contract to the operator:
`'Type your User ID and Password, then press ENTER:'`
[app/bms/COSGN00.bms:145-150], `'User ID     :'` [app/bms/COSGN00.bms:151-155],
`'(8 Char)'` after the user id [app/bms/COSGN00.bms:165-169],
`'Password    :'` [app/bms/COSGN00.bms:170-174], `'(8 Char)'` after the
password [app/bms/COSGN00.bms:185-189], and the footer
`'ENTER=Sign-on  F3=Exit'` [app/bms/COSGN00.bms:201-205].

### 4.1 Symbolic map `COSGN0AI` / `COSGN0AO` (`app/cpy-bms/COSGN00.CPY`)

`●` `01 COSGN0AI` [app/cpy-bms/COSGN00.CPY:17] opens with
`02 FILLER PIC X(12)` — the `TIOAPFX=YES` prefix
[app/cpy-bms/COSGN00.CPY:18]. `01 COSGN0AO REDEFINES COSGN0AI`
[app/cpy-bms/COSGN00.CPY:85].

Per named field the generator emits, in order: `…L COMP PIC S9(4)` (length /
cursor control), `…F PICTURE X` (flag) with `FILLER REDEFINES` exposing
`…A PICTURE X` (attribute), `FILLER PICTURE X(4)`, then the `…I` data field. The
output redefine substitutes `FILLER PICTURE X(3)` + `…C`, `…P`, `…H`, `…V`
(colour, PS, highlight, validation) + the `…O` data field.

`●` **Both prologues are 7 bytes wide**, so `…I` and `…O` of the same field are
the same storage: 2 (`…L COMP PIC S9(4)`) + 1 (`…F`, whose `FILLER REDEFINES`
adds nothing) + 4 (`FILLER PICTURE X(4)`) on the input side
[app/cpy-bms/COSGN00.CPY:73-77], against 3 + 1 + 1 + 1 + 1 on the output side
[app/cpy-bms/COSGN00.CPY:141-145]. Read every "written / never written" cell
below as being about MOVE targets only — never as a statement about what leaves
the program on a `SEND`.

| Input field | Picture | Output field | Picture | Written by the program? |
|---|---|---|---|---|
| `TRNNAMEI` | `PIC X(4)` [app/cpy-bms/COSGN00.CPY:24] | `TRNNAMEO` | `PIC X(4)` [app/cpy-bms/COSGN00.CPY:92] | `●` out only [app/cbl/COSGN00C.cbl:183] |
| `TITLE01I` | `PIC X(40)` [app/cpy-bms/COSGN00.CPY:30] | `TITLE01O` | `PIC X(40)` [app/cpy-bms/COSGN00.CPY:98] | `●` out only [app/cbl/COSGN00C.cbl:181] |
| `CURDATEI` | `PIC X(8)` [app/cpy-bms/COSGN00.CPY:36] | `CURDATEO` | `PIC X(8)` [app/cpy-bms/COSGN00.CPY:104] | `●` out only [app/cbl/COSGN00C.cbl:190] |
| `PGMNAMEI` | `PIC X(8)` [app/cpy-bms/COSGN00.CPY:42] | `PGMNAMEO` | `PIC X(8)` [app/cpy-bms/COSGN00.CPY:110] | `●` out only [app/cbl/COSGN00C.cbl:184] |
| `TITLE02I` | `PIC X(40)` [app/cpy-bms/COSGN00.CPY:48] | `TITLE02O` | `PIC X(40)` [app/cpy-bms/COSGN00.CPY:116] | `●` out only [app/cbl/COSGN00C.cbl:182] |
| `CURTIMEI` | `PIC X(9)` [app/cpy-bms/COSGN00.CPY:54] | `CURTIMEO` | `PIC X(9)` [app/cpy-bms/COSGN00.CPY:122] | `●` out only [app/cbl/COSGN00C.cbl:196] |
| `APPLIDI` | `PIC X(8)` [app/cpy-bms/COSGN00.CPY:60] | `APPLIDO` | `PIC X(8)` [app/cpy-bms/COSGN00.CPY:128] | `●` out only, from `ASSIGN` [app/cbl/COSGN00C.cbl:198-200] |
| `SYSIDI` | `PIC X(8)` [app/cpy-bms/COSGN00.CPY:66] | `SYSIDO` | `PIC X(8)` [app/cpy-bms/COSGN00.CPY:134] | `●` out only, from `ASSIGN` [app/cbl/COSGN00C.cbl:202-204] |
| `USERIDI` | `PIC X(8)` [app/cpy-bms/COSGN00.CPY:72] | `USERIDO` | `PIC X(8)` [app/cpy-bms/COSGN00.CPY:140] | `●` `USERIDI` read [app/cbl/COSGN00C.cbl:118], [app/cbl/COSGN00C.cbl:132]; `USERIDO` is **never a MOVE target** — but `●` it REDEFINES the same bytes [app/cpy-bms/COSGN00.CPY:85], so after a `RECEIVE` it already holds the submitted id and is re-sent by `SEND … FROM(COSGN0AO)` with no `MAPONLY`/`DATAONLY` [app/cbl/COSGN00C.cbl:151-157]. "Never written" ≠ "never sent" |
| `USERIDL` | `COMP PIC S9(4)` [app/cpy-bms/COSGN00.CPY:67] | — | — | `●` set to `-1` for cursor placement [app/cbl/COSGN00C.cbl:82], [app/cbl/COSGN00C.cbl:121], [app/cbl/COSGN00C.cbl:250], [app/cbl/COSGN00C.cbl:255] |
| `PASSWDI` | `PIC X(8)` [app/cpy-bms/COSGN00.CPY:78] | `PASSWDO` | `PIC X(8)` [app/cpy-bms/COSGN00.CPY:146] | `●` `PASSWDI` read [app/cbl/COSGN00C.cbl:123], [app/cbl/COSGN00C.cbl:135]; `PASSWDO` is **never a MOVE target** — but `●` it occupies the identical bytes under `01 COSGN0AO REDEFINES COSGN0AI` [app/cpy-bms/COSGN00.CPY:85], so every post-`RECEIVE` error resend [app/cbl/COSGN00C.cbl:151-157] carries the submitted clear-text password back out. `◐` Non-display (`DRK` [app/bms/COSGN00.bms:175]) but present in the data stream — see `analysis.md` §1.5 |
| `PASSWDL` | `COMP PIC S9(4)` [app/cpy-bms/COSGN00.CPY:73] | — | — | `●` set to `-1` [app/cbl/COSGN00C.cbl:126], [app/cbl/COSGN00C.cbl:244] |
| `ERRMSGI` | `PIC X(78)` [app/cpy-bms/COSGN00.CPY:84] | `ERRMSGO` | `PIC X(78)` [app/cpy-bms/COSGN00.CPY:152] | `●` `ERRMSGO` written [app/cbl/COSGN00C.cbl:78], [app/cbl/COSGN00C.cbl:149] |

---

## 5. Constant / literal structures

### `CCDA-SCREEN-TITLE` (`app/cpy/COTTL01Y.cpy:17-24`)

| Field | Picture | Value | Used? |
|---|---|---|---|
| `CCDA-TITLE01` | `PIC X(40)` | `'      AWS Mainframe Modernization       '` | `●` yes [app/cbl/COSGN00C.cbl:181] |
| `CCDA-TITLE02` | `PIC X(40)` | `'              CardDemo                  '` (an alternative `'  Credit Card Demo Application (CCDA)   '` sits commented out above) | `●` yes [app/cbl/COSGN00C.cbl:182]; comment at [app/cpy/COTTL01Y.cpy:21] |
| `CCDA-THANK-YOU` | `PIC X(40)` | `'Thank you for using CCDA application... '` | `●` **never referenced by this program** [app/cpy/COTTL01Y.cpy:23-24] |

### `CCDA-COMMON-MESSAGES` (`app/cpy/CSMSG01Y.cpy:17-21`)

| Field | Picture | Value | Used? |
|---|---|---|---|
| `CCDA-MSG-THANK-YOU` | `PIC X(50)` | `'Thank you for using CardDemo application...      '` | `●` yes, on F3 [app/cbl/COSGN00C.cbl:89] |
| `CCDA-MSG-INVALID-KEY` | `PIC X(50)` | `'Invalid key pressed. Please see below...         '` | `●` yes, on any other AID [app/cbl/COSGN00C.cbl:93] |

### Literal messages coded inline in `COSGN00C`

| Literal | Branch | Anchor |
|---|---|---|
| `'Please enter User ID ...'` | user id blank / low-values | [app/cbl/COSGN00C.cbl:120] |
| `'Please enter Password ...'` | password blank / low-values | [app/cbl/COSGN00C.cbl:125] |
| `'Wrong Password. Try again ...'` | user exists, password mismatch | [app/cbl/COSGN00C.cbl:242] |
| `'User not found. Try again ...'` | `WS-RESP-CD = 13` | [app/cbl/COSGN00C.cbl:249] |
| `'Unable to verify the User ...'` | any other CICS response | [app/cbl/COSGN00C.cbl:254] |

### Program name literals reached by `XCTL`

| Literal | Condition | Anchor |
|---|---|---|
| `'COADM01C'` | `CDEMO-USRTYP-ADMIN` (`SEC-USR-TYPE = 'A'`) | [app/cbl/COSGN00C.cbl:232] |
| `'COMEN01C'` | every other `SEC-USR-TYPE` value | [app/cbl/COSGN00C.cbl:237] |

---

## 6. `WS-DATE-TIME` — the shared date/time work area (`app/cpy/CSDAT01Y.cpy`)

Defining anchor: [app/cpy/CSDAT01Y.cpy:17-55]. Only the fields this unit touches
are marked "used".

| Field | Picture | Meaning | Used here? |
|---|---|---|---|
| `WS-DATE-TIME` | group | the whole work area [app/cpy/CSDAT01Y.cpy:17] | — |
| `WS-CURDATE-DATA` | group | receives `FUNCTION CURRENT-DATE` (truncated) [app/cpy/CSDAT01Y.cpy:18] | `●` yes [app/cbl/COSGN00C.cbl:179] |
| `WS-CURDATE` | group | `yyyymmdd` [app/cpy/CSDAT01Y.cpy:19] | — |
| `WS-CURDATE-YEAR` | `PIC 9(04)` | year; only `(3:2)` is used [app/cpy/CSDAT01Y.cpy:20] | `●` yes [app/cbl/COSGN00C.cbl:188] |
| `WS-CURDATE-MONTH` | `PIC 9(02)` | month [app/cpy/CSDAT01Y.cpy:21] | `●` yes [app/cbl/COSGN00C.cbl:186] |
| `WS-CURDATE-DAY` | `PIC 9(02)` | day [app/cpy/CSDAT01Y.cpy:22] | `●` yes [app/cbl/COSGN00C.cbl:187] |
| `WS-CURDATE-N` | `REDEFINES WS-CURDATE PIC 9(08)` | numeric date [app/cpy/CSDAT01Y.cpy:23] | no |
| `WS-CURTIME` | group | `hhmmssff` [app/cpy/CSDAT01Y.cpy:24] | — |
| `WS-CURTIME-HOURS` | `PIC 9(02)` | hours [app/cpy/CSDAT01Y.cpy:25] | `●` yes [app/cbl/COSGN00C.cbl:192] |
| `WS-CURTIME-MINUTE` | `PIC 9(02)` | minutes [app/cpy/CSDAT01Y.cpy:26] | `●` yes [app/cbl/COSGN00C.cbl:193] |
| `WS-CURTIME-SECOND` | `PIC 9(02)` | seconds [app/cpy/CSDAT01Y.cpy:27] | `●` yes [app/cbl/COSGN00C.cbl:194] |
| `WS-CURTIME-MILSEC` | `PIC 9(02)` | hundredths [app/cpy/CSDAT01Y.cpy:28] | no |
| `WS-CURTIME-N` | `REDEFINES WS-CURTIME PIC 9(08)` | numeric time [app/cpy/CSDAT01Y.cpy:29] | no |
| `WS-CURDATE-MM-DD-YY` | group, 8 bytes | `mm/dd/yy` with `'/'` FILLERs [app/cpy/CSDAT01Y.cpy:30-35] | `●` yes → `CURDATEO` [app/cbl/COSGN00C.cbl:190] |
| `WS-CURDATE-MM` / `-DD` / `-YY` | `PIC 9(02)` each | its parts [app/cpy/CSDAT01Y.cpy:31], [app/cpy/CSDAT01Y.cpy:33], [app/cpy/CSDAT01Y.cpy:35] | `●` yes [app/cbl/COSGN00C.cbl:186-188] |
| `WS-CURTIME-HH-MM-SS` | group, 8 bytes | `hh:mm:ss` with `':'` FILLERs [app/cpy/CSDAT01Y.cpy:36-41] | `●` yes → `CURTIMEO` [app/cbl/COSGN00C.cbl:196] |
| `WS-CURTIME-HH` / `-MM` / `-SS` | `PIC 9(02)` each | its parts [app/cpy/CSDAT01Y.cpy:37], [app/cpy/CSDAT01Y.cpy:39], [app/cpy/CSDAT01Y.cpy:41] | `●` yes [app/cbl/COSGN00C.cbl:192-194] |
| `WS-TIMESTAMP` | group, 26 bytes | `yyyy-mm-dd hh:mm:ss.ffffff` [app/cpy/CSDAT01Y.cpy:42-55] | `●` **not used by this unit** |

`▲` Note the field-name collision INSIDE the copybook: `WS-CURDATE-MM`
[app/cpy/CSDAT01Y.cpy:31] is the date's month while `WS-CURTIME-MM`
[app/cpy/CSDAT01Y.cpy:39] is the time's minute — similar names, different
meanings, both moved in the same paragraph [app/cbl/COSGN00C.cbl:186-193].

---

## 7. Files and datasets

| Logical name | Kind | Key | Record | Access in this unit | Anchor |
|---|---|---|---|---|---|
| `USRSEC  ` | CICS file (FCT name) | 8-byte user id | 80 bytes into `SEC-USER-DATA` | `●` `EXEC CICS READ … RIDFLD(WS-USER-ID) KEYLENGTH(8)` — read only, no `UPDATE` | [app/cbl/COSGN00C.cbl:39], [app/cbl/COSGN00C.cbl:211-219] |
| `AWS.M2.CARDDEMO.USRSEC.PS` | sequential, `LRECL=80 RECFM=FB DSORG=PS BLKSIZE=0`, `UNIT=SYSAD`, `SPACE=(TRK,(10,5),RLSE)` | — | 80 | `●` deleted by PREDEL, created by IEBGENER from in-stream data, then read by REPRO | [app/jcl/DUSRSECJ.jcl:25-26], [app/jcl/DUSRSECJ.jcl:46-49], [app/jcl/DUSRSECJ.jcl:82] |
| `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` | VSAM KSDS, `KEYS(8,0)`, `RECORDSIZE(80,80)`, `REUSE`, `INDEXED`, `TRACKS(45,15)`, `FREESPACE(10,15)`, `CISZ(8192)` | offset 0, length 8 | 80 fixed | `●` deleted + redefined by STEP02, loaded by `REPRO` in STEP03 | [app/jcl/DUSRSECJ.jcl:62-73], [app/jcl/DUSRSECJ.jcl:83-87] |
| `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.DAT` | VSAM DATA component | — | — | `●` defined | [app/jcl/DUSRSECJ.jcl:72] |
| `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.IDX` | VSAM INDEX component | — | — | `●` defined | [app/jcl/DUSRSECJ.jcl:73] |

`◐` `USRSEC  ` is inferred to be the CICS file definition over
`AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`; no FCT/CSD entry is in this packet
[app/cbl/COSGN00C.cbl:39], [app/jcl/DUSRSECJ.jcl:64].
`●` Note the component suffixes here are `.DAT` / `.IDX`
[app/jcl/DUSRSECJ.jcl:72-73], not the `.DATA` / `.INDEX` used for the
transaction master by another unit — a naming inconsistency across the estate.

---

## 8. Seeded data records (`app/jcl/DUSRSECJ.jcl:34-45`)

Ten in-stream 57-character lines, padded to 80 by `LRECL=80 RECFM=FB`
[app/jcl/DUSRSECJ.jcl:48]. Column mapping: 1-8 id, 9-28 first name, 29-48 last
name, 49-56 password, 57 type [app/cpy/CSUSR01Y.cpy:18-22].

| id | first | last | password | type | anchor |
|---|---|---|---|---|---|
| `ADMIN001` | `MARGARET` | `GOLD` | `PASSWORD` | `A` | [app/jcl/DUSRSECJ.jcl:35] |
| `ADMIN002` | `RUSSELL` | `RUSSELL` | `PASSWORD` | `A` | [app/jcl/DUSRSECJ.jcl:36] |
| `ADMIN003` | `RAYMOND` | `WHITMORE` | `PASSWORD` | `A` | [app/jcl/DUSRSECJ.jcl:37] |
| `ADMIN004` | `EMMANUEL` | `CASGRAIN` | `PASSWORD` | `A` | [app/jcl/DUSRSECJ.jcl:38] |
| `ADMIN005` | `GRANVILLE` | `LACHAPELLE` | `PASSWORD` | `A` | [app/jcl/DUSRSECJ.jcl:39] |
| `USER0001` | `LAWRENCE` | `THOMAS` | `PASSWORD` | `U` | [app/jcl/DUSRSECJ.jcl:40] |
| `USER0002` | `AJITH` | `KUMAR` | `PASSWORD` | `U` | [app/jcl/DUSRSECJ.jcl:41] |
| `USER0003` | `LAURITZ` | `ALME` | `PASSWORD` | `U` | [app/jcl/DUSRSECJ.jcl:42] |
| `USER0004` | `AVERARDO` | `MAZZI` | `PASSWORD` | `U` | [app/jcl/DUSRSECJ.jcl:43] |
| `USER0005` | `LEE` | `TING` | `PASSWORD` | `U` | [app/jcl/DUSRSECJ.jcl:44] |

`●` The only two observed `SEC-USR-TYPE` values are `A` and `U`
[app/jcl/DUSRSECJ.jcl:35-44], matching the two level-88s on the commarea side
[app/cpy/COCOM01Y.cpy:27-28].
