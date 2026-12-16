# Analysis — authentication-and-session

## Unit role

The authentication-and-session unit implements the sign-on screen for the
CardDemo CICS application. It validates a user-entered User ID and Password
against a VSAM user-security file, populates a shared communication area
(commarea) with the authenticated user's identity and type, and transfers
control to either the admin menu (`COADM01C`) or the user menu (`COMEN01C`)
based on the user type. ● [app/cbl/COSGN00C.cbl:5] (program function), ● [app/cbl/COSGN00C.cbl:222-240] (credential check and dispatch).

## Program: COSGN00C.cbl — sign-on screen handler

### Role

`COSGN00C` is a CICS pseudo-conversational COBOL program identified by transid
`CC00`. It handles the CardDemo sign-on screen (map `COSGN0A`, mapset
`COSGN00`). ● [app/cbl/COSGN00C.cbl:36-37] (WS-PGMNAME, WS-TRANID), ● [app/bms/COSGN00.bms:26-28] (map COSGN0A, 24×80).

### Main algorithm (numbered steps)

1. **Initialise.** `SET ERR-FLG-OFF TO TRUE`; clear `WS-MESSAGE` and
   `ERRMSGO OF COSGN0AO`. ● [app/cbl/COSGN00C.cbl:75-78].

2. **Determine first-entry vs. re-entry.** If `EIBCALEN = 0` (no commarea —
   first invocation): move `LOW-VALUES` to `COSGN0AO`, set cursor to the
   `USERID` field (`MOVE -1 TO USERIDL OF COSGN0AI`), and `SEND-SIGNON-SCREEN`.
   Otherwise evaluate `EIBAID`. ● [app/cbl/COSGN00C.cbl:80-96].

3. **Handle attention identifiers.**
   - `DFHENTER` → `PERFORM PROCESS-ENTER-KEY`. ● [app/cbl/COSGN00C.cbl:86-87].
   - `DFHPF3` → load `CCDA-MSG-THANK-YOU` into `WS-MESSAGE` and
     `PERFORM SEND-PLAIN-TEXT` (exits the application with a thank-you text).
     ● [app/cbl/COSGN00C.cbl:88-90].
   - Any other key → set error flag, load `CCDA-MSG-INVALID-KEY`, re-send the
     sign-on screen. ● [app/cbl/COSGN00C.cbl:91-94].

4. **`PROCESS-ENTER-KEY`: receive the map and validate input.**
   a. `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00')` with `RESP`/`RESP2`.
      ● [app/cbl/COSGN00C.cbl:110-115].
   b. **Input validation:**
      - If `USERIDI OF COSGN0AI` is spaces or low-values → error
        *"Please enter User ID ..."*, set cursor to `USERIDL`, re-send screen.
        ● [app/cbl/COSGN00C.cbl:118-122].
      - If `PASSWDI OF COSGN0AI` is spaces or low-values → error
        *"Please enter Password ..."*, set cursor to `PASSWDL`, re-send screen.
        ● [app/cbl/COSGN00C.cbl:123-127].
      - Otherwise `CONTINUE`. ● [app/cbl/COSGN00C.cbl:128-129].
   c. **Normalise input to upper case:**
      - `MOVE FUNCTION UPPER-CASE(USERIDI OF COSGN0AI) TO WS-USER-ID
         CDEMO-USER-ID`. ● [app/cbl/COSGN00C.cbl:132-134].
      - `MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD`.
        ● [app/cbl/COSGN00C.cbl:135-136].
   d. If no error flag, `PERFORM READ-USER-SEC-FILE`. ● [app/cbl/COSGN00C.cbl:138-140].

