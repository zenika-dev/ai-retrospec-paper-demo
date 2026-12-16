# ADR-0004: Store credentials in clear text in a VSAM master, seeded with one shared password, and authenticate by plaintext equality

**Status:** retro-documented (reconstructed from the code as it stands; no date
invented).

## Context

The user-security record carries the password as a plain character field:
`SEC-USR-PWD PIC X(08)` inside `SEC-USER-DATA` (80-byte KSDS record, key
`SEC-USR-ID`) ● [app/cpy/CSUSR01Y.cpy:17-23]. Sign-on reads the record by key
through CICS FILE `USRSEC` ● [app/cbl/COSGN00C.cbl:211-219] and authenticates by
plaintext equality — `IF SEC-USR-PWD = WS-USER-PWD` ● [app/cbl/COSGN00C.cbl:222-223].
Both fields are upper-cased before the compare, making matching
case-insensitive ● [app/cbl/COSGN00C.cbl:132-136]. Provisioning is a batch job
that IEBGENERs ten in-stream seed users into `AWS.M2.CARDDEMO.USRSEC.PS` and
REPROs them into the KSDS — and every seed record carries the literal password
`PASSWORD` (admins `ADMIN001`–`ADMIN005` type 'A', users `USER0001`–`USER0005`
type 'U') ● [app/jcl/DUSRSECJ.jcl:35-44] ● [app/jcl/DUSRSECJ.jcl:76-88]. The
online sign-on path is read-only against USRSEC: no password change, no
registration, no lockout exists in the program ● [app/cbl/COSGN00C.cbl:241-256]
(BR-086).

## Decision

Authentication is one keyed read plus one string compare against a cleartext
field. No hash, salt, attempt counter, lockout, delay or audit write anywhere on
the sign-on path. Credential provisioning is a batch seed file, reproducible by
re-running the job (BR-005); the online path never writes the master.

## Consequences, as observed

- **Positive, as it stands.** The gate is trivially simple, debuggable, and the
  seed makes every dataset reproducible; the dark (non-echo) password field is
  the one hygiene measure present — BMS attribute `DRK` on the `PASSWD` field ●
  [app/bms/COSGN00.bms:170-180] (BR-084).
- **Anyone with the seed file authenticates as anyone, including admins.** All
  ten seed users share the one plaintext password hardcoded in the JCL —
  **A-006** (HIGH), **TD-01**, BR-087 ● [app/jcl/DUSRSECJ.jcl:35-44].
- **The stored secret is recoverable by reading the dataset.** Storage and
  compare are both cleartext — no hash or salt anywhere on the path —
  **A-005** (HIGH), **TD-01**, BR-070 ● [app/cpy/CSUSR01Y.cpy:21] ●
  [app/cbl/COSGN00C.cbl:222-223]. The user-administration screens extend the
  same decision to the write side: a typed password is moved verbatim into
  `SEC-USR-PWD` and written/rewritten unencrypted — **A-014** (HIGH), **TD-01**
  ● [app/cbl/COUSR01C.cbl:157-159] ● [app/cbl/COUSR01C.cbl:240-248] ●
  [app/cbl/COUSR02C.cbl:227-229].
- **The keyspace is shrunk by design choices.** Upper-casing both fields makes
  matching case-insensitive — **A-007**, BR-068, **TD-01** ●
  [app/cbl/COSGN00C.cbl:132-136]; both fields are capped at 8 characters by the
  map (BR-085 ● [app/bms/COSGN00.bms:170-180]).
- **Online guessing is unlimited.** The wrong-password and user-not-found paths
  simply re-send the screen — no counter, lockout or delay — **A-008**,
  BR-074, **TD-01** ● [app/cbl/COSGN00C.cbl:241-256].
- **Operationally, rotation is a batch job.** Because the online path is
  read-only (BR-086), any credential change means re-running `DUSRSECJ`, which
  re-imposes the ten seed users and the shared password — the decision has no
  steady-state administration path other than reseeding ● [app/jcl/DUSRSECJ.jcl:35-44].
- Combined with ADR-0003's absent downstream role checks (**TD-02**), this means
  the whole role model rests on a credential anyone in possession of the seed
  file can assume in either role.
