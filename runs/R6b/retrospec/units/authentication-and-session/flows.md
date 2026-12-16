# Flows — authentication-and-session

Single-packet unit: full end-to-end flows + algorithm-level Mermaid.
Anchors prove each step; ◐ marks a step deduced from convention (CICS
runtime) rather than read in this unit's source.

## Flow 1 — transaction `CC00` entry, first screen (no commarea) ●

1. Terminal invokes transaction `CC00`; CICS starts `COSGN00C` with
   `EIBCALEN = 0` (no commarea parked on the sign-off or initial start). ◐
   (CICS start semantics) [app/cbl/COSGN00C.cbl:80]
2. `SET ERR-FLG-OFF`; clear `WS-MESSAGE` and `ERRMSGO OF COSGN0AO`.
   [app/cbl/COSGN00C.cbl:75-78]
3. `EIBCALEN = 0` branch: `MOVE LOW-VALUES TO COSGN0AO` (blank the whole
   output half) and `MOVE -1 TO USERIDL OF COSGN0AI` (flag user-ID item
   empty for the upcoming send). [app/cbl/COSGN00C.cbl:80-82]
4. `SEND-SIGNON-SCREEN`: populate header (titles, tran/prog, date, time,
   APPLID, SYSID), put the (empty) message into `ERRMSGO`, `CICS SEND
   MAP('COSGN0A') ... ERASE CURSOR`. [app/cbl/COSGN00C.cbl:145-157]
5. Unconditional tail: `CICS RETURN TRANSID (WS-TRANID) COMMAREA
   (CARDDEMO-COMMAREA)` (`WS-TRANID` = `'CC00'`) — terminal parked on
   `CC00` waiting for input. [app/cbl/COSGN00C.cbl:98-102]
   ◐ The commarea carried here is the as-zeroed initial state of
   `CARDDEMO-COMMAREA` (WS-initialized to zeros/Low-Values via map
   `LOW-VALUES` only touched `COSGN0AO`; commarea itself is all zeros in
   fresh WS), and no field of it has been written yet in this pass.
   [app/cbl/COSGN00C.cbl:81], [app/cbl/COSGN00C.cbl:100]

## Flow 2 — ENTER pressed: credential check and sign-on ●

1. Re-entry, `EIBCALEN > 0`, `EIBAID = DFHENTER`.
   [app/cbl/COSGN00C.cbl:80-87]
2. `CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00')` fills `COSGN0AI`.
   [app/cbl/COSGN00C.cbl:110-115]
3. Empty-field guards (in this order): blank/low `USERIDI` → error screen
   `'Please enter User ID ...'`, cursor to user field, reshow, then fall
   through to step 7's `CICS RETURN` (no read performed). Blank/low
   `PASSWDI` → same with `'Please enter Password ...'`.
   [app/cbl/COSGN00C.cbl:118-130]
   ◐ Note the guard path sets `WS-ERR-FLG = 'Y'`
   [app/cbl/COSGN00C.cbl:119], [app/cbl/COSGN00C.cbl:124] which later
   suppresses the READ via `IF NOT ERR-FLG-ON`
   [app/cbl/COSGN00C.cbl:138-140].
4. Both present: `MOVE FUNCTION UPPER-CASE(USERIDI)` → `WS-USER-ID` and
   `CDEMO-USER-ID`; `MOVE FUNCTION UPPER-CASE(PASSWDI)` → `WS-USER-PWD`.
   [app/cbl/COSGN00C.cbl:132-136]
5. `CICS READ DATASET('USRSEC  ')` keyed on
   `RIDFLD(WS-USER-ID)`, `KEYLENGTH(8)`, `INTO(SEC-USER-DATA)`,
   `LENGTH(80)`. [app/cbl/COSGN00C.cbl:211-219]
6. `EVALUATE WS-RESP-CD`:
   - `0` → compare `SEC-USR-PWD` with `WS-USER-PWD`
     [app/cbl/COSGN00C.cbl:223]:
     - equal → populate commarea
       (`CDEMO-FROM-TRANID 'CC00'`, `CDEMO-FROM-PROGRAM 'COSGN00C'`,
       `CDEMO-USER-ID`, `CDEMO-USER-TYPE ← SEC-USR-TYPE`,
       `CDEMO-PGM-CONTEXT ← 0`/`CDEMO-PGM-ENTER`)
       [app/cbl/COSGN00C.cbl:224-228]; branch on 88 `CDEMO-USRTYP-ADMIN`:
       - `'A'` → `CICS XCTL PROGRAM('COADM01C') COMMAREA(CARDDEMO-COMMAREA)`
         [app/cbl/COSGN00C.cbl:230-234]
       - else → `CICS XCTL PROGRAM('COMEN01C') COMMAREA(CARDDEMO-COMMAREA)`
         [app/cbl/COSGN00C.cbl:235-239]
     - not equal → `'Wrong Password. Try again ...'`, cursor to password,
       reshow, then `CICS RETURN TRANSID('CC00')` with the (stale)
       commarea. [app/cbl/COSGN00C.cbl:241-245], [app/cbl/COSGN00C.cbl:98-102]
   - `13` → `'User not found. Try again ...'`, cursor to user field,
     reshow, `CICS RETURN`. [app/cbl/COSGN00C.cbl:247-251]
   - other → `'Unable to verify the User ...'`, cursor to user field,
     reshow, `CICS RETURN`. [app/cbl/COSGN00C.cbl:252-256]
