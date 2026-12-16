# authentication-and-session — flows

Single-packet unit: full flows (trigger → steps → persisted effect) plus a Mermaid `flowchart` per critical path at algorithm level. Glyphs: `●` confirmed · `◐` inferred · `○` gap.

---

## Flow A — Sign-on (transaction `CC00`, program COSGN00C)

**Trigger.** ● Transaction `CC00` started at a terminal (`DEFINE TRANSACTION(CC00) PROGRAM(COSGN00C)`), or entered by `XCTL PROGRAM('COSGN00C')` without commarea from a menu's sign-off path [app/csd/CARDDEMO.CSD:378-379] [app/cbl/COMEN01C.cbl:196-203] [app/cbl/COADM01C.cbl:163-170].

**Leg 1 — first entry (`EIBCALEN = 0`).**
1. ● Clear message, `LOW-VALUES` into `COSGN0AO`, `-1` into `USERIDL` [app/cbl/COSGN00C.cbl:75-82].
2. ● Header populated: `CURRENT-DATE` → `mm/dd/yy` and `HH:MM:SS`, titles, `CC00`/`COSGN00C`, `ASSIGN APPLID/SYSID` [app/cbl/COSGN00C.cbl:177-204].
3. ● `SEND MAP('COSGN0A') MAPSET('COSGN00') ERASE CURSOR` [app/cbl/COSGN00C.cbl:151-157].
4. ● `RETURN TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA)` — commarea content undefined on this leg (no VALUE/INITIALIZE) [app/cbl/COSGN00C.cbl:98-102] [app/cpy/COCOM01Y.cpy:19-44].

