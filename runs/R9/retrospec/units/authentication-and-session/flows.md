# authentication-and-session — flows

Single-packet unit: full end-to-end flows below (no fragment merge needed).

## Flow 1 — sign-on conversation (critical path, COSGN00C under transaction CC00)

- **Trigger:** ● terminal invokes transaction `CC00` — the binding `CC00` → program `COSGN00C` (PCT/RDO definition) is outside this packet ○ (Q1); first invocation arrives with `EIBCALEN = 0` [app/cbl/COSGN00C.cbl:80].
- **Steps (quasi-conversational loop):**
  1. ● First task: clear error flag and message [app/cbl/COSGN00C.cbl:75-78]; `MOVE LOW-VALUES TO COSGN0AO`; cursor `-1` on `USERIDL`; `SEND-SIGNON-SCREEN` — header (titles, `CC00`, `COSGN00C`, `mm/dd/yy` date, `hh:mm:ss` time, `APPLID`, `SYSID` via `CICS ASSIGN`) plus map art and the empty User ID / dark Password fields [app/cbl/COSGN00C.cbl:80-83] [app/cbl/COSGN00C.cbl:145-157] [app/cbl/COSGN00C.cbl:177-204].
  2. ● Park: `EXEC CICS RETURN TRANSID ('CC00') COMMAREA (CARDDEMO-COMMAREA) LENGTH(LENGTH OF CARDDEMO-COMMAREA)` — terminal waits on `CC00` with the commarea retained [app/cbl/COSGN00C.cbl:98-102].
  3. ● Next ENTER re-enters `COSGN00C` with `EIBCALEN ≠ 0`; `EIBAID` dispatch: `DFHENTER` → credential check (below); `DFHPF3` → Flow 2; anything else → `'Invalid key pressed. Please see below...'` and re-send, then park again [app/cbl/COSGN00C.cbl:85-95].
  4. ● Credential check (`PROCESS-ENTER-KEY`): `RECEIVE MAP COSGN0A` (RESP captured, never tested — ▲ D7, analysis.md) [app/cbl/COSGN00C.cbl:110-115]; blank User ID → `'Please enter User ID ...'`; blank Password → `'Please enter Password ...'` — both re-send and park [app/cbl/COSGN00C.cbl:117-130]; otherwise upper-case both halves into `WS-USER-ID`/`WS-USER-PWD` (and `CDEMO-USER-ID`) [app/cbl/COSGN00C.cbl:132-136] and `READ USRSEC` by the 8-byte id [app/cbl/COSGN00C.cbl:138-140] [app/cbl/COSGN00C.cbl:211-219].
  5. ● `EVALUATE WS-RESP-CD`: `0` → compare `SEC-USR-PWD = WS-USER-PWD` [app/cbl/COSGN00C.cbl:222-223]; `13` → `'User not found. Try again ...'`, re-send, park [app/cbl/COSGN00C.cbl:247-251]; other → `'Unable to verify the User ...'`, re-send, park [app/cbl/COSGN00C.cbl:252-256]; password mismatch → `'Wrong Password. Try again ...'`, cursor on Password, re-send, park [app/cbl/COSGN00C.cbl:241-246]. No retry limit exists (▲ analysis.md, Q4).
  6. ● Match: build the session commarea — `CDEMO-FROM-TRANID 'CC00'`, `CDEMO-FROM-PROGRAM 'COSGN00C'`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE` from the record, `CDEMO-PGM-CONTEXT 0` — then hand off within the same task: `CDEMO-USRTYP-ADMIN` → `XCTL COADM01C`, else `XCTL COMEN01C`, both with `COMMAREA (CARDDEMO-COMMAREA)` [app/cbl/COSGN00C.cbl:224-240].
- **Persisted effects:**
  - ● None on any file — the program only reads `USRSEC`; no `WRITE`/`REWRITE` exists (read end to end) [app/cbl/COSGN00C.cbl:209-257].
  - ● Session/commarea handoff: the 160-byte ◐ `CARDDEMO-COMMAREA` (authenticated user id, user type, origin transaction/program, `CDEMO-PGM-ENTER` context) becomes the shared CICS session context for the menu program that receives the `XCTL` [app/cbl/COSGN00C.cbl:224-239] [app/cpy/COCOM01Y.cpy:19-44]. The customer/account/card subgroups cross the boundary uninitialized by this program (◐ analysis.md, Q6).
  - ● Screen state: error line `ERRMSG` and header date/time are recomputed on every send [app/cbl/COSGN00C.cbl:145-157] [app/cbl/COSGN00C.cbl:177-204].
- **Exit:** ● successful sign-on leaves via `XCTL` (the menu program then owns the conversation); every failure re-parks on `CC00` [app/cbl/COSGN00C.cbl:98-102] [app/cbl/COSGN00C.cbl:230-240].

### Mermaid — sign-on algorithm (COSGN00C)

```mermaid
flowchart TD
    T["Terminal invokes transaction CC00<br/>(first task: EIBCALEN = 0)"] --> CLR["Reset err flag, clear message/ERRMSGO"]
    CLR --> INIT["LOW-VALUES to COSGN0AO;<br/>cursor -1 on USERIDL"]
    INIT --> SEND["SEND MAP COSGN0A (ERASE, CURSOR):<br/>titles, CC00/COSGN00C header,<br/>mm/dd/yy + hh:mm:ss, APPLID/SYSID (ASSIGN)"]
    SEND --> RET["RETURN TRANSID(CC00),<br/>COMMAREA(CARDDEMO-COMMAREA)"]
    RET --> KEY["User presses a key → new CC00 task<br/>(EIBCALEN ≠ 0)"]
    KEY --> AID{"EIBAID?"}
    AID -- "ENTER" --> RECV["RECEIVE MAP COSGN0A<br/>(RESP captured, not tested)"]
    AID -- "PF3" --> TXT["WS-MESSAGE = CCDA-MSG-THANK-YOU;<br/>SEND TEXT ERASE FREEKB;<br/>plain RETURN — conversation ends"]
    AID -- "other" --> INV["err flag Y; 'Invalid key pressed...';<br/>re-send screen"] --> RET
    RECV --> U{"USERIDI = spaces/<br/>low-values?"}
    U -- "yes: 'Please enter User ID...',<br/>cursor USERIDL" --> ERR
    U -- "no" --> P{"PASSWDI = spaces/<br/>low-values?"}
    P -- "yes: 'Please enter Password...',<br/>cursor PASSWDL" --> ERR
    P -- "no" --> UC["UPPER-CASE(USERIDI) → WS-USER-ID,<br/>CDEMO-USER-ID;<br/>UPPER-CASE(PASSWDI) → WS-USER-PWD"]
    UC --> RD{"READ USRSEC<br/>RIDFLD = WS-USER-ID (8 bytes)<br/>INTO SEC-USER-DATA"}
    RD -- "RESP 0" --> PW{"SEC-USR-PWD =<br/>WS-USER-PWD?"}
    PW -- "no: 'Wrong Password.<br/>Try again...', cursor PASSWDL" --> ERR
    PW -- "yes" --> CTX["commarea: FROM-TRANID CC00,<br/>FROM-PROGRAM COSGN00C,<br/>USER-ID, USER-TYPE,<br/>PGM-CONTEXT 0"]
    CTX --> TYP{"CDEMO-USRTYP-ADMIN<br/>('A')?"}
    TYP -- "yes" --> XA["XCTL COADM01C<br/>COMMAREA(CARDDEMO-COMMAREA)"]
    TYP -- "no" --> XU["XCTL COMEN01C<br/>COMMAREA(CARDDEMO-COMMAREA)"]
    RD -- "RESP 13: 'User not found.<br/>Try again...', cursor USERIDL" --> ERR
    RD -- "other RESP: 'Unable to verify<br/>the User ...'" --> ERR
    ERR["SEND sign-on screen with<br/>message in ERRMSGO"] --> RET
