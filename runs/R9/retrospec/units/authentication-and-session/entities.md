# authentication-and-session — entities

Verbatim names introduced or owned by this unit's files (name + role + defining anchor). Cross-unit names used but owned elsewhere are marked; no name was renamed to resolve anything.

## Programs and transactions

- `COSGN00C` — CICS COBOL sign-on screen program (`PROGRAM-ID. COSGN00C`) ● [app/cbl/COSGN00C.cbl:23]
- `CC00` — transaction id literal driving the pseudo-conversation (`WS-TRANID PIC X(04) VALUE 'CC00'`) ● [app/cbl/COSGN00C.cbl:37] [app/cbl/COSGN00C.cbl:99]
- `COADM01C` — admin menu program, `XCTL` target on `CDEMO-USRTYP-ADMIN` — program owned by another unit, referenced here only as an `XCTL` literal ● [app/cbl/COSGN00C.cbl:231-234]
- `COMEN01C` — user menu program, `XCTL` target otherwise — program owned by another unit, referenced here only as an `XCTL` literal ● [app/cbl/COSGN00C.cbl:236-239]

## Mapset, map and map structures

- `COSGN00` — BMS mapset (`DFHMSD`) [app/bms/COSGN00.bms:19]; the same token names the compiled map copybook (`COPY COSGN00` in the program) ● [app/cbl/COSGN00C.cbl:50] and the `MAPSET('COSGN00')` operand of `SEND`/`RECEIVE` ● [app/cbl/COSGN00C.cbl:112-113] [app/cbl/COSGN00C.cbl:153-154]
- `COSGN0A` — BMS map (`DFHMDI`, 24×80) ● [app/bms/COSGN00.bms:26-28]
- `COSGN0AI` — generated map input structure ● [app/cpy-bms/COSGN00.CPY:17]
- `COSGN0AO` — generated map output structure, `REDEFINES COSGN0AI` ● [app/cpy-bms/COSGN00.CPY:85]
- Map fields (BMS): `USERID` ● [app/bms/COSGN00.bms:156-160], `PASSWD` ● [app/bms/COSGN00.bms:175-180], `ERRMSG` ● [app/bms/COSGN00.bms:197-200], `TRNNAME` ● [app/bms/COSGN00.bms:34-37], `PGMNAME` ● [app/bms/COSGN00.bms:57-60], `TITLE01` ● [app/bms/COSGN00.bms:38-41], `TITLE02` ● [app/bms/COSGN00.bms:61-64], `CURDATE` ● [app/bms/COSGN00.bms:47-51], `CURTIME` ● [app/bms/COSGN00.bms:70-74], `APPLID` ● [app/bms/COSGN00.bms:80-83], `SYSID` ● [app/bms/COSGN00.bms:89-93]

## Copybooks owned by this unit

- `COCOM01Y` — commarea copybook (`CARDDEMO-COMMAREA`), the shared CICS session context ● [app/cbl/COSGN00C.cbl:48] [app/cpy/COCOM01Y.cpy:19]
- `COTTL01Y` — screen-title copybook (`CCDA-SCREEN-TITLE`) ● [app/cbl/COSGN00C.cbl:52] [app/cpy/COTTL01Y.cpy:17]
- `CSDAT01Y` — current date/time copybook (`WS-DATE-TIME`) ● [app/cbl/COSGN00C.cbl:53] [app/cpy/CSDAT01Y.cpy:17]
- `CSMSG01Y` — common-messages copybook (`CCDA-COMMON-MESSAGES`) ● [app/cbl/COSGN00C.cbl:54] [app/cpy/CSMSG01Y.cpy:17]
- `CSUSR01Y` — user/security record copybook (`SEC-USER-DATA`) ● [app/cbl/COSGN00C.cbl:55] [app/cpy/CSUSR01Y.cpy:17]
- `COSGN00` (as a copybook file) — compiled BMS map structures `COSGN0AI`/`COSGN0AO` ● [app/cpy-bms/COSGN00.CPY:17] [app/cpy-bms/COSGN00.CPY:85]

## Records and structures declared/owned

