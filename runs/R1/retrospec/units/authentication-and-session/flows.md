# Unit `authentication-and-session` — flows

Single packet, so these are full end-to-end flows: trigger → steps → persisted
effect. Two independent flows exist: the online sign-on conversation
(`COSGN00C` / transaction `CC00`) and the batch security-file load
(`DUSRSECJ`).

---

## Flow A — online sign-on (`CC00` / `COSGN00C`)

### A.0 Trigger

`●` The terminal operator enters transaction `CC00`, or CICS re-drives it
because the previous task issued `EXEC CICS RETURN TRANSID (WS-TRANID)` with
`WS-TRANID = 'CC00'` [app/cbl/COSGN00C.cbl:37], [app/cbl/COSGN00C.cbl:98-102].
`◐` The transaction-to-program mapping `CC00` → `COSGN00C` is a CICS resource
definition; no PCT/CSD entry appears in this packet, so it is inferred from the
program's own `WS-TRANID` constant [app/cbl/COSGN00C.cbl:37].

### A.1 First entry — no commarea

1. `●` `SET ERR-FLG-OFF TO TRUE`; `MOVE SPACES TO WS-MESSAGE, ERRMSGO`
   [app/cbl/COSGN00C.cbl:75-78].
2. `●` `IF EIBCALEN = 0` is true [app/cbl/COSGN00C.cbl:80].
3. `●` `MOVE LOW-VALUES TO COSGN0AO`; `MOVE -1 TO USERIDL OF COSGN0AI`
   [app/cbl/COSGN00C.cbl:81-82].
4. `●` `PERFORM SEND-SIGNON-SCREEN` [app/cbl/COSGN00C.cbl:83] →
   `POPULATE-HEADER-INFO` fills the titles, program name, transaction id, date,
   time, APPLID and SYSID [app/cbl/COSGN00C.cbl:177-204] → `SEND MAP('COSGN0A')
   MAPSET('COSGN00') FROM(COSGN0AO) ERASE CURSOR`
   [app/cbl/COSGN00C.cbl:151-157]. The password field arrives on the terminal
   non-display and pre-filled with `'________'`
   [app/bms/COSGN00.bms:175-180].
5. `●` `EXEC CICS RETURN TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA)
   LENGTH(LENGTH OF CARDDEMO-COMMAREA)` — the task ends, the terminal is free
   [app/cbl/COSGN00C.cbl:98-102].

**Persisted effect:** none. Nothing is written to any file
[app/cbl/COSGN00C.cbl:72-257].

### A.2 Re-entry — F3 (exit)

`●` `EIBCALEN` is non-zero, `EIBAID = DFHPF3` → `CCDA-MSG-THANK-YOU` into
`WS-MESSAGE` [app/cbl/COSGN00C.cbl:88-89], [app/cpy/CSMSG01Y.cpy:18-19] →
`SEND-PLAIN-TEXT` issues `SEND TEXT … ERASE FREEKB` and then a bare
`EXEC CICS RETURN` with no `TRANSID` [app/cbl/COSGN00C.cbl:164-172]. The
pseudo-conversation ends; `CC00` is NOT re-armed.

### A.3 Re-entry — any AID other than ENTER or F3

`●` `WHEN OTHER` → `WS-ERR-FLG = 'Y'`, `CCDA-MSG-INVALID-KEY` into the message,
`SEND-SIGNON-SCREEN`, then `RETURN TRANSID('CC00')`
[app/cbl/COSGN00C.cbl:91-94], [app/cpy/CSMSG01Y.cpy:20-21],
[app/cbl/COSGN00C.cbl:98-102]. The loop continues.

### A.4 Re-entry — ENTER: validation and credential check

1. `●` `RECEIVE MAP('COSGN0A') MAPSET('COSGN00') RESP RESP2`
   [app/cbl/COSGN00C.cbl:110-115]. `●` The response is not tested.
2. `●` **Branch V1** — `USERIDI = SPACES OR LOW-VALUES`: flag `'Y'`, message
   `'Please enter User ID ...'`, cursor to the user id, re-send
   [app/cbl/COSGN00C.cbl:118-122]. Falls through to step 4 with the flag on, so
   the file read is skipped [app/cbl/COSGN00C.cbl:138-139], then
   `RETURN TRANSID('CC00')` [app/cbl/COSGN00C.cbl:98-102].
