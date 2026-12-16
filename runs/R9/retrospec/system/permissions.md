# permissions.md — business knowledge (Lens 2): roles and authorization

Evidence-only reconstruction of the CardDemo authorization model. Anchors are
repo-relative `file:line`; glyphs per `.specify/extensions/retrospec/references/confidence.md`.

## 1. The persisted role field

The system persists a single-byte role on every user record in the `USRSEC`
VSAM file ●:

- Record layout `SEC-USER-DATA` in copybook `CSUSR01Y`, field
  `SEC-USR-TYPE PIC X(01)` ● [app/cpy/CSUSR01Y.cpy:17-23] — the 80-byte record
  of the `USRSEC` KSDS cluster (key `SEC-USR-ID X(08)`, `KEYS(8,0)`
  `RECORDSIZE(80,80)` ● [app/jcl/DUSRSECJ.jcl:65-66]; CICS file definition
  `DEFINE FILE(USRSEC)` ● [app/csd/CARDDEMO.CSD:88]).
- The runtime mirror is the commarea field `CDEMO-USER-TYPE PIC X(01)` with its
  two 88 levels `CDEMO-USRTYP-ADMIN VALUE 'A'` and `CDEMO-USRTYP-USER VALUE 'U'`
  ● [app/cpy/COCOM01Y.cpy:25-28]. This is the only place the two role values
  are given names ●.
- The only statement that copies the persisted byte into the session is
  `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` on the successful-credential path of
  the sign-on program ● [app/cbl/COSGN00C.cbl:223-228].

Roles found (R=2), with anchors:

| Role byte | Meaning | Persisted | Interpreted |
|---|---|---|---|
| `'A'` | Admin | 57th byte of seed records `ADMIN001`–`ADMIN005` (e.g. `...PASSWORDA`) ● [app/jcl/DUSRSECJ.jcl:35-39] | `CDEMO-USRTYP-ADMIN` ● [app/cpy/COCOM01Y.cpy:27], tested at sign-on routing ● [app/cbl/COSGN00C.cbl:230] |
| `'U'` | User | 57th byte of seed records `USER0001`–`USER0005` (e.g. `...PASSWORDU`) ● [app/jcl/DUSRSECJ.jcl:40-44] | `CDEMO-USRTYP-USER` ● [app/cpy/COCOM01Y.cpy:28], tested at the main-menu gate ● [app/cbl/COMEN01C.cbl:136] |

No other role/privilege/level field exists in any record layout: grepping
`app/cpy/**` and `app/cbl/**` for role/security/level/privilege/user-type finds
only `CDEMO-USER-TYPE` ● [app/cpy/COCOM01Y.cpy:26], `SEC-USR-TYPE`
● [app/cpy/CSUSR01Y.cpy:22], and the `ERR-LEVEL` message field of the
authorization-processing module (a screen error field, not a role)
● [app/app-authorization-ims-db2-mq/cpy/CCPAUERY.cpy:25].

## 2. Enforcement points

### 2.1 Role checks (statements that read the role to decide something) — 2 in the whole corpus

| # | Point | What it decides | Anchor |
|---|---|---|---|
| E1 | Sign-on routing: after password match, `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE`, then `IF CDEMO-USRTYP-ADMIN` → `XCTL COADM01C` (admin menu), else `XCTL COMEN01C` (main menu) | which menu an authenticated user lands on; this is the **only** gate in front of the admin menu and everything behind it | ● [app/cbl/COSGN00C.cbl:223-240] |
| E2 | Main-menu option gate: `IF CDEMO-USRTYP-USER AND CDEMO-MENU-OPT-USRTYPE(WS-OPTION) = 'A'` → error `'No access - Admin Only option... '` and no dispatch | blocks a `'U'` session from options the menu table marks `'A'` | ● [app/cbl/COMEN01C.cbl:136-143] (message ● [app/cbl/COMEN01C.cbl:140]) |
| (E0) | Role propagation: the `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` itself | not a decision; the single bridge from persisted role to session role | ● [app/cbl/COSGN00C.cbl:227] |

