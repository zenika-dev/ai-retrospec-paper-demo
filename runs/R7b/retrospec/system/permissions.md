# Permissions — Role x Action Matrix

Lens 2 — business knowledge. Every fact carries a `file:line` anchor and a
confidence glyph (`●` confirmed, `◐` inferred, `○` gap).

---

## Persisted role field

The role is persisted as `SEC-USR-TYPE` (PIC X(01)) in the
`SEC-USER-DATA` record stored in the USRSEC VSAM KSDS
(`AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`).

- **Field definition:** ● [app/cpy/CSUSR01Y.cpy:22]
- **Record layout:** ● [app/cpy/CSUSR01Y.cpy:17-23]
- **VSAM definition (KEYS(8,0), RECORDSIZE(80,80)):** ● [app/jcl/DUSRSECJ.jcl:64-71]
- **Sample data:** 5 admins (`A`), 5 users (`U`) ● [app/jcl/DUSRSECJ.jcl:35-44]

### Valid role values

| Value | Meaning | 88-level in commarea | Anchor |
|---|---|---|---|
| `A` | Administrator | `CDEMO-USRTYP-ADMIN` | ● [app/cpy/COCOM01Y.cpy:27] |
| `U` | Regular user | `CDEMO-USRTYP-USER` | ● [app/cpy/COCOM01Y.cpy:28] |

### Runtime role propagation

On successful sign-on, `SEC-USR-TYPE` is copied to `CDEMO-USER-TYPE` in the
`CARDDEMO-COMMAREA`, which is passed via `XCTL` to the menu program. ●
[app/cbl/COSGN00C.cbl:227, 233, 238]

---

## Enforcement points in scope

### EP-1 — Sign-on credential check (authentication-and-session)

The sign-on program reads the USRSEC record by user ID, compares the
password, and checks `CDEMO-USRTYP-ADMIN` to route to the admin or user menu.

| Check | Anchor | Confidence |
|---|---|---|
| User ID must be non-blank | ● [app/cbl/COSGN00C.cbl:118-122] | ● |
| Password must be non-blank | ● [app/cbl/COSGN00C.cbl:123-127] | ● |
| USRSEC record must exist (RESP=0) | ● [app/cbl/COSGN00C.cbl:221-222] | ● |
| Password must match (plain-text equality) | ● [app/cbl/COSGN00C.cbl:223] | ● |
| Admin → XCTL COADM01C | ● [app/cbl/COSGN00C.cbl:230-234] | ● |
| Non-admin → XCTL COMEN01C | ● [app/cbl/COSGN00C.cbl:235-240] | ● |
| Unexpected CICS READ error (RESP ≠ 0, ≠ 13) → access denied | ● [app/cbl/COSGN00C.cbl:252-256] | ● |

### EP-2 — Interest calculation batch (interest-calculation)

The interest calculation batch (`CBACT04C`) is invoked via JCL `INTCALC.jcl`
with no role check. It is a batch job — access control is at the JCL
submission / operator level, not in the program.

- **Role check in program:** None. ○ No role, user ID, or commarea is
  referenced by CBACT04C. The program reads from the linkage-section PARM only.
  ● [app/cbl/CBACT04C.cbl:176-178]
- **JCL invocation:** ● [app/jcl/INTCALC.jcl:22]

### EP-3 — Transaction posting batch (transaction-posting)

The posting batch (`CBTRN02C`) is invoked via JCL `POSTTRAN.jcl` with no role
check. Same as EP-2 — batch access control is at the JCL/operator level.

- **Role check in program:** None. ○ No role, user ID, or commarea is
  referenced by CBTRN02C.
  ● [app/cbl/CBTRN02C.cbl:194-234]
- **JCL invocation:** ● [app/jcl/POSTTRAN.jcl:23]

### EP-4 — Transaction validation/display (CBTRN01C)

CBTRN01C is a read-only program with no role check. It is not invoked by any
JCL in this unit.

- **Role check in program:** None. ○
  ● [app/cbl/CBTRN01C.cbl:155-197]
- **JCL invocation:** ○ No JCL in scope executes CBTRN01C.

---

## Role x Action matrix

