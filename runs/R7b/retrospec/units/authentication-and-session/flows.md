# Flows — authentication-and-session

## Flow 1: Sign-on (initial entry)

**Trigger:** User enters transaction ID `CC00` at a CICS terminal (no commarea
present, `EIBCALEN = 0`). ● [app/cbl/COSGN00C.cbl:37, 80].

**Steps:**
1. `SET ERR-FLG-OFF`, clear `WS-MESSAGE` and `ERRMSGO`.
   ● [app/cbl/COSGN00C.cbl:75-78].
2. `EIBCALEN = 0` → `MOVE LOW-VALUES TO COSGN0AO`, cursor to `USERIDL`,
   `PERFORM SEND-SIGNON-SCREEN`. ● [app/cbl/COSGN00C.cbl:80-83].
3. `SEND-SIGNON-SCREEN` → `POPULATE-HEADER-INFO` (date, time, APPLID, SYSID,
   titles, transid, pgmname), then `EXEC CICS SEND MAP('COSGN0A') FROM(COSGN0AO)
   ERASE CURSOR`. ● [app/cbl/COSGN00C.cbl:145-157, 177-204].
4. `EXEC CICS RETURN TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA)
   LENGTH(...)`. ● [app/cbl/COSGN00C.cbl:98-102].

**Persisted effect:** None — the screen is sent and the program returns
control to CICS, waiting for the user to enter credentials and press a key.

```mermaid
flowchart TD
    A["User enters transid CC00<br/>EIBCALEN = 0"] --> B["SET ERR-FLG-OFF<br/>Clear WS-MESSAGE, ERRMSGO"]
    B --> C["MOVE LOW-VALUES TO COSGN0AO<br/>Cursor → USERIDL (-1)"]
    C --> D["SEND-SIGNON-SCREEN<br/>POPULATE-HEADER-INFO<br/>CICS SEND MAP COSGN0A ERASE CURSOR"]
    D --> E["CICS RETURN TRANSID=CC00<br/>COMMAREA=CARDDEMO-COMMAREA"]
```

## Flow 2: Sign-on credential check (Enter key)

**Trigger:** User presses Enter after typing User ID and Password
(`EIBCALEN > 0`, `EIBAID = DFHENTER`). ● [app/cbl/COSGN00C.cbl:85-87].

**Steps:**
1. `PROCESS-ENTER-KEY`: `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00')`.
   ● [app/cbl/COSGN00C.cbl:110-115].
2. **Validate input:**
   - `USERIDI` blank → error "Please enter User ID ...", re-send.
     ● [app/cbl/COSGN00C.cbl:118-122].
   - `PASSWDI` blank → error "Please enter Password ...", re-send.
     ● [app/cbl/COSGN00C.cbl:123-127].
3. **Normalise:** `FUNCTION UPPER-CASE` on both `USERIDI` → `WS-USER-ID` and
   `CDEMO-USER-ID`; `PASSWDI` → `WS-USER-PWD`. ● [app/cbl/COSGN00C.cbl:132-136].
4. If no error → `READ-USER-SEC-FILE`. ● [app/cbl/COSGN00C.cbl:138-140].
5. **`READ-USER-SEC-FILE`:** `EXEC CICS READ DATASET('USRSEC') INTO(SEC-USER-DATA)
   RIDFLD(WS-USER-ID)`. ● [app/cbl/COSGN00C.cbl:211-219].
6. **Evaluate `WS-RESP-CD`:**
   - **0 (found):** Compare `SEC-USR-PWD` vs `WS-USER-PWD`.
     ● [app/cbl/COSGN00C.cbl:222-223].
     - **Match:** Populate commarea (`CDEMO-FROM-TRANID`, `CDEMO-FROM-PROGRAM`,
       `CDEMO-USER-ID`, `CDEMO-USER-TYPE`, `CDEMO-PGM-CONTEXT=0`).
       ● [app/cbl/COSGN00C.cbl:224-228].
       - `CDEMO-USRTYP-ADMIN` → `XCTL PROGRAM('COADM01C')`.
         ● [app/cbl/COSGN00C.cbl:230-234].
       - Else → `XCTL PROGRAM('COMEN01C')`.
         ● [app/cbl/COSGN00C.cbl:235-240].
     - **No match:** Error "Wrong Password. Try again ...", re-send.
       ● [app/cbl/COSGN00C.cbl:241-245].
   - **13 (not found):** Error "User not found. Try again ...", re-send.
     ● [app/cbl/COSGN00C.cbl:247-251].
   - **Other:** Error "Unable to verify the User ...", re-send.
     ● [app/cbl/COSGN00C.cbl:252-256].