**Leg 2 — attention key (`EIBCALEN > 0`).** Inbound commarea is not read [app/cbl/COSGN00C.cbl:65-67,72-257].
- ● PF3 → `SEND TEXT` `'Thank you for using CardDemo application...'` + `RETURN` without TRANSID → conversation ends [app/cbl/COSGN00C.cbl:88-90,164-172].
- ● Other key → `'Invalid key pressed. Please see below...'`, re-send map, `RETURN TRANSID CC00`; on this path `COSGN0AO` is neither cleared (`LOW-VALUES` only on first entry) nor received, and no `-1` cursor mark is set (analysis §1.3 step 3) [app/cbl/COSGN00C.cbl:80-83,91-94,151-157,98-102].
- ● ENTER →
  1. `RECEIVE MAP COSGN0A` (RESP not checked) [app/cbl/COSGN00C.cbl:110-115].
  2. `USERIDI = SPACES OR LOW-VALUES` → `'Please enter User ID ...'`; else `PASSWDI = SPACES OR LOW-VALUES` → `'Please enter Password ...'` (◐ likely unreachable because `PASSWD` is `FSET` with `INITIAL='________'`) [app/cbl/COSGN00C.cbl:117-130] [app/bms/COSGN00.bms:175-180].
  3. `WS-USER-ID = UPPER-CASE(USERIDI)` (also into `CDEMO-USER-ID`), `WS-USER-PWD = UPPER-CASE(PASSWDI)` [app/cbl/COSGN00C.cbl:132-136].
  4. If no error: `READ DATASET('USRSEC') RIDFLD(WS-USER-ID) KEYLENGTH(8) INTO(SEC-USER-DATA)` [app/cbl/COSGN00C.cbl:138-139,211-219].
  5. `RESP = 13` → `'User not found. Try again ...'`; `RESP` other than 0/13 → `'Unable to verify the User ...'`; both re-send the map and `RETURN TRANSID CC00` [app/cbl/COSGN00C.cbl:247-256,98-102].
  6. `RESP = 0` and `SEC-USR-PWD ≠ WS-USER-PWD` → `'Wrong Password. Try again ...'`, cursor on password, re-send, `RETURN TRANSID CC00` [app/cbl/COSGN00C.cbl:241-246,98-102].
  7. `RESP = 0` and `SEC-USR-PWD = WS-USER-PWD` → commarea filled: `CDEMO-FROM-TRANID='CC00'`, `CDEMO-FROM-PROGRAM='COSGN00C'`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE=SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT=0` [app/cbl/COSGN00C.cbl:223-228].
  8. `CDEMO-USER-TYPE = 'A'` → `XCTL PROGRAM('COADM01C') COMMAREA(CARDDEMO-COMMAREA)`; otherwise → `XCTL PROGRAM('COMEN01C') COMMAREA(CARDDEMO-COMMAREA)` [app/cbl/COSGN00C.cbl:230-240] [app/cpy/COCOM01Y.cpy:27].

**Persisted effect.** ● None on disk: the only I/O is a non-update `READ` of `USRSEC`; no write, no queue, no journal, no CICS sign-on [app/cbl/COSGN00C.cbl:72-257]. ● The in-memory effect is the populated `CDEMO-GENERAL-INFO` handed to the menu by XCTL [app/cbl/COSGN00C.cbl:224-240].

**Receiving side (other units, targeted spans).** ● `COMEN01C`/`COADM01C` copy `DFHCOMMAREA(1:EIBCALEN)` into `CARDDEMO-COMMAREA`, see `CDEMO-PGM-CONTEXT = 0` (`NOT CDEMO-PGM-REENTER`), set `CDEMO-PGM-REENTER`, and send their menu [app/cbl/COMEN01C.cbl:82-90] [app/cbl/COADM01C.cbl:86-94]. ● Entered with `EIBCALEN = 0` they bounce straight back (`MOVE 'COSGN00C' TO CDEMO-FROM-PROGRAM`, `PERFORM RETURN-TO-SIGNON-SCREEN`); the commarea's presence, not its content, is the proof of sign-on they require [app/cbl/COMEN01C.cbl:82-84] [app/cbl/COADM01C.cbl:86-88].

```mermaid
flowchart TD
    A([CC00 started / XCTL from menu without commarea]) --> B{EIBCALEN = 0 ?}
    B -- yes --> C[LOW-VALUES to COSGN0AO<br/>-1 to USERIDL<br/>POPULATE-HEADER-INFO: CURRENT-DATE -> mm/dd/yy, HH:MM:SS, APPLID, SYSID]
    C --> D[SEND MAP COSGN0A ERASE CURSOR]
    D --> R[RETURN TRANSID CC00 COMMAREA CARDDEMO-COMMAREA]
    B -- no --> E{EIBAID}
    E -- PF3 --> F[SEND TEXT CCDA-MSG-THANK-YOU<br/>RETURN no TRANSID: conversation ends]
    E -- other --> G[WS-MESSAGE = CCDA-MSG-INVALID-KEY<br/>COSGN0AO not cleared, no -1 cursor mark] --> D
    E -- ENTER --> H[RECEIVE MAP COSGN0A<br/>RESP not tested]
    H --> I{USERIDI = SPACES/LOW-VALUES ?}
    I -- yes --> I1[msg 'Please enter User ID ...'<br/>cursor USERIDL] --> D
    I -- no --> J{PASSWDI = SPACES/LOW-VALUES ?}
    J -- yes --> J1[msg 'Please enter Password ...'<br/>cursor PASSWDL] --> D
    J -- no --> K[WS-USER-ID = UPPER-CASE USERIDI -> also CDEMO-USER-ID<br/>WS-USER-PWD = UPPER-CASE PASSWDI]
    K --> L[READ DATASET 'USRSEC' RIDFLD WS-USER-ID KEYLENGTH 8<br/>INTO SEC-USER-DATA]
    L --> M{WS-RESP-CD}
    M -- 13 NOTFND --> M1[msg 'User not found. Try again ...'<br/>cursor USERIDL] --> D
    M -- other --> M2[msg 'Unable to verify the User ...'<br/>cursor USERIDL] --> D
    M -- 0 --> N{SEC-USR-PWD = WS-USER-PWD ?<br/>plaintext, 8 bytes, case-folded}
    N -- no --> N1[msg 'Wrong Password. Try again ...'<br/>cursor PASSWDL] --> D
    N -- yes --> O[CDEMO-FROM-TRANID = 'CC00'<br/>CDEMO-FROM-PROGRAM = 'COSGN00C'<br/>CDEMO-USER-ID = WS-USER-ID<br/>CDEMO-USER-TYPE = SEC-USR-TYPE<br/>CDEMO-PGM-CONTEXT = 0]
    O --> P{CDEMO-USER-TYPE = 'A' ?}
    P -- yes --> Q1[XCTL COADM01C COMMAREA]
    P -- no: 'U' or anything else --> Q2[XCTL COMEN01C COMMAREA]
