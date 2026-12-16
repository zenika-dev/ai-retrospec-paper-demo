# ADR-0002: CICS sign-on with persisted user records and clear-text passwords

**Status:** retro-documented

**Date:** Unknown (observed in code)

## Context

CardDemo needs an authentication mechanism for CICS terminal users. The
system must distinguish admin users from regular users to route to
different menu programs.

## Decision

Authentication is implemented as a custom CICS pseudo-conversational sign-on
program (`COSGN00C`, transaction `CC00`) that reads user credentials from a
`USRSEC` VSAM KSDS file. Passwords are stored in clear text (`SEC-USR-PWD`
PIC X(08)) and compared with a plain COBOL `=` after upper-casing. The
authenticated identity is passed to downstream programs via
`CARDDEMO-COMMAREA`.

## Evidence

- `COSGN00C` reads `USRSEC` via `CICS READ DATASET(WS-USRSEC-FILE)
  RIDFLD(WS-USER-ID)`. ● [app/cbl/COSGN00C.cbl:211-219]
- `SEC-USR-PWD` is `PIC X(08)` clear text. ● [app/cpy/CSUSR01Y.cpy:21]
- Seed data shows passwords `PASSWORDA` / `PASSWORDU`. ●
  [app/jcl/DUSRSECJ.jcl:35-44]
- Password comparison: `IF SEC-USR-PWD = WS-USER-PWD`. ●
  [app/cbl/COSGN00C.cbl:223]
- `FUNCTION UPPER-CASE` applied to password before comparison. ●
  [app/cbl/COSGN00C.cbl:135-136]
- Identity passed via `CARDDEMO-COMMAREA`. ●
  [app/cbl/COSGN00C.cbl:224-228]

## Consequences (observed)

- **Positive:** Simple implementation — no external authentication
  infrastructure required. User records are self-contained in the VSAM
  file with first/last name, password, and role.
- **Negative:** Passwords are stored in clear text with no hashing,
  salting, or encryption. Anyone with read access to the `USRSEC` VSAM
  file can see all passwords. ● [app/cpy/CSUSR01Y.cpy:21]
- **Negative:** Passwords are case-insensitive by construction
  (`FUNCTION UPPER-CASE` before comparison), reducing the effective
  password space. ● [app/cbl/COSGN00C.cbl:135-136]
- **Negative:** No account lockout or retry-limit mechanism — unlimited
  brute-force attempts are possible. ● [app/cbl/COSGN00C.cbl:241-257]
- **Negative:** `CDEMO-USER-ID` is populated in the commarea before the
  credential check succeeds, potentially leaking the unauthenticated
  user-id. ● [app/cbl/COSGN00C.cbl:134]
- **Links to debt:** TD-02, TD-03, TD-04, TD-20 in architecture.md
