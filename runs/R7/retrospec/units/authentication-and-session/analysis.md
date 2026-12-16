# Analysis — authentication-and-session

## Unit role

The authentication-and-session unit implements the sign-on entry point for
the CardDemo CICS application. It is a root unit (no dependencies). It owns
the sign-on screen (BMS mapset `COSGN00`), the sign-on transaction program
`COSGN00C`, the shared communication area `CARDDEMO-COMMAREA` (the session
identity contract), the user-security VSAM file `USRSEC`, and several
copybooks for titles, dates, messages, and the user-security record layout.
● [app/cbl/COSGN00C.cbl:1-6] [app/cpy/COCOM01Y.cpy:1-3]

---

## COSGN00C — sign-on program (critical path)

### Overview

`COSGN00C` is a CICS pseudo-conversational COBOL program. Transaction `CC00`
invokes it. It presents a sign-on screen, receives user-id and password,
reads the `USRSEC` VSAM file to validate credentials, populates the
`CARDDEMO-COMMAREA` commarea with the authenticated identity, and XCTL's to
either the admin menu (`COADM01C`) or the user menu (`COMEN01C`) based on
`SEC-USR-TYPE`. ● [app/cbl/COSGN00C.cbl:36-37] [app/cbl/COSGN00C.cbl:230-240]

### Work variables

`WS-VARIABLES` (level-01) holds all program-local state:
- `WS-PGMNAME` = `'COSGN00C'` ● [app/cbl/COSGN00C.cbl:36]
- `WS-TRANID` = `'CC00'` ● [app/cbl/COSGN00C.cbl:37]
- `WS-MESSAGE` = `X(80)`, initialized to spaces ● [app/cbl/COSGN00C.cbl:38]
- `WS-USRSEC-FILE` = `'USRSEC  '` (8 chars, padded) ● [app/cbl/COSGN00C.cbl:39]
- `WS-ERR-FLG` = `X(01)`, `'N'` default; 88-levels `ERR-FLG-ON` (`'Y'`) and
  `ERR-FLG-OFF` (`'N'`) ● [app/cbl/COSGN00C.cbl:40-42]
- `WS-RESP-CD` / `WS-REAS-CD` = `S9(09) COMP`, CICS response/reason codes
  ● [app/cbl/COSGN00C.cbl:43-44]
- `WS-USER-ID` / `WS-USER-PWD` = `X(08)` each, hold upper-cased input
  ● [app/cbl/COSGN00C.cbl:45-46]

### Copybooks included

`COCOM01Y` (commarea), `COSGN00` (BMS symbolic map), `COTTL01Y` (titles),
`CSDAT01Y` (date/time), `CSMSG01Y` (messages), `CSUSR01Y` (user-security
record), `DFHAID` (AID keys), `DFHBMSCA` (BMS attributes).
● [app/cbl/COSGN00C.cbl:48-58]

### Linkage section

`DFHCOMMAREA` is a variable-length commarea: `LK-COMMAREA OCCURS 1 TO 32767
TIMES DEPENDING ON EIBCALEN`. This is the CICS standard variable-length
commarea trick — the actual commarea structure is `CARDDEMO-COMMAREA` (from
`COCOM01Y`), redefined byte-wise here. ● [app/cbl/COSGN00C.cbl:64-67]

### MAIN-PARA — transaction entry and dispatch

**Step 1.** Reset error flag and message:
`SET ERR-FLG-OFF TO TRUE`; `MOVE SPACES TO WS-MESSAGE, ERRMSGO OF COSGN0AO`.
● [app/cbl/COSGN00C.cbl:75-78]

**Step 2.** Branch on `EIBCALEN` (commarea length = 0 means first invocation,
no prior commarea):
- If `EIBCALEN = 0`: `MOVE LOW-VALUES TO COSGN0AO` (clear output map area),
  `MOVE -1 TO USERIDL OF COSGN0AI` (set cursor to USERID field), `PERFORM
  SEND-SIGNON-SCREEN`. ● [app/cbl/COSGN00C.cbl:80-83]
- Else (commarea present — re-entry from RETURN): `EVALUATE EIBAID`:
  - `DFHENTER` → `PERFORM PROCESS-ENTER-KEY` ● [app/cbl/COSGN00C.cbl:86-87]
  - `DFHPF3` → `MOVE CCDA-MSG-THANK-YOU TO WS-MESSAGE`, `PERFORM
    SEND-PLAIN-TEXT` (exits with thank-you text) ● [app/cbl/COSGN00C.cbl:88-90]
  - `WHEN OTHER` → set error flag, `MOVE CCDA-MSG-INVALID-KEY TO
    WS-MESSAGE`, `PERFORM SEND-SIGNON-SCREEN` ● [app/cbl/COSGN00C.cbl:91-94]

**Step 3.** `EXEC CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA)
LENGTH(LENGTH OF CARDDEMO-COMMAREA) END-EXEC` — pseudo-conversational return
that re-invokes transaction `CC00` with the commarea preserved.
● [app/cbl/COSGN00C.cbl:98-102]

> ▲ anomaly-candidate: The `CICS RETURN` at lines 98-102 is reached
> unconditionally after every path except `SEND-PLAIN-TEXT` (which issues its
> own `CICS RETURN` at line 171-172 and never falls through). On the
> successful-authentication path, the code does `CICS XCTL` (lines 231-239),
  which transfers control away — so the `RETURN` at line 98 is only reached
  on error/retry/first-screen paths. This is correct CICS
  pseudo-conversational design but worth noting: the XCTL path never returns
  to this `RETURN`. [app/cbl/COSGN00C.cbl:98-102, 231-239]