3. `●` **Branch V2** — `PASSWDI = SPACES OR LOW-VALUES`: flag `'Y'`, message
   `'Please enter Password ...'`, cursor to the password, re-send, read skipped
   [app/cbl/COSGN00C.cbl:123-127].
   `◐` On a freshly sent map this branch is effectively unreachable: `PASSWD`
   carries `FSET` plus `INITIAL='________'`, so an untouched field returns eight
   underscores rather than spaces or nulls [app/bms/COSGN00.bms:175-180].
4. `●` Whatever happened above, the credentials are folded and stashed:
   `MOVE FUNCTION UPPER-CASE(USERIDI) TO WS-USER-ID, CDEMO-USER-ID`
   [app/cbl/COSGN00C.cbl:132-134] and
   `MOVE FUNCTION UPPER-CASE(PASSWDI) TO WS-USER-PWD`
   [app/cbl/COSGN00C.cbl:135-136].
5. `●` `IF NOT ERR-FLG-ON PERFORM READ-USER-SEC-FILE`
   [app/cbl/COSGN00C.cbl:138-140].
6. `●` `EXEC CICS READ DATASET('USRSEC  ') INTO(SEC-USER-DATA)
   RIDFLD(WS-USER-ID) KEYLENGTH(8) RESP RESP2`
   [app/cbl/COSGN00C.cbl:211-219], [app/cbl/COSGN00C.cbl:39].
7. `●` `EVALUATE WS-RESP-CD` [app/cbl/COSGN00C.cbl:221]:

   - `●` **`WHEN 0` and `SEC-USR-PWD = WS-USER-PWD`** → SUCCESS
     [app/cbl/COSGN00C.cbl:222-223].
     Session established: `CDEMO-FROM-TRANID = 'CC00'`,
     `CDEMO-FROM-PROGRAM = 'COSGN00C'`, `CDEMO-USER-ID = WS-USER-ID`,
     `CDEMO-USER-TYPE = SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT = 0`
     [app/cbl/COSGN00C.cbl:224-228].
     Then the authorisation fork [app/cbl/COSGN00C.cbl:230-240]:
     `IF CDEMO-USRTYP-ADMIN` (`'A'` [app/cpy/COCOM01Y.cpy:27]) →
     `EXEC CICS XCTL PROGRAM('COADM01C') COMMAREA(CARDDEMO-COMMAREA)`
     [app/cbl/COSGN00C.cbl:231-234]; `ELSE` →
     `EXEC CICS XCTL PROGRAM('COMEN01C') COMMAREA(CARDDEMO-COMMAREA)`
     [app/cbl/COSGN00C.cbl:236-239]. Control never returns, so the
     `RETURN TRANSID` at [app/cbl/COSGN00C.cbl:98-102] is not executed.
   - `●` **`WHEN 0` and the passwords differ** → `'Wrong Password. Try again
     ...'`, cursor to the password, re-send, then `RETURN TRANSID('CC00')`
     [app/cbl/COSGN00C.cbl:241-245], [app/cbl/COSGN00C.cbl:98-102]. `WS-ERR-FLG`
     is left at `'N'` on this branch alone [app/cbl/COSGN00C.cbl:242-244].
   - `●` **`WHEN 13`** (not found) → `'User not found. Try again ...'`, flag
     `'Y'`, cursor to the user id, re-send, `RETURN TRANSID('CC00')`
     [app/cbl/COSGN00C.cbl:247-251].
   - `●` **`WHEN OTHER`** (any other CICS response) → `'Unable to verify the
     User ...'`, flag `'Y'`, cursor to the user id, re-send,
     `RETURN TRANSID('CC00')` [app/cbl/COSGN00C.cbl:252-256].

