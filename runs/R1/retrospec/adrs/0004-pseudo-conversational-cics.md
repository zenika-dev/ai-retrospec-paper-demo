# ADR-0004 — Pseudo-conversational CICS: return the terminal on every keystroke, carry state in a commarea

- **Status:** `retro-documented`
- **Deciders / date:** `○` no decision record exists in the repository.
- **Coverage:** one online program is excavated (`COSGN00C`). `◐` That the other online programs follow the same style is inferred from the shared commarea copybook, not read.

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

## Context

`●` The online half is 3270 screen traffic: a BMS mapset per screen
[app/bms/COSGN00.bms:19], a generated symbolic-map copybook
[app/cpy-bms/COSGN00.CPY:17-152], and a program that sends and receives it
[app/cbl/COSGN00C.cbl:151-157], [app/cbl/COSGN00C.cbl:110-115].

## Decision as observed

**End every task by returning the terminal to CICS with the transaction id
re-armed and the whole session state passed back as a commarea; branch on
`EIBCALEN` to tell first entry from re-entry, and on `EIBAID` to tell which key
the user pressed.**

`●` The return:

```cobol
EXEC CICS RETURN
          TRANSID (WS-TRANID)
          COMMAREA (CARDDEMO-COMMAREA)
          LENGTH(LENGTH OF CARDDEMO-COMMAREA)
END-EXEC.
```

[app/cbl/COSGN00C.cbl:98-102], with `WS-TRANID VALUE 'CC00'`
[app/cbl/COSGN00C.cbl:37].

`●` The re-entry test: `IF EIBCALEN = 0` sends a fresh screen, `ELSE` the
program dispatches on `EIBAID` — `DFHENTER`, `DFHPF3`, `WHEN OTHER`
[app/cbl/COSGN00C.cbl:80-96].

`●` The carrier: `CARDDEMO-COMMAREA`, 160 bytes, whose header calls it the
"Communication area for CardDemo application programs"
[app/cpy/COCOM01Y.cpy:1-44] — navigation breadcrumb, identity, customer,
account, card and last-map groups in one flat struct
[app/cpy/COCOM01Y.cpy:19-44]. Handover to the next program is `XCTL` carrying
the same area [app/cbl/COSGN00C.cbl:231-239].

## Consequences as observed

### What it buys

1. `●` No task holds a terminal or a resource between keystrokes: the program's
   entire lifetime is one map send or one map receive plus a `RETURN`
   [app/cbl/COSGN00C.cbl:72-102].
2. `●` The session state is one contiguous, copyable struct
   [app/cpy/COCOM01Y.cpy:19-44] — cheap to pass, trivially inspectable.

### What it costs — observed, not predicted

1. `●` **The state contract is a byte layout, shared by copy.** Every online
   program that participates must `COPY COCOM01Y` and agree on all 160 bytes
   [app/cbl/COSGN00C.cbl:48]; there is no version field on the area
   [app/cpy/COCOM01Y.cpy:19-44], so a layout change is a simultaneous recompile
   of every online program — and `○` the excavated set cannot even enumerate who
   those programs are.
2. `●` **Each pseudo-conversational turn re-sends everything on the screen,
   including the credentials.** The output map view `REDEFINES` the input view
   [app/cpy-bms/COSGN00.CPY:85], the password field is declared with `FSET` and
   an `INITIAL` value [app/bms/COSGN00.bms:175-180], and the error path issues a
   full `SEND MAP … FROM(COSGN0AO) ERASE` with no `DATAONLY`
   [app/cbl/COSGN00C.cbl:151-157]. `◐` The submitted user id and clear-text
   password therefore travel back to the terminal on every failed attempt —
   debt item **D-05**.
3. `●` **Errors are invisible by construction.** 9 of the 10 `EXEC CICS`
   commands in the program carry no usable response handling, and the one
   `RESP` that is captured — on the map `RECEIVE` — is never tested
   [app/cbl/COSGN00C.cbl:110-115], [app/cbl/COSGN00C.cbl:231-239]. A failed
   `XCTL` simply falls through to the `RETURN`. Debt item **D-08**.
4. `●` **The re-entry indicator the design provides is not used.**
   `CDEMO-PGM-CONTEXT` exists for exactly this purpose
   [app/cpy/COCOM01Y.cpy:29-31] and the sign-on sets it to zero and never tests
   it [app/cbl/COSGN00C.cbl:228]; the program relies on `EIBCALEN` instead
   [app/cbl/COSGN00C.cbl:80]. Two mechanisms for one concern, one of them dead.
5. `◐` **State lives only in the commarea, and the commarea is never
   persisted.** The sign-on performs one keyed `READ` without `UPDATE` and no
   write of any kind [app/cbl/COSGN00C.cbl:72-257], so there is no server-side
   session record to invalidate, audit or time out — which is why ADR-0002's
   model has no logout, no session expiry and no audit trail to point at.

## Alternatives

`○` Not recorded. No comment in the program or the mapset weighs conversational
against pseudo-conversational.

## Related

`retrospec/system/architecture.md` §3 (D-05, D-08);
`retrospec/system/bounded-contexts.md` §3, §4 (online shared kernel, conformist
relationship); ADR-0002, ADR-0005.