### PROCESS-ENTER-KEY — receive and validate input

**Step 1.** `EXEC CICS RECEIVE MAP('COSGN0A') MAPSET('COSGN00')
RESP(WS-RESP-CD) RESP2(WS-REAS-CD) END-EXEC` — receive the screen input into
`COSGN0AI`. ● [app/cbl/COSGN00C.cbl:110-115]

**Step 2.** Input validation (EVALUATE TRUE):
- If `USERIDI OF COSGN0AI = SPACES OR LOW-VALUES`: set error flag, message
  `'Please enter User ID ...'`, cursor to `USERIDL`, send sign-on screen.
  ● [app/cbl/COSGN00C.cbl:118-122]
- If `PASSWDI OF COSGN0AI = SPACES OR LOW-VALUES`: set error flag, message
  `'Please enter Password ...'`, cursor to `PASSWDL`, send sign-on screen.
  ● [app/cbl/COSGN00C.cbl:123-127]
- `WHEN OTHER` → `CONTINUE` (proceed to credential check).
  ● [app/cbl/COSGN00C.cbl:128-129]

**Step 3.** Upper-case the input:
`MOVE FUNCTION UPPER-CASE(USERIDI OF COSGN0AI) TO WS-USER-ID,
CDEMO-USER-ID` — the user-id is upper-cased and simultaneously stored in both
the local work variable and the commarea. ● [app/cbl/COSGN00C.cbl:132-134]
`MOVE FUNCTION UPPER-CASE(PASSWDI OF COSGN0AI) TO WS-USER-PWD` — the password
is upper-cased into the local variable only (not stored in commarea).
● [app/cbl/COSGN00C.cbl:135-136]

> ▲ anomaly-candidate: The password is upper-cased before comparison
> (`FUNCTION UPPER-CASE` at line 135), and the seed data in JCL uses
> passwords like `PASSWORDA` / `PASSWORDU` which are already uppercase.
> This means passwords are case-insensitive by construction.
> [app/cbl/COSGN00C.cbl:135-136] [app/jcl/DUSRSECJ.jcl:35-44]

> ▲ anomaly-candidate: `CDEMO-USER-ID` is populated at line 134
> *unconditionally* — even before the credential check at `READ-USER-SEC-FILE`
> succeeds. If the user-id is not found (RESP=13) or the password is wrong,
> the commarea still carries the (unauthenticated) user-id. However, the
> XCTL does not happen on those paths, so the commarea is not forwarded to
> a downstream program — it is only returned via `CICS RETURN` (line 98)
> back to this same program. The next re-entry will overwrite it. The
> risk is that a commarea with a pre-populated `CDEMO-USER-ID` could be
> observed if the commarea is inspected by other means. 
> [app/cbl/COSGN00C.cbl:134, 224-240]

**Step 4.** `IF NOT ERR-FLG-ON PERFORM READ-USER-SEC-FILE` — only attempt
the file read if input validation did not set the error flag.
● [app/cbl/COSGN00C.cbl:138-140]

### READ-USER-SEC-FILE — credential check (critical path)

**Step 1.** `EXEC CICS READ DATASET(WS-USRSEC-FILE) INTO(SEC-USER-DATA)
LENGTH(LENGTH OF SEC-USER-DATA) RIDFLD(WS-USER-ID) KEYLENGTH(LENGTH OF
WS-USER-ID) RESP(WS-RESP-CD) RESP2(WS-REAS-CD) END-EXEC` — direct read of
the USRSEC VSAM KSDS using the upper-cased 8-byte user-id as the full key.
● [app/cbl/COSGN00C.cbl:211-219]

**Step 2.** Evaluate `WS-RESP-CD`:

- **`WHEN 0` (read succeeded):** Compare `SEC-USR-PWD = WS-USER-PWD`.
  ● [app/cbl/COSGN00C.cbl:222-223]
  - **If passwords match (success):** Populate the commarea identity fields:
    - `MOVE WS-TRANID TO CDEMO-FROM-TRANID` (`'CC00'`)
    - `MOVE WS-PGMNAME TO CDEMO-FROM-PROGRAM` (`'COSGN00C'`)
    - `MOVE WS-USER-ID TO CDEMO-USER-ID` (overwrites the value set at line 134;
      same value since both came from the same upper-cased input)
    - `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` (the role from the security record)
    - `MOVE ZEROS TO CDEMO-PGM-CONTEXT` (set to `0` = enter)
    ● [app/cbl/COSGN00C.cbl:224-228]
  - Then route based on `CDEMO-USRTYP-ADMIN` (88-level, `CDEMO-USER-TYPE =
    'A'`):
    - If admin: `EXEC CICS XCTL PROGRAM('COADM01C')
      COMMAREA(CARDDEMO-COMMAREA) END-EXEC`
    - Else (user): `EXEC CICS XCTL PROGRAM('COMEN01C')
      COMMAREA(CARDDEMO-COMMAREA) END-EXEC`
    ● [app/cbl/COSGN00C.cbl:230-240]
  - **If passwords do NOT match:** Message `'Wrong Password. Try again ...'`,
    cursor to `PASSWDL`, `PERFORM SEND-SIGNON-SCREEN`.
    ● [app/cbl/COSGN00C.cbl:241-246]

- **`WHEN 13` (file record not found):** Set error flag, message
  `'User not found. Try again ...'`, cursor to `USERIDL`, send sign-on screen.
  ● [app/cbl/COSGN00C.cbl:247-251]

