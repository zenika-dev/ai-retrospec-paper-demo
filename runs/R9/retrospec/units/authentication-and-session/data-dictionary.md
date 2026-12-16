# authentication-and-session — data dictionary

Single-packet unit: every record/layout this unit owns or declares, with verbatim field names and native notation. Positions are 1-based and ◐ derived by summing PIC lengths; keys and lengths cross-checked against the JCL where possible.

## 1. `SEC-USER-DATA` — user/security record (owned: `CSUSR01Y`)

80 bytes total ◐ (8+20+20+8+1+23); key `SEC-USR-ID` (8 bytes at offset 0), matching the cluster `KEYS(8,0)` ● [app/jcl/DUSRSECJ.jcl:65]. Read by `COSGN00C` via `EXEC CICS READ INTO (SEC-USER-DATA) LENGTH (LENGTH OF SEC-USER-DATA)` ● [app/cbl/COSGN00C.cbl:211-219]; seeded from `LRECL=80` records ● [app/jcl/DUSRSECJ.jcl:35-48].

| Field | PIC | Bytes | Pos (1-based) | Anchor |
|---|---|---|---|---|
| `SEC-USR-ID` | `X(08)` | 8 | 1–8 | ● [app/cpy/CSUSR01Y.cpy:18] |
| `SEC-USR-FNAME` | `X(20)` | 20 | 9–28 | ● [app/cpy/CSUSR01Y.cpy:19] |
| `SEC-USR-LNAME` | `X(20)` | 20 | 29–48 | ● [app/cpy/CSUSR01Y.cpy:20] |
| `SEC-USR-PWD` | `X(08)` | 8 | 49–56 | ● [app/cpy/CSUSR01Y.cpy:21] |
| `SEC-USR-TYPE` | `X(01)` | 1 | 57 | ● [app/cpy/CSUSR01Y.cpy:22] |
| `SEC-USR-FILLER` | `X(23)` | 23 | 58–80 | ● [app/cpy/CSUSR01Y.cpy:23] |

Valid values / keys: file key = `SEC-USR-ID` ● [app/cbl/COSGN00C.cbl:215-216]; `SEC-USR-TYPE` takes `'A'` (admin) / `'U'` (user) per the seed bytes (§9) and the consumer 88-levels `CDEMO-USRTYP-ADMIN VALUE 'A'`, `CDEMO-USRTYP-USER VALUE 'U'` ● [app/cpy/COCOM01Y.cpy:27-28] (◐ the copybook itself declares no 88 on `SEC-USR-TYPE` [app/cpy/CSUSR01Y.cpy:22]). The 80-byte total matches the KSDS `RECORDSIZE(80,80)` ● [app/jcl/DUSRSECJ.jcl:66].

## 2. `CARDDEMO-COMMAREA` — shared session commarea (owned: `COCOM01Y`)

The unit's shared CICS session context ● [app/cpy/COCOM01Y.cpy:19]. 160 bytes total ◐ (34+84+12+16+14); passed on every `RETURN` (`LENGTH(LENGTH OF CARDDEMO-COMMAREA)` ● [app/cbl/COSGN00C.cbl:98-102]) and on both `XCTL`s ● [app/cbl/COSGN00C.cbl:230-239]. `COSGN00C` writes only the `CDEMO-GENERAL-INFO` fields marked "w" below ● [app/cbl/COSGN00C.cbl:224-228].

