# authentication-and-session — entities

Verbatim entity/record/dataset names introduced or used by this packet (name + one-line role + defining anchor). `retrospec/ledger/canonical.md` already lists `USRSEC` (CICS file name, closed/opened by `CLOSEFIL`/`OPENFIL`) under unit transaction-posting as referenced-only; it is reused verbatim below and owned here. The orchestrator merges.

## Owned by this unit (defined in packet files)

- `SEC-USER-DATA` — user security record (80 bytes): `SEC-USR-ID X(08)` key, `SEC-USR-FNAME X(20)`, `SEC-USR-LNAME X(20)`, `SEC-USR-PWD X(08)` plaintext, `SEC-USR-TYPE X(01)`, `SEC-USR-FILLER X(23)`. ● [app/cpy/CSUSR01Y.cpy:17-23]
- `CARDDEMO-COMMAREA` — shared CICS communication area of every online program; groups `CDEMO-GENERAL-INFO`, `CDEMO-CUSTOMER-INFO`, `CDEMO-ACCOUNT-INFO`, `CDEMO-CARD-INFO`, `CDEMO-MORE-INFO`. ● [app/cpy/COCOM01Y.cpy:19-44]
- `CDEMO-GENERAL-INFO` — session part of the commarea: `CDEMO-FROM-TRANID X(04)`, `CDEMO-FROM-PROGRAM X(08)`, `CDEMO-TO-TRANID X(04)`, `CDEMO-TO-PROGRAM X(08)`, `CDEMO-USER-ID X(08)`, `CDEMO-USER-TYPE X(01)` (88 `CDEMO-USRTYP-ADMIN 'A'`, `CDEMO-USRTYP-USER 'U'`), `CDEMO-PGM-CONTEXT 9(01)` (88 `CDEMO-PGM-ENTER 0`, `CDEMO-PGM-REENTER 1`). ● [app/cpy/COCOM01Y.cpy:20-31]
- `CDEMO-CUSTOMER-INFO` — `CDEMO-CUST-ID 9(09)`, `CDEMO-CUST-FNAME X(25)`, `CDEMO-CUST-MNAME X(25)`, `CDEMO-CUST-LNAME X(25)`; defined here, not written by this unit. ● [app/cpy/COCOM01Y.cpy:32-36]
- `CDEMO-ACCOUNT-INFO` — `CDEMO-ACCT-ID 9(11)`, `CDEMO-ACCT-STATUS X(01)`; defined here, not written by this unit. ● [app/cpy/COCOM01Y.cpy:37-39]
- `CDEMO-CARD-INFO` — `CDEMO-CARD-NUM 9(16)`; defined here, not written by this unit. ● [app/cpy/COCOM01Y.cpy:40-41]
- `CDEMO-MORE-INFO` — `CDEMO-LAST-MAP X(7)`, `CDEMO-LAST-MAPSET X(7)`; defined here, not written by this unit. ● [app/cpy/COCOM01Y.cpy:42-44]
- `COSGN0AI` / `COSGN0AO` — symbolic map (input / output REDEFINES) of the sign-on screen; fields `TRNNAME`, `TITLE01`, `CURDATE`, `PGMNAME`, `TITLE02`, `CURTIME`, `APPLID`, `SYSID`, `USERID`, `PASSWD`, `ERRMSG` with `L/F/A/I` and `C/P/H/V/O` suffixes. ● [app/cpy-bms/COSGN00.CPY:17-152]
- `COSGN00` (mapset) / `COSGN0A` (map) — BMS sign-on screen, 24x80, `MODE=INOUT`, `EXTATT=YES`. ● [app/bms/COSGN00.bms:19-28] [app/csd/CARDDEMO.CSD:141]
- `CCDA-SCREEN-TITLE` — `CCDA-TITLE01 X(40)`, `CCDA-TITLE02 X(40)`, `CCDA-THANK-YOU X(40)` display constants. ● [app/cpy/COTTL01Y.cpy:17-24]
- `CCDA-COMMON-MESSAGES` — `CCDA-MSG-THANK-YOU X(50)`, `CCDA-MSG-INVALID-KEY X(50)`. ● [app/cpy/CSMSG01Y.cpy:17-21]
- `WS-DATE-TIME` — date/time work area: `WS-CURDATE-DATA` (`WS-CURDATE`, `WS-CURDATE-N`, `WS-CURTIME`, `WS-CURTIME-N`), `WS-CURDATE-MM-DD-YY`, `WS-CURTIME-HH-MM-SS`, `WS-TIMESTAMP`. ● [app/cpy/CSDAT01Y.cpy:17-55]
- `WS-VARIABLES` — COSGN00C working storage: `WS-PGMNAME 'COSGN00C'`, `WS-TRANID 'CC00'`, `WS-MESSAGE X(80)`, `WS-USRSEC-FILE 'USRSEC  '`, `WS-ERR-FLG` (88 `ERR-FLG-ON`/`ERR-FLG-OFF`), `WS-RESP-CD`, `WS-REAS-CD`, `WS-USER-ID X(08)`, `WS-USER-PWD X(08)`. ● [app/cbl/COSGN00C.cbl:35-46]
- `DFHCOMMAREA` / `LK-COMMAREA` — linkage view of the inbound commarea (`PIC X(01) OCCURS 1 TO 32767 TIMES DEPENDING ON EIBCALEN`), never referenced in procedure code. ● [app/cbl/COSGN00C.cbl:65-67]
- `COSGN00C` — CICS sign-on program (credential check, user-type routing). ● [app/cbl/COSGN00C.cbl:23] [app/csd/CARDDEMO.CSD:249-253]
- `CC00` — CICS transaction id of the sign-on program (`RESSEC(NO) CMDSEC(NO)`). ● [app/cbl/COSGN00C.cbl:37] [app/csd/CARDDEMO.CSD:378-385]
- `USRSEC` — CICS file name of the user security KSDS, read by COSGN00C. ● [app/cbl/COSGN00C.cbl:39,212] [app/csd/CARDDEMO.CSD:88-89]
- `DUSRSECJ` — job creating the seed PS, defining the user security KSDS and loading it by REPRO. ● [app/jcl/DUSRSECJ.jcl:1,23,32,58,80]