- **`WHEN OTHER` (any other CICS error):** Set error flag, message
  `'Unable to verify the User ...'`, cursor to `USERIDL`, send sign-on screen.
  ● [app/cbl/COSGN00C.cbl:252-257]

> ▲ anomaly-candidate: Password comparison is a plain COBOL `=` on
> `X(08)` fields (`SEC-USR-PWD = WS-USER-PWD` at line 223). Passwords are
> stored in clear text in the VSAM file (seed data at
> [app/jcl/DUSRSECJ.jcl:35-44] shows `PASSWORDA` / `PASSWORDU`), and no
> hashing, salting, or encryption is performed. This is a clear-text
> credential storage and comparison.
> [app/cbl/COSGN00C.cbl:223] [app/jcl/DUSRSECJ.jcl:35-44]

> ▲ anomaly-candidate: There is no account lockout or retry-limit
> mechanism. A failed password or unknown user-id simply re-displays the
> screen with an error message. Unlimited retries are possible.
> [app/cbl/COSGN00C.cbl:241-257]

> ▲ anomaly-candidate: The `CICS RECEIVE` RESP/RESP2 codes at line 113-114
> are captured but never checked. If the RECEIVE fails (e.g., map failure),
> the program proceeds to validate potentially stale/garbage input from the
> `COSGN0AI` area.
> [app/cbl/COSGN00C.cbl:110-130]

### SEND-SIGNON-SCREEN — map output

1. `PERFORM POPULATE-HEADER-INFO` (fills header fields — see below).
   ● [app/cbl/COSGN00C.cbl:147]
2. `MOVE WS-MESSAGE TO ERRMSGO OF COSGN0AO` — put the error/status message
   into the output map's ERRMSG field. ● [app/cbl/COSGN00C.cbl:149]
3. `EXEC CICS SEND MAP('COSGN0A') MAPSET('COSGN00') FROM(COSGN0AO) ERASE
   CURSOR END-EXEC` — send the map with cursor positioning.
   ● [app/cbl/COSGN00C.cbl:151-157]

### SEND-PLAIN-TEXT — text exit (PF3)

`EXEC CICS SEND TEXT FROM(WS-MESSAGE) LENGTH(LENGTH OF WS-MESSAGE) ERASE
FREEKB END-EXEC` followed by `EXEC CICS RETURN END-EXEC`. This sends the
thank-you message as plain text and terminates the transaction (no
`TRANSID` on the RETURN, so the conversation ends). ● [app/cbl/COSGN00C.cbl:162-172]

### POPULATE-HEADER-INFO — header field population

1. `MOVE FUNCTION CURRENT-DATE TO WS-CURDATE-DATA` — populates the date/time
   staging area from the COBOL intrinsic. ● [app/cbl/COSGN00C.cbl:179]
2. Move title and program info to map output:
   - `CCDA-TITLE01` → `TITLE01O OF COSGN0AO`
   - `CCDA-TITLE02` → `TITLE02O OF COSGN0AO`
   - `WS-TRANID` → `TRNNAMEO OF COSGN0AO`
   - `WS-PGMNAME` → `PGMNAMEO OF COSGN0AO`
   ● [app/cbl/COSGN00C.cbl:181-184]
3. Build date string `MM/DD/YY`:
   - `WS-CURDATE-MONTH` → `WS-CURDATE-MM`
   - `WS-CURDATE-DAY` → `WS-CURDATE-DD`
   - `WS-CURDATE-YEAR(3:2)` → `WS-CURDATE-YY` (extracts last 2 digits of the
     4-digit year — a Y2K-style 2-digit year display)
   - `WS-CURDATE-MM-DD-YY` → `CURDATEO OF COSGN0AO`
   ● [app/cbl/COSGN00C.cbl:186-190]
4. Build time string `HH:MM:SS`:
   - `WS-CURTIME-HOURS` → `WS-CURTIME-HH`
   - `WS-CURTIME-MINUTE` → `WS-CURTIME-MM`
   - `WS-CURTIME-SECOND` → `WS-CURTIME-SS`
   - `WS-CURTIME-HH-MM-SS` → `CURTIMEO OF COSGN0AO`
   ● [app/cbl/COSGN00C.cbl:192-196]
5. `EXEC CICS ASSIGN APPLID(APPLIDO OF COSGN0AO) END-EXEC` — retrieve the
   CICS APPLID into the map output. ● [app/cbl/COSGN00C.cbl:198-200]
6. `EXEC CICS ASSIGN SYSID(SYSIDO OF COSGN0AO) END-EXEC` — retrieve the CICS
   SYSID into the map output. ● [app/cbl/COSGN00C.cbl:202-204]

> ▲ anomaly-candidate: The year is truncated to 2 digits for display
> (`WS-CURDATE-YEAR(3:2)` → `WS-CURDATE-YY` at line 188). The underlying
> `WS-CURDATE-YEAR` is 4 digits (`PIC 9(04)`), so the full year is available
> but only 2 digits are shown on the screen. This is a display-only concern,
> not a computation issue.
> [app/cbl/COSGN00C.cbl:188] [app/cpy/CSDAT01Y.cpy:20]

---

## CARDDEMO-COMMAREA — session identity contract

Defined in `COCOM01Y.cpy`, `COPY COCOM01Y` at [app/cbl/COSGN00C.cbl:48].
This is the shared commarea structure passed between all CardDemo CICS
programs via `CICS RETURN COMMAREA` and `CICS XCTL COMMAREA`.

● [app/cpy/COCOM01Y.cpy:19-44]