| Field | PIC | Pos ◐ | Written by COSGN00C | Anchor |
|---|---|---|---|---|
| `CDEMO-FROM-TRANID` | `X(04)` | 1–4 | w — `'CC00'` ● [app/cbl/COSGN00C.cbl:224] | ● [app/cpy/COCOM01Y.cpy:21] |
| `CDEMO-FROM-PROGRAM` | `X(08)` | 5–12 | w — `'COSGN00C'` ● [app/cbl/COSGN00C.cbl:225] | ● [app/cpy/COCOM01Y.cpy:22] |
| `CDEMO-TO-TRANID` | `X(04)` | 13–16 | never (○ Q5) | ● [app/cpy/COCOM01Y.cpy:23] |
| `CDEMO-TO-PROGRAM` | `X(08)` | 17–24 | never (○ Q5) | ● [app/cpy/COCOM01Y.cpy:24] |
| `CDEMO-USER-ID` | `X(08)` | 25–32 | w — upper-cased entered id ● [app/cbl/COSGN00C.cbl:132-134] [app/cbl/COSGN00C.cbl:226] | ● [app/cpy/COCOM01Y.cpy:25] |
| `CDEMO-USER-TYPE` | `X(01)` | 33 | w — copied from `SEC-USR-TYPE` ● [app/cbl/COSGN00C.cbl:227] | ● [app/cpy/COCOM01Y.cpy:26] |
| `CDEMO-PGM-CONTEXT` | `9(01)` | 34 | w — `ZEROS` (→ `CDEMO-PGM-ENTER`) ● [app/cbl/COSGN00C.cbl:228] | ● [app/cpy/COCOM01Y.cpy:29] |
| `CDEMO-CUST-ID` | `9(09)` | 35–43 | never (in this unit) | ● [app/cpy/COCOM01Y.cpy:33] |
| `CDEMO-CUST-FNAME` | `X(25)` | 44–68 | never | ● [app/cpy/COCOM01Y.cpy:34] |
| `CDEMO-CUST-MNAME` | `X(25)` | 69–93 | never | ● [app/cpy/COCOM01Y.cpy:35] |
| `CDEMO-CUST-LNAME` | `X(25)` | 94–118 | never | ● [app/cpy/COCOM01Y.cpy:36] |
| `CDEMO-ACCT-ID` | `9(11)` | 119–129 | never | ● [app/cpy/COCOM01Y.cpy:38] |
| `CDEMO-ACCT-STATUS` | `X(01)` | 130 | never | ● [app/cpy/COCOM01Y.cpy:39] |
| `CDEMO-CARD-NUM` | `9(16)` | 131–146 | never | ● [app/cpy/COCOM01Y.cpy:41] |
| `CDEMO-LAST-MAP` | `X(7)` | 147–153 | never | ● [app/cpy/COCOM01Y.cpy:43] |
| `CDEMO-LAST-MAPSET` | `X(7)` | 154–160 | never | ● [app/cpy/COCOM01Y.cpy:44] |

Valid values (level-88s, verbatim): `CDEMO-USRTYP-ADMIN VALUE 'A'`, `CDEMO-USRTYP-USER VALUE 'U'` ● [app/cpy/COCOM01Y.cpy:27-28]; `CDEMO-PGM-ENTER VALUE 0`, `CDEMO-PGM-REENTER VALUE 1` ● [app/cpy/COCOM01Y.cpy:30-31]. Group structure: `05 CDEMO-GENERAL-INFO` ● [app/cpy/COCOM01Y.cpy:20], `05 CDEMO-CUSTOMER-INFO` ● [app/cpy/COCOM01Y.cpy:32], `05 CDEMO-ACCOUNT-INFO` ● [app/cpy/COCOM01Y.cpy:37], `05 CDEMO-CARD-INFO` ● [app/cpy/COCOM01Y.cpy:40], `05 CDEMO-MORE-INFO` ● [app/cpy/COCOM01Y.cpy:42].

## 3. `COSGN0AI` / `COSGN0AO` — compiled map structures (owned: `COSGN00.CPY`, from mapset `COSGN00`)