8. `●` **What every re-send carries back.** All five resends reached after the
   `RECEIVE` [app/cbl/COSGN00C.cbl:122], [app/cbl/COSGN00C.cbl:127],
   [app/cbl/COSGN00C.cbl:245], [app/cbl/COSGN00C.cbl:251],
   [app/cbl/COSGN00C.cbl:256] go through `SEND MAP … FROM(COSGN0AO) ERASE
   CURSOR` with no `MAPONLY` and no `DATAONLY` [app/cbl/COSGN00C.cbl:151-157],
   and on a re-entry nothing clears the map area first — `MOVE LOW-VALUES TO
   COSGN0AO` is on the `EIBCALEN = 0` branch alone
   [app/cbl/COSGN00C.cbl:80-81]. Because `COSGN0AO REDEFINES COSGN0AI`
   [app/cpy-bms/COSGN00.CPY:85], `USERIDO` / `PASSWDO`
   [app/cpy-bms/COSGN00.CPY:140], [app/cpy-bms/COSGN00.CPY:146] still hold what
   the `RECEIVE` put in `USERIDI` / `PASSWDI` [app/cpy-bms/COSGN00.CPY:72],
   [app/cpy-bms/COSGN00.CPY:78].
   `◐` So the submitted user id and the submitted clear-text password both go
   back down to the terminal on every failed attempt — the password non-display
   (`DRK` [app/bms/COSGN00.bms:175]) but present in the data stream — and both
   fields carry `FSET` [app/bms/COSGN00.bms:156], [app/bms/COSGN00.bms:175], so
   they return unchanged on the next `RECEIVE` unless the operator overtypes
   them. This is why a retry arrives pre-filled. See `analysis.md` §1.5 and
   §1.7.

### A.5 Persisted effects of Flow A

`●` **None.** The unit performs exactly one file operation, a keyed `READ`
without `UPDATE` [app/cbl/COSGN00C.cbl:211-219]; there is no `WRITE`, `REWRITE`,
`DELETE`, `WRITEQ` or `SYNCPOINT` anywhere in the program
[app/cbl/COSGN00C.cbl:72-257]. A sign-on, successful or failed, leaves no trace
on disk.

Two carriers of state cross a task boundary, not one.

1. `●` The 160-byte `CARDDEMO-COMMAREA` `◐` [app/cpy/COCOM01Y.cpy:19-44] —
   either back to the same transaction [app/cbl/COSGN00C.cbl:100-101] or forward
   to `COADM01C` / `COMEN01C` [app/cbl/COSGN00C.cbl:233],
   [app/cbl/COSGN00C.cbl:238]. It is the program's own WORKING-STORAGE copy
   [app/cbl/COSGN00C.cbl:48], re-initialised by CICS on every task, so it
   carries nothing of a previous failed attempt.
2. `●` **The terminal's own buffer**, via the map area. Nothing clears
   `COSGN0AO` on a re-entry [app/cbl/COSGN00C.cbl:77-81] and the resend is
   `FROM(COSGN0AO)` with no `MAPONLY`/`DATAONLY` [app/cbl/COSGN00C.cbl:151-157]
   over storage that `REDEFINES` the input view [app/cpy-bms/COSGN00.CPY:85].
   `◐` With `FSET` on `USERID` and `PASSWD` [app/bms/COSGN00.bms:156],
   [app/bms/COSGN00.bms:175], the id and the password submitted on one turn are
   returned on the next — so the statement "no session state survives a failed
   attempt" holds for PROGRAM storage only, not for the conversation.

### A.6 Calls out of the unit

| Target | Mechanism | Payload | Anchor |
|---|---|---|---|
| `COADM01C` | `EXEC CICS XCTL` (no return) | `CARDDEMO-COMMAREA` with user id + type `'A'` | [app/cbl/COSGN00C.cbl:231-234] |
| `COMEN01C` | `EXEC CICS XCTL` (no return) | `CARDDEMO-COMMAREA` with user id + any non-`'A'` type | [app/cbl/COSGN00C.cbl:236-239] |
| `CC00` (itself) | `EXEC CICS RETURN TRANSID` | `CARDDEMO-COMMAREA` | [app/cbl/COSGN00C.cbl:98-102] |
| `USRSEC  ` | `EXEC CICS READ` | key = upper-cased user id | [app/cbl/COSGN00C.cbl:211-219] |
| terminal | `EXEC CICS SEND MAP` / `SEND TEXT` | `COSGN0AO` / `WS-MESSAGE` | [app/cbl/COSGN00C.cbl:151-157], [app/cbl/COSGN00C.cbl:164-169] |
| CICS region | `EXEC CICS ASSIGN APPLID` / `SYSID` | into map output fields | [app/cbl/COSGN00C.cbl:198-204] |

