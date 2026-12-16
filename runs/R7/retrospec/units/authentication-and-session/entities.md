# Entities — authentication-and-session

## COBOL records (level-01)

- `WS-VARIABLES` — COSGN00C local work area (`WS-PGMNAME`, `WS-TRANID`,
  `WS-MESSAGE`, `WS-USRSEC-FILE`, `WS-ERR-FLG` with 88-levels
  `ERR-FLG-ON`/`ERR-FLG-OFF`, `WS-RESP-CD`, `WS-REAS-CD`, `WS-USER-ID`,
  `WS-USER-PWD`). [app/cbl/COSGN00C.cbl:35-46]
- `DFHCOMMAREA` — CICS linkage-section commarea, variable-length
  (`LK-COMMAREA OCCURS 1 TO 32767 DEPENDING ON EIBCALEN`). 
  [app/cbl/COSGN00C.cbl:65-67]
- `CARDDEMO-COMMAREA` — the CardDemo inter-program commarea, the session
  identity contract (`CDEMO-GENERAL-INFO` with identity/session fields,
  `CDEMO-CUSTOMER-INFO`, `CDEMO-ACCOUNT-INFO`, `CDEMO-CARD-INFO`,
  `CDEMO-MORE-INFO`); carries the authenticated identity downstream via
  XCTL/RETURN COMMAREA. [app/cpy/COCOM01Y.cpy:19-44]
- `SEC-USER-DATA` — the user-security record read from the USRSEC VSAM
  file; fields `SEC-USR-ID` (key, X(08)), `SEC-USR-FNAME` (X(20)),
  `SEC-USR-LNAME` (X(20)), `SEC-USR-PWD` (X(08), clear text),
  `SEC-USR-TYPE` (X(01), `'A'`/`'U'`), `SEC-USR-FILLER` (X(23)); total
  80 bytes. [app/cpy/CSUSR01Y.cpy:17-23]
- `CCDA-SCREEN-TITLE` — title text constants (`CCDA-TITLE01`,
  `CCDA-TITLE02`, `CCDA-THANK-YOU`), each `X(40)`.
  [app/cpy/COTTL01Y.cpy:17-24]
- `CCDA-COMMON-MESSAGES` — message constants (`CCDA-MSG-THANK-YOU`
  `X(50)`, `CCDA-MSG-INVALID-KEY` `X(50)`). [app/cpy/CSMSG01Y.cpy:17-21]
- `WS-DATE-TIME` — date/time staging area (`WS-CURDATE-DATA` with
  `WS-CURDATE`/`WS-CURTIME` and REDEFINES, `WS-CURDATE-MM-DD-YY`,
  `WS-CURTIME-HH-MM-SS`, `WS-TIMESTAMP`). [app/cpy/CSDAT01Y.cpy:17-55]

## BMS map field areas

- `COSGN0AI` — sign-on map input area (I-suffix fields); level-01 with
  12-byte TIOAPFX FILLER; contains length/flag/data triads for TRNNAME,
  TITLE01, CURDATE, PGMNAME, TITLE02, CURTIME, APPLID, SYSID, USERID,
  PASSWD, ERRMSG. [app/cpy-bms/COSGN00.CPY:17-84]
- `COSGN0AO` — sign-on map output area (O-suffix fields); REDEFINES
  `COSGN0AI`; contains attribute bytes (C/P/H/V) and data (O-suffix) for
  the same 11 fields. [app/cpy-bms/COSGN00.CPY:85-152]

## BMS fields (map `COSGN0A`, mapset `COSGN00`)

- `USERID` — user-id input field, `ATTRB=(FSET,IC,NORM,UNPROT)`, `X(8)`,
  `POS=(19,43)`; IC = initial cursor position. [app/bms/COSGN00.bms:156-160]
- `PASSWD` — password input field, `ATTRB=(DRK,FSET,UNPROT)`, `X(8)`,
  `POS=(20,43)`, `INITIAL='________'`; DRK = dark/hidden (non-display).
  [app/bms/COSGN00.bms:175-180]
- `TRNNAME` — transaction name display, `ASKIP,FSET,NORM`, `X(4)`,
  `POS=(1,8)`. [app/bms/COSGN00.bms:34-37]
- `TITLE01` — title line 1 display, `ASKIP,FSET,NORM`, `X(40)`,
  `POS=(1,21)`, `COLOR=YELLOW`. [app/bms/COSGN00.bms:38-41]
- `CURDATE` — current date display, `ASKIP,FSET,NORM`, `X(8)`,
  `POS=(1,71)`, `INITIAL='mm/dd/yy'`. [app/bms/COSGN00.bms:47-51]
- `PGMNAME` — program name display, `FSET,NORM,PROT`, `X(8)`,
  `POS=(2,8)`. [app/bms/COSGN00.bms:57-60]
- `TITLE02` — title line 2 display, `ASKIP,FSET,NORM`, `X(40)`,
  `POS=(2,21)`, `COLOR=YELLOW`. [app/bms/COSGN00.bms:61-64]
- `CURTIME` — current time display, `FSET,NORM,PROT`, `X(9)`,
  `POS=(2,71)`, `INITIAL='Ahh:mm:ss'`. [app/bms/COSGN00.bms:70-74]
- `APPLID` — CICS APPLID display, `FSET,NORM,PROT`, `X(8)`,
  `POS=(3,8)`. [app/bms/COSGN00.bms:80-83]
- `SYSID` — CICS SYSID display, `FSET,NORM,PROT`, `X(8)`, `POS=(3,71)`,
  `INITIAL='        '`. [app/bms/COSGN00.bms:89-93]
