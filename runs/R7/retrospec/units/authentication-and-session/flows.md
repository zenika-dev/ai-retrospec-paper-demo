# Flows — authentication-and-session

## Transaction flows

This unit owns a single CICS transaction (`CC00`) with one program
(`COSGN00C`). The flow is pseudo-conversational: the program sends a screen,
returns to CICS with a commarea, and is re-invoked when the user presses an
AID key.

---

## Flow 1: Initial sign-on screen (first entry)

**Trigger:** User enters transaction `CC00` in CICS terminal.

1. CICS invokes `COSGN00C` with `EIBCALEN = 0` (no commarea from prior
   conversation). ● [app/cbl/COSGN00C.cbl:80]
2. `MAIN-PARA`: `SET ERR-FLG-OFF TO TRUE`, clear `WS-MESSAGE` and
   `ERRMSGO`. ● [app/cbl/COSGN00C.cbl:75-78]
3. `EIBCALEN = 0` → `MOVE LOW-VALUES TO COSGN0AO` (clear output map),
   `MOVE -1 TO USERIDL OF COSGN0AI` (set cursor to USERID field),
   `PERFORM SEND-SIGNON-SCREEN`. ● [app/cbl/COSGN00C.cbl:80-83]
4. `SEND-SIGNON-SCREEN`: `PERFORM POPULATE-HEADER-INFO` (fills title,
   transaction name, program name, date, time, APPLID, SYSID into map
   output fields), then `MOVE WS-MESSAGE TO ERRMSGO`, then
   `EXEC CICS SEND MAP('COSGN0A') MAPSET('COSGN00') FROM(COSGN0AO) ERASE
   CURSOR`. ● [app/cbl/COSGN00C.cbl:145-157, 177-204]
5. `EXEC CICS RETURN TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA)
   LENGTH(LENGTH OF CARDDEMO-COMMAREA)` — pseudo-conversational return. CICS
   holds the commarea and re-invokes `CC00` when the user presses an AID
   key. ● [app/cbl/COSGN00C.cbl:98-102]

**Persisted effect:** None (screen display only). The commarea is saved by
CICS for the next invocation. ● [app/cbl/COSGN00C.cbl:98-102]

---

## Flow 2: Sign-on with valid credentials (happy path)

**Trigger:** User types user-id and password, presses ENTER (re-entry from
pseudo-conversational RETURN).

1. CICS re-invokes `COSGN00C` with `EIBCALEN > 0` (commarea present),
   `EIBAID = DFHENTER`. ● [app/cbl/COSGN00C.cbl:80, 85-87]
2. `MAIN-PARA` → `EVALUATE EIBAID` → `WHEN DFHENTER` → `PERFORM
   PROCESS-ENTER-KEY`. ● [app/cbl/COSGN00C.cbl:86-87]
3. `PROCESS-ENTER-KEY`: `EXEC CICS RECEIVE MAP('COSGN0A')
   MAPSET('COSGN00')` into `COSGN0AI`. ● [app/cbl/COSGN00C.cbl:110-115]
4. Input validation: `USERIDI` not spaces/low-values, `PASSWDI` not
   spaces/low-values → `CONTINUE`. ● [app/cbl/COSGN00C.cbl:117-130]
5. `MOVE FUNCTION UPPER-CASE(USERIDI OF COSGN0AI) TO WS-USER-ID,
   CDEMO-USER-ID` — upper-case user-id into both local var and commarea.
   `MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD` —
   upper-case password into local var. ● [app/cbl/COSGN00C.cbl:132-136]
6. `IF NOT ERR-FLG-ON PERFORM READ-USER-SEC-FILE`.
   ● [app/cbl/COSGN00C.cbl:138-140]
7. `READ-USER-SEC-FILE`: `EXEC CICS READ DATASET('USRSEC')
   INTO(SEC-USER-DATA) RIDFLD(WS-USER-ID) KEYLENGTH(8)` — read the VSAM
   record by user-id key. ● [app/cbl/COSGN00C.cbl:211-219]
8. `EVALUATE WS-RESP-CD WHEN 0` (read succeeded):
   ● [app/cbl/COSGN00C.cbl:221-222]