`●` **Any call into this unit would be payload-blind.** The entry is `MAIN-PARA`
with no `USING` phrase on `PROCEDURE DIVISION` [app/cbl/COSGN00C.cbl:72-73], and
neither `DFHCOMMAREA` nor `LK-COMMAREA` is referenced in the PROCEDURE DIVISION
[app/cbl/COSGN00C.cbl:64-67], [app/cbl/COSGN00C.cbl:72-257] — so a program that
reached `COSGN00C` by `XCTL` or `LINK` would have its commarea content ignored,
only its length being consulted [app/cbl/COSGN00C.cbl:80].
`○` **Whether any other program actually does `LINK`/`XCTL` to `COSGN00C`
cannot be determined from this packet** — it holds one online program
[app/cbl/COSGN00C.cbl:23] and no caller-side source, and no CSD/PPT definition
is present. The earlier `●` "there are no calls INTO this unit" overstated what
the nine files can prove, and the point is security-relevant because a caller
could re-drive the sign-on screen with a commarea already carrying an identity.
Raised as an open question; see Q-13.

### A.7 Re-entry with a forged or truncated commarea

`●` The program consults `EIBCALEN` only [app/cbl/COSGN00C.cbl:80] and never
references `DFHCOMMAREA` or `LK-COMMAREA` in the PROCEDURE DIVISION
[app/cbl/COSGN00C.cbl:64-67], [app/cbl/COSGN00C.cbl:72-257]. Therefore:
- any inbound commarea of length >= 1 is treated as a normal re-entry and the
  AID decides the path [app/cbl/COSGN00C.cbl:84-96];
- a length of 0 always re-draws the sign-on screen
  [app/cbl/COSGN00C.cbl:80-83];
- no inbound field value can pre-set `CDEMO-USER-ID` or `CDEMO-USER-TYPE`,
  because the outbound commarea is the program's own WORKING-STORAGE copy
  [app/cbl/COSGN00C.cbl:48], [app/cbl/COSGN00C.cbl:100-101].
`○` What `COADM01C` / `COMEN01C` do with a commarea that did NOT come from
`COSGN00C` is outside this packet.

### A.8 Mermaid — Flow A at algorithm level

```mermaid
flowchart TD
    T["CICS starts CC00 -> COSGN00C\n[app/cbl/COSGN00C.cbl:72-73]"] --> R{"EIBCALEN = 0 ?\n[app/cbl/COSGN00C.cbl:80]"}
    R -- yes --> F["LOW-VALUES to COSGN0AO\ncursor -1 to USERIDL\n[app/cbl/COSGN00C.cbl:81-82]"]
    F --> S["SEND MAP COSGN0A ERASE CURSOR\n[app/cbl/COSGN00C.cbl:151-157]"]
    R -- no --> A{"EVALUATE EIBAID\n[app/cbl/COSGN00C.cbl:85]"}
    A -- DFHPF3 --> X["msg = CCDA-MSG-THANK-YOU\nSEND TEXT + bare RETURN\n[app/cbl/COSGN00C.cbl:88-90,164-172]"]
    A -- other --> IK["ERR-FLG = Y\nmsg = CCDA-MSG-INVALID-KEY\n[app/cbl/COSGN00C.cbl:91-94]"] --> S
    A -- DFHENTER --> RC["RECEIVE MAP\nRESP captured, NOT tested\n[app/cbl/COSGN00C.cbl:110-115]"]
    RC --> V1{"USERIDI = SPACES\nOR LOW-VALUES ?\n[app/cbl/COSGN00C.cbl:118]"}
    V1 -- yes --> E1["ERR-FLG = Y\n'Please enter User ID ...'\ncursor -1 to USERIDL\n[app/cbl/COSGN00C.cbl:119-121]"] --> SB
    V1 -- no --> V2{"PASSWDI = SPACES\nOR LOW-VALUES ?\n[app/cbl/COSGN00C.cbl:123]"}
    V2 -- yes --> E2["ERR-FLG = Y\n'Please enter Password ...'\ncursor -1 to PASSWDL\n[app/cbl/COSGN00C.cbl:124-126]"] --> SB
    SB["PERFORM SEND-SIGNON-SCREEN\nINSIDE the EVALUATE branch\n[app/cbl/COSGN00C.cbl:122], [app/cbl/COSGN00C.cbl:127]"] --> UC
    V2 -- no --> UC["WS-USER-ID  = UPPER-CASE(USERIDI)\nCDEMO-USER-ID = same (UNVERIFIED)\nWS-USER-PWD = UPPER-CASE(PASSWDI)\n[app/cbl/COSGN00C.cbl:132-136]"]
    UC --> G{"ERR-FLG-ON ?\n[app/cbl/COSGN00C.cbl:138]"}
    G -- "yes (PERFORM nothing;\nthe map was already sent)" --> RET
    G -- no --> RD["EXEC CICS READ USRSEC\nRIDFLD = WS-USER-ID, KEYLENGTH 8\n[app/cbl/COSGN00C.cbl:211-219]"]
    RD --> EV{"WS-RESP-CD\n[app/cbl/COSGN00C.cbl:221]"}
    EV -- 13 --> NF["'User not found. Try again ...'\nERR-FLG = Y\n[app/cbl/COSGN00C.cbl:247-251]"] --> S
    EV -- other --> UV["'Unable to verify the User ...'\nERR-FLG = Y\n[app/cbl/COSGN00C.cbl:252-256]"] --> S
    EV -- 0 --> CMP{"SEC-USR-PWD = WS-USER-PWD ?\nclear-text, full 8 bytes\n[app/cbl/COSGN00C.cbl:223]"}
    CMP -- no --> WP["'Wrong Password. Try again ...'\nERR-FLG NOT set\n[app/cbl/COSGN00C.cbl:242-245]"] --> S
    CMP -- yes --> SESS["CDEMO-FROM-TRANID  = CC00\nCDEMO-FROM-PROGRAM = COSGN00C\nCDEMO-USER-ID      = WS-USER-ID\nCDEMO-USER-TYPE    = SEC-USR-TYPE\nCDEMO-PGM-CONTEXT  = 0\n[app/cbl/COSGN00C.cbl:224-228]"]
    SESS --> AUT{"CDEMO-USRTYP-ADMIN ?\ni.e. type = 'A'\n[app/cbl/COSGN00C.cbl:230]"}
    AUT -- yes --> ADM["XCTL COADM01C\nCOMMAREA carried\n[app/cbl/COSGN00C.cbl:231-234]"]
    AUT -- "no (ANY other byte)" --> MEN["XCTL COMEN01C\nCOMMAREA carried\n[app/cbl/COSGN00C.cbl:236-239]"]
    S --> RET["EXEC CICS RETURN TRANSID CC00\nCOMMAREA = CARDDEMO-COMMAREA\n[app/cbl/COSGN00C.cbl:98-102]"]
```