5. **`READ-USER-SEC-FILE`: credential check and dispatch.**
   a. `EXEC CICS READ DATASET(WS-USRSEC-FILE) INTO(SEC-USER-DATA)
      RIDFLD(WS-USER-ID) KEYLENGTH(LENGTH OF WS-USER-ID)`. ● [app/cbl/COSGN00C.cbl:211-219].
   b. **Evaluate response code:**
      - **`WS-RESP-CD = 0` (record found):** compare `SEC-USR-PWD` to
        `WS-USER-PWD`. ● [app/cbl/COSGN00C.cbl:222-223].
        - **Match:** populate commarea —
          `CDEMO-FROM-TRANID` ← `WS-TRANID`,
          `CDEMO-FROM-PROGRAM` ← `WS-PGMNAME`,
          `CDEMO-USER-ID` ← `WS-USER-ID`,
          `CDEMO-USER-TYPE` ← `SEC-USR-TYPE`,
          `CDEMO-PGM-CONTEXT` ← `ZEROS` (signals `CDEMO-PGM-ENTER`).
          ● [app/cbl/COSGN00C.cbl:224-228].
          Then dispatch by user type:
          - If `CDEMO-USRTYP-ADMIN` → `EXEC CICS XCTL PROGRAM('COADM01C')
            COMMAREA(CARDDEMO-COMMAREA)`. ● [app/cbl/COSGN00C.cbl:230-234].
          - Else → `EXEC CICS XCTL PROGRAM('COMEN01C')
            COMMAREA(CARDDEMO-COMMAREA)`. ● [app/cbl/COSGN00C.cbl:235-240].
        - **No match (wrong password):** error *"Wrong Password. Try again ..."*,
          cursor to `PASSWDL`, re-send. ● [app/cbl/COSGN00C.cbl:241-245].
      - **`WS-RESP-CD = 13` (not found):** error
        *"User not found. Try again ..."*, cursor to `USERIDL`, re-send.
        ● [app/cbl/COSGN00C.cbl:247-251].
      - **Other (unexpected error):** error *"Unable to verify the User ..."*,
        cursor to `USERIDL`, re-send. ● [app/cbl/COSGN00C.cbl:252-256].

6. **Return (pseudo-conversational).** After processing, `EXEC CICS RETURN
   TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA) LENGTH(LENGTH OF
   CARDDEMO-COMMAREA)` — returns control to CICS, and re-invokes this same
   transaction (`CC00`) when the user presses a key. ● [app/cbl/COSGN00C.cbl:98-102].

### Worked example: authentication of `ADMIN001`

From the sample data in `DUSRSECJ.jcl`, user record `ADMIN001` is:
`ADMIN001` + `MARGARET` (20-char first name, padded) + ` ` (last name
`GOLD`, 20-char padded) + `PASSWORDA` (8-char password) + `A` (user type).
● [app/jcl/DUSRSECJ.jcl:35].

Step-by-step:
1. User types `ADMIN001` in `USERID` and `PASSWORDA` in `PASSWD`, presses
   Enter. ● [app/bms/COSGN00.bms:156-180] (field definitions).
2. `EIBCALEN > 0`, `EIBAID = DFHENTER` → `PROCESS-ENTER-KEY`. ● [app/cbl/COSGN00C.cbl:86-87].
3. Map received; neither field is blank → `CONTINUE`. ● [app/cbl/COSGN00C.cbl:128-129].
4. `WS-USER-ID` = `ADMIN001` (upper-cased). `WS-USER-PWD` = `PASSWORDA`
   (upper-cased). ● [app/cbl/COSGN00C.cbl:132-136].
5. `READ-USER-SEC-FILE`: CICS READ `USRSEC` with key `ADMIN001`.
   `WS-RESP-CD = 0` → `SEC-USER-DATA` is filled. ● [app/cbl/COSGN00C.cbl:211-222].
6. `SEC-USR-PWD` = `PASSWORDA` = `WS-USER-PWD` → match. ● [app/cbl/COSGN00C.cbl:223].
7. Commarea populated: `CDEMO-FROM-TRANID` = `CC00`,
   `CDEMO-FROM-PROGRAM` = `COSGN00C`, `CDEMO-USER-ID` = `ADMIN001`,
   `CDEMO-USER-TYPE` = `A` (admin), `CDEMO-PGM-CONTEXT` = `0` (enter).
   ● [app/cbl/COSGN00C.cbl:224-228].
8. `CDEMO-USRTYP-ADMIN` is true → `XCTL PROGRAM('COADM01C')`. ● [app/cbl/COSGN00C.cbl:230-234].

### Worked example: wrong password for `USER0001`

1. User types `USER0001` / `WRONGPWD`, presses Enter.
2. `WS-USER-ID` = `USER0001`, `WS-USER-PWD` = `WRONGPWD`.
3. CICS READ finds `USER0001` → `SEC-USR-PWD` = `PASSWORDU`.
4. `SEC-USR-PWD` (`PASSWORDU`) ≠ `WS-USER-PWD` (`WRONGPWD`) → error
   *"Wrong Password. Try again ..."*, cursor set to `PASSWDL`.
   ● [app/cbl/COSGN00C.cbl:241-245].

### Worked example: user not found

