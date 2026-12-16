# Unit `authentication-and-session` — entities

VERBATIM names introduced by this unit, for the orchestrator to merge into
`retrospec/ledger/canonical.md`. Never edited there by this worker.

**Ledger collision check.** Every name below was checked against
`retrospec/ledger/canonical.md` (84 entries from `interest-calculation` and
`transaction-posting`). `●` **No name in this unit already appears in the
ledger** — this unit is disjoint from the two batch units by name. What DOES
overlap is CONCEPT, under different names; those are listed in the final
section as `▲ concept overlap` and MUST NOT be merged or renamed.

---

## Records / structures

- `●` **`SEC-USER-DATA`** — the user security record: the authentication
  entity. 80 bytes, flat, read by the sign-on program.
  [app/cpy/CSUSR01Y.cpy:17-23], read at [app/cbl/COSGN00C.cbl:211-214].
- `●` **`CARDDEMO-COMMAREA`** — the shared CICS session context passed between
  every online program of the application; the carrier of the signed-on
  identity. [app/cpy/COCOM01Y.cpy:19-44], passed at
  [app/cbl/COSGN00C.cbl:98-102], [app/cbl/COSGN00C.cbl:233],
  [app/cbl/COSGN00C.cbl:238].
- `●` **`CDEMO-GENERAL-INFO`** — the navigation + identity group of the
  commarea. [app/cpy/COCOM01Y.cpy:20-31].
- `●` **`CDEMO-CUSTOMER-INFO`** — the customer group of the commarea; never
  populated by this unit. [app/cpy/COCOM01Y.cpy:32-36].
- `●` **`CDEMO-ACCOUNT-INFO`** — the account group of the commarea; never
  populated by this unit. [app/cpy/COCOM01Y.cpy:37-39].
- `●` **`CDEMO-CARD-INFO`** — the card group of the commarea; never populated
  by this unit. [app/cpy/COCOM01Y.cpy:40-41].
- `●` **`CDEMO-MORE-INFO`** — last-map / last-mapset group used for screen
  return navigation; never populated by this unit.
  [app/cpy/COCOM01Y.cpy:42-44].
- `●` **`WS-DATE-TIME`** — the shared date/time work area used to render the
  screen header. [app/cpy/CSDAT01Y.cpy:17-55], used at
  [app/cbl/COSGN00C.cbl:179].
- `●` **`CCDA-SCREEN-TITLE`** — the shared screen-title constants block.
  [app/cpy/COTTL01Y.cpy:17-24].
- `●` **`CCDA-COMMON-MESSAGES`** — the shared message-literal block.
  [app/cpy/CSMSG01Y.cpy:17-21].
- `●` **`WS-VARIABLES`** — the sign-on program's own working-storage group,
  holding the submitted credentials. [app/cbl/COSGN00C.cbl:35-46].
- `●` **`COSGN0AI`** / **`COSGN0AO`** — the generated BMS symbolic map, input
  view and its `REDEFINES` output view. [app/cpy-bms/COSGN00.CPY:17],
  [app/cpy-bms/COSGN00.CPY:85].
- `●` **`DFHCOMMAREA`** / **`LK-COMMAREA`** — the LINKAGE declaration of the
  inbound commarea in `COSGN00C`; declared as a variable-length byte array and
  never referenced in the PROCEDURE DIVISION.
  [app/cbl/COSGN00C.cbl:65-67].

## Key business identifiers

- `●` **`SEC-USR-ID`** (`PIC X(08)`) — the user identifier; the primary key of
  the security file (`KEYS(8,0)`). [app/cpy/CSUSR01Y.cpy:18],
  [app/jcl/DUSRSECJ.jcl:65], used as `RIDFLD` at
  [app/cbl/COSGN00C.cbl:215].
- `●` **`CDEMO-USER-ID`** (`PIC X(08)`) — the same identifier on the session
  side; set from raw screen input before verification and again after a
  successful compare. [app/cpy/COCOM01Y.cpy:25],
  [app/cbl/COSGN00C.cbl:134], [app/cbl/COSGN00C.cbl:226].
- `●` **`WS-USER-ID`** (`PIC X(08)`) — the upper-cased submitted user id; a
  third name for the same concept inside the program.
  [app/cbl/COSGN00C.cbl:45], [app/cbl/COSGN00C.cbl:132-133].
- `●` **`SEC-USR-PWD`** (`PIC X(08)`) — the stored password, CLEAR TEXT; the
  right operand of the only credential comparison **in `COSGN00C`**.
  [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:223].
  `◐` That it is the only credential comparison in the application's sign-on as
  a whole is an inference: this packet holds one online program
  [app/cbl/COSGN00C.cbl:23] and cannot see the rest of the estate.