## Datasets named in the packet

- `AWS.M2.CARDDEMO.USRSEC.PS` — clear-text seed file of user records, `LRECL=80 RECFM=FB`, written by IEBGENER from in-stream data and left catalogued. ● [app/jcl/DUSRSECJ.jcl:25,46-49] [app/catlg/LISTCAT.txt:3831]
- `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` — user security cluster, `KEYS(8,0) RECORDSIZE(80,80) REUSE INDEXED TRACKS(45,15) FREESPACE(10,15) CISZ(8192)`; catalog: `SHROPTNS(1,3)`, `RACF (NO)`, encryption `NO`. ● [app/jcl/DUSRSECJ.jcl:62-71] [app/catlg/LISTCAT.txt:3846,3868-3869,3883-3885]
- `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.DAT`, `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.IDX` — its DATA and INDEX components. ● [app/jcl/DUSRSECJ.jcl:72-73]

## Referenced, owned by other units (targeted spans only)

- `COADM01C` — admin menu, XCTL target when `CDEMO-USRTYP-ADMIN`; copies `DFHCOMMAREA(1:EIBCALEN)` into `CARDDEMO-COMMAREA`; returns to `COSGN00C` without commarea on PF3. ● [app/cbl/COSGN00C.cbl:231-234] [app/cbl/COADM01C.cbl:86-102,163-170]
- `COMEN01C` — user menu, XCTL target for every other user type; same commarea handling and sign-off path; `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` commented out. ● [app/cbl/COSGN00C.cbl:236-239] [app/cbl/COMEN01C.cbl:82-105,181-182,196-203]
- `COUSR01C` — user-maintenance program whose `RETURN-TO-PREV-SCREEN` XCTLs to `CDEMO-TO-PROGRAM` (default `'COSGN00C'`) with commarea; `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` commented out. ● [app/cbl/COUSR01C.cbl:165-178]
- `CBADMCDJ` — DFHCSDUP job defining `PROGRAM(COSGN00C) ... TRANSID(CC00) DESCRIPTION(LOGIN)` among the CardDemo resources. ● [app/jcl/CBADMCDJ.jcl:1,22,98-99]
- `CARDDEMO` (CSD group) — group holding `FILE(USRSEC)`, `MAPSET(COSGN00)`, `PROGRAM(COSGN00C)`, `TRANSACTION(CC00)`. ● [app/csd/CARDDEMO.CSD:88,141,249,378]
- `ESDSRRDS` (job) / `AWS.M2.CARDDEMO.USRSEC.VSAM.ESDS` / `AWS.M2.CARDDEMO.USRSEC.VSAM.RRDS` / `AWS.M2.CARDDEMO.ESDSRRDS.PS` — alternative non-indexed copies of the user file loaded from a separate PS; no reader in this packet. ● [app/jcl/ESDSRRDS.jcl:1,63-72,81-82,97-106,115-116]
- `CLOSEFIL`, `OPENFIL` — jobs closing/opening CICS file `USRSEC` around the batch chain (already in the ledger under transaction-posting). ● [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/OPENFIL.jcl:26-30]
- `DFHAID`, `DFHBMSCA` — CICS-supplied copybooks (attention identifiers `DFHENTER`, `DFHPF3`; BMS attribute constants — no `DFHBMSCA` symbol is referenced by COSGN00C). ● [app/cbl/COSGN00C.cbl:57-58,86,88,72-257]
