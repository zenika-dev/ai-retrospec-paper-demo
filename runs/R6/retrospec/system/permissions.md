# Permissions (Lens 2 — business knowledge)

Role × action matrix derived **only** from persisted role/permission fields and
their in-scope enforcement points, across the three in-scope units. Every claim
carries a `file:line` anchor and glyph (`●`/`◐`/`○`). Actions that have **no
check at all** are flagged `⚠ UNGUARDED` (these feed anomaly class S2 — the
anomalies.md file itself is Lens 1's, not written here). Out-of-scope units are
named but not anchored as in-scope.

In-scope units: `authentication-and-session`, `interest-calculation`,
`transaction-posting`.

---

## 1. Persisted role / permission data (the only thing that is stored)

There is **exactly one** persisted role field in scope, a 1-byte discriminator.
There is **no** persisted per-action permission table, no capability set, no
per-user entitlement list, and no session/lockout state.

| Persisted field | Type | Values | Where stored | Anchor |
|---|---|---|---|---|
| `SEC-USR-TYPE` | `PIC X(01)` | `'A'` (admin) / `'U'` (user) | `USRSEC` KSDS (80-byte `SEC-USER-DATA`) | [app/cpy/CSUSR01Y.cpy:22] ● |
| — seeded | — | 5 rows `'A'`, 5 rows `'U'`, all pwd `PASSWORD` | in-stream JCL → PS → KSDS | [app/jcl/DUSRSECJ.jcl:35-44] ● |
| `CDEMO-USER-TYPE` | `PIC X(01)` | copy of `SEC-USR-TYPE` | **runtime** commarea (NOT re-persisted) | [app/cpy/COCOM01Y.cpy:26] ● |
| `88 CDEMO-USRTYP-ADMIN` | — | `VALUE 'A'` | copybook 88-level | [app/cpy/COCOM01Y.cpy:27] ● |
| `88 CDEMO-USRTYP-USER` | — | `VALUE 'U'` | copybook 88-level | [app/cpy/COCOM01Y.cpy:28] ● |
| `CDEMO-PGM-CONTEXT` | `PIC 9(01)` | 0=ENTER, 1=RE-ENTER | runtime commarea (not a permission) | [app/cpy/COCOM01Y.cpy:29-31] ● |

> `ACCT-ACTIVE-STATUS PIC X(01)` exists on the account record
> [app/cpy/CVACT01Y.cpy:6] but is **not** a user permission and **no** in-scope
> program reads it (zero matches for `ACCT-ACTIVE-STATUS|ACTIVE` in
> CBACT04C / CBTRN02C / CBTRN01C) — see §4. ●

**Roles (2):** `ADMIN` (`'A'`), `USER` (`'U'`) — both sourced from
`SEC-USR-TYPE` [app/cpy/CSUSR01Y.cpy:22][app/jcl/DUSRSECJ.jcl:35-44] ●

---

## 2. Role × action matrix

`✓` = role may perform; `—` = not granted; `⚠ UNGUARDED` = **no role/identity
check anywhere in scope** (feeds S2). "Enforced" is anchored; "unguarded" means
the action is reached with no persisted-role test in any in-scope file.

| # | Action | Triggered by (in-scope) | ADMIN | USER | Enforcement point (anchor) |
|---|---|---|:--:|:--:|---|
| A1 | Sign on / authenticate (read `USRSEC`) | COSGN00C (`CC00`) | ✓ | ✓ | Blank guard [app/cbl/COSGN00C.cbl:117-127]; plaintext compare [app/cbl/COSGN00C.cbl:223] ● |
| A2 | Enter **admin** menu `COADM01C` | sign-on success, type `'A'` | ✓ | — | role dispatch `IF CDEMO-USRTYP-ADMIN → XCTL COADM01C` [app/cbl/COSGN00C.cbl:230-234] ● |
| A3 | Enter **user** menu `COMEN01C` | sign-on success, type ≠`'A'` | — | ✓ | `ELSE → XCTL COMEN01C` [app/cbl/COSGN00C.cbl:236-239] ● |
| A4 | Act inside admin/user menus (re-enter, browse, mutate) | `COADM01C`/`COMEN01C` targets | ○ | ○ | targets **out of scope** — per-action checks **unobserved** [app/cbl/COSGN00C.cbl:232, 237] ○ |
| A5 | Post a daily transaction (validate + write balances + master) | batch `CBTRN02C` (job `POSTTRAN`) | ⚠ UNGUARDED | ⚠ UNGUARDED | **no role, no user identity, no audit id** — only card/account/limit/expiry business checks [app/cbl/CBTRN02C.cbl:370-465] ● |
| A6 | Compute & post monthly interest to accounts | batch `CBACT04C` (job `INTCALC`) | ⚠ UNGUARDED | ⚠ UNGUARDED | **no role, no user identity**; source hardcoded `'System'` [app/cbl/CBACT04C.cbl:484] ● |
| A7 | REWRITE account master balances (`ACCT-CURR-BAL`, cycle fields) | CBTRN02C & CBACT04C | ⚠ UNGUARDED | ⚠ UNGUARDED | [app/cbl/CBTRN02C.cbl:547-559][app/cbl/CBACT04C.cbl:352-356] ● |
| A8 | Read / create / rewrite per-category balances (`TCATBALF`) | CBTRN02C writes; CBACT04C reads | ⚠ UNGUARDED | ⚠ UNGUARDED | [app/cbl/CBTRN02C.cbl:467-542][app/cbl/CBACT04C.cbl:326, 464-465] ● |
| A9 | Re-enter a session (`CDEMO-PGM-CONTEXT` = 1 = RE-ENTER) | commarea value | ⚠ UNGUARDED | ⚠ UNGUARDED | field exists [app/cpy/COCOM01Y.cpy:29-31] but **no in-scope code checks it**; no lockout/attempts [app/cbl/COSGN00C.cbl:241-256] ◐ |

### Count
- **Roles R = 2** (ADMIN, USER)
- **Actions A = 9** (A1…A9)
- **Unguarded actions W = 5** (A5, A6, A7, A8, A9) — flagged for S2.

---

## 3. Enforcement points (exhaustive, in-scope)

There is **exactly one** persisted-role enforcement point in the three units:

1. **Sign-on role dispatch** — `COSGN00C`, the `EVALUATE` on `SEC-USR-TYPE`
   copied into `CDEMO-USER-TYPE`, branching `CDEMO-USRTYP-ADMIN` →
   `COADM01C` vs `COMEN01C`.
   [app/cbl/COSGN00C.cbl:227-239] ●

That is the **only** place any persisted role is consulted. All other
enforcement in scope is **business validation, not permission** (card exists
[app/cbl/CBTRN02C.cbl:382-391], account exists [..:394-399], credit limit
[..:407-413], expiration [..:414-420]) — i.e. eligibility of the *data*, not
authorization of the *actor*.

**No enforcement point exists for** the money-movement actions A5–A9 — the
batch programs carry no user identity field and test no role.

---

## 4. Divergences between persisted and runtime role data

- **Persisted role (`SEC-USR-TYPE`) is read exactly once, at sign-on, and then
  carried forward only as `CDEMO-USER-TYPE` by value.**
  [app/cbl/COSGN00C.cbl:227] → [app/cpy/COCOM01Y.cpy:26] ●
- **No in-scope code re-validates `CDEMO-USER-TYPE` against `USRSEC`** after
  dispatch. The single `CICS READ` on `USRSEC` precedes the dispatch and is not
  repeated for the RE-ENTER context
  (A4/A9). So a downstream program is granted whatever
  `CDEMO-USER-TYPE` holds in the commarea without re-checking the persisted store.
  This is a **runtime-vs-persisted divergence**: the authority that is *stored*
  (A/U) is decoupled from the authority that is *acted on* (commarea value), with
  no in-scope re-derivation. ⚠ (feeds S2) ●
- **Batch money-movement programs bypass the role model entirely** — neither
  `CBTRN02C` nor `CBACT04C` references `SEC-USR-TYPE`, `CDEMO-USER-TYPE`, or any
  principal; the sole "identity" on posted interest is the hardcoded string
  `TRAN-SOURCE = 'System'`. There is no divergence to detect because there is no
  role at all — the persistence of an actor is **absent**. ⚠ (feeds S2/audit) ●
- **Lockout / attempt state is not persisted** (no attempt counter in
  `SEC-USER-DATA` [app/cpy/CSUSR01Y.cpy:17-23]), so a "locked" state cannot be
  persisted or enforced — divergence-by-absence. ⚠ (feeds S2) ◐

---

## 5. Unguarded actions flagged (feed S2 — NOT written into anomalies.md)

1. **Post daily transactions** — `CBTRN02C` writes balances + master with no
   actor identity or role check. [app/cbl/CBTRN02C.cbl:440-442, 547-579] ●
2. **Compute & post interest** — `CBACT04C` rewrites `ACCT-CURR-BAL` with no
   actor; identity is the constant `'System'`.
   [app/cbl/CBACT04C.cbl:352, 484] ●
3. **Rewrite account master** — A7, same two programs, no role gate. ●
4. **Read/modify category-balance ledger** — A8, no role gate. ●
5. **Trusted-by-value session role / re-enter** — `CDEMO-USER-TYPE` /
   `CDEMO-PGM-CONTEXT` are honored downstream with no persisted re-check in
   scope (A4/A9). [app/cpy/COCOM01Y.cpy:26-31][app/cbl/COSGN00C.cbl:232, 237] ◐

> Per instruction, these are recorded here as flagged unguarded actions only;
> the S2 anomaly narrative is Lens 1's `anomalies.md`.
