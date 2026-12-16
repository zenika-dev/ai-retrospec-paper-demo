# ADR-0001: Password-based sign-on against a seeded VSAM credential file with clear-text comparison

- **Status:** retro-documented
- **Decided by:** observed in code (no decision record exists in the corpus)
- **Date:** observed in code (seed rows and program logic coexist on-disk)

## Context

The application authenticates an operator by user-id + password. The system
holds ten seeded users (five `A`din, five `U`ser) in the `USRSEC` KSDS and
must decide, on every ENTER key, whether to route the session to the admin
menu or the user menu.

## Decision

- Store credentials in a fixed 80-byte VSAM KSDS keyed on an 8-char user-id
  [app/cpy/CSUSR01Y.cpy:17-23][app/jcl/DUSRSECJ.jcl:64-73]. ●
- Verify by direct string equality of an upper-cased 8-char password against
  the stored value — no digest, no salt, no lockout
  [app/cbl/COSGN00C.cbl:135-136, 223]. ●
- Encode the role as a one-letter `SEC-USR-TYPE` and propagate it as a commarea
  field for menu routing [app/cpy/CSUSR01Y.cpy:22][app/cbl/COSGN00C.cbl:230-239]. ●

## Consequences (as observed)

Positive:

- The path is small and single-threaded: one `CICS READ`, one compare, one
  role bit — easy to audit in one session
  [app/cbl/COSGN00C.cbl:211-239]. ●

Negative:

- **All ten users share the password `PASSWORD`**, seeded in open in JCL
  in-stream data [app/jcl/DUSRSECJ.jcl:35-44] — the authn decision
  (TD-1) is defeated by the seed data it protects. ●
- The 8-char key cap (`KEYS(8,0)`) and 8-char password field are structural
  (TD-2); growth requires re-keying the cluster and relinking the CICS file
  [app/jcl/DUSRSECJ.jcl:65]. ●
- The password is compared in clear text in program storage
  (`WS-USER-PWD`, PIC X(08)) [app/cbl/COSGN00C.cbl:46] — the S1 anomaly class
  the excavation flagged is not an accident but the decision itself
  [app/cbl/COSGN00C.cbl:135-136]. ●
- `RESP2` of the credential READ is captured and never inspected, so
  infrastructure failures and "user not found" share one message path
  [app/cbl/COSGN00C.cbl:218, 221]. ●
- Downstream authorization rests on the commarea role bit alone; no in-scope
  code re-checks it (TD-3, see ADR-0002 on the session ABI). ○

## Related

- Debt: TD-1, TD-2, TD-3 (architecture.md)
- Anomaly classes: S1 (plaintext secret), S1 shared credential
- ADR-0002 (session ABI this decision feeds)