`●` **Note on the validation-error ordering.** `SEND-SIGNON-SCREEN` is performed
*inside* the `EVALUATE` branches [app/cbl/COSGN00C.cbl:122],
[app/cbl/COSGN00C.cbl:127], i.e. BEFORE the upper-casing at
[app/cbl/COSGN00C.cbl:132-136]; the later `IF NOT ERR-FLG-ON`
[app/cbl/COSGN00C.cbl:138-140] performs nothing at all when the flag is on, so
control falls straight through to `RETURN TRANSID`
[app/cbl/COSGN00C.cbl:98-102]. There is exactly ONE `SEND` on a validation-error
turn, not two — node `SB` above, not node `S`.

---

## Flow B — batch security-file load (`DUSRSECJ`)

### B.0 Trigger

`◐` Operator- or scheduler-submitted job; no trigger condition is stated in the
JCL, which carries only `NOTIFY=&SYSUID` [app/jcl/DUSRSECJ.jcl:1-2]. No other
packet file references it.

### B.1 Steps

1. `●` **PREDEL** `EXEC PGM=IEFBR14`, `DD01 DD
   DSN=AWS.M2.CARDDEMO.USRSEC.PS, DISP=(MOD,DELETE,DELETE)` — creates then
   deletes the flat file, so the next step always starts clean
   [app/jcl/DUSRSECJ.jcl:23-26].
2. `●` **STEP01** `EXEC PGM=IEBGENER`. `SYSUT1 DD *` carries ten in-stream
   credential records [app/jcl/DUSRSECJ.jcl:34-45]. `SYSUT2` creates
   `AWS.M2.CARDDEMO.USRSEC.PS`, `DISP=(NEW,CATLG,DELETE)`,
   `LRECL=80 RECFM=FB DSORG=PS BLKSIZE=0`, `UNIT=SYSAD`,
   `SPACE=(TRK,(10,5),RLSE)` [app/jcl/DUSRSECJ.jcl:46-49]. `SYSIN DD DUMMY`, so
   no record selection or reformatting is applied
   [app/jcl/DUSRSECJ.jcl:52].