● `01 COSGN0AI` (input) ● [app/cpy-bms/COSGN00.CPY:17] and `01 COSGN0AO REDEFINES COSGN0AI` (output) ● [app/cpy-bms/COSGN00.CPY:85]. Headed by `FILLER PIC X(12)` — the `TIOAPFX=YES` prefix ● [app/cpy-bms/COSGN00.CPY:18] [app/bms/COSGN00.bms:24]. Per field the generated suffixes are: input `L` `COMP PIC S9(4)` (length halfword), `F`/`A` (attribute flag/byte), `I` (data); output `C`/`P`/`H`/`V` (attribute bytes) and `O` (data) ◐ (BMS-generated convention). Data lengths per field: `TRNNAME` X(4), `TITLE01` X(40), `CURDATE` X(8), `PGMNAME` X(8), `TITLE02` X(40), `CURTIME` X(9), `APPLID` X(8), `SYSID` X(8), `USERID` X(8), `PASSWD` X(8), `ERRMSG` X(78) ● [app/cpy-bms/COSGN00.CPY:17-152]. `COSGN00C` uses: `USERIDI`/`PASSWDI`/`USERIDL`/`PASSWDL` (receive/cursor), `ERRMSGO` (message), `TRNNAMEO`/`PGMNAMEO`/`TITLE01O`/`TITLE02O`/`CURDATEO`/`CURTIMEO`/`APPLIDO`/`SYSIDO` (header) ● [app/cbl/COSGN00C.cbl:82] [app/cbl/COSGN00C.cbl:121-126] [app/cbl/COSGN00C.cbl:181-204].

### 3.1 BMS field definitions on the map (verbatim attributes)

| Field | POS | LENGTH | ATTRB | COLOR | Anchor |
|---|---|---|---|---|---|
| `TRNNAME` | (1,8) | 4 | `ASKIP,FSET,NORM` | BLUE | ● [app/bms/COSGN00.bms:34-37] |
| `TITLE01` | (1,21) | 40 | `ASKIP,FSET,NORM` | YELLOW | ● [app/bms/COSGN00.bms:38-41] |
| `CURDATE` | (1,71) | 8 | `ASKIP,FSET,NORM` | BLUE, `INITIAL='mm/dd/yy'` | ● [app/bms/COSGN00.bms:47-51] |
| `PGMNAME` | (2,8) | 8 | `FSET,NORM,PROT` | BLUE | ● [app/bms/COSGN00.bms:57-60] |
| `TITLE02` | (2,21) | 40 | `ASKIP,FSET,NORM` | YELLOW | ● [app/bms/COSGN00.bms:61-64] |
| `CURTIME` | (2,71) | 9 | `FSET,NORM,PROT` | BLUE, `INITIAL='Ahh:mm:ss'` | ● [app/bms/COSGN00.bms:70-74] |
| `APPLID` | (3,8) | 8 | `FSET,NORM,PROT` | BLUE | ● [app/bms/COSGN00.bms:80-83] |
| `SYSID` | (3,71) | 8 | `FSET,NORM,PROT` | BLUE | ● [app/bms/COSGN00.bms:89-93] |
| `USERID` | (19,43) | 8 | `FSET,IC,NORM,UNPROT` | GREEN | ● [app/bms/COSGN00.bms:156-160] |
| `PASSWD` | (20,43) | 8 | `DRK,FSET,UNPROT` | GREEN, `INITIAL='________'` | ● [app/bms/COSGN00.bms:175-180] |
| `ERRMSG` | (23,1) | 78 | `ASKIP,BRT,FSET` | RED | ● [app/bms/COSGN00.bms:197-200] |

Unnamed literal fields (labels, banner art, prompts, `(8 Char)` hints, the dark 1-char attribute field at (20,61), `LENGTH=0` continuations) are as defined at ● [app/bms/COSGN00.bms:29-35] [app/bms/COSGN00.bms:94-205].

## 4. `WS-VARIABLES` — working storage (declared: `COSGN00C`)