The option-type table E2 reads is `CDEMO-MENU-OPT-USRTYPE` in `COMEN02Y`
● [app/cpy/COMEN02Y.cpy:93-98]; all 11 main-menu options carry `'U'`
● [app/cpy/COMEN02Y.cpy:25-90], so the E2 gate is currently inert — no option
is admin-marked (see §5, divergence D3).

### 2.2 Session-existence redirects (authentication-presence, not role)

These programs never read the role; they refuse to run without a commarea by
`XCTL`-ing back to `COSGN00C` when `EIBCALEN = 0`:

| Program | Anchor |
|---|---|
| `COMEN01C` (CM00 main menu) | ● [app/cbl/COMEN01C.cbl:82-84] |
| `COADM01C` (CA00 admin menu) | ● [app/cbl/COADM01C.cbl:86-88] |
| `COUSR00C` (CU00 user list) | ● [app/cbl/COUSR00C.cbl:110-112] |
| `COUSR01C` (CU01 user add) | ● [app/cbl/COUSR01C.cbl:78-80] |
| `COUSR02C` (CU02 user update) | ● [app/cbl/COUSR02C.cbl:90-92] |
| `COUSR03C` (CU03 user delete) | ● [app/cbl/COUSR03C.cbl:90-92] |
| `COTRN00C` (CT00 transaction list) | ● [app/cbl/COTRN00C.cbl:107-109] |
| `COTRN01C` (CT01 transaction view) | ● [app/cbl/COTRN01C.cbl:94-96] |
| `COTRN02C` (CT02 transaction add) | ● [app/cbl/COTRN02C.cbl:115-117] |
| `COBIL00C` (CB00 bill payment) | ● [app/cbl/COBIL00C.cbl:107-109] |
| `CORPT00C` (CR00 transaction reports) | ● [app/cbl/CORPT00C.cbl:172-174] |
| `COPAUS1C` (CPVD pending-auth detail) | ● [app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:165-169] |

### 2.3 Platform level

Every CICS transaction in the group `CARDDEMO` is defined with
`RESSEC(NO) CMDSEC(NO)` — no external security manager checks on any
transaction ● [app/csd/CARDDEMO.CSD:314] [app/csd/CARDDEMO.CSD:334]
[app/csd/CARDDEMO.CSD:385] [app/csd/CARDDEMO.CSD:406] (same pair on every
transaction definition in the file, read end to end ● [app/csd/CARDDEMO.CSD:306-488];
likewise `CPVD`/`CPVS`/`CP00` ● [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:39-66]
and `CTLI`/`CTTU` ● [app/app-transaction-type-db2/csd/CRDDEMOD.csd:25-42]).
Authorization is therefore entirely in-program — and §2.1 shows the in-program
surface is two decision points.

## 3. Role × action matrix

Rows: the two persisted roles plus the unauthenticated case (direct transaction
invocation with `EIBCALEN = 0`, reachable because transactions are `STATUS(ENABLED)`
and `CMDSEC(NO)`/`RESSEC(NO)` ● [app/csd/CARDDEMO.CSD:378-386]). Columns: the
online actions (transaction → program) from the `retrospec/ledger/units.json`
inventory; the anchor on each cell is the statement that decides it.

