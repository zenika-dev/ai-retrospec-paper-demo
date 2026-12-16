# ADR-0005 — The copybook is the schema: no DDL, no registry, no version

- **Status:** `retro-documented`
- **Deciders / date:** `○` no decision record exists in the repository.
- **Coverage:** reconstructed from 3 of 15 units — see `0000-adr-index.md`.

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

## Context

`●` An IDCAMS `DEFINE CLUSTER` states a key offset, a key length and a record
length and nothing else: `KEYS(16 0) RECORDSIZE(350 350)`
[app/jcl/TRANFILE.jcl:53-54]. The 350 bytes have no declared structure at the
storage layer. Something has to say what they mean, and in this estate that
something is a COBOL copybook `COPY`d into each program.

## Decision as observed

**Let the copybook be the authoritative record layout, and distribute it by
textual inclusion into every program that touches the file. There is no DDL, no
schema registry and no version marker on any layout.**

`●` `CVTRA05Y` declares `TRAN-RECORD`, 350 bytes [app/cpy/CVTRA05Y.cpy:4-18],
and is copied into the interest run [app/cbl/CBACT04C.cbl:117], the poster
[app/cbl/CBTRN02C.cbl:107] and the reader [app/cbl/CBTRN01C.cbl:124]. The same
pattern holds for `CVACT01Y` [app/cpy/CVACT01Y.cpy:4-17], `CVACT03Y`
[app/cpy/CVACT03Y.cpy:4-8] and `CVTRA01Y` [app/cpy/CVTRA01Y.cpy:4-10]. On the
online side, `COCOM01Y` plays the same role for the session context
[app/cpy/COCOM01Y.cpy:1-44], [app/cbl/COSGN00C.cbl:48].

## Consequences as observed

### What it buys

1. `●` One text file names every field, its `PIC` and its position, and it is
   the same text in every program — an unambiguous shared model when it is
   respected [app/cpy/CVTRA05Y.cpy:4-18].
2. `●` It costs nothing at runtime: inclusion is a compile-time copy, with no
   marshalling layer [app/cbl/CBTRN02C.cbl:102-126].

### What it costs — observed, not predicted

1. `●` **The layout is shared; the *rules* are not — and that is what breaks.**
   `CVTRA05Y` guarantees that `TRAN-ID` is 16 alphanumeric bytes
   [app/cpy/CVTRA05Y.cpy:5] and guarantees nothing about what goes in them. So
   the same primary key is produced two incompatible ways into one cluster: the
   interest run **mints** it as `PARM-DATE` + a 6-digit run sequence
   [app/cbl/CBACT04C.cbl:473-480], the poster **copies** it verbatim from the
   feed [app/cbl/CBTRN02C.cbl:425]. `retrospec/ledger/canonical.md` records the
   pair as a **DISAGREE** kept side by side. **This decision is the direct
   cause**: a schema language with a domain, a check constraint or a generator
   would have had somewhere to put the rule; a copybook has nowhere. Debt item
   **D-22**, and `retrospec/system/bounded-contexts.md` §3.1.
2. `●` **Nothing prevents a second copy of the same schema from drifting.**
   `CVTRA05Y` and `CVTRA06Y` are field-for-field identical apart from the
   `DALYTRAN-` prefix [app/cpy/CVTRA05Y.cpy:4-18], [app/cpy/CVTRA06Y.cpy:4-18]
   — debt item **D-27**. `◐` The customer record is declared twice and the two
   copies already disagree on a field name, `CUST-DOB-YYYY-MM-DD`
   [app/cpy/CVCUS01Y.cpy:19] against `CUST-DOB-YYYYMMDD`
   [app/cpy/CUSTREC.cpy:19] — debt item **D-26**.
3. `●` **Every program re-declares the same bytes a second time** as an `FD`
   key-plus-blob view alongside the copybook [app/cbl/CBTRN02C.cbl:66-97],
   [app/cbl/CBACT04C.cbl:62-92], and the second declaration contradicts itself:
   `FD-ACCT-DATA` is `PIC X(289)` in one FD and `PIC X(334)` in another inside
   one program [app/cbl/CBTRN01C.cbl:89], [app/cbl/CBTRN01C.cbl:94]. Debt item
   **D-28**.
4. `●` **A typo in a copybook is a typo in the schema, for ever.**
   `ACCT-EXPIRAION-DATE` [app/cpy/CVACT01Y.cpy:11] propagates to every reader,
   including the posting cut-off test [app/cbl/CBTRN02C.cbl:414];
   `FD-FD-TRAN-CAT-DATA` recurs verbatim in a second program
   [app/cbl/CBTRN02C.cbl:97]. Debt item **D-29**.
5. `●` **Two copybooks can disagree on the type of one concept and nothing
   notices.** The card number is `PIC X(16)` across the batch kernel
   [app/cpy/CVACT03Y.cpy:5], [app/cpy/CVTRA05Y.cpy:15] and `PIC 9(16)` on the
   session context [app/cpy/COCOM01Y.cpy:41] — a cross-unit **DISAGREE** in
   `retrospec/ledger/canonical.md`, with no translation layer anywhere
   [app/cbl/COSGN00C.cbl:72-257].
6. `●` **There is no `WHERE USED`.** Because inclusion is textual and the estate
   has no build manifest, the blast radius of changing a copybook can only be
   found by grep — and `○` the excavated set can enumerate the users of
   `CVTRA05Y` only for the three units it read
   [app/cbl/CBACT04C.cbl:117], [app/cbl/CBTRN02C.cbl:107],
   [app/cbl/CBTRN01C.cbl:124].
7. `●` **No layout carries a version field**, so a partial rollout cannot be
   detected at runtime [app/cpy/CVTRA05Y.cpy:4-18], [app/cpy/COCOM01Y.cpy:19-44].

## Alternatives

`○` Not recorded. `◐` The estate demonstrably knows how to declare a schema to a
store — the DB2 branch does it, with types and a real foreign key
[app/app-transaction-type-db2/ddl/TRNTYCAT.ddl:1-7] — but nothing says why the
VSAM core does not.

## Related

`retrospec/system/architecture.md` §2.4, §3 (D-22, D-26 … D-29);
`retrospec/system/bounded-contexts.md` §3 (the shared kernel *is* this
decision); ADR-0001, ADR-0003, ADR-0004.