- `●` **`WS-USER-PWD`** (`PIC X(08)`) — the submitted password after
  `FUNCTION UPPER-CASE`; the left operand of that comparison.
  [app/cbl/COSGN00C.cbl:46], [app/cbl/COSGN00C.cbl:135-136],
  [app/cbl/COSGN00C.cbl:223].
- `●` **`SEC-USR-TYPE`** (`PIC X(01)`) — the role byte on the security record;
  the sole authorisation input **of `COSGN00C`**, copied to
  `CDEMO-USER-TYPE` and then tested to pick the target program.
  [app/cpy/CSUSR01Y.cpy:22], [app/cbl/COSGN00C.cbl:227],
  [app/cbl/COSGN00C.cbl:230].
  `◐` That it is the sole source of authorisation in the application is an
  inference beyond this packet: no consumer of `CDEMO-USER-TYPE` is in the nine
  files, so nothing here shows whether a downstream program applies further
  checks [app/cpy/COCOM01Y.cpy:26-28]. Open question Q-13.
- `●` **`CDEMO-USER-TYPE`** (`PIC X(01)`) — the same role byte on the session
  side, with the only level-88 enumeration of its domain.
  [app/cpy/COCOM01Y.cpy:26-28], [app/cbl/COSGN00C.cbl:227],
  [app/cbl/COSGN00C.cbl:230].
- `●` **`SEC-USR-FNAME`** / **`SEC-USR-LNAME`** (`PIC X(20)` each) — the user's
  first and last name on the security record; read into storage but never
  displayed or forwarded by this unit. [app/cpy/CSUSR01Y.cpy:19-20].
- `●` **`SEC-USR-FILLER`** (`PIC X(23)`) — the unused 23-byte tail of the
  security record. [app/cpy/CSUSR01Y.cpy:23].
- `●` **`CDEMO-PGM-CONTEXT`** (`PIC 9(01)`) — the commarea's own first-entry /
  re-entry indicator; set to zero on success and never tested here.
  [app/cpy/COCOM01Y.cpy:29-31], [app/cbl/COSGN00C.cbl:228].
- `●` **`CDEMO-FROM-TRANID`** (`PIC X(04)`) / **`CDEMO-FROM-PROGRAM`**
  (`PIC X(08)`) — the navigation breadcrumb written on a successful sign-on.
  [app/cpy/COCOM01Y.cpy:21-22], [app/cbl/COSGN00C.cbl:224-225].
- `●` **`CDEMO-TO-TRANID`** (`PIC X(04)`) / **`CDEMO-TO-PROGRAM`**
  (`PIC X(08)`) — the forward-navigation pair; declared, never set here.
  [app/cpy/COCOM01Y.cpy:23-24].
- `●` **`CDEMO-CUST-ID`** (`PIC 9(09)`) — customer identifier slot on the
  session context. [app/cpy/COCOM01Y.cpy:33].
- `●` **`CDEMO-ACCT-ID`** (`PIC 9(11)`) — account identifier slot on the
  session context. [app/cpy/COCOM01Y.cpy:38].
- `●` **`CDEMO-ACCT-STATUS`** (`PIC X(01)`) — account status slot on the
  session context. [app/cpy/COCOM01Y.cpy:39].
- `●` **`CDEMO-CARD-NUM`** (`PIC 9(16)`) — card number slot on the session
  context, declared NUMERIC. [app/cpy/COCOM01Y.cpy:41].
- `●` **`CDEMO-CUST-FNAME`** / **`CDEMO-CUST-MNAME`** / **`CDEMO-CUST-LNAME`**
  (`PIC X(25)` each) — customer name slots on the session context.
  [app/cpy/COCOM01Y.cpy:34-36].
- `●` **`CDEMO-LAST-MAP`** / **`CDEMO-LAST-MAPSET`** (`PIC X(7)` each) — the
  screen-return slots on the session context. [app/cpy/COCOM01Y.cpy:43-44].

## Reserved / literal values observed

- `●` **`'A'`** — `SEC-USR-TYPE` value meaning administrator; the level-88
  `CDEMO-USRTYP-ADMIN` and the only value that routes to the admin menu.
  [app/cpy/COCOM01Y.cpy:27], [app/cbl/COSGN00C.cbl:230],
  [app/jcl/DUSRSECJ.jcl:35-39].
- `●` **`'U'`** — `SEC-USR-TYPE` value meaning regular user; the level-88
  `CDEMO-USRTYP-USER`, declared but never referenced by the sign-on program.
  [app/cpy/COCOM01Y.cpy:28], [app/jcl/DUSRSECJ.jcl:40-44].