1. User types `NOUSER00`, presses Enter.
2. `WS-USER-ID` = `NOUSER00`.
3. CICS READ returns `WS-RESP-CD = 13` (record not found).
4. Error *"User not found. Try again ..."*, cursor set to `USERIDL`.
   ● [app/cbl/COSGN00C.cbl:247-251].

### Error and edge handling

- **Empty User ID:** rejected before any file access. ● [app/cbl/COSGN00C.cbl:118-122].
- **Empty Password:** rejected before any file access. ● [app/cbl/COSGN00C.cbl:123-127].
- **Record not found (RESP=13):** explicit user-facing message. ● [app/cbl/COSGN00C.cbl:247-251].
- **Unexpected READ error (any other RESP):** generic
  *"Unable to verify the User ..."*. ● [app/cbl/COSGN00C.cbl:252-256].
- **Wrong password:** user-facing message, cursor positioned at the password
  field. ● [app/cbl/COSGN00C.cbl:241-245].
- **Invalid attention key:** `CCDA-MSG-INVALID-KEY` message displayed.
  ● [app/cbl/COSGN00C.cbl:91-94].
- **No explicit account lockout, attempt counter, or password masking beyond
  the BMS `DRK` (dark/non-display) attribute on the PASSWD field.**
  ● [app/bms/COSGN00.bms:175] (`ATTRB=(DRK,FSET,UNPROT)`).
  ○ No lockout logic was found in COSGN00C; confirm whether it exists
  elsewhere or is absent (see questions).

### External calls (CICS commands)

| Command | Purpose | Anchor |
|---|---|---|
| `EXEC CICS RECEIVE MAP` | Read the terminal input map | [app/cbl/COSGN00C.cbl:110-115] |
| `EXEC CICS SEND MAP` | Send the sign-on screen to the terminal | [app/cbl/COSGN00C.cbl:151-157] |
| `EXEC CICS SEND TEXT` | Send plain-text exit message (PF3) | [app/cbl/COSGN00C.cbl:164-169] |
| `EXEC CICS RETURN` (with TRANSID/COMMAREA) | Pseudo-conversational return | [app/cbl/COSGN00C.cbl:98-102] |
| `EXEC CICS RETURN` (bare) | Terminal return after text send | [app/cbl/COSGN00C.cbl:171-172] |
| `EXEC CICS READ` (VSAM) | Read user-security record by key | [app/cbl/COSGN00C.cbl:211-219] |
| `EXEC CICS XCTL` | Transfer control to `COADM01C` or `COMEN01C` | [app/cbl/COSGN00C.cbl:231-239] |
| `EXEC CICS ASSIGN APPLID` | Get CICS application ID for display | [app/cbl/COSGN00C.cbl:198-200] |
| `EXEC CICS ASSIGN SYSID` | Get CICS system ID for display | [app/cbl/COSGN00C.cbl:202-204] |

### Anomaly candidates

- `▲ anomaly-candidate: Password comparison uses plain-text equality
  (SEC-USR-PWD = WS-USER-PWD), no hashing or obfuscation visible in this
  program.` [app/cbl/COSGN00C.cbl:223]
- `▲ anomaly-candidate: Passwords are stored in clear text in the
  user-security VSAM file (sample data shows PASSWORDA, PASSWORDU in the
  JCL in-stream data).` [app/jcl/DUSRSECJ.jcl:35-44]
- `▲ anomaly-candidate: No account lockout or failed-attempt counter after
  a wrong password — the user is simply asked to try again.` [app/cbl/COSGN00C.cbl:241-245]
- `▲ anomaly-candidate: The password field uses DRK (dark/non-display) on
  the BMS map but is transmitted and compared in clear text.` [app/bms/COSGN00.bms:175]

## Supporting copybooks

### COCOM01Y.cpy — communication area (CARDDEMO-COMMAREA)

Defines the shared CICS commarea structure passed between CardDemo programs.
`COSGN00C` writes `CDEMO-FROM-TRANID`, `CDEMO-FROM-PROGRAM`, `CDEMO-USER-ID`,
`CDEMO-USER-TYPE`, and `CDEMO-PGM-CONTEXT` on successful sign-on.
● [app/cpy/COCOM01Y.cpy:19-44], ● [app/cbl/COSGN00C.cbl:224-228].

The commarea also carries customer, account, card, and last-map state for
downstream programs — `COSGN00C` does not populate these on sign-on.
● [app/cpy/COCOM01Y.cpy:32-44].

### COTTL01Y.cpy — screen titles

