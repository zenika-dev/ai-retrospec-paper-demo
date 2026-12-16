# Rules - authentication-and-session

## BR-100 - user id required
- statement: Sign-on rejects a blank User ID (spaces or low-values) with the message 'Please enter User ID ...' and repositions the cursor on the User ID field; no credential lookup is performed.
- anchors: `app/cbl/COSGN00C.cbl:117-122`, `app/cbl/COSGN00C.cbl:138-140`
- units affected: authentication-and-session
- confidence: ●
- evidence: `EVALUATE TRUE` sets `WS-ERR-FLG 'Y'` and re-sends; the `READ-USER-SEC-FILE` is gated by `IF NOT ERR-FLG-ON` [app/cbl/COSGN00C.cbl:138-140].

## BR-101 - password required
- statement: Sign-on rejects a blank Password (spaces or low-values) with the message 'Please enter Password ...' and repositions the cursor on the Password field; no credential lookup is performed.
- anchors: `app/cbl/COSGN00C.cbl:123-127`, `app/cbl/COSGN00C.cbl:138-140`
- units affected: authentication-and-session
- confidence: ●
- evidence: Second `EVALUATE TRUE` branch mirrors BR-100; the same `IF NOT ERR-FLG-ON` gate skips the read.

## BR-102 - credentials case-folded
- statement: Both the User ID and the Password are folded to upper case before verification, making credentials case-insensitive (e.g. 'password' authenticates as 'PASSWORD').
- anchors: `app/cbl/COSGN00C.cbl:132-136`
- units affected: authentication-and-session
- confidence: ●
- evidence: `MOVE FUNCTION UPPER-CASE(...)` applied to `USERIDI` (into `WS-USER-ID`/`CDEMO-USER-ID`) and to `PASSWDI` (into `WS-USER-PWD`).

## BR-103 - identity lookup by exact 8-byte key
- statement: A user is resolved by a single keyed read of CICS file `USRSEC` with `RIDFLD` = the upper-cased user id and `KEYLENGTH` 8; no partial, wildcard or secondary lookup exists.
- anchors: `app/cbl/COSGN00C.cbl:211-219`, `app/cbl/COSGN00C.cbl:39`
- units affected: authentication-and-session
- confidence: ●
- evidence: `EXEC CICS READ DATASET (WS-USRSEC-FILE) RIDFLD (WS-USER-ID) KEYLENGTH (LENGTH OF WS-USER-ID)`; `WS-USRSEC-FILE PIC X(08) VALUE 'USRSEC  '`; the program's only file access is this one read.

## BR-104 - unknown user rejected
- statement: A user id with no `USRSEC` record (read RESP 13, `NOTFND`) is rejected with the message 'User not found. Try again ...' and the cursor repositioned on the User ID field.
- anchors: `app/cbl/COSGN00C.cbl:247-251`
- units affected: authentication-and-session
- confidence: ●
- evidence: `WHEN 13` branch of `EVALUATE WS-RESP-CD` sets the flag, message and cursor, then re-sends the screen.

## BR-105 - cleartext password equality
- statement: Authentication compares the stored password against the entered password by direct string equality of cleartext values; no hashing, salting or encoding is applied on either side.
- anchors: `app/cbl/COSGN00C.cbl:222-223`, `app/cpy/CSUSR01Y.cpy:21`
- units affected: authentication-and-session
- confidence: ●
- evidence: `IF SEC-USR-PWD = WS-USER-PWD` over `SEC-USR-PWD PIC X(08)` stored as cleartext in the 80-byte record.

## BR-106 - wrong password rejected
- statement: A known user whose stored `SEC-USR-PWD` differs from the entered password is rejected with the message 'Wrong Password. Try again ...' and the cursor repositioned on the Password field.
- anchors: `app/cbl/COSGN00C.cbl:241-246`
- units affected: authentication-and-session
- confidence: ●
- evidence: `ELSE` of the password comparison sets the message and `MOVE -1 TO PASSWDL OF COSGN0AI`, then re-sends.