```

## Flow 2 — PF3 exit (session ends)

- **Trigger:** ● `EIBAID = DFHPF3` on a re-entry of `COSGN00C` [app/cbl/COSGN00C.cbl:88].
- **Steps:** ● `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE` then `SEND-PLAIN-TEXT`: `EXEC CICS SEND TEXT FROM(WS-MESSAGE) LENGTH(LENGTH OF WS-MESSAGE) ERASE FREEKB`, immediately followed by a bare `EXEC CICS RETURN` (no `TRANSID`) [app/cbl/COSGN00C.cbl:89-90] [app/cbl/COSGN00C.cbl:162-172].
- **Persisted effect / exit:** ● none — the terminal is released from transaction `CC00` (no next transaction is named), the pseudo-conversation and the commarea session end; the sign-on screen's legend advertises this as `F3=Exit` [app/bms/COSGN00.bms:201-205].

## Flow 3 — invalid attention key

- **Trigger:** ● any `EIBAID` other than `DFHENTER`/`DFHPF3` on a re-entry (e.g. CLEAR, PA/PF keys) [app/cbl/COSGN00C.cbl:91].
- **Steps:** ● `WS-ERR-FLG 'Y'`; `MOVE CCDA-MSG-INVALID-KEY TO WS-MESSAGE`; re-send the sign-on screen with the message in `ERRMSGO` [app/cbl/COSGN00C.cbl:91-94] [app/cbl/COSGN00C.cbl:145-157].
- **Persisted effect:** ● none; the terminal re-parks on `CC00` via the commarea `RETURN` [app/cbl/COSGN00C.cbl:98-102].

## Flow 4 — USRSEC provisioning (DUSRSECJ)

- **Trigger:** ● operator submits JCL job `DUSRSECJ` (`JOB 'DEF USRSEC FILE'`) [app/jcl/DUSRSECJ.jcl:1-2].
- **Steps:**
  1. ● `PREDEL` (`IEFBR14`): pre-delete `AWS.M2.CARDDEMO.USRSEC.PS` (`DISP=(MOD,DELETE,DELETE)`) [app/jcl/DUSRSECJ.jcl:23-26].
  2. ● `STEP01` (`IEBGENER`): generate the sequential seed file from ten in-stream 80-byte records (five admins `ADMIN001`–`ADMIN005`, five users `USER0001`–`USER0005`) into `AWS.M2.CARDDEMO.USRSEC.PS`, `DISP=(NEW,CATLG,DELETE)`, `DCB=(LRECL=80,RECFM=FB,DSORG=PS,BLKSIZE=0)` [app/jcl/DUSRSECJ.jcl:32-49] [app/jcl/DUSRSECJ.jcl:35-44].
  3. ● `STEP02` (`IDCAMS`): `DELETE AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` + `SET MAXCC = 0`, then `DEFINE CLUSTER` — `KEYS(8,0)`, `RECORDSIZE(80,80)`, `REUSE`, `INDEXED`, `TRACKS(45,15)`, `FREESPACE(10,15)`, `CISZ(8192)`, with `...KSDS.DAT` data and `...KSDS.IDX` index components [app/jcl/DUSRSECJ.jcl:58-74].
  4. ● `STEP03` (`IDCAMS`): `REPRO INFILE(IN) OUTFILE(OUT)` — copy the PS (`DD IN`, `DISP=SHR`) into the KSDS (`DD OUT`, `DISP=SHR`) [app/jcl/DUSRSECJ.jcl:80-88].
- **Persisted effects:**
  - ● `AWS.M2.CARDDEMO.USRSEC.PS` — sequential seed file, 10 records × 80 bytes [app/jcl/DUSRSECJ.jcl:46-49].
  - ● `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` — KSDS with 10 user/security records keyed by the first 8 bytes (`SEC-USR-ID`), i.e. the file `COSGN00C` reads as `USRSEC` (FCT binding outside packet, Q1) [app/jcl/DUSRSECJ.jcl:62-73] [app/cbl/COSGN00C.cbl:211-219].
  - ▲ S1: every seeded record carries the literal password `PASSWORD` in cleartext [app/jcl/DUSRSECJ.jcl:35-44].

### Mermaid — USRSEC provisioning (DUSRSECJ)

```mermaid
flowchart TD
    J["Job DUSRSECJ 'DEF USRSEC FILE'<br/>REGION=8M, CLASS=A"] --> P["PREDEL (IEFBR14):<br/>delete old AWS.M2.CARDDEMO.USRSEC.PS"]
    P --> G["STEP01 (IEBGENER):<br/>10 in-stream records → AWS.M2.CARDDEMO.USRSEC.PS<br/>(LRECL=80, RECFM=FB)"]
    G --> D["STEP02 (IDCAMS): DELETE cluster;<br/>DEFINE KSDS AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS<br/>KEYS(8,0) RECORDSIZE(80,80) INDEXED REUSE"]
    D --> R["STEP03 (IDCAMS): REPRO PS → KSDS<br/>(10 records, key = SEC-USR-ID bytes 1–8)"]
```