9. `IF SEC-USR-PWD = WS-USER-PWD` (password match):
   ● [app/cbl/COSGN00C.cbl:223]
10. Populate commarea identity: `CDEMO-FROM-TRANID = 'CC00'`,
    `CDEMO-FROM-PROGRAM = 'COSGN00C'`, `CDEMO-USER-ID = WS-USER-ID`,
    `CDEMO-USER-TYPE = SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT = 0`.
    ● [app/cbl/COSGN00C.cbl:224-228]
11. `IF CDEMO-USRTYP-ADMIN` (SEC-USR-TYPE = 'A'):
    `EXEC CICS XCTL PROGRAM('COADM01C') COMMAREA(CARDDEMO-COMMAREA)` —
    transfer to admin menu. ● [app/cbl/COSGN00C.cbl:230-234]
12. `ELSE` (non-admin): `EXEC CICS XCTL PROGRAM('COMEN01C')
    COMMAREA(CARDDEMO-COMMAREA)` — transfer to user menu.
    ● [app/cbl/COSGN00C.cbl:235-239]

**Persisted effect:** `CARDDEMO-COMMAREA` is populated with authenticated
identity and passed to the downstream menu program via XCTL. The USRSEC
file is read-only (no update). ● [app/cbl/COSGN00C.cbl:224-239]

**Note:** After XCTL, control does NOT return to `COSGN00C`. The
`CICS RETURN` at line 98 is never reached on this path. The XCTL'd program
(`COADM01C` or `COMEN01C`) owns the conversation from this point.
● [app/cbl/COSGN00C.cbl:231-239, 98-102]

---

## Flow 3: Sign-on with empty User ID

**Trigger:** User presses ENTER with blank USERID field.

1-3. Same as Flow 2 steps 1-3 (re-entry, RECEIVE).
4. `EVALUATE TRUE`: `USERIDI OF COSGN0AI = SPACES OR LOW-VALUES` → set
   `WS-ERR-FLG = 'Y'`, message `'Please enter User ID ...'`, cursor to
   `USERIDL`, `PERFORM SEND-SIGNON-SCREEN`. ● [app/cbl/COSGN00C.cbl:118-122]
5. `SEND-SIGNON-SCREEN` → `POPULATE-HEADER-INFO` → `CICS SEND` with error
   message and cursor on USERID. ● [app/cbl/COSGN00C.cbl:145-157]
6. Falls through to `CICS RETURN TRANSID('CC00') COMMAREA(CARDDEMO-COMMAREA)`
   — pseudo-conversational return, waits for next AID key.
   ● [app/cbl/COSGN00C.cbl:98-102]

**Persisted effect:** None (screen re-display with error message).

---

## Flow 4: Sign-on with empty Password

**Trigger:** User enters user-id but leaves password blank, presses ENTER.

1-3. Same as Flow 2 steps 1-3.
4. `EVALUATE TRUE`: `USERIDI` not spaces (passes), then `PASSWDI OF
   COSGN0AI = SPACES OR LOW-VALUES` → set `WS-ERR-FLG = 'Y'`, message
   `'Please enter Password ...'`, cursor to `PASSWDL`, `PERFORM
   SEND-SIGNON-SCREEN`. ● [app/cbl/COSGN00C.cbl:123-127]
5-6. Same as Flow 3 steps 5-6.

**Persisted effect:** None.

---

## Flow 5: Sign-on with wrong password

**Trigger:** User enters valid user-id but wrong password, presses ENTER.

1-7. Same as Flow 2 steps 1-7 (RECEIVE, validation, upper-case, CICS READ).
8. `WS-RESP-CD = 0` (record found). ● [app/cbl/COSGN00C.cbl:221-222]
9. `SEC-USR-PWD ≠ WS-USER-PWD` (password mismatch): message `'Wrong
   Password. Try again ...'`, cursor to `PASSWDL`, `PERFORM
   SEND-SIGNON-SCREEN`. ● [app/cbl/COSGN00C.cbl:241-246]
10. Falls through to `CICS RETURN TRANSID('CC00')`.
    ● [app/cbl/COSGN00C.cbl:98-102]

**Persisted effect:** None (screen re-display with error message).

---

## Flow 6: Sign-on with unknown user-id

**Trigger:** User enters a user-id not in the USRSEC file, presses ENTER.