7. Terminal outcome of a successful pass: the new task (`COADM01C` or
   `COMEN01C`) runs with the commarea; `COSGN00C` remains on the task
   stack. When the child finally issues `CICS RETURN TRANSID('CC00')`,
   this program re-enters at MAIN-PARA with `EIBCALEN > 0` and the
   commarea the child passed. ◐ (CICS XCTL/RETURN task semantics)
   [app/cbl/COSGN00C.cbl:231-239], [app/cbl/COSGN00C.cbl:80]
8. Persisted effect of the unit: **no write**. The only datastore contact
   is the `CICS READ` of the `USRSEC` KSDS
   (`AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, key `SEC-USR-ID`, 80 B), seeded by
   `DUSRSECJ`. [app/cbl/COSGN00C.cbl:211-219],
   [app/jcl/DUSRSECJ.jcl:64-73], [app/jcl/DUSRSECJ.jcl:87]

### Algorithm-level flowchart (sign-on decision path) ●

```mermaid
flowchart TD
    A["EIBCALEN = 0?"] -->|yes| S["blank output half<br/>CURSOR on USERID<br/>SEND MAP COSGN0A"] --> R1["CICS RETURN<br/>TRANSID CC00"]
    A -->|no| B{"EIBAID?"}
    B -->|DFHENTER| RC["CICS RECEIVE<br/>MAP COSGN0A"]
    RC --> G1{"USERIDI<br/>blank/low?"}
    G1 -->|yes| E1["msg: Please enter User ID<br/>cursor USERID"] --> S
    G1 -->|no| G2{"PASSWDI<br/>blank/low?"}
    G2 -->|yes| E2["msg: Please enter Password<br/>cursor PASSWD"] --> S
    G2 -->|no| UC["UPPER-CASE both fields<br/>WS-USER-ID / WS-USER-PWD"]
    UC --> RD["CICS READ USRSEC<br/>key = WS-USER-ID (8 B)"]
    RD --> RS{"RESP?"}
    RS -->|0| CP{"SEC-USR-PWD<br/>= WS-USER-PWD ?"}
    CP -->|yes| CT{"SEC-USR-TYPE<br/>= 'A' ?"}
    CT -->|yes| XA["XCTL COADM01C<br/>commarea set, PGM-CONTEXT=0"]
    CT -->|no| XU["XCTL COMEN01C<br/>commarea set, PGM-CONTEXT=0"]
    CP -->|no| EW["msg: Wrong Password<br/>cursor PASSWD"] --> S
    RS -->|13| EU["msg: User not found<br/>cursor USERID"] --> S
    RS -->|other| ER["msg: Unable to verify<br/>cursor USERID"] --> S
    B -->|DFHPF3| F3["msg: Thank you...<br/>SEND TEXT + RETURN (no TRANSID)"] --> R2["CICS RETURN TRANSID CC00 (second)"]
    B -->|OTHER| IK["msg: Invalid key<br/>reshow with ERRMSG"] --> S
    S --> R1
```

Every node above is anchored in the source lines cited in Flow 1 / Flow 2
(`app/cbl/COSGN00C.cbl`, `app/bms/COSGN00.bms`).

## Flow 3 — F3 (exit) ●

1. Re-entry, `EIBAID = DFHPF3`. [app/cbl/COSGN00C.cbl:88]
2. `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE`
   [app/cbl/COSGN00C.cbl:89], [app/cpy/CSMSG01Y.cpy:18-19]
3. `SEND-PLAIN-TEXT`: `CICS SEND TEXT ... ERASE FREEKB`
   [app/cbl/COSGN00C.cbl:164-169].
4. `CICS RETURN` (no TRANSID) inside `SEND-PLAIN-TEXT`
   [app/cbl/COSGN00C.cbl:171-172].
5. Fall through to MAIN-PARA tail: `CICS RETURN TRANSID('CC00')
   COMMAREA(CARDDEMO-COMMAREA)` [app/cbl/COSGN00C.cbl:98-102].
   ▲ double-RETURN anomaly — see `analysis.md`; the terminal's final
   transaction state after F3 is `CC00` per step 5, but the step-4 RETURN
   had no TRANSID. ◐ (final state per CICS behaviour, not source-readable)
6. Persisted effect: none.

## Flow 4 — invalid key ●

1. Re-entry, `EIBAID` is any value other than `DFHENTER`/`DFHPF3`
   (e.g. PF1..PF13 that the map/terminal maps, DATA key, etc.). ◐
   (CICS AID set) [app/cbl/COSGN00C.cbl:91]
2. `MOVE 'Y' TO WS-ERR-FLG`; `MOVE CCDA-MSG-INVALID-KEY TO WS-MESSAGE`
   [app/cbl/COSGN00C.cbl:92-93], [app/cpy/CSMSG01Y.cpy:20-21]
3. `SEND-SIGNON-SCREEN` → `SEND MAP ... ERASE CURSOR`
   [app/cbl/COSGN00C.cbl:145-157]; the message field shows
   `CCDA-MSG-INVALID-KEY`. [app/cbl/COSGN00C.cbl:149]
4. `CICS RETURN TRANSID('CC00')` tail. [app/cbl/COSGN00C.cbl:98-102]
   Persisted effect: none.

## Flow 5 — seeding the credential store (batch, JCL) ●

1. `PREDEL`/`IEFBR14` deletes `AWS.M2.CARDDEMO.USRSEC.PS` if present.
   [app/jcl/DUSRSECJ.jcl:23-26]
2. `STEP01`/`IEBGENER` writes 10 in-stream rows to
   `AWS.M2.CARDDEMO.USRSEC.PS` — `LRECL=80 RECFM=FB DSORG=PS`
   [app/jcl/DUSRSECJ.jcl:32-49].
   Seed population (all 10 share password `PASSWORD`):
   [app/jcl/DUSRSECJ.jcl:35-44]
   - `ADMIN001` MARGARET GOLD, type `A`
   - `ADMIN002` RUSSELL RUSSELL, type `A`
   - `ADMIN003` RAYMOND WHITMORE, type `A`
   - `ADMIN004` EMMANUEL CASGRAIN, type `A`
   - `ADMIN005` GRANVILLE LACHAPELLE, type `A`
   - `USER0001` LAWRENCE THOMAS, type `U`
   - `USER0002` AJITH KUMAR, type `U`
   - `USER0003` LAURITZ ALME, type `U`
   - `USER0004` AVERARDO MAZZI, type `U`
   - `USER0005` LEE TING, type `U`
3. `STEP02`/`IDCAMS DELETE` (with `SET MAXCC = 0` on a not-exist
   condition) then `DEFINE CLUSTER
   AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS KEYS(8,0)
   RECORDSIZE(80,80) REUSE INDEXED`
   + `DATA ...DAT` + `INDEX ...IDX`.
   [app/jcl/DUSRSECJ.jcl:62-73]
4. `STEP03`/`IDCAMS REPRO INFILE(IN) OUTFILE(OUT)` populates the KSDS
   from the PS; `//IN DISP=SHR` the PS, `//OUT DISP=SHR` the KSDS.
   [app/jcl/DUSRSECJ.jcl:80-88]
5. End state: the online CICS file name `USRSEC  '` (8-char constant in
   `WS-USRSEC-FILE`) resolves (per CICS system mapping, not visible here)
   to `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`. ◐ (CICS FILE definition is in a
   CICS system initialisation table, out of scope for this unit)
   [app/cbl/COSGN00C.cbl:39], [app/cbl/COSGN00C.cbl:212],
   [app/jcl/DUSRSECJ.jcl:64]

## Outbound / inbound call summary ●

- Inbound triggers (into `COSGN00C`): CICS transaction `CC00`; re-entry
  AIDs `DFHENTER`, `DFHPF3`, `OTHER`. [app/cbl/COSGN00C.cbl:80-95]
- Outbound calls: `CICS RECEIVE`, `CICS SEND MAP`, `CICS SEND TEXT`,
  `CICS READ` (USRSEC), `CICS XCTL` (COADM01C, COMEN01C), `CICS ASSIGN`
  (APPLID, SYSID), `CICS RETURN` (with and without TRANSID).
  [app/cbl/COSGN00C.cbl:98-102], [app/cbl/COSGN00C.cbl:110-115],
  [app/cbl/COSGN00C.cbl:151-157], [app/cbl/COSGN00C.cbl:164-169],
  [app/cbl/COSGN00C.cbl:171-172], [app/cbl/COSGN00C.cbl:198-204],
  [app/cbl/COSGN00C.cbl:211-219], [app/cbl/COSGN00C.cbl:231-234],
  [app/cbl/COSGN00C.cbl:235-239]
- Downstream programs (out of scope, not read): `COADM01C`, `COMEN01C`.
  Their commarea field usage cannot be confirmed from this unit.
  (context: app/cbl/COSGN00C.cbl:232,237)