| Field | PIC / VALUE | Notes | Anchor |
|---|---|---|---|
| `WS-PGMNAME` | `X(08) VALUE 'COSGN00C'` | sent to `PGMNAMEO`, `CDEMO-FROM-PROGRAM` | ● [app/cbl/COSGN00C.cbl:36] |
| `WS-TRANID` | `X(04) VALUE 'CC00'` | `RETURN TRANSID`, `CDEMO-FROM-TRANID`, `TRNNAMEO` | ● [app/cbl/COSGN00C.cbl:37] |
| `WS-MESSAGE` | `X(80) VALUE SPACES` | current `ERRMSG` payload | ● [app/cbl/COSGN00C.cbl:38] |
| `WS-USRSEC-FILE` | `X(08) VALUE 'USRSEC  '` | CICS file name literal (space-padded) | ● [app/cbl/COSGN00C.cbl:39] |
| `WS-ERR-FLG` | `X(01) VALUE 'N'` | 88 `ERR-FLG-ON VALUE 'Y'`, `ERR-FLG-OFF VALUE 'N'` | ● [app/cbl/COSGN00C.cbl:40-42] |
| `WS-RESP-CD` | `S9(09) COMP VALUE ZEROS` | CICS RESP; `0` ok, `13` not-found handled | ● [app/cbl/COSGN00C.cbl:43] [app/cbl/COSGN00C.cbl:222] [app/cbl/COSGN00C.cbl:247] |
| `WS-REAS-CD` | `S9(09) COMP VALUE ZEROS` | CICS RESP2 (captured, never tested) | ● [app/cbl/COSGN00C.cbl:44] |
| `WS-USER-ID` | `X(08)` | upper-cased entered id; VSAM `RIDFLD` | ● [app/cbl/COSGN00C.cbl:45] [app/cbl/COSGN00C.cbl:132-134] [app/cbl/COSGN00C.cbl:215] |
| `WS-USER-PWD` | `X(08)` | upper-cased entered password | ● [app/cbl/COSGN00C.cbl:46] [app/cbl/COSGN00C.cbl:135-136] |

## 5. `WS-DATE-TIME` — current date/time staging (owned: `CSDAT01Y`)

● `01 WS-DATE-TIME` [app/cpy/CSDAT01Y.cpy:17]. Subgroups:

- `WS-CURDATE-DATA` (filled by `MOVE FUNCTION CURRENT-DATE` ● [app/cbl/COSGN00C.cbl:179]): `WS-CURDATE` = `WS-CURDATE-YEAR 9(04)` + `WS-CURDATE-MONTH 9(02)` + `WS-CURDATE-DAY 9(02)`, redefined whole as `WS-CURDATE-N PIC 9(08)` ● [app/cpy/CSDAT01Y.cpy:18-23]; `WS-CURTIME` = `WS-CURTIME-HOURS 9(02)` + `WS-CURTIME-MINUTE 9(02)` + `WS-CURTIME-SECOND 9(02)` + `WS-CURTIME-MILSEC 9(02)`, redefined as `WS-CURTIME-N PIC 9(08)` ● [app/cpy/CSDAT01Y.cpy:24-29].
- `WS-CURDATE-MM-DD-YY` = `WS-CURDATE-MM 9(02)` + `FILLER X(01) VALUE '/'` + `WS-CURDATE-DD 9(02)` + `FILLER X(01) VALUE '/'` + `WS-CURDATE-YY 9(02)` ● [app/cpy/CSDAT01Y.cpy:30-35]; the program fills it with `WS-CURDATE-MONTH`, `WS-CURDATE-DAY`, `WS-CURDATE-YEAR(3:2)` ● [app/cbl/COSGN00C.cbl:186-188] and sends it to `CURDATEO` ● [app/cbl/COSGN00C.cbl:190].
- `WS-CURTIME-HH-MM-SS` = `WS-CURTIME-HH 9(02)` + `':'` + `WS-CURTIME-MM 9(02)` + `':'` + `WS-CURTIME-SS 9(02)` ● [app/cpy/CSDAT01Y.cpy:36-41]; sent to `CURTIMEO` ● [app/cbl/COSGN00C.cbl:192-196].
- `WS-TIMESTAMP` = `WS-TIMESTAMP-DT-YYYY 9(04)` + `'-'` + `-DT-MM 9(02)` + `'-'` + `-DT-DD 9(02)` + `' '` + `-TM-HH 9(02)` + `':'` + `-TM-MM 9(02)` + `':'` + `-TM-SS 9(02)` + `'.'` + `-TM-MS6 9(06)` — declared but unused by `COSGN00C` ● [app/cpy/CSDAT01Y.cpy:42-55].