| Action (tran → program, unit) | Admin `'A'` | User `'U'` | Unauthenticated direct |
|---|---|---|---|
| CC00 sign-on → `COSGN00C` (authentication-and-session) | allowed (entry point) ● [app/cbl/COSGN00C.cbl:80-96] | allowed ● [app/cbl/COSGN00C.cbl:80-96] | allowed ● [app/cbl/COSGN00C.cbl:80-96] |
| CA00 admin menu → `COADM01C` (user-administration) | allowed — routed here by E1 ● [app/cbl/COSGN00C.cbl:230-234] | denied — never routed here by E1 ● [app/cbl/COSGN00C.cbl:235-239]; direct CA00 hits the session redirect ● [app/cbl/COADM01C.cbl:86-88]; no role check inside the menu itself ● [app/cbl/COADM01C.cbl:140-148] | denied ● [app/cbl/COADM01C.cbl:86-88] |
| CU00 user list → `COUSR00C` (user-administration) | allowed — admin-menu option 1 ● [app/cpy/COADM02Y.cpy:26-29], dispatched ● [app/cbl/COADM01C.cbl:140-148]; no role check in program | denied — no main-menu option exists ● [app/cpy/COMEN02Y.cpy:25-90]; direct CU00 hits session redirect ● [app/cbl/COUSR00C.cbl:110-112] | denied ● [app/cbl/COUSR00C.cbl:110-112] |
| CU01 user add → `COUSR01C` (user-administration) | allowed — admin-menu option 2 ● [app/cpy/COADM02Y.cpy:31-34]; no role check in program ● [app/cbl/COUSR01C.cbl:153-160] | denied — same routing/redirect evidence ● [app/cbl/COUSR01C.cbl:78-80] ● [app/cpy/COMEN02Y.cpy:25-90] | denied ● [app/cbl/COUSR01C.cbl:78-80] |
| CU02 user update → `COUSR02C` (user-administration) | allowed — admin-menu option 3 ● [app/cpy/COADM02Y.cpy:36-39]; no role check in program ● [app/cbl/COUSR02C.cbl:215-239] | denied ● [app/cbl/COUSR02C.cbl:90-92] ● [app/cpy/COMEN02Y.cpy:25-90] | denied ● [app/cbl/COUSR02C.cbl:90-92] |
| CU03 user delete → `COUSR03C` (user-administration) | allowed — admin-menu option 4 ● [app/cpy/COADM02Y.cpy:41-44]; no role check in program, deletes any user id ● [app/cbl/COUSR03C.cbl:156-169] | denied ● [app/cbl/COUSR03C.cbl:90-92] ● [app/cpy/COMEN02Y.cpy:25-90] | denied ● [app/cbl/COUSR03C.cbl:90-92] |
| CTLI transaction-type list → `COTRTLIC` (transaction-type-reference) | allowed — admin-menu option 5 ● [app/cpy/COADM02Y.cpy:46-49] | **allowed** — no menu route, but direct invocation proceeds and even fabricates `'A'`: `IF EIBCALEN = 0 ... SET CDEMO-USRTYP-ADMIN TO TRUE` ● [app/app-transaction-type-db2/cbl/COTRTLIC.cbl:515-525] | **allowed** ● [app/app-transaction-type-db2/cbl/COTRTLIC.cbl:515-525] |
| CTTU transaction-type maintenance → `COTRTUPC` (transaction-type-reference) | allowed — admin-menu option 6 ● [app/cpy/COADM02Y.cpy:50-53] | **allowed** — direct invocation proceeds uninitialized (`IF EIBCALEN IS EQUAL TO 0 ... INITIALIZE CARDDEMO-COMMAREA`, no sign-on, no role check) ● [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:366-374] | **allowed** ● [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:366-374] |
| CM00 main menu → `COMEN01C` (menu-navigation) | n/a — never routed here at sign-on ● [app/cbl/COSGN00C.cbl:230-234] | allowed ● [app/cbl/COSGN00C.cbl:235-239] | denied ● [app/cbl/COMEN01C.cbl:82-84] |
| CCLI card list → `COCRDLIC` (card-management) | allowed (menu option 3) ● [app/cpy/COMEN02Y.cpy:37-41] | allowed ● [app/cpy/COMEN02Y.cpy:37-41] [app/cbl/COMEN01C.cbl:136-143] | **allowed** — `IF EIBCALEN = 0` initializes the commarea, `SET CDEMO-USRTYP-USER TO TRUE`, proceeds ● [app/cbl/COCRDLIC.cbl:315-325] |
| CCDL card view → `COCRDSLC` (card-management) | allowed (menu option 4) ● [app/cpy/COMEN02Y.cpy:43-47] | allowed ● [app/cpy/COMEN02Y.cpy:43-47] | **allowed** — proceeds uninitialized ● [app/cbl/COCRDSLC.cbl:268-272] |
| CCUP card update → `COCRDUPC` (card-management) | allowed (menu option 5) ● [app/cpy/COMEN02Y.cpy:49-53] | allowed ● [app/cpy/COMEN02Y.cpy:49-53] | **allowed** — proceeds uninitialized ● [app/cbl/COCRDUPC.cbl:388-394] |
| CAVW account view → `COACTVWC` (account-management) | allowed (menu option 1) ● [app/cpy/COMEN02Y.cpy:25-29] | allowed ● [app/cpy/COMEN02Y.cpy:25-29] | **allowed** — proceeds uninitialized ● [app/cbl/COACTVWC.cbl:282-285] |
| CAUP account update → `COACTUPC` (account-management) | allowed (menu option 2) ● [app/cpy/COMEN02Y.cpy:31-35] | allowed ● [app/cpy/COMEN02Y.cpy:31-35] | **allowed** — proceeds uninitialized ● [app/cbl/COACTUPC.cbl:880-886] |
| CT00 transaction list → `COTRN00C` (transaction-inquiry) | allowed (menu option 6) ● [app/cpy/COMEN02Y.cpy:55-59] | allowed ● [app/cpy/COMEN02Y.cpy:55-59] | denied ● [app/cbl/COTRN00C.cbl:107-109] |
| CT01 transaction view → `COTRN01C` (transaction-inquiry) | allowed (menu option 7) ● [app/cpy/COMEN02Y.cpy:61-65] | allowed ● [app/cpy/COMEN02Y.cpy:61-65] | denied ● [app/cbl/COTRN01C.cbl:94-96] |
| CT02 transaction add → `COTRN02C` (transaction-inquiry) | allowed (menu option 8) ● [app/cpy/COMEN02Y.cpy:67-72] | allowed — option is `'U'` ● [app/cpy/COMEN02Y.cpy:67-72] | denied ● [app/cbl/COTRN02C.cbl:115-117] |
| CB00 bill payment → `COBIL00C` (bill-payment) | allowed (menu option 10) ● [app/cpy/COMEN02Y.cpy:80-84] | allowed ● [app/cpy/COMEN02Y.cpy:80-84] | denied ● [app/cbl/COBIL00C.cbl:107-109] |
| CR00 transaction reports → `CORPT00C` (reporting) | allowed (menu option 9) ● [app/cpy/COMEN02Y.cpy:74-78] | allowed ● [app/cpy/COMEN02Y.cpy:74-78] | denied ● [app/cbl/CORPT00C.cbl:172-174] |
| CPVS pending-auth summary → `COPAUS0C` (authorization-processing) | allowed (menu option 11) ● [app/cpy/COMEN02Y.cpy:86-90] | allowed ● [app/cpy/COMEN02Y.cpy:86-90] | **allowed** — `IF EIBCALEN = 0` initializes and sends the list screen ● [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:190-198] |
| CPVD pending-auth detail → `COPAUS1C` (authorization-processing) | allowed (reached from CPVS) ● [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:316-318] | allowed ● same | denied ● [app/app-authorization-ims-db2-mq/cbl/COPAUS1C.cbl:165-169] |
| CDV1 developer transaction → `COCRDSEC` | unknown ○ — transaction is defined, `PROGRAM(COCRDSEC)`, `STATUS(ENABLED)` ● [app/csd/CARDDEMO.CSD:388-396], but no `COCRDSEC` source exists anywhere in the corpus (searched `app/**`); behaviour cannot be determined | unknown ○ | unknown ○ |
| Batch entry points: `CBACT01C`/`CBACT02C`/`CBACT03C` (account-management), `CBACT04C` (interest-calculation), `CBTRN01C`/`CBTRN02C` (transaction-posting), `CBTRN03C` (reporting), `CBCUS01C`/`CBEXPORT`/`CBIMPORT` (customer-data-management), `CBSTM03A`/`CBSTM03B` (statements), `CBPAUP0C` (authorization-processing) | no role check exists in any of them — batch has no in-program authorization surface (whole procedure divisions are file operations and `DISPLAY`s; the transaction validation is existence/limit/expiry checking, not authorization ● [app/cbl/CBACT04C.cbl:180-652] ● [app/cbl/CBTRN01C.cbl:154-494] ● [app/cbl/CBTRN02C.cbl:370-422]); protection is job-submission security, outside this corpus ◐ | same | same |