- `SEC-USER-DATA` — 80-byte user/security record; key `SEC-USR-ID`; fields `SEC-USR-ID`, `SEC-USR-FNAME`, `SEC-USR-LNAME`, `SEC-USR-PWD`, `SEC-USR-TYPE`, `SEC-USR-FILLER` ● [app/cpy/CSUSR01Y.cpy:17-23]
- `CARDDEMO-COMMAREA` — 160-byte ◐ session commarea; groups `CDEMO-GENERAL-INFO` ● [app/cpy/COCOM01Y.cpy:20], `CDEMO-CUSTOMER-INFO` ● [app/cpy/COCOM01Y.cpy:32], `CDEMO-ACCOUNT-INFO` ● [app/cpy/COCOM01Y.cpy:37], `CDEMO-CARD-INFO` ● [app/cpy/COCOM01Y.cpy:40], `CDEMO-MORE-INFO` ● [app/cpy/COCOM01Y.cpy:42]; 88s `CDEMO-USRTYP-ADMIN`/`CDEMO-USRTYP-USER` ● [app/cpy/COCOM01Y.cpy:27-28], `CDEMO-PGM-ENTER`/`CDEMO-PGM-REENTER` ● [app/cpy/COCOM01Y.cpy:30-31]
- `WS-VARIABLES` — program working storage (`WS-PGMNAME`, `WS-TRANID`, `WS-MESSAGE`, `WS-USRSEC-FILE`, `WS-ERR-FLG` + 88s `ERR-FLG-ON`/`ERR-FLG-OFF`, `WS-RESP-CD`, `WS-REAS-CD`, `WS-USER-ID`, `WS-USER-PWD`) ● [app/cbl/COSGN00C.cbl:35-46]
- `WS-DATE-TIME` — date/time staging (`WS-CURDATE-DATA`, `WS-CURDATE-MM-DD-YY`, `WS-CURTIME-HH-MM-SS`, `WS-TIMESTAMP`) ● [app/cpy/CSDAT01Y.cpy:17-55]
- `CCDA-SCREEN-TITLE` — `CCDA-TITLE01`, `CCDA-TITLE02`, `CCDA-THANK-YOU` (dead in this unit) ● [app/cpy/COTTL01Y.cpy:17-24]
- `CCDA-COMMON-MESSAGES` — `CCDA-MSG-THANK-YOU`, `CCDA-MSG-INVALID-KEY` ● [app/cpy/CSMSG01Y.cpy:17-21]
- `DFHCOMMAREA` / `LK-COMMAREA` — linkage commarea declaration, never referenced (▲ D1) ● [app/cbl/COSGN00C.cbl:64-67]

## CICS file (resource names as literals)

- `USRSEC  ` (literal in `WS-USRSEC-FILE PIC X(08)`, i.e. name `USRSEC` space-padded to 8) — the CICS file `COSGN00C` reads; FCT binding to the physical cluster outside packet (Q1) ● [app/cbl/COSGN00C.cbl:39] [app/cbl/COSGN00C.cbl:211-219]
- `DFHAID`, `DFHBMSCA` — CICS system copybooks included (`DFHENTER`, `DFHPF3` constants); not owned by this unit ● [app/cbl/COSGN00C.cbl:57-58]; `DFHATTR` present only as a commented-out `COPY` ● [app/cbl/COSGN00C.cbl:59]

## Jobs and datasets (JCL)

- `DUSRSECJ` — JCL job `JOB 'DEF USRSEC FILE'` provisioning the user-security file ● [app/jcl/DUSRSECJ.jcl:1-2]
- `AWS.M2.CARDDEMO.USRSEC.PS` — sequential seed file (`LRECL=80, RECFM=FB, DSORG=PS`), written by `STEP01` from in-stream data and REPRO'd into the KSDS ● [app/jcl/DUSRSECJ.jcl:46-49] [app/jcl/DUSRSECJ.jcl:82-87]
- `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` — user-security KSDS (`KEYS(8,0)`, `RECORDSIZE(80,80)`, `REUSE`, `INDEXED`), with data component `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.DAT` and index component `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.IDX` ● [app/jcl/DUSRSECJ.jcl:62-73]
- `IEFBR14`, `IEBGENER`, `IDCAMS` — system utilities executed by the job ● [app/jcl/DUSRSECJ.jcl:23] [app/jcl/DUSRSECJ.jcl:32] [app/jcl/DUSRSECJ.jcl:58] [app/jcl/DUSRSECJ.jcl:80]

## Seed identities (provisioned user records)

- `ADMIN001`, `ADMIN002`, `ADMIN003`, `ADMIN004`, `ADMIN005` — admin users (`SEC-USR-TYPE 'A'`) ● [app/jcl/DUSRSECJ.jcl:35-39]
- `USER0001`, `USER0002`, `USER0003`, `USER0004`, `USER0005` — regular users (`SEC-USR-TYPE 'U'`) ● [app/jcl/DUSRSECJ.jcl:40-44]

## Reconciliation against `retrospec/ledger/canonical.md`

- No `## authentication-and-session` section exists in the canonical registry yet; every name above is new to it. Checked name-by-name against the `interest-calculation` and `transaction-posting` sections: no collisions (their namespaces are `CB*` programs, `CVTRA*`/`CVACT*` copybooks, `AWS.M2.CARDDEMO.{TRANSACT,DALYTRAN,TCATBALF,ACCTDATA,CARDXREF,SYSTRAN,DALYREJS,DISCGRP,LOADLIB}` datasets) ● [retrospec/ledger/canonical.md:9-135].
- `COADM01C` / `COMEN01C` are cross-unit references from this unit — `XCTL` targets whose programs live outside this packet; recorded for the orchestrator's merge under whichever unit excavates them (ownership not claimed here) ● [app/cbl/COSGN00C.cbl:231-239].
- The token `COSGN00` denotes both the BMS mapset and the compiled map copybook — the standard BMS mapset/copybook pairing, not a conflict; recorded, not renamed ● [app/bms/COSGN00.bms:19] [app/cbl/COSGN00C.cbl:50].
- The literal `WS-USRSEC-FILE VALUE 'USRSEC  '` carries two trailing spaces to fill `PIC X(08)`; the resource name is recorded verbatim as declared ● [app/cbl/COSGN00C.cbl:39].
- No name conflicts requiring a canonical conflict entry were found.