## BR-107 - unreadable registry rejected
- statement: Any `USRSEC` read failure other than not-found (RESP other than 0 or 13) is rejected with the message 'Unable to verify the User ...' and the cursor repositioned on the User ID field.
- anchors: `app/cbl/COSGN00C.cbl:252-256`
- units affected: authentication-and-session
- confidence: ●
- evidence: `WHEN OTHER` branch of `EVALUATE WS-RESP-CD`; `RESP2` is captured but never tested.

## BR-108 - unlimited sign-on retries, no lockout
- statement: The system imposes no limit, delay or lockout on failed sign-on attempts: after every failure the sign-on screen is re-presented and any number of consecutive retries is accepted.
- anchors: `app/cbl/COSGN00C.cbl:241-256`, `app/cbl/COSGN00C.cbl:98-102`
- units affected: authentication-and-session
- confidence: ●
- evidence: Every failure branch only sets a message and re-sends; all then fall through to the plain commarea `RETURN`, and no counter/delay/lockout statement exists anywhere in the fully read program.

## BR-109 - credential length bounded to 8 characters
- statement: User ID and Password entry is bounded to 8 characters each (BMS field `LENGTH=8`); longer input cannot reach the program.
- anchors: `app/bms/COSGN00.bms:156-160`, `app/bms/COSGN00.bms:175-180`
- units affected: authentication-and-session
- confidence: ●
- evidence: `USERID` and `PASSWD` map fields both declare `LENGTH=8`, matching `WS-USER-ID`/`WS-USER-PWD PIC X(08)`.

## BR-110 - password masked on entry
- statement: The Password field is displayed dark (`DRK`) so typed characters are not echoed to the screen; the field renders as '________' initially.
- anchors: `app/bms/COSGN00.bms:175-180`
- units affected: authentication-and-session
- confidence: ●
- evidence: `PASSWD DFHMDF ATTRB=(DRK,FSET,UNPROT) ... INITIAL='________'`.

## BR-111 - session context built on success
- statement: On successful authentication the program builds the session commarea as `CDEMO-FROM-TRANID='CC00'`, `CDEMO-FROM-PROGRAM='COSGN00C'`, `CDEMO-USER-ID` = the upper-cased entered id, `CDEMO-USER-TYPE` = the record's `SEC-USR-TYPE`, `CDEMO-PGM-CONTEXT = 0` (enter state), then hands it to the menu.
- anchors: `app/cbl/COSGN00C.cbl:224-228`, `app/cpy/COCOM01Y.cpy:20-31`
- units affected: authentication-and-session
- confidence: ●
- evidence: Five `MOVE`s into `CDEMO-GENERAL-INFO`; `CDEMO-PGM-ENTER VALUE 0` per [app/cpy/COCOM01Y.cpy:30].

## BR-112 - admin/user routing by type byte
- statement: An authenticated user with type 'A' is transferred (`XCTL`, same CICS task) to the admin menu program `COADM01C`; any other type value goes to the user menu program `COMEN01C` — the single-byte user type is the sole authorization decision at sign-on.
- anchors: `app/cbl/COSGN00C.cbl:230-240`, `app/cpy/COCOM01Y.cpy:27-28`
- units affected: authentication-and-session, user-administration, menu-navigation
- confidence: ●
- evidence: `IF CDEMO-USRTYP-ADMIN` (88 on `'A'`) selects the `XCTL PROGRAM`; `COADM01C` is owned by user-administration and `COMEN01C` by menu-navigation — both receive `CARDDEMO-COMMAREA` as their session token. Cross-cutting.

## BR-113 - user types are 'A' and 'U' only
- statement: User classification is a single byte (`SEC-USR-TYPE`/`CDEMO-USER-TYPE`) with exactly two recognized values: 'A' (admin) and 'U' (user).
- anchors: `app/cpy/COCOM01Y.cpy:26-28`, `app/jcl/DUSRSECJ.jcl:35-44`
- units affected: authentication-and-session, user-administration, menu-navigation
- confidence: ●
- evidence: 88-levels `CDEMO-USRTYP-ADMIN VALUE 'A'` / `CDEMO-USRTYP-USER VALUE 'U'`; all ten seed records carry 'A' or 'U'. Note: `CSUSR01Y` itself declares no 88 on `SEC-USR-TYPE` [app/cpy/CSUSR01Y.cpy:22]. Cross-cutting (downstream menus branch on the same byte).