Reading of the matrix: apart from the sign-on routing (E1) and the inert menu
gate (E2), **every online action is open to any signed-on user**, and eight
transaction programs accept fully unauthenticated direct invocation (§4).

## 4. Actions with NO authorization check at all (feeds anomaly class S2)

1. ● **Admin menu dispatch** — `COADM01C` dispatches to any option without
   reading `CDEMO-USER-TYPE`; its option table has no per-option usertype column
   ● [app/cbl/COADM01C.cbl:140-148] [app/cpy/COADM02Y.cpy:55-59]. The admin
   surface is protected only by the sign-on routing (E1) and the session
   redirect ● [app/cbl/COADM01C.cbl:86-88].
2. ● **User administration programs** — `COUSR00C`, `COUSR01C`, `COUSR02C`,
   `COUSR03C` contain no role check; they list, create, update and delete
   `USRSEC` records (including the role byte itself) on any commarea-bearing
   invocation ● [app/cbl/COUSR01C.cbl:153-160] [app/cbl/COUSR02C.cbl:215-239]
   [app/cbl/COUSR03C.cbl:156-169].
3. ● **No role-value validation** — user add/update accept any non-blank
   `USRTYPEI` byte (`WHEN USRTYPEI ... = SPACES OR LOW-VALUES` is the only
   check); no `A`/`U` domain test anywhere ● [app/cbl/COUSR01C.cbl:142-158]
   [app/cbl/COUSR02C.cbl:204-232]. `COUSR03C` deletes admin accounts with no
   restriction ● [app/cbl/COUSR03C.cbl:145-169].