Defines `CCDA-SCREEN-TITLE` with `CCDA-TITLE01`, `CCDA-TITLE02`, and
`CCDA-THANK-YOU`. `COSGN00C` uses `CCDA-TITLE01` and `CCDA-TITLE02` in
`POPULATE-HEADER-INFO`. ● [app/cpy/COTTL01Y.cpy:17-24],
● [app/cbl/COSGN00C.cbl:181-182].

### CSDAT01Y.cpy — date/time work area

Defines `WS-DATE-TIME` with current date, time, and timestamp sub-fields.
`COSGN00C` uses `WS-CURDATE-DATA` (via `FUNCTION CURRENT-DATE`) and
rearranges year/month/day and hours/minutes/seconds for screen display.
● [app/cpy/CSDAT01Y.cpy:17-55], ● [app/cbl/COSGN00C.cbl:179-196].

### CSMSG01Y.cpy — common messages

Defines `CCDA-COMMON-MESSAGES` with `CCDA-MSG-THANK-YOU` (PF3 exit) and
`CCDA-MSG-INVALID-KEY` (invalid AID). ● [app/cpy/CSMSG01Y.cpy:17-22],
● [app/cbl/COSGN00C.cbl:89,93].

### CSUSR01Y.cpy — user-security record layout

Defines `SEC-USER-DATA` — the 01-level record INTO which `COSGN00C` reads
from the `USRSEC` VSAM file. Fields: `SEC-USR-ID` (X(08)),
`SEC-USR-FNAME` (X(20)), `SEC-USR-LNAME` (X(20)), `SEC-USR-PWD` (X(08)),
`SEC-USR-TYPE` (X(01)), `SEC-USR-FILLER` (X(23)). Total record length 80.
● [app/cpy/CSUSR01Y.cpy:17-23].

### COSGN00.CPY (BMS symbolic map) and COSGN00.bms (BMS source)

The BMS map `COSGN0A` defines a 24×80 sign-on screen with:
- Header fields: `TRNNAME`, `TITLE01`, `CURDATE`, `PGMNAME`, `TITLE02`,
  `CURTIME`, `APPLID`, `SYSID` (all protected/askip output).
- Input fields: `USERID` (8 chars, unprotected, green, IC) at (19,43);
  `PASSWD` (8 chars, unprotected, dark/non-display) at (20,43).
- `ERRMSG` (78 chars, red, bright) at (23,1) for error display.
● [app/bms/COSGN00.bms:26-200], ● [app/cpy-bms/COSGN00.CPY:17-152].

The compiled symbolic map produces two 01-levels: `COSGN0AI` (input) and
`COSGN0AO` (output, `REDEFINES COSGN0AI`). Each field has length (`L`),
flag (`F`), attribute (`A`/`C`), protection (`P`), highlight (`H`),
validation (`V`), and data (`I`/`O`) sub-fields. ● [app/cpy-bms/COSGN00.CPY:17-152].

### DUSRSECJ.jcl — user-security file definition and load

JCL job `DUSRSECJ`:
1. `PREDEL` (PGM=IEFBR14): delete any existing
   `AWS.M2.CARDDEMO.USRSEC.PS` flat file. ● [app/jcl/DUSRSECJ.jcl:23-26].
2. `STEP01` (PGM=IEBGENER): create `AWS.M2.CARDDEMO.USRSEC.PS` (LRECL=80,
   RECFM=FB) from 10 in-stream records (5 admins, 5 users).
   ● [app/jcl/DUSRSECJ.jcl:32-49].
3. `STEP02` (PGM=IDCAMS): `DEFINE CLUSTER` for
   `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` — KSDS, KEYS(8,0), RECORDSIZE(80,80),
   INDEXED. ● [app/jcl/DUSRSECJ.jcl:58-73].
4. `STEP03` (PGM=IDCAMS): `REPRO` from the PS file to the VSAM KSDS.
   ● [app/jcl/DUSRSECJ.jcl:80-88].

Key definition: 8 bytes at offset 0 → `SEC-USR-ID` (X(08)) is the primary
key. ● [app/jcl/DUSRSECJ.jcl:65], ● [app/cpy/CSUSR01Y.cpy:18].

Sample users defined: `ADMIN001`–`ADMIN005` (type `A`, password
`PASSWORDA`), `USER0001`–`USER0005` (type `U`, password `PASSWORDU`).
● [app/jcl/DUSRSECJ.jcl:35-44].