### CDEMO-GENERAL-INFO (identity/session fields)

| Field | PIC | Purpose | Anchor |
|---|---|---|---|
| `CDEMO-FROM-TRANID` | `X(04)` | Originating transaction id | [app/cpy/COCOM01Y.cpy:21] |
| `CDEMO-FROM-PROGRAM` | `X(08)` | Originating program name | [app/cpy/COCOM01Y.cpy:22] |
| `CDEMO-TO-TRANID` | `X(04)` | Target transaction id | [app/cpy/COCOM01Y.cpy:23] |
| `CDEMO-TO-PROGRAM` | `X(08)` | Target program name | [app/cpy/COCOM01Y.cpy:24] |
| `CDEMO-USER-ID` | `X(08)` | Authenticated user-id | [app/cpy/COCOM01Y.cpy:25] |
| `CDEMO-USER-TYPE` | `X(01)` | Role: `'A'`=admin, `'U'`=user | [app/cpy/COCOM01Y.cpy:26] |
| `CDEMO-USRTYP-ADMIN` (88) | — | `CDEMO-USER-TYPE = 'A'` | [app/cpy/COCOM01Y.cpy:27] |
| `CDEMO-USRTYP-USER` (88) | — | `CDEMO-USER-TYPE = 'U'` | [app/cpy/COCOM01Y.cpy:28] |
| `CDEMO-PGM-CONTEXT` | `9(01)` | 0=enter, 1=re-enter | [app/cpy/COCOM01Y.cpy:29] |
| `CDEMO-PGM-ENTER` (88) | — | `CDEMO-PGM-CONTEXT = 0` | [app/cpy/COCOM01Y.cpy:30] |
| `CDEMO-PGM-REENTER` (88) | — | `CDEMO-PGM-CONTEXT = 1` | [app/cpy/COCOM01Y.cpy:31] |

Fields set by `COSGN00C` on successful authentication:
- `CDEMO-FROM-TRANID` ← `WS-TRANID` (`'CC00'`) ● [app/cbl/COSGN00C.cbl:224]
- `CDEMO-FROM-PROGRAM` ← `WS-PGMNAME` (`'COSGN00C'`) ● [app/cbl/COSGN00C.cbl:225]
- `CDEMO-USER-ID` ← `WS-USER-ID` (upper-cased input) ● [app/cbl/COSGN00C.cbl:226]
- `CDEMO-USER-TYPE` ← `SEC-USR-TYPE` (from VSAM record) ● [app/cbl/COSGN00C.cbl:227]
- `CDEMO-PGM-CONTEXT` ← `ZEROS` (0 = enter) ● [app/cbl/COSGN00C.cbl:228]

`CDEMO-TO-TRANID` and `CDEMO-TO-PROGRAM` are **not** set by this program —
they are left as initialized (likely spaces or leftover from a prior
commarea). ● [app/cpy/COCOM01Y.cpy:23-24]

### CDEMO-CUSTOMER-INFO / CDEMO-ACCOUNT-INFO / CDEMO-CARD-INFO / CDEMO-MORE-INFO

These sub-groups carry customer/account/card context and last-map state for
downstream programs. `COSGN00C` does not populate them — they exist in the
commarea structure but are only meaningful after downstream programs set
them. ● [app/cpy/COCOM01Y.cpy:32-44]

- `CDEMO-CUST-ID` `9(09)`, `CDEMO-CUST-FNAME/-MNAME/-LNAME` `X(25)` each
  ● [app/cpy/COCOM01Y.cpy:33-36]
- `CDEMO-ACCT-ID` `9(11)`, `CDEMO-ACCT-STATUS` `X(01)`
  ● [app/cpy/COCOM01Y.cpy:38-39]
- `CDEMO-CARD-NUM` `9(16)` ● [app/cpy/COCOM01Y.cpy:41]
- `CDEMO-LAST-MAP` `X(7)`, `CDEMO-LAST-MAPSET` `X(7)`
  ● [app/cpy/COCOM01Y.cpy:43-44]

---

## SEC-USER-DATA — user-security record (critical path)

Defined in `CSUSR01Y.cpy`, `COPY CSUSR01Y` at [app/cbl/COSGN00C.cbl:55].
This is the record layout read from the `USRSEC` VSAM file.

● [app/cpy/CSUSR01Y.cpy:17-23]

| Field | PIC | Offset (approx) | Purpose | Anchor |
|---|---|---|---|---|
| `SEC-USR-ID` | `X(08)` | 0 | User-id (VSAM key) | [app/cpy/CSUSR01Y.cpy:18] |
| `SEC-USR-FNAME` | `X(20)` | 8 | First name | [app/cpy/CSUSR01Y.cpy:19] |
| `SEC-USR-LNAME` | `X(20)` | 28 | Last name | [app/cpy/CSUSR01Y.cpy:20] |
| `SEC-USR-PWD` | `X(08)` | 48 | Password (clear text) | [app/cpy/CSUSR01Y.cpy:21] |
| `SEC-USR-TYPE` | `X(01)` | 56 | Role: `'A'`=admin, `'U'`=user | [app/cpy/CSUSR01Y.cpy:22] |
| `SEC-USR-FILLER` | `X(23)` | 57 | Padding to 80 bytes | [app/cpy/CSUSR01Y.cpy:23] |

Total record length = 8+20+20+8+1+23 = **80 bytes**, matching the VSAM
`RECORDSIZE(80,80)` in the JCL. ● [app/jcl/DUSRSECJ.jcl:66]