- `●` **`'CC00'`** — the sign-on transaction id, re-armed on every
  pseudo-conversational return. [app/cbl/COSGN00C.cbl:37],
  [app/cbl/COSGN00C.cbl:99].
- `●` **`'USRSEC  '`** — the CICS file name of the security file.
  [app/cbl/COSGN00C.cbl:39], [app/cbl/COSGN00C.cbl:212].
- `●` **`13`** — the CICS `RESP` value the program treats as "user not found",
  coded as a bare literal rather than `DFHRESP(NOTFND)`.
  [app/cbl/COSGN00C.cbl:247].
- `●` **`0`** — the CICS `RESP` value for a successful read, the only gateway
  to the credential compare. [app/cbl/COSGN00C.cbl:222].
- `●` **`'PASSWORD'`** — the single password literal shared by all ten seeded
  accounts. [app/jcl/DUSRSECJ.jcl:35-44].
- `●` **`'________'`** — the `INITIAL` value of the password map field, which
  carries `FSET`. [app/bms/COSGN00.bms:175], [app/bms/COSGN00.bms:180].
  `◐` That this is therefore what an untouched password field returns is a
  behavioural inference from the standard 3270 `FSET`+`INITIAL` rule, not
  something the anchor states — the same `◐` as `analysis.md` §3.1 and
  `flows.md` §A.4. Open question Q-09.
- `●` **`'Wrong Password. Try again ...'`** — the failure message for an
  existing user with a bad password. [app/cbl/COSGN00C.cbl:242].
- `●` **`'User not found. Try again ...'`** — the failure message for an
  unknown user id; together with the previous one it forms a user-enumeration
  oracle. [app/cbl/COSGN00C.cbl:249].
- `●` **`'Unable to verify the User ...'`** — the catch-all message for every
  other CICS file condition. [app/cbl/COSGN00C.cbl:254].
- `●` **`'Please enter User ID ...'`** — the blank-user-id message.
  [app/cbl/COSGN00C.cbl:120].
- `●` **`'Please enter Password ...'`** — the blank-password message.
  [app/cbl/COSGN00C.cbl:125].
- `●` **`CCDA-MSG-THANK-YOU`** = `'Thank you for using CardDemo application...
  '` — the F3 exit message. [app/cpy/CSMSG01Y.cpy:18-19].
- `●` **`CCDA-MSG-INVALID-KEY`** = `'Invalid key pressed. Please see below...
  '` — the unsupported-AID message. [app/cpy/CSMSG01Y.cpy:20-21].
- `●` **`CCDA-TITLE01`** = `'      AWS Mainframe Modernization       '` —
  screen title line 1. [app/cpy/COTTL01Y.cpy:18-19].
- `●` **`CCDA-TITLE02`** = `'              CardDemo                  '` —
  screen title line 2, with a commented-out alternative
  `'  Credit Card Demo Application (CCDA)   '` above it.
  [app/cpy/COTTL01Y.cpy:20-22].
- `●` **`CCDA-THANK-YOU`** = `'Thank you for using CCDA application... '` — a
  second, unused exit literal. [app/cpy/COTTL01Y.cpy:23-24].
- `●` **`'ENTER=Sign-on  F3=Exit'`** — the map footer declaring the only two
  supported AIDs. [app/bms/COSGN00.bms:205].

## Programs / transactions / jobs

- `●` **`COSGN00C`** — the CICS sign-on program; its own banner calls it
  "Signon Screen for the CardDemo Application". [app/cbl/COSGN00C.cbl:23],
  [app/cbl/COSGN00C.cbl:2-5].
  `◐` That it is the SINGLE authentication point of the online application is
  an inference the packet cannot carry: the PROGRAM-ID proves the name, not
  uniqueness, and no other online program is in these nine files. Open question
  Q-13.
- `●` **`CC00`** — its transaction id. [app/cbl/COSGN00C.cbl:37].
- `●` **`'COADM01C'`** — the program-name literal reached by `EXEC CICS XCTL`
  when `CDEMO-USRTYP-ADMIN` is true, i.e. `SEC-USR-TYPE = 'A'`.
  [app/cbl/COSGN00C.cbl:232], [app/cbl/COSGN00C.cbl:230-234].
  `◐` That the program behind the literal is "the admin menu program" is an
  inference from the name and from the branch that reaches it; the program is
  not in this packet, so nothing here shows what it does.