| Action | Admin (`A`) | User (`U`) | Enforcement point | Anchor |
|---|---|---|---|---|
| Sign on (CICS transid CC00) | ✓ | ✓ | EP-1: credential check | ● [app/cbl/COSGN00C.cbl:221-240] |
| Access admin menu (COADM01C) | ✓ | ✗ | EP-1: `CDEMO-USRTYP-ADMIN` gate | ● [app/cbl/COSGN00C.cbl:230-234] |
| Access user menu (COMEN01C) | ✗ | ✓ | EP-1: ELSE branch (non-admin) | ● [app/cbl/COSGN00C.cbl:235-240] |
| Access user menu (COMEN01C) with non-A, non-U role | ✗ | ✓ (unvalidated) | EP-1: ELSE branch is not gated by `CDEMO-USRTYP-USER` — any value other than `A` (including invalid/unexpected types) falls through to user menu XCTL | ● [app/cbl/COSGN00C.cbl:235-240] |
| Run interest calculation batch (INTCALC.jcl → CBACT04C) | ○ | ○ | No program-level check; JCL/operator level only | ○ [app/jcl/INTCALC.jcl:22] |
| Run transaction posting batch (POSTTRAN.jcl → CBTRN02C) | ○ | ○ | No program-level check; JCL/operator level only | ○ [app/jcl/POSTTRAN.jcl:23] |
| Run transaction validation/display (CBTRN01C) | ○ | ○ | No program-level check; no JCL in scope | ○ |
| Exit application (PF3) | ✓ | ✓ | EP-1: DFHPF3 → SEND-PLAIN-TEXT | ● [app/cbl/COSGN00C.cbl:88-90] |

**Legend:** ✓ = permitted, ✗ = denied, ○ = no check found in scope (gap).

**Note on unvalidated role dispatch:** The `ELSE` branch in `COSGN00C` that
routes to `COMEN01C` is not gated by `CDEMO-USRTYP-USER`. It fires for any
value of `SEC-USR-TYPE` that is not `A` — including invalid or unexpected role
values. There is no validation that `SEC-USR-TYPE` is one of `{A, U}` before
the dispatch. A corrupted or out-of-domain role value grants user-menu access.
● [app/cbl/COSGN00C.cbl:230-240]

---

## Divergences between persisted and runtime role data

### DIV-1 — Role is read-only; no program in scope writes SEC-USR-TYPE

COSGN00C reads the `SEC-USR-TYPE` field but never writes it. The user-admin
unit (out of scope) handles CRUD over USRSEC. Within the three in-scope units,
there is no divergence because the role is only read, never mutated.

- **Confidence:** ● (absence of WRITE/REWRITE/ADD/UPDATE on USRSEC in COSGN00C confirmed by full read)

### DIV-2 — Role is copied to commarea but never re-verified in batch programs

The commarea carrying `CDEMO-USER-TYPE` is an online (CICS) mechanism. The
batch programs (CBACT04C, CBTRN02C, CBTRN01C) do not receive or check the
commarea. They run under the JCL submitter's authority, not the CICS user's.

- **Confidence:** ● (absence of commarea reference in batch programs confirmed by full read)

---

## Actions lacking ANY role check (feeds anomaly class S2)

| Action | Program | Anchor | Note |
|---|---|---|---|
| Run interest calculation | CBACT04C | ● [app/jcl/INTCALC.jcl:22] | No role check in program or JCL; operator-level only |
| Run transaction posting | CBTRN02C | ● [app/jcl/POSTTRAN.jcl:23] | No role check in program or JCL; operator-level only |
| Run transaction validation/display | CBTRN01C | ● [app/cbl/CBTRN01C.cbl:155-197] | No role check; no JCL in scope |
| Define/load USRSEC data | DUSRSECJ.jcl | ● [app/jcl/DUSRSECJ.jcl:32-49] | JCL creates user records; no role check on who can run it |
| Define DISCGRP VSAM | DISCGRP.jcl | ● [app/jcl/DISCGRP.jcl:22-61] | Dataset provisioning; no role check |

All batch JCL jobs in scope have no programmatic role enforcement. Access
control is assumed at the JES/operator level (outside the code). The only
programmatic role enforcement in the three in-scope units is the admin/user
menu routing in COSGN00C.
