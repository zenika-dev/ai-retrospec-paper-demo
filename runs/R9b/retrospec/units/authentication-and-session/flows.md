# authentication-and-session — flows

Single-packet unit: full end-to-end flows (trigger → steps → persisted effect), plus one Mermaid flowchart per critical path at algorithm level. All anchors are in this unit's files unless marked as out-of-packet targeted reads.

## F1 — Fresh entry: sign-on screen displayed

- Trigger: terminal user invokes transaction `CC00`; task starts at `COSGN00C` `MAIN-PARA` with `EIBCALEN = 0` (no commarea) ● [app/cbl/COSGN00C.cbl:37] [app/cbl/COSGN00C.cbl:73] [app/cbl/COSGN00C.cbl:80].
- Steps:
  1. Error flag reset; message area cleared ● [app/cbl/COSGN00C.cbl:75-78].
  2. `MOVE LOW-VALUES TO COSGN0AO`; `MOVE -1 TO USERIDL OF COSGN0AI` (cursor to User ID field); `PERFORM SEND-SIGNON-SCREEN` ● [app/cbl/COSGN00C.cbl:81-83].
  3. `SEND-SIGNON-SCREEN`: header populated (titles, `CC00`, `COSGN00C`, current date 'mm/dd/yy', time 'HH:MM:SS', `ASSIGN APPLID`/`SYSID`) ● [app/cbl/COSGN00C.cbl:177-204]; empty message moved to `ERRMSGO` ● [app/cbl/COSGN00C.cbl:149]; `EXEC CICS SEND MAP('COSGN0A') MAPSET('COSGN00') FROM(COSGN0AO) ERASE CURSOR` ● [app/cbl/COSGN00C.cbl:151-157].
  4. Pseudo-conversational return: `EXEC CICS RETURN TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA) LENGTH(...)` ● [app/cbl/COSGN00C.cbl:98-102].
- Persisted effect: none on datasets. CICS stores the 160-byte ◐ commarea and re-arms `CC00` for the next terminal input ◐.

## F2 — ENTER: credential validation and sign-on

