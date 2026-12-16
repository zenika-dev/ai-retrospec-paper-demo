# ADR-0002: Plain-text password storage and comparison

- **Status:** retro-documented
- **Date:** 2022-02-19 (earliest CSD change time for USRSEC)
- **Decided by:** inferred from the codebase

## Context

The authentication-and-session unit needs to validate a user-entered
User ID and Password against a stored credential record to control
access to the CardDemo CICS application.

## Decision

User passwords are stored as **plain-text 8-character strings** in
the `SEC-USER-DATA` record (`SEC-USR-PWD PIC X(08)`) in the `USRSEC`
VSAM KSDS file. The sign-on program `COSGN00C` compares the entered
password with the stored password using a direct COBOL equality
comparison (`SEC-USR-PWD = WS-USER-PWD`), with no hashing, salting, or
obfuscation. The password is also transmitted in clear text from the
terminal (the BMS `DRK` attribute only suppresses screen display,
not the data stream). ● [app/cpy/CSUSR01Y.cpy:21,
app/cbl/COSGN00C.cbl:132-136, 222-223, app/bms/COSGN00.bms:175,
app/jcl/DUSRSECJ.jcl:35-44].

## Consequences (as observed)

### Positive

- Simple implementation: no hash function, no salt management, no
  password reset flow needed (the JCL re-loads passwords from
  in-stream data). ● [app/jcl/DUSRSECJ.jcl:34-44].
- Easy debugging: operators can read passwords directly from the
  VSAM file or the JCL in-stream data.

### Negative

- **Security vulnerability: passwords are visible** to anyone with
  read access to the `USRSEC` VSAM file or the `DUSRSECJ.jcl` source.
  Sample data shows `PASSWORDA` for all admins and `PASSWORDU` for
  all users. ● [app/jcl/DUSRSECJ.jcl:35-44].
- **No protection against replay or interception.** The password is
  transmitted in clear text in the CICS data stream; the `DRK`
  attribute only prevents screen echo. ●
  [app/bms/COSGN00.bms:175].
- **No account lockout or rate limiting.** After a wrong password,
  the program simply re-displays the screen with an error message.
  There is no failed-attempt counter, no lockout, and no delay. An
  attacker can try unlimited passwords. ●
  [app/cbl/COSGN00C.cbl:241-245].
- **Password length limited to 8 characters** (`PIC X(08)`), which
  is insufficient for modern password strength requirements. ●
  [app/cpy/CSUSR01Y.cpy:21].
- **All admins share the same password** (`PASSWORDA`) and all users
  share the same password (`PASSWORDU`) in the sample data, suggesting
  no individual password management. ●
  [app/jcl/DUSRSECJ.jcl:35-44].

## Links

- Debt D1 (plain-text password storage and comparison) — architecture.md
- Debt D2 (no account lockout or failed-attempt counter) — architecture.md
- Debt D3 (password only masked by BMS DRK attribute) — architecture.md