Fields used by `COSGN00C`:
- `SEC-USR-PWD` — compared to `WS-USER-PWD` for password validation
  ● [app/cbl/COSGN00C.cbl:223]
- `SEC-USR-TYPE` — moved to `CDEMO-USER-TYPE` to drive the admin/user
  routing decision ● [app/cbl/COSGN00C.cbl:227, 230]

`SEC-USR-ID`, `SEC-USR-FNAME`, `SEC-USR-LNAME`, `SEC-USR-FILLER` are not
referenced by `COSGN00C` (they are read into the buffer but not used for any
logic in this program). ● [app/cpy/CSUSR01Y.cpy:18-20, 23]

---

## USRSEC VSAM file — definition and seed data

### JCL DUSRSECJ — file definition

The JCL `DUSRSECJ.jcl` defines and loads the user-security VSAM cluster in
four steps:

1. **PREDEL** (`PGM=IEFBR14`): pre-delete the PS file
   `AWS.M2.CARDDEMO.USRSEC.PS`. ● [app/jcl/DUSRSECJ.jcl:23-26]

2. **STEP01** (`PGM=IEBGENER`): create the PS seed file from in-stream data.
   The in-stream data (lines 35-44) contains 10 user records, each 80 bytes
   (padded by the FB format). ● [app/jcl/DUSRSECJ.jcl:32-49]
   - DCB: `LRECL=80, RECFM=FB, DSORG=PS, BLKSIZE=0`
   ● [app/jcl/DUSRSECJ.jcl:48]
   - DSN: `AWS.M2.CARDDEMO.USRSEC.PS`, `DISP=(NEW,CATLG,DELETE)`
   ● [app/jcl/DUSRSECJ.jcl:46-47]

3. **STEP02** (`PGM=IDCAMS`): define the VSAM KSDS cluster.
   ● [app/jcl/DUSRSECJ.jcl:58-73]
   - Cluster: `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`
   ● [app/jcl/DUSRSECJ.jcl:64]
   - `KEYS(8,0)` — 8-byte key at offset 0 (matches `SEC-USR-ID X(08)`)
   ● [app/jcl/DUSRSECJ.jcl:65]
   - `RECORDSIZE(80,80)` — fixed 80-byte records
   ● [app/jcl/DUSRSECJ.jcl:66]
   - `INDEXED`, `REUSE` ● [app/jcl/DUSRSECJ.jcl:67-68]
   - Data component: `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.DAT`
   ● [app/jcl/DUSRSECJ.jcl:72]
   - Index component: `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.IDX`
   ● [app/jcl/DUSRSECJ.jcl:73]
   - `TRACKS(45,15)`, `FREESPACE(10,15)`, `CISZ(8192)`
   ● [app/jcl/DUSRSECJ.jcl:69-71]

4. **STEP03** (`PGM=IDCAMS`): `REPRO INFILE(IN) OUTFILE(OUT)` — copy the PS
   seed data into the VSAM KSDS. ● [app/jcl/DUSRSECJ.jcl:80-88]

### Seed user records (in-stream data)

The 10 seed records are at [app/jcl/DUSRSECJ.jcl:35-44]. Each line is a
fixed-position record (no delimiters in the data itself):

| User-ID | First Name | Last Name | Password | Type |
|---|---|---|---|---|
| `ADMIN001` | `MARGARET` | `GOLD` | `PASSWORDA` | `A` |
| `ADMIN002` | `RUSSELL` | `RUSSELL` | `PASSWORDA` | `A` |
| `ADMIN003` | `RAYMOND` | `WHITMORE` | `PASSWORDA` | `A` |
| `ADMIN004` | `EMMANUEL` | `CASGRAIN` | `PASSWORDA` | `A` |
| `ADMIN005` | `GRANVILLE` | `LACHAPELLE` | `PASSWORDA` | `A` |
| `USER0001` | `LAWRENCE` | `THOMAS` | `PASSWORDU` | `U` |
| `USER0002` | `AJITH` | `KUMAR` | `PASSWORDU` | `U` |
| `USER0003` | `LAURITZ` | `ALME` | `PASSWORDU` | `U` |
| `USER0004` | `AVERARDO` | `MAZZI` | `PASSWORDU` | `U` |
| `USER0005` | `LEE` | `TING` | `PASSWORDU` | `U` |

● [app/jcl/DUSRSECJ.jcl:35-44]

The layout matches `SEC-USER-DATA`: positions 1-8 = `SEC-USR-ID`,
9-28 = `SEC-USR-FNAME` (20 chars), 29-48 = `SEC-USR-LNAME` (20 chars),
49-56 = `SEC-USR-PWD` (8 chars), 57 = `SEC-USR-TYPE` (1 char), 58-80 =
`SEC-USR-FILLER` (23 chars, blank). ● [app/cpy/CSUSR01Y.cpy:18-23]

5 admin users (type `A`) and 5 regular users (type `U`). All admins share
password `PASSWORDA`; all regular users share `PASSWORDU`.
● [app/jcl/DUSRSECJ.jcl:35-44]

### CICS file binding

The CICS file name used in the program is `USRSEC` (stored in
`WS-USRSEC-FILE` = `'USRSEC  '`) ● [app/cbl/COSGN00C.cbl:39, 212]. The binding
from the CICS file name `USRSEC` to the VSAM DSN
`AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` is done by a CICS CSD (system
definition) entry, which is not in this unit's file set (○ — would be in a
`.csd` file owned by another unit, likely `batch-orchestration` which owns
`CARDDEMO.CSD`).

---