1-7. Same as Flow 2 steps 1-7.
8. `WS-RESP-CD = 13` (not found): set `WS-ERR-FLG = 'Y'`, message `'User
   not found. Try again ...'`, cursor to `USERIDL`, `PERFORM
   SEND-SIGNON-SCREEN`. ● [app/cbl/COSGN00C.cbl:247-251]
9. Falls through to `CICS RETURN TRANSID('CC00')`.
   ● [app/cbl/COSGN00C.cbl:98-102]

**Persisted effect:** None.

---

## Flow 7: CICS READ error (other than not-found)

**Trigger:** User enters user-id, CICS READ fails with a response code other
than 0 or 13 (e.g., file not open, I/O error).

1-7. Same as Flow 2 steps 1-7.
8. `WS-RESP-CD` is neither 0 nor 13 (`WHEN OTHER`): set `WS-ERR-FLG = 'Y'`,
   message `'Unable to verify the User ...'`, cursor to `USERIDL`,
   `PERFORM SEND-SIGNON-SCREEN`. ● [app/cbl/COSGN00C.cbl:252-257]
9. Falls through to `CICS RETURN TRANSID('CC00')`.
   ● [app/cbl/COSGN00C.cbl:98-102]

**Persisted effect:** None.

---

## Flow 8: PF3 — exit

**Trigger:** User presses PF3 on the sign-on screen.

1. CICS re-invokes `COSGN00C` with `EIBCALEN > 0`, `EIBAID = DFHPF3`.
   ● [app/cbl/COSGN00C.cbl:85, 88]
2. `EVALUATE EIBAID WHEN DFHPF3`: `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE`,
   `PERFORM SEND-PLAIN-TEXT`. ● [app/cbl/COSGN00C.cbl:88-90]
3. `SEND-PLAIN-TEXT`: `EXEC CICS SEND TEXT FROM(WS-MESSAGE) ERASE FREEKB`,
   then `EXEC CICS RETURN` (no TRANSID — conversation terminates).
   ● [app/cbl/COSGN00C.cbl:162-172]

**Persisted effect:** None. Conversation ends. No commarea is returned.

---

## Flow 9: Invalid AID key

**Trigger:** User presses an AID key other than ENTER or PF3 (e.g., PF1,
PF5, CLEAR).

1. CICS re-invokes `COSGN00C` with `EIBCALEN > 0`, `EIBAID` is not
   `DFHENTER` or `DFHPF3`. ● [app/cbl/COSGN00C.cbl:85, 91]
2. `EVALUATE EIBAID WHEN OTHER`: set `WS-ERR-FLG = 'Y'`,
   `MOVE CCDA-MSG-INVALID-KEY TO WS-MESSAGE`, `PERFORM SEND-SIGNON-SCREEN`.
   ● [app/cbl/COSGN00C.cbl:91-94]
3. Falls through to `CICS RETURN TRANSID('CC00')`.
   ● [app/cbl/COSGN00C.cbl:98-102]

**Persisted effect:** None (screen re-display with "Invalid key" message).

---

## Abend path

There is **no abend path** in this unit. `COSGN00C` handles all error
conditions (invalid input, credential failures, CICS READ errors) by
re-displaying the sign-on screen with an error message. No `EXEC CICS
ABEND`, no `CALL CEE3ABD`, no `HANDLE ABEND` is present. Unlike the batch
programs in other units that call `CEE3ABD` on file errors, this online
program treats all failures as recoverable user-facing errors.
● [app/cbl/COSGN00C.cbl:1-260]

---

## Mermaid flowchart — sign-on critical path