- `●` **`'COMEN01C'`** — the program-name literal reached by `EXEC CICS XCTL`
  for every other `SEC-USR-TYPE` value. [app/cbl/COSGN00C.cbl:237],
  [app/cbl/COSGN00C.cbl:236-239].
  `◐` "The regular user menu program" is likewise an inference from the name;
  not in this packet.
- `●` **`DUSRSECJ`** — the JCL job 'DEF USRSEC FILE' that defines and loads the
  user security file. [app/jcl/DUSRSECJ.jcl:1].

## BMS maps

- `●` **`COSGN00`** — the sign-on mapset. [app/bms/COSGN00.bms:19].
- `●` **`COSGN0A`** — the sign-on map itself, 24x80.
  [app/bms/COSGN00.bms:26-28], referenced at [app/cbl/COSGN00C.cbl:111-112].
- `●` **`USERID`** — the user id input field, `ATTRB=(FSET,IC,NORM,UNPROT)`,
  8 characters, displayed. [app/bms/COSGN00.bms:156-160].
- `●` **`PASSWD`** — the password input field, `ATTRB=(DRK,FSET,UNPROT)`,
  8 characters, non-display, pre-filled with `'________'`.
  [app/bms/COSGN00.bms:175-180].
- `●` **`ERRMSG`** — the 78-character message field, `ATTRB=(ASKIP,BRT,FSET)`,
  red. [app/bms/COSGN00.bms:197-200].
- `●` **`TRNNAME`**, **`TITLE01`**, **`CURDATE`**, **`PGMNAME`**, **`TITLE02`**,
  **`CURTIME`**, **`APPLID`**, **`SYSID`** — the header fields of the map.
  [app/bms/COSGN00.bms:34-93].

## Copybooks

- `●` **`CSUSR01Y`** — user security record layout.
  [app/cpy/CSUSR01Y.cpy:1-23], used at [app/cbl/COSGN00C.cbl:55].