7. If not XCTL'd (error paths), falls through to `EXEC CICS RETURN
   TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA)`.
   ● [app/cbl/COSGN00C.cbl:98-102].

**Persisted effect:** On success, the `CARDDEMO-COMMAREA` is populated with
the authenticated user's identity and type, and control transfers (XCTL) to
the menu program. The USRSEC VSAM file is read-only (no write).

```mermaid
flowchart TD
    A["User presses ENTER<br/>EIBCALEN > 0, EIBAID = DFHENTER"] --> B["CICS RECEIVE MAP COSGN0A"]
    B --> C{"USERIDI blank?"}
    C -- Yes --> E1["Error: Please enter User ID<br/>Cursor → USERIDL<br/>SEND-SIGNON-SCREEN"]
    C -- No --> D{"PASSWDI blank?"}
    D -- Yes --> E2["Error: Please enter Password<br/>Cursor → PASSWDL<br/>SEND-SIGNON-SCREEN"]
    D -- No --> F["UPPER-CASE → WS-USER-ID, WS-USER-PWD<br/>UPPER-CASE → CDEMO-USER-ID"]
    F --> G["CICS READ USRSEC<br/>RIDFLD=WS-USER-ID<br/>INTO=SEC-USER-DATA"]
    G --> H{"WS-RESP-CD"}
    H -- "0 (found)" --> I{"SEC-USR-PWD = WS-USER-PWD?"}
    I -- Yes --> J["Populate COMMAREA:<br/>FROM-TRANID=CC00<br/>FROM-PROGRAM=COSGN00C<br/>USER-ID, USER-TYPE, PGM-CONTEXT=0"]
    J --> K{"CDEMO-USRTYP-ADMIN?"}
    K -- Yes --> L["XCTL PROGRAM=COADM01C<br/>COMMAREA=CARDDEMO-COMMAREA"]
    K -- No --> M["XCTL PROGRAM=COMEN01C<br/>COMMAREA=CARDDEMO-COMMAREA"]
    I -- No --> E3["Error: Wrong Password<br/>Cursor → PASSWDL<br/>SEND-SIGNON-SCREEN"]
    H -- "13 (not found)" --> E4["Error: User not found<br/>Cursor → USERIDL<br/>SEND-SIGNON-SCREEN"]
    H -- "Other" --> E5["Error: Unable to verify<br/>Cursor → USERIDL<br/>SEND-SIGNON-SCREEN"]
    E1 --> R["CICS RETURN TRANSID=CC00<br/>COMMAREA=CARDDEMO-COMMAREA"]
    E2 --> R
    E3 --> R
    E4 --> R
    E5 --> R
```

## Flow 3: Exit (PF3)

**Trigger:** User presses PF3 (`EIBCALEN > 0`, `EIBAID = DFHPF3`).
● [app/cbl/COSGN00C.cbl:88-90].

**Steps:**
1. `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE`.
   ● [app/cbl/COSGN00C.cbl:89].
2. `PERFORM SEND-PLAIN-TEXT`: `EXEC CICS SEND TEXT FROM(WS-MESSAGE) ERASE
   FREEKB`. ● [app/cbl/COSGN00C.cbl:164-169].
3. `EXEC CICS RETURN` (bare — no TRANSID, terminates the pseudo-conversational
   loop). ● [app/cbl/COSGN00C.cbl:171-172].

**Persisted effect:** None. The terminal is freed and the session ends.

## Flow 4: Invalid key

**Trigger:** User presses any key other than Enter or PF3 (`EIBCALEN > 0`).
● [app/cbl/COSGN00C.cbl:91-94].

**Steps:**
1. `MOVE 'Y' TO WS-ERR-FLG`.
2. `MOVE CCDA-MSG-INVALID-KEY TO WS-MESSAGE`.
3. `PERFORM SEND-SIGNON-SCREEN`.
4. Falls through to `CICS RETURN TRANSID('CC00')`.

**Persisted effect:** None — screen re-sent with error message.

## Flow 5: USRSEC file provisioning (JCL DUSRSECJ)

**Trigger:** Batch job submission of `DUSRSECJ`. ● [app/jcl/DUSRSECJ.jcl:1].

**Steps:**
1. `PREDEL` (IEFBR14): delete existing `AWS.M2.CARDDEMO.USRSEC.PS`.
   ● [app/jcl/DUSRSECJ.jcl:23-26].
2. `STEP01` (IEBGENER): create PS file from 10 in-stream user records.
   ● [app/jcl/DUSRSECJ.jcl:32-49].
3. `STEP02` (IDCAMS): `DEFINE CLUSTER` for `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`
   (KSDS, KEYS(8,0), RECORDSIZE(80,80)).
   ● [app/jcl/DUSRSECJ.jcl:58-73].
4. `STEP03` (IDCAMS): `REPRO` from PS to VSAM KSDS.
   ● [app/jcl/DUSRSECJ.jcl:80-88].

**Persisted effect:** The VSAM KSDS `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` is
created and loaded with 10 user records (5 admins, 5 users).

## Calls in/out summary

### Incoming calls (triggers)

- CICS transaction `CC00` (transid `WS-TRANID`) — terminal user enters it or
  pseudo-conversational RETURN re-invokes it. ● [app/cbl/COSGN00C.cbl:37, 99].

### Outgoing calls (from COSGN00C)

- `XCTL PROGRAM('COADM01C')` — admin menu, on successful admin sign-on.
  ● [app/cbl/COSGN00C.cbl:231-234].
- `XCTL PROGRAM('COMEN01C')` — user menu, on successful non-admin sign-on.
  ● [app/cbl/COSGN00C.cbl:236-239].
- `CICS READ` of file `USRSEC` — credential lookup.
  ● [app/cbl/COSGN00C.cbl:211-219].
- `CICS ASSIGN APPLID` / `CICS ASSIGN SYSID` — for screen display only.
  ● [app/cbl/COSGN00C.cbl:198-204].

### Data persistence

- **Read:** `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (via CICS file `USRSEC`).
  ● [app/cbl/COSGN00C.cbl:211-219].
- **Write:** None. COSGN00C does not write to any file or queue.
  ● (absence of WRITE/REWRITE/ADD/UPDATE commands in COSGN00C.cbl — full
  read confirms no persistence writes).
- **Commarea:** `CARDDEMO-COMMAREA` is populated and passed to `XCTL`/`RETURN`.
  ● [app/cbl/COSGN00C.cbl:100-101, 233, 238].
