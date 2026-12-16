# ADR-0002 — Sign-on by clear-text compare, authorisation by one role byte in the commarea

- **Status:** `retro-documented`
- **Deciders / date:** `○` no decision record exists in the repository.
- **Coverage:** reconstructed from 3 of 15 units. `○` The eleven other online units may apply further checks; nothing in the excavated set shows whether they do. Open question `Q-061` in `retrospec/questions.md`.

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

## Context

`●` One CICS program, `COSGN00C`, transaction `CC00`
[app/cbl/COSGN00C.cbl:23], [app/cbl/COSGN00C.cbl:37], is the entry point of the
online half. It reads one record from the `USRSEC` KSDS by user id
[app/cbl/COSGN00C.cbl:211-219]. The security record is 80 flat bytes:
`SEC-USR-ID X(08)`, two names, `SEC-USR-PWD X(08)`, `SEC-USR-TYPE X(01)`,
filler [app/cpy/CSUSR01Y.cpy:17-23]. There is no hash, no salt, no expiry, no
failed-attempt counter, no lock flag, no last-sign-on timestamp and no status
field on it [app/cpy/CSUSR01Y.cpy:17-23].

## Decision as observed

**Authenticate with a single COBOL comparison against a clear-text password
field, then express the entire authorisation model as one byte copied into the
session context, tested exactly once, at the moment of handover.**

`●` The compare: `IF SEC-USR-PWD = WS-USER-PWD` [app/cbl/COSGN00C.cbl:223],
where the right operand is the screen input after `FUNCTION UPPER-CASE`
[app/cbl/COSGN00C.cbl:135-136].

`●` The authorisation: `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE`
[app/cbl/COSGN00C.cbl:227], then

```cobol
IF CDEMO-USRTYP-ADMIN
     EXEC CICS XCTL PROGRAM ('COADM01C') COMMAREA(CARDDEMO-COMMAREA) END-EXEC
ELSE
     EXEC CICS XCTL PROGRAM ('COMEN01C') COMMAREA(CARDDEMO-COMMAREA) END-EXEC
END-IF
```

[app/cbl/COSGN00C.cbl:230-240].

`●` The role byte's only enumeration is a pair of level-88s on the commarea side
— `CDEMO-USRTYP-ADMIN` for `'A'`, `CDEMO-USRTYP-USER` for `'U'`
[app/cpy/COCOM01Y.cpy:26-28]; the field on the security record itself carries no
88 at all [app/cpy/CSUSR01Y.cpy:22].

`◐` No external security manager participates: the CICS transaction definition
carries `RESSEC(NO) CMDSEC(NO)` [app/csd/CARDDEMO.CSD:385].

## Consequences as observed

### What it buys

1. `●` The whole decision is three lines of COBOL and one byte of commarea, with
   no product, exit or interface to configure [app/cbl/COSGN00C.cbl:222-240].

### What it costs — observed, not predicted

1. `●` **The sole enforcement point is a fork whose `ELSE` arm grants rather
   than denies.** Any `SEC-USR-TYPE` value that is not `'A'` — including a value
   that is not `'U'`, and including spaces or low-values from a malformed
   record — falls into the `ELSE` and is transferred to `'COMEN01C'` with a
   populated, signed-on commarea [app/cbl/COSGN00C.cbl:230-240]. There is no
   default-deny arm anywhere in the program [app/cbl/COSGN00C.cbl:72-257]. Debt
   item **D-03**.
2. `●` **Passwords are stored, seeded and compared in clear text**, and all ten
   seeded users share the literal `'PASSWORD'` [app/cpy/CSUSR01Y.cpy:21],
   [app/cbl/COSGN00C.cbl:223], [app/jcl/DUSRSECJ.jcl:35-44]. Debt item **D-01**.
3. `●` **The input is upper-cased before the compare**
   [app/cbl/COSGN00C.cbl:135-136], which halves the password alphabet and makes
   any stored lower-case password permanently unmatchable. Debt item **D-07**.
4. `●` **User enumeration is built in**: `'User not found. Try again ...'`
   [app/cbl/COSGN00C.cbl:249] and `'Wrong Password. Try again ...'`
   [app/cbl/COSGN00C.cbl:242] are distinct messages on distinct branches. Debt
   item **D-04**.
5. `●` **Nothing counts, locks, delays or audits.** The program issues no
   `WRITE`, `REWRITE`, `WRITEQ` or `SYNCPOINT` anywhere
   [app/cbl/COSGN00C.cbl:72-257], and the record has no field that could hold an
   attempt count even if it wanted to [app/cpy/CSUSR01Y.cpy:17-23]. Debt item
   **D-06**.
6. `●` **The identity domain is joined to nothing.** The security record carries
   no customer id, account id or card number [app/cpy/CSUSR01Y.cpy:17-23], so
   "which accounts may this user touch?" cannot be answered from the data model
   at all — see `retrospec/system/erd.md` §1. Authorisation is therefore
   *role-shaped only*; there is no data-scoping dimension in the design.
7. `●` **The CICS `RESP` of the map `RECEIVE` is captured and never tested**
   [app/cbl/COSGN00C.cbl:110-115], and the "user not found" branch is keyed on
   the bare literal `13` rather than `DFHRESP(NOTFND)`
   [app/cbl/COSGN00C.cbl:247]. Debt item **D-08**.
8. `○` **Whether the role byte is re-checked downstream is unknown.** No
   consumer of `CDEMO-USER-TYPE` is in the excavated set
   [app/cpy/COCOM01Y.cpy:26-28]; if `COADM01C` and `COMEN01C` trust the byte, a
   direct transaction-id entry that bypasses `CC00` bypasses the whole model.
   That is precisely the question the twelve unexcavated units would answer.

## Alternatives

`○` No alternative is recorded. The CSD's `RESSEC(NO) CMDSEC(NO)`
[app/csd/CARDDEMO.CSD:385] shows an external security manager was *available*
and switched off, but no rationale is written anywhere.

## Related

`retrospec/system/architecture.md` §3 (D-01 … D-08);
`retrospec/system/bounded-contexts.md` §4 (Identity and Session → Separate
Ways); ADR-0004, ADR-0007.