4. ● **Unauthenticated direct invocation** — eight transactions proceed with
   `EIBCALEN = 0` (no sign-on, no session): `CCLI` ● [app/cbl/COCRDLIC.cbl:315-325],
   `CCDL` ● [app/cbl/COCRDSLC.cbl:268-272], `CCUP` ● [app/cbl/COCRDUPC.cbl:388-394],
   `CAVW` ● [app/cbl/COACTVWC.cbl:282-285], `CAUP` ● [app/cbl/COACTUPC.cbl:880-886],
   `CTLI` ● [app/app-transaction-type-db2/cbl/COTRTLIC.cbl:515-525], `CTTU`
   ● [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:366-374], `CPVS`
   ● [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:190-198]. `CTLI` and
   `CTTU` are Db2 reference-data maintenance — admin-menu options reachable
   without authentication.
5. ● **In-app batch job submission** — `CORPT00C` (main-menu option 9, open to
   `'U'`) writes in-stream JCL (`//TRNRPT00 JOB ...`, `//STEP10 EXEC
   PROC=TRANREPT`) to the `JOBS` TDQ (internal reader) with no role or
   confirmation check on submission ● [app/cbl/CORPT00C.cbl:82-125]
   [app/cbl/CORPT00C.cbl:498-523]; the TDQ is defined for job submission with no
   security attributes ● [app/csd/CARDDEMO.CSD:499-505].
6. ● **Batch programs** — every `CB*` program has no authorization surface
   (no screens, no transactions, no role reads; their "validation" is
   existence/limit/expiry checking, not authorization): `CBACT04C`'s entire
   procedure division is file operations and `DISPLAY`s
   ● [app/cbl/CBACT04C.cbl:180-652]; the posting validators likewise
   ● [app/cbl/CBTRN01C.cbl:154-494] ● [app/cbl/CBTRN02C.cbl:370-422]. Any
   user who can submit JCL runs them; that control is outside the corpus ◐.
7. ○ **CDV1** — the `COCRDSEC` "DEVELOPER TRANSACTION" is `STATUS(ENABLED)` in
   the CSD ● [app/csd/CARDDEMO.CSD:388-396] but its source is absent from the
   corpus; whether it checks anything cannot be determined.
8. ● Residue transactions `CDRA` (`COACCT01`) and `CDRD` (`CODATE01`) are
   defined enabled with `RESSEC(NO) CMDSEC(NO)` and their programs are
   unassigned residue in the inventory ● [app/app-vsam-mq/csd/CRDDEMOM.csd:17-34];
   no role check exists in the corpus for them ○ (out of the 15-unit scope).

