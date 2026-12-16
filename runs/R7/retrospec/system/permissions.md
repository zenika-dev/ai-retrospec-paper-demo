# Permissions Matrix — role × action (Lens 2)

Built from the persisted role field and enforcement points found in the
three in-scope units. Confidence glyphs: `●` confirmed, `◐` inferred,
`○` gap.

---

## 1. Persisted role field

### `SEC-USR-TYPE` — the persisted role field ●

The role is persisted in the USRSEC VSAM KSDS as field `SEC-USR-TYPE`
`PIC X(01)` at offset 56 in the 80-byte `SEC-USER-DATA` record.

**Definition:** [app/cpy/CSUSR01Y.cpy:22]

**VSAM file:** `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, `KEYS(8,0)`,
`RECORDSIZE(80,80)` ● [app/jcl/DUSRSECJ.jcl:64-66]

**Valid values:**

| Value | Meaning | 88-level | Anchor |
|---|---|---|---|
| `'A'` | Administrator | `CDEMO-USRTYP-ADMIN` | [app/cpy/COCOM01Y.cpy:27] |
| `'U'` | Regular user | `CDEMO-USRTYP-USER` | [app/cpy/COCOM01Y.cpy:28] |

**Seed data:** 5 admins (`ADMIN001`–`ADMIN005`, type `'A'`, password
`PASSWORDA`) and 5 users (`USER0001`–`USER0005`, type `'U'`, password
`PASSWORDU`). ● [app/jcl/DUSRSECJ.jcl:35-44]

### Runtime role field: `CDEMO-USER-TYPE` ●

On successful authentication, `SEC-USR-TYPE` is copied to the commarea field
`CDEMO-USER-TYPE` `PIC X(01)` [app/cpy/COCOM01Y.cpy:26] at
[app/cbl/COSGN00C.cbl:227]. This commarea field is the runtime role
carried through the CICS transaction chain via XCTL/RETURN COMMAREA.

---

## 2. Enforcement points

### EP-1: Sign-on routing (COSGN00C) ●

**Location:** [app/cbl/COSGN00C.cbl:230-239]

**Check:** `IF CDEMO-USRTYP-ADMIN` (88-level: `CDEMO-USER-TYPE = 'A'`)

**Effect:**
- If `'A'` → `CICS XCTL PROGRAM('COADM01C')` (admin menu) —
  [app/cbl/COSGN00C.cbl:231-234]
- Else (any non-`'A'` value, not just `'U'`) →
  `CICS XCTL PROGRAM('COMEN01C')` (user menu) —
  [app/cbl/COSGN00C.cbl:235-239]

This is the **only** explicit role-based enforcement point in the three
in-scope units. It gates access to the admin menu vs. the user menu at
the sign-on entry point. All downstream programs (`COADM01C`,
`COMEN01C`) are **out of scope** — whether they re-check the role before
allowing specific actions is not visible from the in-scope unit analyses.

### EP-2: Credential check (COSGN00C) ●

**Location:** [app/cbl/COSGN00C.cbl:211-223]

**Check:** CICS READ of USRSEC by user-id key; if found, compare
`SEC-USR-PWD = WS-USER-PWD`.

**Effect:** Only authenticated users proceed to the routing decision
(EP-1). Unauthenticated users are re-displayed the sign-on screen. This
is authentication, not authorization — it does not differentiate between
roles, only between valid and invalid credentials.

---

## 3. Role × Action Matrix

Actions are the transactions/programs and batch jobs identifiable from the
three in-scope units. The matrix shows whether each role can access each
action, based on the enforcement points found.

### Online CICS transactions (from authentication-and-session)

| Action | Program | Admin (`'A'`) | User (`'U'`) | Unauthenticated | Enforcement point | Anchor |
|---|---|---|---|---|---|---|
| Sign-on screen (CC00) | COSGN00C | ✅ | ✅ | ✅ | None — open to all | [app/cbl/COSGN00C.cbl:80-83] |
| Admin menu | COADM01C | ✅ | ❌ | ❌ | EP-1: `CDEMO-USRTYP-ADMIN` | [app/cbl/COSGN00C.cbl:230-234] |
| User menu | COMEN01C | ❌ | ✅ | ❌ | EP-1: ELSE branch (any non-`'A'`) | [app/cbl/COSGN00C.cbl:235-239] |

**Notes:**
- The sign-on screen (`CC00`) is accessible to anyone — no credential
  check is needed to see the screen. ●
- Admins are routed to `COADM01C` and **never** to `COMEN01C`. ●
- Users are routed to `COMEN01C` and **never** to `COADM01C`. ●
- Any `SEC-USR-TYPE` value other than `'A'` (including unexpected values
  like `'X'`) routes to `COMEN01C` — there is no whitelist check. ○
  [app/cbl/COSGN00C.cbl:235-239]

### Batch jobs (from interest-calculation and transaction-posting)

| Action | Program/JCL | Admin (`'A'`) | User (`'U'`) | Unauthenticated | Enforcement point | Anchor |
|---|---|---|---|---|---|---|
| Interest calculation batch | CBACT04C / INTCALC.jcl | ✅ | ✅ | ✅ | **None** — batch JCL, no CICS auth | [app/jcl/INTCALC.jcl:22] |
| Disclosure-group VSAM load | IDCAMS / DISCGRP.jcl | ✅ | ✅ | ✅ | **None** — batch JCL | [app/jcl/DISCGRP.jcl:1] |
| Transaction posting batch | CBTRN02C / POSTTRAN.jcl | ✅ | ✅ | ✅ | **None** — batch JCL | [app/jcl/POSTTRAN.jcl:23] |
| Transaction validation (read-only) | CBTRN01C | ✅ | ✅ | ✅ | **None** — batch program, no JCL found | [app/cbl/CBTRN01C.cbl:155] |
| Transaction master VSAM define/load | IDCAMS / TRANFILE.jcl | ✅ | ✅ | ✅ | **None** — batch JCL | [app/jcl/TRANFILE.jcl:1] |
| Transaction AIX rebuild | IDCAMS / TRANIDX.jcl | ✅ | ✅ | ✅ | **None** — batch JCL | [app/jcl/TRANIDX.jcl:1] |
| Combine transaction feeds | SORT + IDCAMS / COMBTRAN.jcl | ✅ | ✅ | ✅ | **None** — batch JCL | [app/jcl/COMBTRAN.jcl:1] |
| Rejects GDG base define | IDCAMS / DALYREJS.jcl | ✅ | ✅ | ✅ | **None** — batch JCL | [app/jcl/DALYREJS.jcl:1] |

**Notes:**
- Batch jobs run under the JCL submitter's MVS user identity, not under
  CICS authentication. There is **no role check** in any of the batch
  programs (CBACT04C, CBTRN01C, CBTRN02C). Access control to batch jobs
  is enforced at the MVS/JES level (RACF or equivalent), which is outside
  the scope of the in-scope units. ○
- The batch programs do not read the commarea or check `CDEMO-USER-TYPE`.
  They have no concept of the CICS role. ●

---

## 4. Divergences between persisted and runtime role data

### DIV-1: No divergence observed — `SEC-USR-TYPE` is copied verbatim ●

`COSGN00C` copies `SEC-USR-TYPE` to `CDEMO-USER-TYPE` at line 227 with a
plain `MOVE` — no transformation, no defaulting. The runtime role in the
commarea is an exact copy of the persisted role. ●
[app/cbl/COSGN00C.cbl:227]

### DIV-2: `CDEMO-USER-ID` is set before credential validation ●

`CDEMO-USER-ID` is populated at line 134 (before the credential check),
while `CDEMO-USER-TYPE` is only set at line 227 (after the password
matches). On failure paths, the commarea carries an unauthenticated
user-id with no valid role. However, no downstream program receives
this commarea because no XCTL occurs on failure paths. ●
[app/cbl/COSGN00C.cbl:134, 227, 98-102]

### DIV-3: No validation of `SEC-USR-TYPE` against defined values ○

The routing logic at EP-1 only checks for `'A'` via the 88-level
`CDEMO-USRTYP-ADMIN`. The `ELSE` branch catches everything else,
including `'U'` and any unexpected value. There is no explicit check
that `SEC-USR-TYPE` is one of `'A'` or `'U'`. A corrupt or unexpected
value would be treated as a regular user. ○
[app/cbl/COSGN00C.cbl:230-239]

---

## 5. Actions lacking ANY authorization check (anomaly class S2)

These are actions within the three in-scope units where no role-based
authorization check is performed before the action is allowed.

### S2-1: Batch jobs have no role check ●

All batch programs (`CBACT04C`, `CBTRN01C`, `CBTRN02C`) and their JCL
jobs (`INTCALC`, `POSTTRAN`, `COMBTRAN`, `TRANFILE`, `TRANIDX`,
`DALYREJS`, `DISCGRP`) perform no authentication or authorization check.
They do not read the commarea, do not check `CDEMO-USER-TYPE`, and do
not reference `SEC-USR-TYPE`. Access control, if any, is at the MVS/JES
submitter level (RACF), which is outside these units' source files. ●

**Anchors:**
- [app/cbl/CBACT04C.cbl:182-186] (CBACT04C — opens files and proceeds
  with no auth check)
- [app/cbl/CBTRN02C.cbl:195-200] (CBTRN02C — opens files and proceeds
  with no auth check)
- [app/cbl/CBTRN01C.cbl:157-162] (CBTRN01C — opens files and proceeds
  with no auth check)

### S2-2: Sign-on screen is accessible without authentication ●

The `CC00` transaction's initial screen (first entry, `EIBCALEN = 0`)
is displayed without any credential check. This is expected behavior
(the user must see the screen to enter credentials), but it means the
sign-on screen itself has no access control. ●
[app/cbl/COSGN00C.cbl:80-83]

### S2-3: CICS RECEIVE response codes not checked ●

The `CICS RECEIVE MAP` at [app/cbl/COSGN00C.cbl:110-115] captures
`WS-RESP-CD` and `WS-REAS-CD` but never evaluates them. If the RECEIVE
fails, the program proceeds with potentially invalid input — bypassing
the input validation that precedes credential check. This is a
missing-check anomaly, not a role-based authorization gap, but it
weakens the authentication gate. ●
[app/cbl/COSGN00C.cbl:110-130]

### S2-4: Downstream menu programs' authorization checks are out of scope ○

`COADM01C` (admin menu) and `COMEN01C` (user menu) receive the commarea
with `CDEMO-USER-TYPE` via XCTL, but both programs are in the
`user-administration` and `menu-navigation` units respectively — out of
scope for this analysis. Whether they re-verify the role before allowing
specific actions (e.g., user CRUD, account updates) is not determinable
from the in-scope unit files. ○

---

## 6. Summary

| Aspect | Finding |
|---|---|
| Persisted role field | `SEC-USR-TYPE` `PIC X(01)` in USRSEC VSAM [app/cpy/CSUSR01Y.cpy:22] |
| Runtime role field | `CDEMO-USER-TYPE` `PIC X(01)` in commarea [app/cpy/COCOM01Y.cpy:26] |
| Role values | `'A'` = admin, `'U'` = user [app/cpy/COCOM01Y.cpy:27-28] |
| Enforcement points | 1 role check (EP-1: sign-on routing) + 1 auth check (EP-2: credential validation) |
| Online actions gated by role | 2 (admin menu, user menu) |
| Batch actions with NO role check | 8 (all batch programs and JCL jobs) |
| Divergences persisted vs runtime | None (verbatim MOVE); but `CDEMO-USER-ID` set pre-auth |
| Unvalidated role values | Any non-`'A'` value routes to user menu (○) |
| Actions with no auth check | All batch jobs (S2-1); sign-on screen (S2-2, expected) |
| Downstream auth checks | Out of scope (S2-4, ○) |
