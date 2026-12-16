# permissions.md — role × action permission matrix (Lens 2)

Built from the three excavated Protocol A units (`authentication-and-session`,
`interest-calculation`, `transaction-posting`) plus the canonical ledger. Every
claim carries an anchor and a confidence glyph (`●` confirmed, `◐` inferred,
`○` gap) per `references/confidence.md`.

## 1. The persisted role field

The role the code persists is **`SEC-USR-TYPE`**, the user-type field of the
`SEC-USER-DATA` record stored in the `USRSEC` VSAM KSDS
(`AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, 80-byte records, key `SEC-USR-ID`) ●
[app/cpy/CSUSR01Y.cpy:17-23] [app/jcl/DUSRSECJ.jcl:65-66].

Verbatim declaration: `05 SEC-USR-TYPE PIC X(01).` ● [app/cpy/CSUSR01Y.cpy:22].

- No 88s are attached to `SEC-USR-TYPE` in the record copybook — the field has
  no declared value domain ● [app/cpy/CSUSR01Y.cpy:17-23].
- Observed values come from the seed data only: `'A'` for `ADMIN001`-`ADMIN005`,
  `'U'` for `USER0001`-`USER0005` ◐ (value set inferred from seed records, not
  from a declared domain) [app/jcl/DUSRSECJ.jcl:35-44].
- The write side of this field (the programs that maintain `USRSEC`) belongs to
  the `user-administration` unit, which this run did NOT excavate — whether any
  write-side validation of `SEC-USR-TYPE` exists is unverified ○.

## 2. Role × action matrix

Roles are the two values the code persists and names at runtime: **admin**
(`'A'`, 88 `CDEMO-USRTYP-ADMIN VALUE 'A'`) and **regular user** (`'U'`, 88
`CDEMO-USRTYP-USER VALUE 'U'`) ● [app/cpy/COCOM01Y.cpy:26-28]. Actions are
those evidenced in the three excavated units.

| # | Action (unit) | Admin `'A'` | Regular user `'U'` | Enforcement point |
|---|---|---|---|---|
| 1 | Sign-on / credential check (authentication-and-session) | allowed | allowed | Credential gate — not role-based: keyed `READ` of FILE `USRSEC` by user id, then plaintext compare `IF SEC-USR-PWD = WS-USER-PWD` ● [app/cbl/COSGN00C.cbl:211-219] [app/cbl/COSGN00C.cbl:222-223] |
| 2 | Route to admin menu `COADM01C` (authentication-and-session) | allowed | blocked | `IF CDEMO-USRTYP-ADMIN` → `EXEC CICS XCTL PROGRAM('COADM01C')` ● [app/cbl/COSGN00C.cbl:230-234] |
| 3 | Route to user menu `COMEN01C` (authentication-and-session) | blocked (takes branch 2) | allowed | `ELSE` → `EXEC CICS XCTL PROGRAM('COMEN01C')` — the else is NOT a test of `'U'`: any value other than `'A'` lands here ● [app/cbl/COSGN00C.cbl:235-240] |
| 4 | Batch interest run — `INTCALC` job → `CBACT04C` (interest-calculation) | no check found | no check found | **No check found.** Batch entry `//STEP15 EXEC PGM=CBACT04C,PARM='2022071800'`; the program's only input is `EXTERNAL-PARMS` (`PARM-DATE`) — no commarea, no session, no role field anywhere in the unit (all six packet files read fully end to end per the excavation) ● entry [app/jcl/INTCALC.jcl:22] [app/cbl/CBACT04C.cbl:180]; the run rewrites account-master balances unconditionally at the account break ● [app/cbl/CBACT04C.cbl:352-356] |
| 5 | Batch posting run — `POSTTRAN` job → `CBTRN02C` (transaction-posting) | no check found | no check found | **No check found.** Batch entry `//STEP15 EXEC PGM=CBTRN02C`; the excavation's S2 verdict: "No authorization or role check exists anywhere in the unit's programs or JCL" — no commarea, no role field (both critical programs read fully end to end) ● entry [app/jcl/POSTTRAN.jcl:23]; posting loop and account-master `REWRITE` ● [app/cbl/CBTRN02C.cbl:193-234] [app/cbl/CBTRN02C.cbl:545-554] |

Notes on the matrix:

- The sign-on gate itself is weak as an authentication control: all 10 seed
  users share the plaintext password `PASSWORD` ● [app/jcl/DUSRSECJ.jcl:35-44],
  and credentials are upper-cased before comparison (case-insensitive
  matching) ● [app/cbl/COSGN00C.cbl:132-136]. These feed anomaly class S1, not
  S2, but they bound how much the "allowed" cells above actually restrict
  anyone ◐.
- The routing decision (rows 2-3) is the ONLY role-based check evidenced
  anywhere in the three excavated units ● (whole-unit reads recorded in
  `retrospec/units/*/analysis.md`).

## 3. Divergences: persisted role data vs runtime role data

Persisted side: `SEC-USR-TYPE PIC X(01)` in the 80-byte VSAM record, no 88s, no
declared domain ● [app/cpy/CSUSR01Y.cpy:22]. Runtime side:
`CDEMO-USER-TYPE PIC X(01)` in the 160-byte ◐ `CARDDEMO-COMMAREA`, with 88s
`CDEMO-USRTYP-ADMIN 'A'` / `CDEMO-USRTYP-USER 'U'` ●
[app/cpy/COCOM01Y.cpy:26-28].

1. **Unvalidated copy.** The record value is moved verbatim into the commarea:
   `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` ● [app/cbl/COSGN00C.cbl:227].
   `SEC-USR-TYPE` is never validated against the `'A'`/`'U'` set — a corrupted
   or unexpected persisted value travels into the session context unchanged ◐.
2. **The `'U'` 88 is never tested.** Routing evaluates only
   `CDEMO-USRTYP-ADMIN`; the `ELSE` catches everything non-`'A'` ●
   [app/cbl/COSGN00C.cbl:230-240]. So at runtime the effective role test is
   binary "admin / not-admin", while the persisted data implies a two-value
   domain — the `CDEMO-USRTYP-USER` 88 ● [app/cpy/COCOM01Y.cpy:28] is dead at
   the only enforcement point read in this run. Unexpected types are silently
   treated as regular users: fail-closed, but neither rejected nor logged
   (S2-adjacent, per the auth unit's analysis) ◐.
3. **Incoming commarea role data is discarded on `CC00` re-entry.** The linkage
   `DFHCOMMAREA`/`LK-COMMAREA` is declared but never referenced; only
   `EIBCALEN` is consumed ● [app/cbl/COSGN00C.cbl:64-67] [app/cbl/COSGN00C.cbl:80].
   The persisted `USRSEC` record is therefore the sole role authority at every
   sign-on pass; any role state a downstream program wrote into the commarea
   does not survive a return to `CC00` ●.
4. **Outbound commarea is partial.** At successful sign-on only
   `CDEMO-GENERAL-INFO` is populated (`CDEMO-FROM-TRANID`, `CDEMO-FROM-PROGRAM`,
   `CDEMO-USER-ID`, `CDEMO-USER-TYPE`, `CDEMO-PGM-CONTEXT=0`); `CDEMO-TO-TRANID`,
   `CDEMO-TO-PROGRAM` and the customer/account/card blocks are NOT initialized
   ● [app/cbl/COSGN00C.cbl:224-228] [app/cpy/COCOM01Y.cpy:23-44]. Downstream
   programs receive the role in the commarea via `XCTL`/`RETURN COMMAREA` ●
   [app/cbl/COSGN00C.cbl:231-239] [app/cbl/COSGN00C.cbl:98-102] — whether any
   of them re-checks it is unverified (see scope note) ○.

## 4. Actions lacking any check (feeds anomaly class S2)

Every evidenced action with NO authorization check of any kind in the
excavated code:

1. **Batch interest run** (`INTCALC` → `CBACT04C`) — rewrites account-master
   balances (`ADD WS-TOTAL-INT TO ACCT-CURR-BAL` + `REWRITE`) with no user
   identity, no role, no session in the program or JCL ●
   [app/jcl/INTCALC.jcl:22] [app/cbl/CBACT04C.cbl:352-356]. Guarded only by
   external z/OS dataset/job security, which is not visible in the packet ○.
2. **Batch posting run** (`POSTTRAN` → `CBTRN02C`) — posts to the transaction
   master, the account master and the transaction-category balances with no
   user identity, no role, no session in the program or JCL ●
   [app/jcl/POSTTRAN.jcl:23] [app/cbl/CBTRN02C.cbl:193-234] [app/cbl/CBTRN02C.cbl:545-554]. The excavation's S2 verdict states the same: "No authorization or
   role check exists anywhere in the unit's programs or JCL" ● (unit analysis);
   external z/OS security invisible in packet ○.

Both are batch jobs: by construction they carry no commarea and therefore
cannot consult `CDEMO-USER-TYPE`; there is no in-code role gate to find ◐.
This is the S2 finding for this run — the only role enforcement evidenced is
the menu-routing fork at [app/cbl/COSGN00C.cbl:230-240], and the two
money-moving batch paths sit entirely outside it.

## 5. Scope note (honest coverage statement)

This run excavated **3 of the 15 domain units** in
`retrospec/ledger/units.json` (Protocol A scope, per `retrospec-config.yml`
`analysis.scope_units`): `authentication-and-session`, `interest-calculation`,
`transaction-posting`. The other **12 units are unverified**: their
enforcement points were not read, and this artifact makes NO claim about them —
their checks are neither asserted to exist nor to be absent. In particular:

- `user-administration` owns the admin menu `COADM01C` (the `XCTL` target for
  admins ● [app/cbl/COSGN00C.cbl:231-234]) and the `COUSR00C`-`COUSR03C`
  programs that maintain the `USRSEC` records — i.e. both the read side and the
  write side of `SEC-USR-TYPE` beyond sign-on. Whether `COADM01C` re-checks
  `CDEMO-USER-TYPE`, and whether user maintenance is admin-gated, is
  unverified ○.
- `menu-navigation` owns the user menu `COMEN01C` (the `XCTL` target for
  non-admins ● [app/cbl/COSGN00C.cbl:235-240]) — same gap ○.
- The online business units (`card-management`, `account-management`,
  `transaction-inquiry`, `bill-payment`, `authorization-processing`,
  `reporting`, `statements`, `customer-data-management`,
  `transaction-type-reference`, `batch-orchestration`) — every question of
  whether a `CCxx` transaction can be driven without sign-on, or whether any
  screen enforces the session's role, is open ○. The auth unit's own S2 row
  records exactly this: "whether other `CCxx` transactions (outside packet)
  enforce the session context is out of scope here" ○.

No check was invented for any unexcavated unit, and no coverage is claimed
beyond the three units above.