## BR-114 - pseudo-conversational park on CC00
- statement: Every sign-on path that neither `XCTL`s nor ends the conversation re-parks the terminal on transaction `CC00` carrying the full `CARDDEMO-COMMAREA` as retained CICS session state until the next keypress.
- anchors: `app/cbl/COSGN00C.cbl:98-102`, `app/cpy/COCOM01Y.cpy:19`
- units affected: authentication-and-session
- confidence: ●
- evidence: `EXEC CICS RETURN TRANSID (WS-TRANID) COMMAREA (CARDDEMO-COMMAREA) LENGTH(LENGTH OF CARDDEMO-COMMAREA)`; `WS-TRANID PIC X(04) VALUE 'CC00'` [app/cbl/COSGN00C.cbl:37].

## BR-115 - incoming commarea contents ignored
- statement: The sign-on program never reads the incoming commarea's contents; only its length distinguishes invocations — `EIBCALEN = 0` shows a fresh sign-on screen with the cursor on User ID, any non-zero length dispatches on the attention key (`EIBAID`).
- anchors: `app/cbl/COSGN00C.cbl:80-96`, `app/cbl/COSGN00C.cbl:64-67`
- units affected: authentication-and-session
- confidence: ●
- evidence: The linkage `DFHCOMMAREA`/`LK-COMMAREA` is declared but no statement references it; only `EIBCALEN` and `EIBAID` are tested.

## BR-116 - PF3 exits the session
- statement: Pressing PF3 at the sign-on screen ends the pseudo-conversation: the terminal receives the plain text 'Thank you for using CardDemo application...' and is released (the bare `RETURN` names no next transaction).
- anchors: `app/cbl/COSGN00C.cbl:88-90`, `app/cbl/COSGN00C.cbl:162-172`, `app/bms/COSGN00.bms:201-205`
- units affected: authentication-and-session
- confidence: ●
- evidence: `SEND-PLAIN-TEXT` does `SEND TEXT ... ERASE FREEKB` then `EXEC CICS RETURN` with no operands; the map legend advertises `F3=Exit`.

## BR-117 - invalid attention key rejected
- statement: Any attention key other than ENTER or PF3 (e.g. CLEAR, PA, other PF keys) is rejected with the message 'Invalid key pressed. Please see below...' and the sign-on screen redisplayed; the session stays parked on `CC00`.
- anchors: `app/cbl/COSGN00C.cbl:91-94`, `app/cpy/CSMSG01Y.cpy:20-21`
- units affected: authentication-and-session
- confidence: ●
- evidence: `WHEN OTHER` of `EVALUATE EIBAID` moves `CCDA-MSG-INVALID-KEY` and re-sends, then falls through to the commarea `RETURN`.

## BR-118 - failed RECEIVE MAP undetected
- statement: A failed `RECEIVE MAP` is never detected (`RESP`/`RESP2` are captured but untested), so validation proceeds on stale or low-value input and a receive failure surfaces as a blank-field message ('Please enter User ID ...') rather than as a receive error.
- anchors: `app/cbl/COSGN00C.cbl:110-115`, `app/cbl/COSGN00C.cbl:117-130`
- units affected: authentication-and-session
- confidence: ●
- evidence: `RESP(WS-RESP-CD) RESP2(WS-REAS-CD)` captured at 113-114 with no test before the `EVALUATE TRUE` at 117; `WS-RESP-CD` is next written by the `READ` at 217.

## BR-119 - attempted id stamped into commarea before verification
- statement: The upper-cased entered User ID is written into the session commarea (`CDEMO-USER-ID`) before verification runs, so the commarea retained across a failed sign-on carries the attempted id; nothing in this unit reads it back.
- anchors: `app/cbl/COSGN00C.cbl:132-134`, `app/cbl/COSGN00C.cbl:138-140`, `app/cbl/COSGN00C.cbl:98-102`
- units affected: authentication-and-session
- confidence: ●
- evidence: The `MOVE` at 132-134 executes unconditionally after the presence checks (error branches fall through), before the `IF NOT ERR-FLG-ON` gate; per BR-115 the incoming commarea is never read.