## 5. Divergences between persisted role data and runtime role usage

- **D1 — role re-stamping on navigation (runtime role diverges from `USRSEC`).**
  ● `COCRDSLC`, `COCRDUPC`, `COACTVWC`, `COACTUPC` stamp the session `'U'`
  (`SET CDEMO-USRTYP-USER TO TRUE`) on their PF3 exit toward the main menu:
  [app/cbl/COCRDSLC.cbl:326] [app/cbl/COCRDUPC.cbl:464] [app/cbl/COACTVWC.cbl:344]
  [app/cbl/COACTUPC.cbl:947]. ● `COTRTLIC` and `COTRTUPC` stamp `'A'`
  (`SET CDEMO-USRTYP-ADMIN TO TRUE`) on their PF3 exit toward the admin menu:
  [app/app-transaction-type-db2/cbl/COTRTLIC.cbl:611] [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:448].
  ● `COTRTLIC` also stamps `'U'` before `XCTL` to the add screen
  [app/app-transaction-type-db2/cbl/COTRTLIC.cbl:634] and `'A'` at first
  direct entry [app/app-transaction-type-db2/cbl/COTRTLIC.cbl:520]; `COCRDLIC`
  stamps `'U'` at first direct entry [app/cbl/COCRDLIC.cbl:320]. Consequence
  ◐: an admin returning from card/account functions lands on the main menu
  as `'U'`; a user exiting the Db2 transaction-type screens lands as `'A'` —
  the session role is navigation state, not the persisted identity.
- **D2 — dead propagation code.** ● The copy that would re-sync the session
  role from the record is commented out in `COUSR01C`
  (`* MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE`) ● [app/cbl/COUSR01C.cbl:173] and
  in `COMEN01C` (`* MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE`) ● [app/cbl/COMEN01C.cbl:182];
  the same block's user-id copy is commented out with it
  [app/cbl/COMEN01C.cbl:181] [app/cbl/COUSR01C.cbl:172].
- **D3 — privilege widening in the menu table.** ● Option 8's display name is
  `'Transaction Add'` with required type `'U'`, while the line above it is the
  commented-out `'Transaction Add (Admin Only)'` ● [app/cpy/COMEN02Y.cpy:67-72]:
  transaction add was admin-only and was opened to all users, leaving the E2
  gate with zero `'A'` options to enforce (all 11 are `'U'` ● [app/cpy/COMEN02Y.cpy:25-90]).
- **D4 — role values outside the `A`/`U` pair bypass the menu gate.** ● E2
  blocks only `CDEMO-USRTYP-USER` sessions ● [app/cbl/COMEN01C.cbl:136-137];
  since add/update accept any non-blank type byte (§4.3) and the 88 levels
  define only `'A'`/`'U'` ● [app/cpy/COCOM01Y.cpy:26-28], a session carrying
  any other byte (or spaces after a direct invocation that only
  `INITIALIZE`s ● [app/cbl/COCRDUPC.cbl:388-394]) is neither admin nor user and
  would not match the gate's `CDEMO-USRTYP-USER` condition ◐ (currently
  unobservable because no option is `'A'`-marked).
- **D5 — admin menu has no per-option type column.** ● The main menu table
  carries `CDEMO-MENU-OPT-USRTYPE` per option ● [app/cpy/COMEN02Y.cpy:93-98]
  but the admin table `CDEMO-ADMIN-OPT` has only `NUM`, `NAME`, `PGMNAME`
  ● [app/cpy/COADM02Y.cpy:55-59] — the two menus enforce at different
  strengths (one inert gate vs none at all).

## Summary counts

- Roles: 2 (`'A'` admin, `'U'` user) ● [app/cpy/COCOM01Y.cpy:27-28] [app/jcl/DUSRSECJ.jcl:35-44]
- Role decision points: 2 (E1 sign-on routing, E2 main-menu gate)
- Session-existence redirects: 12 (§2.2)
- Platform security: none on any transaction (`RESSEC(NO) CMDSEC(NO)` ● [app/csd/CARDDEMO.CSD:306-488])
- Every fact above carries a repo-relative anchor; no role is invented beyond
  the two persisted values.