- Trigger: user typed User ID + Password (map fields `USERID`, `PASSWD`, both length 8 ● [app/bms/COSGN00.bms:156-160] [app/bms/COSGN00.bms:175-180]) and pressed ENTER (`EIBAID = DFHENTER`, `EIBCALEN > 0`) ● [app/cbl/COSGN00C.cbl:85-87].
- Steps:
  1. `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00') RESP/RESP2` into `COSGN0AI` ● [app/cbl/COSGN00C.cbl:110-115] (RESP not evaluated — see analysis.md D7 candidate).
  2. Input validation: empty User ID → 'Please enter User ID ...' + cursor + re-send; empty Password → 'Please enter Password ...' + cursor + re-send ● [app/cbl/COSGN00C.cbl:117-127].
  3. `FUNCTION UPPER-CASE` of User ID → `WS-USER-ID` and `CDEMO-USER-ID`; Password → `WS-USER-PWD` ● [app/cbl/COSGN00C.cbl:132-136].
  4. Credential check `READ-USER-SEC-FILE`: `EXEC CICS READ DATASET('USRSEC  ') INTO(SEC-USER-DATA) RIDFLD(WS-USER-ID) KEYLENGTH(8) RESP/RESP2` ● [app/cbl/COSGN00C.cbl:211-219].
  5. Outcome evaluation `EVALUATE WS-RESP-CD` ● [app/cbl/COSGN00C.cbl:221-257]:
     - `RESP=0` + `SEC-USR-PWD = WS-USER-PWD` (plaintext compare): commarea session context established (`CDEMO-FROM-TRANID='CC00'`, `CDEMO-FROM-PROGRAM='COSGN00C'`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE=SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT=0`) ● [app/cbl/COSGN00C.cbl:223-228]; routing `IF CDEMO-USRTYP-ADMIN` → `XCTL 'COADM01C'` (admin menu), `ELSE` → `XCTL 'COMEN01C'` (user menu), commarea passed along ● [app/cbl/COSGN00C.cbl:230-240]. Task continues in the target program; `COSGN00C` regains control on no path ◐.
     - `RESP=0` + password mismatch: 'Wrong Password. Try again ...', cursor to password, re-send screen ● [app/cbl/COSGN00C.cbl:241-246]; then `RETURN TRANSID('CC00') COMMAREA(...)` re-arms the signon ● [app/cbl/COSGN00C.cbl:98-102].
     - `RESP=13` (user not found): 'User not found. Try again ...', cursor to User ID, re-send ● [app/cbl/COSGN00C.cbl:247-251]; then the same `RETURN` ● [app/cbl/COSGN00C.cbl:98-102].
     - any other RESP: 'Unable to verify the User ...', re-send ● [app/cbl/COSGN00C.cbl:252-256]; then the same `RETURN` ● [app/cbl/COSGN00C.cbl:98-102].
  6. Validation-empty subcases (steps 2): re-send with the specific message and cursor, then `RETURN TRANSID('CC00') COMMAREA(...)` re-arms the signon ● [app/cbl/COSGN00C.cbl:118-127] [app/cbl/COSGN00C.cbl:132-140] [app/cbl/COSGN00C.cbl:98-102].
- Persisted effect on datasets: none — `READ` only, no WRITE/REWRITE/DELETE in the unit ● (whole of `COSGN00C` [app/cbl/COSGN00C.cbl:72-257]). Persisted effect on session: on success, the 160-byte ◐ commarea (user id, user type, provenance, `CDEMO-PGM-CONTEXT=0`) is handed to `COADM01C`/`COMEN01C` via `XCTL` — this is the sign-on state every downstream program depends on ● [app/cbl/COSGN00C.cbl:224-239].

## F3 — PF3: exit and conversation end

- Trigger: `EIBAID = DFHPF3` with `EIBCALEN > 0` ● [app/cbl/COSGN00C.cbl:88].
- Steps: `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE` ● [app/cbl/COSGN00C.cbl:89] [app/cpy/CSMSG01Y.cpy:18-19]; `SEND-PLAIN-TEXT`: `EXEC CICS SEND TEXT FROM(WS-MESSAGE) LENGTH(...) ERASE FREEKB` then its own `EXEC CICS RETURN` ● [app/cbl/COSGN00C.cbl:162-172].
- Persisted effect: none. The inner `RETURN` carries no `TRANSID`, so the pseudo-conversation ends and the terminal is released; a new session starts at F1 ◐ (CICS `RETURN` semantics, code fact ● [app/cbl/COSGN00C.cbl:171-172]).

## F4 — Any other AID key: invalid-key recovery

- Trigger: `EIBAID` other than ENTER/PF3 with `EIBCALEN > 0` (includes CLEAR, PA keys, other PF keys) ● [app/cbl/COSGN00C.cbl:91-94].
- Steps: `WS-ERR-FLG='Y'`; `MOVE CCDA-MSG-INVALID-KEY TO WS-MESSAGE` ● [app/cbl/COSGN00C.cbl:92-93] [app/cpy/CSMSG01Y.cpy:20-21]; `SEND-SIGNON-SCREEN` (typed values are not received on this path; screen re-sent from working storage — see analysis.md D7 candidate) ● [app/cbl/COSGN00C.cbl:94] [app/cbl/COSGN00C.cbl:145-157]; then `RETURN TRANSID('CC00') COMMAREA(...)` ● [app/cbl/COSGN00C.cbl:98-102].
- Persisted effect: none.

## F5 — Batch provisioning: USRSEC file creation (`DUSRSECJ`)

- Trigger: job submission of `DUSRSECJ JOB 'DEF USRSEC FILE',REGION=8M` ● [app/jcl/DUSRSECJ.jcl:1-2].
- Steps:
  1. `PREDEL` `PGM=IEFBR14` deletes `AWS.M2.CARDDEMO.USRSEC.PS` if present (`DISP=(MOD,DELETE,DELETE)`) ● [app/jcl/DUSRSECJ.jcl:23-26].
  2. `STEP01` `PGM=IEBGENER` writes 10 in-stream seed user records (80 chars each) to `AWS.M2.CARDDEMO.USRSEC.PS` (`LRECL=80,RECFM=FB,DSORG=PS`) ● [app/jcl/DUSRSECJ.jcl:32-52].
  3. `STEP02` `PGM=IDCAMS` deletes then defines `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (`KEYS(8,0) RECORDSIZE(80,80) REUSE INDEXED TRACKS(45,15) FREESPACE(10,15) CISZ(8192)` + `.DAT`/`.IDX` components) ● [app/jcl/DUSRSECJ.jcl:58-74].
  4. `STEP03` `PGM=IDCAMS` `REPRO INFILE(IN) OUTFILE(OUT)` loads the PS into the KSDS ● [app/jcl/DUSRSECJ.jcl:80-88].
- Persisted effect: `AWS.M2.CARDDEMO.USRSEC.PS` and `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (with 10 user records) created — the dataset the sign-on's `READ` depends on. The CICS FILE resource `USRSEC` binding the KSDS is defined outside the packet ● (targeted read) [app/csd/CARDDEMO.CSD:88-89].

## Calls in / out (unit boundary observations)

- In: transaction `CC00` → `COSGN00C` (`WS-TRANID` ● [app/cbl/COSGN00C.cbl:37]; binding outside packet, targeted read ● [app/csd/CARDDEMO.CSD:378-379]); the pseudo-conversational `RETURN TRANSID(CC00)` self-re-entry ● [app/cbl/COSGN00C.cbl:98-102].
- Out: `XCTL PROGRAM('COADM01C')` / `XCTL PROGRAM('COMEN01C')` with `CARDDEMO-COMMAREA` (programs outside this unit) ● [app/cbl/COSGN00C.cbl:230-240]; CICS dataset `USRSEC  ` read ● [app/cbl/COSGN00C.cbl:39] [app/cbl/COSGN00C.cbl:211-219]; CICS `ASSIGN APPLID`/`SYSID` ● [app/cbl/COSGN00C.cbl:198-204].
- Session-context handoff: `CARDDEMO-COMMAREA` is the carrier — populated only at successful sign-on ● [app/cbl/COSGN00C.cbl:224-228], declared ● [app/cpy/COCOM01Y.cpy:19-44]. Its incoming copy (`DFHCOMMAREA`) is never read back by `COSGN00C`; `EIBCALEN=0` vs `≠0` is the only session signal the program consumes ● [app/cbl/COSGN00C.cbl:64-67] [app/cbl/COSGN00C.cbl:80].

## Mermaid — sign-on critical path (algorithm level)

```mermaid
flowchart TD
    A["Terminal: transid CC00 or AID key"] --> B{"EIBCALEN = 0?"}
    B -- "yes, first entry" --> C["init map out area LOW-VALUES,<br/>cursor to USERID, send sign-on screen"]
    B -- no --> D{"EIBAID?"}
    D -- ENTER --> E["RECEIVE MAP COSGN0A<br/>(RESP captured, not checked)"]
    D -- PF3 --> F["SEND TEXT thank-you, then RETURN<br/>conversation ends, terminal released"]
    D -- "other key" --> G["flag error, message invalid key,<br/>re-send sign-on screen"]
    E --> H{"USERIDI empty?"}
    H -- yes --> I["message Please enter User ID,<br/>cursor USERID, re-send"]
    H -- no --> J{"PASSWDI empty?"}
    J -- yes --> K["message Please enter Password,<br/>cursor PASSWD, re-send"]
    J -- no --> L["UPPER-CASE User ID and Password"]
    L --> M["CICS READ USRSEC<br/>key = USERID into SEC-USER-DATA"]
    M --> N{"RESP code"}
    N -- 0 --> O{"SEC-USR-PWD = typed password?"}
    N -- "13 not found" --> P["message User not found,<br/>cursor USERID, re-send"]
    N -- other --> Q["message Unable to verify the User,<br/>re-send"]
    O -- no --> R["message Wrong Password,<br/>cursor PASSWD, re-send"]
    O -- yes --> S["build commarea session context:<br/>FROM-TRANID, FROM-PROGRAM, USER-ID,<br/>USER-TYPE, PGM-CONTEXT = 0"]
    S --> T{"USER-TYPE = 'A' admin?"}
    T -- yes --> U["XCTL COADM01C with commarea"]
    T -- no --> V["XCTL COMEN01C with commarea"]
    C --> W["RETURN TRANSID CC00 COMMAREA 160B,<br/>pseudo-conversational wait"]
    G --> W
    I --> W
    K --> W
    P --> W
    Q --> W
    R --> W
    U -. "task continues in target program" .-> X["no return to COSGN00C"]
    V -. "task continues in target program" .-> X
    F -. "task ends" .-> Y["terminal released"]
```