## BR-120 - user-security record layout invariant
- statement: A user-security record is exactly 80 bytes keyed by the 8-byte `SEC-USR-ID`: first name `X(20)`, last name `X(20)`, cleartext password `X(08)`, type `X(01)`, filler `X(23)`; the VSAM cluster is defined with `KEYS(8,0)` and `RECORDSIZE(80,80)`.
- anchors: `app/cpy/CSUSR01Y.cpy:17-23`, `app/jcl/DUSRSECJ.jcl:65-66`
- units affected: authentication-and-session, user-administration
- confidence: ●
- evidence: PIC clauses sum to 80 bytes (positions in the data dictionary are derived ◐); the JCL cluster definition matches; `COADM01C` (user-administration) manages the same records. Cross-cutting.

## BR-121 - provisioning replaces the registry
- statement: Running job `DUSRSECJ` replaces the entire user registry: it pre-deletes the old `AWS.M2.CARDDEMO.USRSEC.PS`, deletes and redefines `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (tolerating absence with `SET MAXCC = 0`), then `REPRO`s the seed records — any users registered since the last run are lost.
- anchors: `app/jcl/DUSRSECJ.jcl:23-26`, `app/jcl/DUSRSECJ.jcl:58-74`, `app/jcl/DUSRSECJ.jcl:80-88`
- units affected: authentication-and-session, user-administration
- confidence: ●
- evidence: `PREDEL` (IEFBR14) deletes the PS; `STEP02` (IDCAMS) `DELETE` + `DEFINE CLUSTER` with `REUSE`; `STEP03` `REPRO` copies PS into the KSDS. Cross-cutting: the registry consumed by user-administration is reset.

## BR-122 - fixed seed accounts, shared password
- statement: The provisioned registry contains exactly ten accounts — `ADMIN001`..`ADMIN005` (type 'A') and `USER0001`..`USER0005` (type 'U') — all sharing the same cleartext password 'PASSWORD'.
- anchors: `app/jcl/DUSRSECJ.jcl:35-44`
- units affected: authentication-and-session, user-administration
- confidence: ●
- evidence: Ten in-stream 80-byte records; every record's password bytes are the literal `PASSWORD` with the type byte appended. Cross-cutting: these are the bootstrap credentials for every downstream function.

## BR-123 - header date and time display
- statement: Every sign-on screen shows the current date as mm/dd/yy — the year being the last two digits of the 4-digit `CURRENT-DATE` year — and the time as hh:mm:ss, recomputed at each send.
- anchors: `app/cbl/COSGN00C.cbl:179-196`, `app/cpy/CSDAT01Y.cpy:30-41`
- units affected: authentication-and-session
- confidence: ●
- evidence: `MOVE WS-CURDATE-YEAR(3:2) TO WS-CURDATE-YY`; the display-only 2-digit year does not feed any date arithmetic.

## BR-124 - single error line presentation
- statement: All sign-on errors are rendered one at a time on the map's 78-character bright red `ERRMSG` line at row 23, and the screen is re-sent with `ERASE`.
- anchors: `app/cbl/COSGN00C.cbl:145-157`, `app/bms/COSGN00.bms:197-200`
- units affected: authentication-and-session
- confidence: ●
- evidence: `MOVE WS-MESSAGE TO ERRMSGO OF COSGN0AO` then `SEND MAP('COSGN0A') ... ERASE CURSOR`; `ERRMSG DFHMDF ATTRB=(ASKIP,BRT,FSET) COLOR=RED LENGTH=78 POS=(23,1)`.

## BR-125 - session identity handed downstream without re-validation
- statement: The authenticated identity (`CDEMO-USER-ID`, `CDEMO-USER-TYPE`) is passed to the menu programs as trusted commarea state with no re-validation anywhere in this unit; downstream programs receive identity purely on the sign-on program's word.
- anchors: `app/cbl/COSGN00C.cbl:224-239`, `app/cpy/COCOM01Y.cpy:19-31`
- units affected: authentication-and-session, user-administration, menu-navigation
- confidence: ●
- evidence: The commarea built at 224-228 is `XCTL`ed at 230-239 with no signature, token or re-check in the fully read source; whether the menus re-validate is outside this unit's files (open question Q2 in the excavation). Cross-cutting trust boundary.