- `ERRMSG` — error message display, `ASKIP,BRT,FSET`, `X(78)`,
  `POS=(23,1)`, `COLOR=RED`. [app/bms/COSGN00.bms:197-200]

## Commarea identity & session fields

Fields of `CDEMO-GENERAL-INFO` within `CARDDEMO-COMMAREA`:

- `CDEMO-FROM-TRANID` — originating transaction id, `X(04)`; set to `'CC00'`
  by COSGN00C. [app/cpy/COCOM01Y.cpy:21] [app/cbl/COSGN00C.cbl:224]
- `CDEMO-FROM-PROGRAM` — originating program name, `X(08)`; set to
  `'COSGN00C'`. [app/cpy/COCOM01Y.cpy:22] [app/cbl/COSGN00C.cbl:225]
- `CDEMO-TO-TRANID` — target transaction id, `X(04)`; not set by COSGN00C.
  [app/cpy/COCOM01Y.cpy:23]
- `CDEMO-TO-PROGRAM` — target program name, `X(08)`; not set by COSGN00C.
  [app/cpy/COCOM01Y.cpy:24]
- `CDEMO-USER-ID` — authenticated user-id, `X(08)`; set from upper-cased
  input. [app/cpy/COCOM01Y.cpy:25] [app/cbl/COSGN00C.cbl:134, 226]
- `CDEMO-USER-TYPE` — role field, `X(01)`; set from `SEC-USR-TYPE`.
  [app/cpy/COCOM01Y.cpy:26] [app/cbl/COSGN00C.cbl:227]
- `CDEMO-USRTYP-ADMIN` (88) — `CDEMO-USER-TYPE = 'A'`; drives XCTL to
  COADM01C. [app/cpy/COCOM01Y.cpy:27] [app/cbl/COSGN00C.cbl:230]
- `CDEMO-USRTYP-USER` (88) — `CDEMO-USER-TYPE = 'U'`.
  [app/cpy/COCOM01Y.cpy:28]
- `CDEMO-PGM-CONTEXT` — enter/re-enter discriminator, `9(01)`; set to `0`
  (enter) by COSGN00C. [app/cpy/COCOM01Y.cpy:29] [app/cbl/COSGN00C.cbl:228]
- `CDEMO-PGM-ENTER` (88) — `CDEMO-PGM-CONTEXT = 0`.
  [app/cpy/COCOM01Y.cpy:30]
- `CDEMO-PGM-REENTER` (88) — `CDEMO-PGM-CONTEXT = 1`.
  [app/cpy/COCOM01Y.cpy:31]

## Files

- `AWS.M2.CARDDEMO.USRSEC.PS` — sequential flat-file seed for the
  user-security rows (`LRECL=80`, `RECFM=FB`, `DSORG=PS`); created by
  IEBGENER from in-stream data, then REPRO'd into the VSAM KSDS.
  [app/jcl/DUSRSECJ.jcl:46-49]
- `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` — KSDS cluster holding the
  user-security rows (`KEYS(8,0)`, `RECORDSIZE(80,80)`, `INDEXED`);
  data component `.DAT`, index component `.IDX`; read by COSGN00C via
  CICS READ. [app/jcl/DUSRSECJ.jcl:64-73] [app/cbl/COSGN00C.cbl:211-219]
- CICS file name `USRSEC` — the logical name passed to `CICS READ`
  (`WS-USRSEC-FILE = 'USRSEC  '`); bound to the KSDS by a CICS CSD entry
  not present in this unit's files (○). [app/cbl/COSGN00C.cbl:39, 212]

## Routines / programs referenced (targets outside packet)

- `COADM01C` — admin menu program; XCTL target when
  `CDEMO-USRTYP-ADMIN` (SEC-USR-TYPE = `'A'`). [app/cbl/COSGN00C.cbl:232]
- `COMEN01C` — user menu program; XCTL target when not admin.
  [app/cbl/COSGN00C.cbl:237]
- `FUNCTION UPPER-CASE` — COBOL intrinsic; applied to USERID and PASSWD
  input before credential check. [app/cbl/COSGN00C.cbl:132-136]
- `FUNCTION CURRENT-DATE` — COBOL intrinsic; used to populate
  `WS-CURDATE-DATA` for header date/time display.
  [app/cbl/COSGN00C.cbl:179]
- `DFHAID` — IBM-provided CICS AID-key constant copybook (`DFHENTER`,
  `DFHPF3`); `COPY DFHAID`. [app/cbl/COSGN00C.cbl:57]
- `DFHBMSCA` — IBM-provided BMS attribute constant copybook;
  `COPY DFHBMSCA`. [app/cbl/COSGN00C.cbl:58]

## Programs

- `COSGN00C` — sign-on CICS COBOL program; transaction `CC00`; presents
  sign-on screen, validates credentials against USRSEC VSAM, populates
  `CARDDEMO-COMMAREA` with authenticated identity, XCTL's to admin menu
  (`COADM01C`) or user menu (`COMEN01C`). [app/cbl/COSGN00C.cbl:22-23, 36-37]

## Transactions

- `CC00` — CICS transaction id for the sign-on screen; defined in
  `WS-TRANID = 'CC00'` and used in `CICS RETURN TRANSID(WS-TRANID)`.
  [app/cbl/COSGN00C.cbl:37, 99]

## Mapsets / maps

- `COSGN00` — BMS mapset containing the sign-on screen; `LANG=COBOL`,
  `MODE=INOUT`, `CTRL=(ALARM,FREEKB)`. [app/bms/COSGN00.bms:19-25]
- `COSGN0A` — the single map in mapset `COSGN00`; `SIZE=(24,80)`.
  [app/bms/COSGN00.bms:26-28]