- `●` **`COCOM01Y`** — the shared commarea layout ("Communication area for
  CardDemo application programs"). [app/cpy/COCOM01Y.cpy:1-44], used at
  [app/cbl/COSGN00C.cbl:48].
- `●` **`COSGN00`** (in `app/cpy-bms/`) — the generated BMS symbolic map
  copybook; same base name as the mapset source.
  [app/cpy-bms/COSGN00.CPY:17-152], used at [app/cbl/COSGN00C.cbl:50].
- `●` **`COTTL01Y`** — screen title constants. [app/cpy/COTTL01Y.cpy:1-24],
  used at [app/cbl/COSGN00C.cbl:52].
- `●` **`CSDAT01Y`** — date/time work area. [app/cpy/CSDAT01Y.cpy:1-55], used
  at [app/cbl/COSGN00C.cbl:53].
- `●` **`CSMSG01Y`** — common message constants. [app/cpy/CSMSG01Y.cpy:1-21],
  used at [app/cbl/COSGN00C.cbl:54].
- `●` **`DFHAID`** — CICS-supplied AID equates (`DFHENTER`, `DFHPF3`).
  [app/cbl/COSGN00C.cbl:57], used at [app/cbl/COSGN00C.cbl:86],
  [app/cbl/COSGN00C.cbl:88]. (name only; product copybook, not in the repo)
- `●` **`DFHBMSCA`** — CICS-supplied BMS attribute equates; copied but no
  symbol from it is referenced in the program.
  [app/cbl/COSGN00C.cbl:58], [app/cbl/COSGN00C.cbl:72-257].
- `●` **`DFHATTR`** — commented out. [app/cbl/COSGN00C.cbl:59].

## Datasets (physical entities)

- `●` `AWS.M2.CARDDEMO.USRSEC.PS` — the flat security file built from in-stream
  data. [app/jcl/DUSRSECJ.jcl:25], [app/jcl/DUSRSECJ.jcl:46].
- `●` `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` — the user security KSDS,
  `KEYS(8,0)`, `RECORDSIZE(80,80)`, `REUSE`, `TRACKS(45,15)`,
  `FREESPACE(10,15)`, `CISZ(8192)`. [app/jcl/DUSRSECJ.jcl:64-71].
- `●` `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.DAT` — its DATA component.
  [app/jcl/DUSRSECJ.jcl:72].
- `●` `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS.IDX` — its INDEX component.
  [app/jcl/DUSRSECJ.jcl:73].

## Seeded identities (data entities present in the source)

- `●` `ADMIN001` `MARGARET GOLD`, type `A` [app/jcl/DUSRSECJ.jcl:35]
- `●` `ADMIN002` `RUSSELL RUSSELL`, type `A` [app/jcl/DUSRSECJ.jcl:36]
- `●` `ADMIN003` `RAYMOND WHITMORE`, type `A` [app/jcl/DUSRSECJ.jcl:37]
- `●` `ADMIN004` `EMMANUEL CASGRAIN`, type `A` [app/jcl/DUSRSECJ.jcl:38]
- `●` `ADMIN005` `GRANVILLE LACHAPELLE`, type `A` [app/jcl/DUSRSECJ.jcl:39]
- `●` `USER0001` `LAWRENCE THOMAS`, type `U` [app/jcl/DUSRSECJ.jcl:40]
- `●` `USER0002` `AJITH KUMAR`, type `U` [app/jcl/DUSRSECJ.jcl:41]
- `●` `USER0003` `LAURITZ ALME`, type `U` [app/jcl/DUSRSECJ.jcl:42]
- `●` `USER0004` `AVERARDO MAZZI`, type `U` [app/jcl/DUSRSECJ.jcl:43]
- `●` `USER0005` `LEE TING`, type `U` [app/jcl/DUSRSECJ.jcl:44]

---

## Names already in `retrospec/ledger/canonical.md`

`●` **None.** No entity name contributed by this unit appears verbatim in the
canonical ledger as of the `transaction-posting` merge.

## `▲ Concept overlaps` — record, do NOT merge or rename

These are DIFFERENT names for concepts the ledger already carries under other
names. Per the ledger's own rule, both sides stay as written.

- `▲` **`CDEMO-ACCT-ID`** (`PIC 9(11)`) [app/cpy/COCOM01Y.cpy:38] is the same
  account identifier the ledger holds as `ACCT-ID` / `TRANCAT-ACCT-ID` /
  `XREF-ACCT-ID` / `FD-ACCT-ID` / `FD-TRANCAT-ACCT-ID` (`9(11)`). Same width,
  new name, session-context vantage point.
- `▲` **`CDEMO-CARD-NUM`** (`PIC 9(16)`) [app/cpy/COCOM01Y.cpy:41] is the same
  card number the ledger holds as `XREF-CARD-NUM` / `TRAN-CARD-NUM` /
  `DALYTRAN-CARD-NUM` / `FD-XREF-CARD-NUM` — but declared **`PIC 9(16)`
  (numeric)** here versus **`PIC X(16)` (alphanumeric)** on every ledger entry.
  A genuine type disagreement across the estate, not just a naming one.
- `▲` **`CDEMO-CUST-ID`** (`PIC 9(09)`) [app/cpy/COCOM01Y.cpy:33] is the same
  customer identifier the ledger holds as `XREF-CUST-ID` / `FD-XREF-CUST-NUM`
  (`9(09)`).
- `▲` **`CDEMO-ACCT-STATUS`** (`PIC X(01)`) [app/cpy/COCOM01Y.cpy:39] names an
  account status; the ledger carries `ACCOUNT-RECORD` but no status field by
  name, so this may be a third name for a field of `CVACT01Y` — unresolved
  from this packet.
- `▲` **`COSGN00`** is used as BOTH a BMS mapset name [app/bms/COSGN00.bms:19]
  and a copybook name [app/cpy-bms/COSGN00.CPY:17], in two different
  directories — a name collision inside this unit's own scope, preserved.
- `▲` `SEC-USR-ID` / `CDEMO-USER-ID` / `WS-USER-ID` are three names for the one
  user identifier, in three layers [app/cpy/CSUSR01Y.cpy:18],
  [app/cpy/COCOM01Y.cpy:25], [app/cbl/COSGN00C.cbl:45] — recorded as an
  in-unit alias set, not merged.
- `▲` `SEC-USR-PWD` / `WS-USER-PWD` likewise for the password
  [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:46]; and
  `SEC-USR-TYPE` / `CDEMO-USER-TYPE` for the role
  [app/cpy/CSUSR01Y.cpy:22], [app/cpy/COCOM01Y.cpy:26].
- `▲` `WS-CURDATE-MM` (month) [app/cpy/CSDAT01Y.cpy:31] and `WS-CURTIME-MM`
  (minute) [app/cpy/CSDAT01Y.cpy:39] are near-identical names for different
  units of time in the same copybook.
- `▲` `CCDA-THANK-YOU` [app/cpy/COTTL01Y.cpy:23] and `CCDA-MSG-THANK-YOU`
  [app/cpy/CSMSG01Y.cpy:18] are two different literals for the same message, in
  two different copybooks; only the second is used.
- `▲` The VSAM component suffixes here are `.DAT` / `.IDX`
  [app/jcl/DUSRSECJ.jcl:72-73], whereas the ledger's transaction-master
  components use `.DATA` / `.INDEX` — an estate-wide naming inconsistency.