```mermaid
flowchart TD
    A["CC00 transaction\nEIBCALEN = 0"] --> B["Clear error flag & message\nMOVE LOW-VALUES to COSGN0AO\nCursor → USERIDL"]
    B --> C["SEND-SIGNON-SCREEN\nPOPULATE-HEADER-INFO\nCICS SEND MAP + ERASE CURSOR"]
    C --> D["CICS RETURN TRANSID=CC00\nCOMMAREA=CARDDEMO-COMMAREA\npseudo-conversational wait"]
    D --> E{"User presses AID key\nEIBCALEN > 0"}

    E -->|ENTER| F["PROCESS-ENTER-KEY\nCICS RECEIVE MAP into COSGN0AI"]
    E -->|PF3| G["SEND-PLAIN-TEXT\nCCDA-MSG-THANK-YOU\nCICS SEND TEXT + RETURN\nconversation ends"]
    E -->|Other| H["ERR-FLG = Y\nCCDA-MSG-INVALID-KEY\nSEND-SIGNON-SCREEN → D"]

    F --> I{"USERIDI = spaces\nor low-values?"}
    I -->|Yes| J["ERR-FLG = Y\n'Please enter User ID ...'\nCursor → USERIDL\nSEND-SIGNON-SCREEN → D"]
    I -->|No| K{"PASSWDI = spaces\nor low-values?"}
    K -->|Yes| L["ERR-FLG = Y\n'Please enter Password ...'\nCursor → PASSWDL\nSEND-SIGNON-SCREEN → D"]
    K -->|No| M["UPPER-CASE(USERIDI) → WS-USER-ID, CDEMO-USER-ID\nUPPER-CASE(PASSWDI) → WS-USER-PWD"]

    M --> N["CICS READ USRSEC\nRIDFLD = WS-USER-ID\nKEYLENGTH = 8\nINTO = SEC-USER-DATA"]

    N --> O{"WS-RESP-CD"}
    O -->|0| P{"SEC-USR-PWD = WS-USER-PWD?"}
    O -->|13| Q["ERR-FLG = Y\n'User not found. Try again ...'\nCursor → USERIDL\nSEND-SIGNON-SCREEN → D"]
    O -->|Other| R["ERR-FLG = Y\n'Unable to verify the User ...'\nCursor → USERIDL\nSEND-SIGNON-SCREEN → D"]

    P -->|Yes| S["Populate COMMAREA:\nFROM-TRANID = CC00\nFROM-PROGRAM = COSGN00C\nUSER-ID = WS-USER-ID\nUSER-TYPE = SEC-USR-TYPE\nPGM-CONTEXT = 0"]
    P -->|No| T["'Wrong Password. Try again ...'\nCursor → PASSWDL\nSEND-SIGNON-SCREEN → D"]

    S --> U{"CDEMO-USRTYP-ADMIN?\nUSER-TYPE = 'A'?"}
    U -->|Yes| V["CICS XCTL PROGRAM=COADM01C\nCOMMAREA=CARDDEMO-COMMAREA\n→ admin menu"]
    U -->|No| W["CICS XCTL PROGRAM=COMEN01C\nCOMMAREA=CARDDEMO-COMMAREA\n→ user menu"]
```

● All decision nodes and branches anchored in
[app/cbl/COSGN00C.cbl:73-257].

---

## Call graph (outgoing)

```
COSGN00C (transaction CC00)
├── CICS RECEIVE MAP(COSGN0A) MAPSET(COSGN00)          [app/cbl/COSGN00C.cbl:110-115]
├── CICS SEND MAP(COSGN0A) MAPSET(COSGN00)              [app/cbl/COSGN00C.cbl:151-157]
├── CICS SEND TEXT                                     [app/cbl/COSGN00C.cbl:164-169]
├── CICS RETURN TRANSID(CC00) COMMAREA(...)             [app/cbl/COSGN00C.cbl:98-102]
├── CICS RETURN (no TRANSID, on PF3 exit)               [app/cbl/COSGN00C.cbl:171-172]
├── CICS READ DATASET(USRSEC) INTO(SEC-USER-DATA)       [app/cbl/COSGN00C.cbl:211-219]
├── CICS ASSIGN APPLID(...)                             [app/cbl/COSGN00C.cbl:198-200]
├── CICS ASSIGN SYSID(...)                              [app/cbl/COSGN00C.cbl:202-204]
├── CICS XCTL PROGRAM(COADM01C) COMMAREA(...)           [app/cbl/COSGN00C.cbl:231-234]
└── CICS XCTL PROGRAM(COMEN01C) COMMAREA(...)           [app/cbl/COSGN00C.cbl:236-239]
```

No inbound calls — `COSGN00C` is an entry point (invoked by transaction
`CC00`). ● [app/cbl/COSGN00C.cbl:37, 99]