3. `●` **STEP02** `EXEC PGM=IDCAMS`:
   `DELETE AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`; `SET MAXCC = 0`;
   `DEFINE CLUSTER (… KEYS(8,0) RECORDSIZE(80,80) REUSE INDEXED TRACKS(45,15)
   FREESPACE(10,15) CISZ(8192))` with `DATA(NAME(…KSDS.DAT))` and
   `INDEX(NAME(…KSDS.IDX))` [app/jcl/DUSRSECJ.jcl:58-73].
4. `●` **STEP03** `EXEC PGM=IDCAMS`, `IN DD …USRSEC.PS,DISP=SHR`,
   `OUT DD …USRSEC.VSAM.KSDS,DISP=SHR`, `REPRO INFILE(IN) OUTFILE(OUT)`
   [app/jcl/DUSRSECJ.jcl:80-88].

### B.2 Persisted effect

`●` `AWS.M2.CARDDEMO.USRSEC.PS` is (re)created holding the ten 80-byte
credential records [app/jcl/DUSRSECJ.jcl:34-49].
`●` `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` is deleted, redefined and reloaded with
exactly those ten records, keyed on `SEC-USR-ID`
[app/jcl/DUSRSECJ.jcl:62-73], [app/jcl/DUSRSECJ.jcl:87],
[app/cpy/CSUSR01Y.cpy:18].
`◐` This is the file `COSGN00C` reads as `USRSEC  `
[app/cbl/COSGN00C.cbl:39], [app/cbl/COSGN00C.cbl:211-212] — inferred by name
and geometry, not proven in this packet.
`●` Re-running the job therefore RESETS the entire user population to the
seeded list [app/jcl/DUSRSECJ.jcl:62-73].
`▲ anomaly-candidate: no step is conditioned on an earlier step's return code —
STEP03 REPROs even if the DEFINE failed [app/jcl/DUSRSECJ.jcl:23-88]; and no
step closes or reopens the CICS file around the delete/redefine
[app/jcl/DUSRSECJ.jcl:58-88].`

### B.3 Mermaid — Flow B

```mermaid
flowchart TD
    J["DUSRSECJ submitted\n'DEF USRSEC FILE'\n[app/jcl/DUSRSECJ.jcl:1-2]"] --> P["PREDEL: IEFBR14\nDISP=(MOD,DELETE,DELETE) on USRSEC.PS\n[app/jcl/DUSRSECJ.jcl:23-26]"]
    P --> S1["STEP01: IEBGENER\nSYSUT1 = 10 in-stream records,\nclear-text passwords\n[app/jcl/DUSRSECJ.jcl:32-45]"]
    S1 --> PS["AWS.M2.CARDDEMO.USRSEC.PS\nLRECL=80 RECFM=FB\n[app/jcl/DUSRSECJ.jcl:46-49]"]
    PS --> S2["STEP02: IDCAMS\nDELETE / SET MAXCC=0 / DEFINE CLUSTER\nKEYS(8,0) RECORDSIZE(80,80) REUSE\n[app/jcl/DUSRSECJ.jcl:58-73]"]
    S2 --> KS["AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS\n(+ .DAT / .IDX)\n[app/jcl/DUSRSECJ.jcl:64-73]"]
    PS --> S3["STEP03: IDCAMS\nREPRO INFILE(IN) OUTFILE(OUT)\n[app/jcl/DUSRSECJ.jcl:80-88]"]
    KS --> S3
    S3 --> LOADED["KSDS holds the 10 records\nkeyed on SEC-USR-ID\n[app/cpy/CSUSR01Y.cpy:18]"]
    LOADED -.->|"read as CICS file 'USRSEC  ' (inferred)"| RD["EXEC CICS READ in COSGN00C\n[app/cbl/COSGN00C.cbl:211-219]"]
```

---

## Flow C — the cross-flow dependency

`●` Flow A's only data dependency is the file Flow B produces: the credential
compare can only succeed against a record `DUSRSECJ` seeded
[app/jcl/DUSRSECJ.jcl:35-44], [app/cbl/COSGN00C.cbl:223]. `●` There is no
program in this packet that WRITES a user record — no sign-on, no admin screen
here creates, updates or deletes one. The batch job is the sole write path to
the security file inside this unit [app/jcl/DUSRSECJ.jcl:80-88],
[app/cbl/COSGN00C.cbl:211-219].
`○` Whether another program elsewhere in the estate (for instance an admin user
maintenance screen reached through `COADM01C`) also writes `USRSEC` cannot be
determined from this packet.