## BMS mapset COSGN00 — sign-on screen

### Mapset definition

`COSGN00 DFHMSD` with `CTRL=(ALARM,FREEKB)`, `LANG=COBOL`, `MODE=INOUT`,
`STORAGE=AUTO`, `TIOAPFX=YES`, `TYPE=&&SYSPARM`.
● [app/bms/COSGN00.bms:19-25]

The single map `COSGN0A` is defined at `COLUMN=1, LINE=1, SIZE=(24,80)`.
● [app/bms/COSGN00.bms:26-28]

### Input fields

Two user-input fields on the sign-on screen:

- **`USERID`** — `ATTRB=(FSET,IC,NORM,UNPROT)`, `COLOR=GREEN`, `LENGTH=8`,
  `POS=(19,43)`. IC = initial cursor; UNPROT = unprotected (user can type);
  FSET = field-set flag. ● [app/bms/COSGN00.bms:156-160]

- **`PASSWD`** — `ATTRB=(DRK,FSET,UNPROT)`, `COLOR=GREEN`, `LENGTH=8`,
  `POS=(20,43)`, `INITIAL='________'`. DRK = dark (hidden, non-display);
  FSET and UNPROT allow input but the typed characters are not shown on
  screen. ● [app/bms/COSGN00.bms:175-180]

### Header/status fields (protected, display-only)

| Field | Length | Pos | Initial/Notes | Anchor |
|---|---|---|---|---|
| `TRNNAME` | 4 | (1,8) | Transaction name (protected, FSET) | [app/bms/COSGN00.bms:34-37] |
| `TITLE01` | 40 | (1,21) | Title line 1 (yellow) | [app/bms/COSGN00.bms:38-41] |
| `CURDATE` | 8 | (1,71) | Current date, initial `'mm/dd/yy'` | [app/bms/COSGN00.bms:47-51] |
| `PGMNAME` | 8 | (2,8) | Program name (protected) | [app/bms/COSGN00.bms:57-60] |
| `TITLE02` | 40 | (2,21) | Title line 2 (yellow) | [app/bms/COSGN00.bms:61-64] |
| `CURTIME` | 9 | (2,71) | Current time, initial `'Ahh:mm:ss'` | [app/bms/COSGN00.bms:70-74] |
| `APPLID` | 8 | (3,8) | CICS APPLID (protected) | [app/bms/COSGN00.bms:80-83] |
| `SYSID` | 8 | (3,71) | CICS SYSID (protected), initial spaces | [app/bms/COSGN00.bms:89-93] |
| `ERRMSG` | 78 | (23,1) | Error message (red, bright) | [app/bms/COSGN00.bms:197-200] |

The screen also includes decorative elements: a "one dollar" ASCII-art
panel (lines 100-144), an instruction line `'Type your User ID and Password,
then press ENTER:'` (lines 145-150), labels `'User ID     :'` and
`'Password    :'` (lines 151-174), `'(8 Char)'` hints, and a footer
`'ENTER=Sign-on  F3=Exit'` (lines 201-205). ● [app/bms/COSGN00.bms:94-205]

### Symbolic map (COSGN00.CPY)

The BMS symbolic map copybook defines the input area `COSGN0AI` (level-01)
and the output area `COSGN0AO` (REDEFINES `COSGN0AI`). Each map field has
the standard BMS triad: a length field (`*L`, `COMP S9(4)`), a flag byte
(`*F`), filler, and the data field (`*I` for input / `*O` for output).
● [app/cpy-bms/COSGN00.CPY:17-84] (input) [app/cpy-bms/COSGN00.CPY:85-152] (output)

Input fields used by the program:
- `USERIDI` / `USERIDL` / `USERIDF` — input data, length, flag for USERID
  ● [app/cpy-bms/COSGN00.CPY:67-72]
- `PASSWDI` / `PASSWDL` / `PASSWDF` — input data, length, flag for PASSWD
  ● [app/cpy-bms/COSGN00.CPY:73-78]
- `ERRMSGI` / `ERRMSGL` / `ERRMSGF` — error message input area
  ● [app/cpy-bms/COSGN00.CPY:79-84]

Output fields used by the program:
- `ERRMSGO` — error message output ● [app/cpy-bms/COSGN00.CPY:152]
- `TRNNAMEO` — transaction name output ● [app/cpy-bms/COSGN00.CPY:92]
- `TITLE01O` — title 1 output ● [app/cpy-bms/COSGN00.CPY:98]
- `PGMNAMEO` — program name output ● [app/cpy-bms/COSGN00.CPY:110]
- `TITLE02O` — title 2 output ● [app/cpy-bms/COSGN00.CPY:116]
- `CURDATEO` — date output ● [app/cpy-bms/COSGN00.CPY:104]
- `CURTIMEO` — time output ● [app/cpy-bms/COSGN00.CPY:122]
- `APPLIDO` — APPLID output ● [app/cpy-bms/COSGN00.CPY:128]
- `SYSIDO` — SYSID output ● [app/cpy-bms/COSGN00.CPY:134]
- `USERIDO` — user-id output (not directly used by the program, but part of
  the map structure) ● [app/cpy-bms/COSGN00.CPY:140]
- `PASSWDO` — password output (not directly used by the program)
  ● [app/cpy-bms/COSGN00.CPY:146]

---

## Supporting copybooks

### COTTL01Y — title constants

`CCDA-SCREEN-TITLE` (level-01):
- `CCDA-TITLE01` = `'      AWS Mainframe Modernization       '`
  ● [app/cpy/COTTL01Y.cpy:18-19]