```

Anchors for the chart: [app/cbl/COSGN00C.cbl:73-257] [app/cpy/COCOM01Y.cpy:26-31] [app/cpy/CSUSR01Y.cpy:21-22].

---

## Flow B — Sign-off / return to sign-on (observed from the menus, other units)

1. ● PF3 on the user or admin menu → `MOVE 'COSGN00C' TO CDEMO-TO-PROGRAM`, `PERFORM RETURN-TO-SIGNON-SCREEN` [app/cbl/COMEN01C.cbl:96-98] [app/cbl/COADM01C.cbl:100-102].
2. ● `RETURN-TO-SIGNON-SCREEN`: default `CDEMO-TO-PROGRAM` to `'COSGN00C'` if empty, then `EXEC CICS XCTL PROGRAM(CDEMO-TO-PROGRAM)` — **no COMMAREA** [app/cbl/COMEN01C.cbl:196-203] [app/cbl/COADM01C.cbl:163-170].
3. ● COSGN00C sees `EIBCALEN = 0` → Flow A leg 1 (blank sign-on screen) [app/cbl/COSGN00C.cbl:80-83].
4. ● Persisted effect: none; the identity lived only in the commarea, which is simply not passed on [app/cbl/COMEN01C.cbl:201-203].
5. ● Variant: `COUSR01C.RETURN-TO-PREV-SCREEN` XCTLs to `CDEMO-TO-PROGRAM` (default `'COSGN00C'`) **with** `COMMAREA(CARDDEMO-COMMAREA)` after setting `CDEMO-FROM-TRANID/PROGRAM` and `CDEMO-PGM-CONTEXT = 0` [app/cbl/COUSR01C.cbl:165-178]. ◐ Landing in COSGN00C this way takes leg 2 with a foreign `EIBAID` (see analysis §1.7). ○ Reachability is a question.

```mermaid
flowchart LR
    A([PF3 on COMEN01C / COADM01C menu]) --> B[CDEMO-TO-PROGRAM = 'COSGN00C']
    B --> C[XCTL PROGRAM CDEMO-TO-PROGRAM<br/>no COMMAREA]
    C --> D[COSGN00C: EIBCALEN = 0]
    D --> E[blank sign-on screen<br/>RETURN TRANSID CC00]
    F([COUSR01C RETURN-TO-PREV-SCREEN]) --> G[XCTL CDEMO-TO-PROGRAM<br/>WITH COMMAREA]
    G -. if target is COSGN00C .-> H[COSGN00C: EIBCALEN > 0<br/>evaluates EIBAID of previous screen]
```

---

## Flow C — Build/load of the user security file (job DUSRSECJ)

**Trigger.** ● Manual submission; no scheduler entry or calling JCL under `app/` references `DUSRSECJ` (grep) [app/jcl/DUSRSECJ.jcl:1].

1. ● `PREDEL` `IEFBR14`: delete `AWS.M2.CARDDEMO.USRSEC.PS` (`DISP=(MOD,DELETE,DELETE)`) [app/jcl/DUSRSECJ.jcl:23-26].
2. ● `STEP01` `IEBGENER`: in-stream records (ids `ADMIN001`-`ADMIN005` type `A`, `USER0001`-`USER0005` type `U`, password `PASSWORD`) → `AWS.M2.CARDDEMO.USRSEC.PS` `LRECL=80 RECFM=FB` [app/jcl/DUSRSECJ.jcl:32-52].
3. ● `STEP02` `IDCAMS`: `DELETE` + `DEFINE CLUSTER AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS KEYS(8,0) RECORDSIZE(80,80) REUSE INDEXED` with `.DAT`/`.IDX` components [app/jcl/DUSRSECJ.jcl:58-73].
4. ● `STEP03` `IDCAMS REPRO` PS → KSDS [app/jcl/DUSRSECJ.jcl:80-87].

**Persisted effect.** ● A fresh `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` containing exactly the in-stream seed users, and a catalogued clear-text copy `AWS.M2.CARDDEMO.USRSEC.PS` [app/jcl/DUSRSECJ.jcl:35-47,64-73,87] [app/catlg/LISTCAT.txt:3831,3846]. ● CICS reaches it as `FILE(USRSEC)` [app/csd/CARDDEMO.CSD:88-89]. ◐ Any user created online before the run is lost (cluster deleted and redefined). ○ Whether the job is a one-time seed or a reset procedure is a question.

```mermaid
flowchart LR
    A([submit DUSRSECJ]) --> B[IEFBR14: delete USRSEC.PS]
    B --> C[IEBGENER: in-stream seed users -> USRSEC.PS LRECL 80 FB]
    C --> D[IDCAMS: DELETE + DEFINE KSDS KEYS 8,0 RECORDSIZE 80,80 REUSE]
    D --> E[IDCAMS REPRO: USRSEC.PS -> USRSEC.VSAM.KSDS]
    E --> F([CICS FILE USRSEC read by COSGN00C])
```

---

## Cross-unit observations

- ● `USRSEC` is among the CICS files closed by `CLOSEFIL` and reopened by `OPENFIL` around the daily posting chain (ledger, unit transaction-posting) [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/OPENFIL.jcl:26-30]. ◐ Sign-on during that window fails with "Unable to verify the User ..." [app/cbl/COSGN00C.cbl:252-256].
- ● `CDEMO-USER-ID`/`CDEMO-USER-TYPE` written here are carried unchanged through every later XCTL; the downstream re-derivations are commented out [app/cbl/COMEN01C.cbl:181-182] [app/cbl/COUSR01C.cbl:172-173].
- ● Every online program that copies `COCOM01Y` (list in `data-dictionary.md` §2) sets `CDEMO-TO-PROGRAM = 'COSGN00C'` on some exit path (grep hits in `COUSR00C`, `COMEN01C`, `COBIL00C`, `COTRN00C`, `COUSR01C`, `COTRN02C`, `COTRN01C`, `COADM01C`, `CORPT00C`, `COUSR02C`, `COUSR03C`, and `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:669`), making COSGN00C the universal fall-back target [app/cbl/COMEN01C.cbl:97,199] [app/cbl/COADM01C.cbl:101,166].