## 6. `CCDA-SCREEN-TITLE` — screen titles (owned: `COTTL01Y`)

● `01 CCDA-SCREEN-TITLE` [app/cpy/COTTL01Y.cpy:17]:

| Field | PIC | VALUE (verbatim) | Used by COSGN00C | Anchor |
|---|---|---|---|---|
| `CCDA-TITLE01` | `X(40)` | `'      AWS Mainframe Modernization       '` | yes → `TITLE01O` ● [app/cbl/COSGN00C.cbl:181] | ● [app/cpy/COTTL01Y.cpy:18-19] |
| `CCDA-TITLE02` | `X(40)` | `'              CardDemo                  '` (an alternative `'  Credit Card Demo Application (CCDA)   '` is commented out) | yes → `TITLE02O` ● [app/cbl/COSGN00C.cbl:182] | ● [app/cpy/COTTL01Y.cpy:20-22] |
| `CCDA-THANK-YOU` | `X(40)` | `'Thank you for using CCDA application... '` | no — dead in this unit (▲ D8, analysis.md) | ● [app/cpy/COTTL01Y.cpy:23-24] |

## 7. `CCDA-COMMON-MESSAGES` — common messages (owned: `CSMSG01Y`)

● `01 CCDA-COMMON-MESSAGES` [app/cpy/CSMSG01Y.cpy:17]:

| Field | PIC | VALUE (verbatim) | Used by COSGN00C | Anchor |
|---|---|---|---|---|
| `CCDA-MSG-THANK-YOU` | `X(50)` | `'Thank you for using CardDemo application...      '` | PF3 → `WS-MESSAGE` ● [app/cbl/COSGN00C.cbl:89] | ● [app/cpy/CSMSG01Y.cpy:18-19] |
| `CCDA-MSG-INVALID-KEY` | `X(50)` | `'Invalid key pressed. Please see below...         '` | other keys ● [app/cbl/COSGN00C.cbl:93] | ● [app/cpy/CSMSG01Y.cpy:20-21] |

## 8. `DFHCOMMAREA` / `LK-COMMAREA` — linkage declaration (declared: `COSGN00C`)

● `01 DFHCOMMAREA. 05 LK-COMMAREA PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN` [app/cbl/COSGN00C.cbl:64-67]. Never referenced by any statement in the program — only `EIBCALEN` is tested ● [app/cbl/COSGN00C.cbl:80-96] (▲ D1, analysis.md).

## 9. Seed user records (owned: `DUSRSECJ` in-stream data)

Ten 80-byte records [app/jcl/DUSRSECJ.jcl:35-44], each mapping onto `SEC-USER-DATA` (§1) position-for-position ◐ (derived from the PIC sums; `PASSWORDA` = `SEC-USR-PWD 'PASSWORD'` bytes 49–56 + `SEC-USR-TYPE 'A'` byte 57):

| Seed id | `SEC-USR-FNAME` | `SEC-USR-LNAME` | `SEC-USR-PWD` | `SEC-USR-TYPE` | Anchor |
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

All ten share the same password `PASSWORD`; the forty-ninth through fifty-seventh bytes are the literal string `PASSWORDx` where the final `x` is the type byte ◐ (▲ S1, analysis.md).

Out-of-packet includes referenced: `DFHAID` (attention-key constants `DFHENTER`, `DFHPF3` used at ● [app/cbl/COSGN00C.cbl:86-88]) and `DFHBMSCA` ● [app/cbl/COSGN00C.cbl:57-58] — CICS system copybooks, not owned by this unit; `DFHATTR` commented out ● [app/cbl/COSGN00C.cbl:59].