- `CCDA-TITLE02` = `'              CardDemo                  '`
  (note: a commented-out alternative `'  Credit Card Demo Application
  (CCDA)   '` exists at line 21) ● [app/cpy/COTTL01Y.cpy:20-22]
- `CCDA-THANK-YOU` = `'Thank you for using CCDA application... '`
  ● [app/cpy/COTTL01Y.cpy:23-24]

`CCDA-THANK-YOU` is defined but not referenced by `COSGN00C` (the program
uses `CCDA-MSG-THANK-YOU` from `CSMSG01Y` instead for the PF3 exit
message). ○ [app/cbl/COSGN00C.cbl:89]

### CSDAT01Y — date/time utility

`WS-DATE-TIME` (level-01) provides date/time staging structures:
- `WS-CURDATE-DATA` containing `WS-CURDATE` (YYYY MM DD, all numeric) and
  `WS-CURTIME` (HH MM SS MS, all numeric). `WS-CURDATE-N` and `WS-CURTIME-N`
  are REDEFINES for 8-digit packed access. ● [app/cpy/CSDAT01Y.cpy:18-29]
- `WS-CURDATE-MM-DD-YY` — formatted as `MM/DD/YY` with `/` separators.
  ● [app/cpy/CSDAT01Y.cpy:30-35]
- `WS-CURTIME-HH-MM-SS` — formatted as `HH:MM:SS` with `:` separators.
  ● [app/cpy/CSDAT01Y.cpy:36-41]
- `WS-TIMESTAMP` — full `YYYY-MM-DD HH:MM:SS.SSSSSS` format (26 chars).
  ● [app/cpy/CSDAT01Y.cpy:42-55]

`COSGN00C` uses `WS-CURDATE-DATA` (via `FUNCTION CURRENT-DATE`),
`WS-CURDATE-MM-DD-YY`, and `WS-CURTIME-HH-MM-SS`. `WS-TIMESTAMP` is not
referenced by this program. ● [app/cbl/COSGN00C.cbl:179, 190, 196]

### CSMSG01Y — message constants

`CCDA-COMMON-MESSAGES` (level-01):
- `CCDA-MSG-THANK-YOU` = `'Thank you for using CardDemo application...      '`
  (50 chars) — used on PF3 exit. ● [app/cpy/CSMSG01Y.cpy:18-19]
  [app/cbl/COSGN00C.cbl:89]
- `CCDA-MSG-INVALID-KEY` = `'Invalid key pressed. Please see below...         '`
  (50 chars) — used on invalid AID key. ● [app/cpy/CSMSG01Y.cpy:20-21]
  [app/cbl/COSGN00C.cbl:93]

Note: `CCDA-MSG-THANK-YOU` (from CSMSG01Y) is a different constant from
`CCDA-THANK-YOU` (from COTTL01Y) — they have different text and different
lengths. ● [app/cpy/CSMSG01Y.cpy:18-19] [app/cpy/COTTL01Y.cpy:23-24]

### DFHAID / DFHBMSCA

`COPY DFHAID` provides the AID key constants (`DFHENTER`, `DFHPF3`, etc.)
used in the `EVALUATE EIBAID` block. ● [app/cbl/COSGN00C.cbl:57, 86-88]
`COPY DFHBMSCA` provides BMS attribute constants. ● [app/cbl/COSGN00C.cbl:58]
These are IBM-provided CICS copybooks, not part of this unit's source.

---

## Error handling and abend paths

### Error paths (re-display sign-on screen)

All error conditions re-display the sign-on screen with a message and
cursor positioning. None cause a CICS ABEND:

1. **Empty User ID**: message `'Please enter User ID ...'`, cursor on
   `USERIDL`. ● [app/cbl/COSGN00C.cbl:118-122]
2. **Empty Password**: message `'Please enter Password ...'`, cursor on
   `PASSWDL`. ● [app/cbl/COSGN00C.cbl:123-127]
3. **Wrong Password** (read OK, password mismatch): message
   `'Wrong Password. Try again ...'`, cursor on `PASSWDL`.
   ● [app/cbl/COSGN00C.cbl:241-246]
4. **User Not Found** (CICS RESP=13): message `'User not found. Try
   again ...'`, cursor on `USERIDL`. ● [app/cbl/COSGN00C.cbl:247-251]
5. **Other CICS READ error**: message `'Unable to verify the User ...'`,
   cursor on `USERIDL`. ● [app/cbl/COSGN00C.cbl:252-257]
6. **Invalid AID key** (not ENTER or PF3): message `CCDA-MSG-INVALID-KEY`,
   re-display screen. ● [app/cbl/COSGN00C.cbl:91-94]

### PF3 exit path

On PF3: sends `CCDA-MSG-THANK-YOU` as plain text via `CICS SEND TEXT`, then
`CICS RETURN` (no TRANSID — conversation terminates).
● [app/cbl/COSGN00C.cbl:88-90, 162-172]

### Abend path

There is **no explicit ABEND** in this program. Unlike the batch programs
(`CBACT04C`, `CBTRN01C`, `CBTRN02C`) which call `CEE3ABD` on file errors,
`COSGN00C` handles all CICS READ errors via the `EVALUATE WS-RESP-CD` block
and re-displays the screen. ● [app/cbl/COSGN00C.cbl:221-257]

No `EXEC CICS ABEND`, no `CALL CEE3ABD`, no `HANDLE ABEND` appears anywhere
in the source. ● [app/cbl/COSGN00C.cbl:1-260]

---

## XCTL routing — admin vs user menu

