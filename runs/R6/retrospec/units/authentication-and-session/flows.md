# authentication-and-session — flows

Single-packet unit: full flows (trigger → steps → persisted effect) plus a Mermaid
flowchart of the critical path at algorithm level. Anchors point into this unit's files.

## Flow 1 — First invocation (blank sign-on screen)

- Trigger: operator signs on / program invoked with no commarea (`EIBCALEN = 0`)
  [app/cbl/COSGN00C.cbl:80].
- Steps: `SET ERR-FLG-OFF`, blank `WS-MESSAGE` + map `ERRMSGO`
  [app/cbl/COSGN00C.cbl:75-78]; `MOVE LOW-VALUES TO COSGN0AO`;
  `MOVE -1 TO USERIDL OF COSGN0AI` (cursor lands on the user-id field)
  [app/cbl/COSGN00C.cbl:81-82]; `PERFORM SEND-SIGNON-SCREEN` → `POPULATE-HEADER-INFO`
  (CURRENT-DATE, titles, APPLID/SYSID) then `CICS SEND MAP ... ERASE CURSOR`
  [app/cbl/COSGN00C.cbl:83, 145-157]. Then `CICS RETURN TRANSID('CC00')`
  [app/cbl/COSGN00C.cbl:98-99].
- Persisted effect: none (screen only). The commarea is returned but unpopulated
  (it was never `SET` for this path; `CDEMO-CUSTOMER-INFO` etc. hold initial
  contents) [app/cbl/COSGN00C.cbl:100-101]. ◐

## Flow 2 — ENTER key: credential check and role dispatch (the security core)

- Trigger: operator presses ENTER (`EIBAID = DFHENTER`)
  [app/cbl/COSGN00C.cbl:86-87].
- Steps:
  1. `CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00')`
     [app/cbl/COSGN00C.cbl:110-115].
  2. Guard blank user-id / blank password, re-focus + re-send on failure
     [app/cbl/COSGN00C.cbl:117-130].
  3. `UPPER-CASE` both fields into `WS-USER-ID` (+`CDEMO-USER-ID`) and
     `WS-USER-PWD` [app/cbl/COSGN00C.cbl:132-136].
  4. `CICS READ DATASET('USRSEC') RIDFLD(WS-USER-ID) KEYLENGTH(8)`
     [app/cbl/COSGN00C.cbl:211-219].
  5. `EVALUATE WS-RESP-CD`:
     - `0` + `SEC-USR-PWD = WS-USER-PWD`: populate identity commarea (FROM-TRANID,
       FROM-PROGRAM, USER-ID, USER-TYPE, PGM-CONTEXT=0)
       [app/cbl/COSGN00C.cbl:222-228]; then role dispatch
       `CDEMO-USRTYP-ADMIN ? XCTL COADM01C : XCTL COMEN01C` (one-way, commarea passed)
       [app/cbl/COSGN00C.cbl:230-240].
     - `0` + password mismatch → 'Wrong Password', re-focus password, re-send
       [app/cbl/COSGN00C.cbl:241-246].
     - `13` → 'User not found', re-focus user-id, re-send
       [app/cbl/COSGN00C.cbl:247-251].
     - other → 'Unable to verify the User', re-focus user-id, re-send
       [app/cbl/COSGN00C.cbl:252-256].
- Persisted effect: **no file is written or rewritten by this unit** — the unit only
  READS `USRSEC` [app/cbl/COSGN00C.cbl:211-219]. The persisted effect of a successful
  sign-on is the hand-off of the identity commarea to `COADM01C`/`COMEN01C` (targets
  outside this packet; what they persist is out of scope) ◐.

## Flow 3 — PF3 (exit)

- Trigger: `EIBAID = DFHPF3` [app/cbl/COSGN00C.cbl:88-90].
- Steps: `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE`; `SEND-PLAIN-TEXT` =
  `CICS SEND TEXT ... ERASE FREEKB` then a bare `CICS RETURN`
  [app/cbl/COSGN00C.cbl:89-90, 162-172].
- Persisted effect: none.

## Flow 4 — any other key

- Trigger: `EIBAID WHEN OTHER` [app/cbl/COSGN00C.cbl:91-94].
- Steps: set error flag, `MOVE CCDA-MSG-INVALID-KEY TO WS-MESSAGE`,
  `SEND-SIGNON-SCREEN` [app/cbl/COSGN00C.cbl:92-94].
- Persisted effect: none.

## Upstream data provisioning (batch, not online)

The `USRSEC` store the flow above reads is provisioned by `DUSRSECJ`:
inline seed rows → `USRSEC.PS` (IEBGENER) → KSDS DEFINE (IDCAMS) → PS→VSAM COPY
(IDCAMS). [app/jcl/DUSRSECJ.jcl:32-49, 58-73, 80-88]. Persisted effect: the 10-row
credential file (5 admin / 5 user, shared password `PASSWORD`)
[app/jcl/DUSRSECJ.jcl:35-44]. ●

## Critical-path flowchart (algorithm level)

```mermaid
flowchart TD
    A[transaction start] --> B{EIBCALEN = 0?}
    B -- yes --> C["blank commarea, cursor on USERID<br/>SEND MAP, RETURN 'CC00'"]
    B -- no --> D{EIBAID}
    D -- PF3 --> E["'Thank you', SEND TEXT, RETURN"]
    D -- other --> F["'Invalid key', SEND MAP"]
    D -- ENTER --> G[RECEIVE map]
    G --> H{USERID blank?}
    H -- yes --> I["'Please enter User ID', re-focus USERID, SEND MAP"]
    H -- no --> J{PASSWD blank?}
    J -- yes --> K["'Please enter Password', re-focus PASSWD, SEND MAP"]
    J -- no --> L["UPPER-CASE USERID & PASSWD<br/>identity -> CDEMO-USER-ID / WS-USER-PWD"]
    L --> M["CICS READ USRSEC by USERID (8-char key)"]
    M --> N{RESP-CODE}
    N -- 0 --> O{SEC-USR-PWD = WS-USER-PWD?}
    O -- no --> P["'Wrong Password', re-focus PASSWD, SEND MAP"]
    O -- yes --> Q["identity -> commarea (user-id, type, context=enter)"]
    N -- 13 --> R["'User not found', re-focus USERID, SEND MAP"]
    N -- other --> S["'Unable to verify the User', re-focus USERID, SEND MAP"]
    Q --> T{CDEMO-USRTYP-ADMIN?}
    T -- yes --> U["one-way XCTL COADM01C (admin menu)"]
    T -- no --> V["one-way XCTL COMEN01C (user menu)"]
```