The routing decision is based on `CDEMO-USRTYP-ADMIN` (88-level on
`CDEMO-USER-TYPE = 'A'`), which is set from `SEC-USR-TYPE` read from the
VSAM record:

- **Admin** (`SEC-USR-TYPE = 'A'`): `EXEC CICS XCTL PROGRAM('COADM01C')
  COMMAREA(CARDDEMO-COMMAREA) END-EXEC` — transfers control to the admin
  menu program. ● [app/cbl/COSGN00C.cbl:230-234]
- **Non-admin** (anything else, expected `'U'`): `EXEC CICS XCTL
  PROGRAM('COMEN01C') COMMAREA(CARDDEMO-COMMAREA) END-EXEC` — transfers
  control to the user menu program. ● [app/cbl/COSGN00C.cbl:235-239]

The `ELSE` branch is not explicitly restricted to `CDEMO-USRTYP-USER` — any
`SEC-USR-TYPE` value other than `'A'` routes to `COMEN01C`. This means a
user with a type of e.g. `'X'` (not in the 88-level definitions) would be
routed to the user menu. ○ [app/cbl/COSGN00C.cbl:235-239]

> ▲ anomaly-candidate: The ELSE branch at line 235 catches any
> `SEC-USR-TYPE` that is not `'A'`, including unexpected values. There is
> no validation that `SEC-USR-TYPE` is one of the defined values (`'A'` or
> `'U'`). A corrupt or unexpected value would be treated as a regular user
> and routed to `COMEN01C`. [app/cbl/COSGN00C.cbl:230-239]

---

## Worked example — successful sign-on as ADMIN001

1. User enters transaction `CC00`. `EIBCALEN = 0` (first entry).
2. `MAIN-PARA` clears error flag and message, sees `EIBCALEN = 0`, clears
   `COSGN0AO`, sets cursor to `USERIDL`, sends sign-on screen.
3. Screen displays with header (title, date, time, APPLID, SYSID) and
   empty USERID/PASSWD fields. `CICS RETURN TRANSID('CC00')
   COMMAREA(CARDDEMO-COMMAREA)` — pseudo-conversational return.
4. User types `ADMIN001` in USERID, `PASSWORDA` in PASSWD, presses ENTER.
5. CICS re-invokes `COSGN00C` with `EIBCALEN > 0`, `EIBAID = DFHENTER`.
6. `PROCESS-ENTER-KEY`: `CICS RECEIVE` into `COSGN0AI`.
7. Input validation: `USERIDI` is not spaces, `PASSWDI` is not spaces →
   `CONTINUE`.
8. `FUNCTION UPPER-CASE(USERIDI)` → `WS-USER-ID = 'ADMIN001'`,
   `CDEMO-USER-ID = 'ADMIN001'`.
   `FUNCTION UPPER-CASE(PASSWDI)` → `WS-USER-PWD = 'PASSWORDA'`.
9. `READ-USER-SEC-FILE`: `CICS READ DATASET('USRSEC') RIDFLD('ADMIN001')
   KEYLENGTH(8) INTO(SEC-USER-DATA)`. RESP = 0 (found).
10. `SEC-USR-PWD = 'PASSWORDA'` = `WS-USER-PWD = 'PASSWORDA'` → match.
11. Commarea populated: `CDEMO-FROM-TRANID = 'CC00'`,
    `CDEMO-FROM-PROGRAM = 'COSGN00C'`, `CDEMO-USER-ID = 'ADMIN001'`,
    `CDEMO-USER-TYPE = 'A'`, `CDEMO-PGM-CONTEXT = 0`.
12. `CDEMO-USRTYP-ADMIN` is TRUE → `CICS XCTL PROGRAM('COADM01C')
    COMMAREA(CARDDEMO-COMMAREA)` — control transfers to admin menu.

● [app/cbl/COSGN00C.cbl:73-240]

---

## Worked example — failed sign-on (wrong password)

1-5. Same as above up to `CICS RECEIVE`.
6-8. User enters `USER0001` / `WRONGPWD`. Upper-cased:
   `WS-USER-ID = 'USER0001'`, `WS-USER-PWD = 'WRONGPWD'`,
   `CDEMO-USER-ID = 'USER0001'` (set early at line 134).
9. `CICS READ` RESP = 0 (record found). `SEC-USR-PWD = 'PASSWORDU'` ≠
   `WS-USER-PWD = 'WRONGPWD'` → mismatch.
10. Message `'Wrong Password. Try again ...'`, cursor to `PASSWDL`,
    `SEND-SIGNON-SCREEN`.
11. Falls through to `CICS RETURN TRANSID('CC00')
    COMMAREA(CARDDEMO-COMMAREA)` — the commarea carries
    `CDEMO-USER-ID = 'USER0001'` (set at line 134, before validation), but
    `CDEMO-USER-TYPE` is whatever was in the commarea from the prior
    pseudo-conversational cycle (likely spaces on first re-entry). No XCTL
    occurs, so no downstream program receives this commarea.

● [app/cbl/COSGN00C.cbl:132-140, 221-246, 98-102]

---

## Worked example — user not found

1-5. Same as above.
6-8. User enters `NOBODY` / `WHATEVER`. `WS-USER-ID = 'NOBODY'`.
9. `CICS READ` RESP = 13 (not found).
10. Message `'User not found. Try again ...'`, cursor to `USERIDL`,
    `SEND-SIGNON-SCREEN`.
11. `CICS RETURN` — same as wrong-password path.

● [app/cbl/COSGN00C.cbl:211-251, 98-102]
