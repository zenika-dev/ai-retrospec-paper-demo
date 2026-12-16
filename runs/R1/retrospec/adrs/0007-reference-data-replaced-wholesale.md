# ADR-0007 — Reference data is deleted, redefined and REPROed as a unit; never versioned, never dated

- **Status:** `retro-documented`
- **Deciders / date:** `○` no decision record exists in the repository.
- **Coverage:** reconstructed from 3 of 15 units — see `0000-adr-index.md`.

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

## Context

`●` Two of the excavated units depend on a reference table that no program
maintains: the disclosure-group rate table read by the interest run
[app/cbl/CBACT04C.cbl:416] and the user security file read by the sign-on
[app/cbl/COSGN00C.cbl:211-219]. Neither table has a maintenance program in the
excavated set; both have a JCL member instead
[app/jcl/DISCGRP.jcl:1-65], [app/jcl/DUSRSECJ.jcl:1-92].

## Decision as observed

**Maintain reference data by replacing the whole dataset: `DELETE`, `DEFINE
CLUSTER`, `REPRO` from a flat file, in one job, with no row-level operation and
no history.**

`●` Rates: `DELETE AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS`, `DEFINE CLUSTER … KEYS(16
0) RECORDSIZE(50 50)`, `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)`
[app/jcl/DISCGRP.jcl:22-61].

`●` Users: the same shape, with the source rows **written inline in the JCL
member itself** — ten users, every one of them carrying the literal password
`'PASSWORD'` [app/jcl/DUSRSECJ.jcl:35-44], then `DELETE` / `DEFINE CLUSTER …
KEYS(8,0) RECORDSIZE(80,80) REUSE` / `REPRO INFILE(IN) OUTFILE(OUT)`
[app/jcl/DUSRSECJ.jcl:58-88].

## Consequences as observed

### What it buys

1. `●` The dataset is reproducible from one artefact in source control, in one
   step [app/jcl/DISCGRP.jcl:50-61].
2. `●` No maintenance program has to exist, be tested, or be secured.

### What it costs — observed, not predicted

1. `●` **Reference data has no time dimension, because the record has no field
   to hold one.** `DIS-GROUP-RECORD` is a key, a rate and filler — no effective
   date, no expiry, no version [app/cpy/CVTRA02Y.cpy:4-10]. So "what rate
   applied last March?" is unanswerable from the system, and a rate change is
   retroactive to every subsequent run. Debt item **D-24**.
2. `●` **Every load is a full-population reset.** Running `DUSRSECJ` replaces
   the entire user population with the seeded list
   [app/jcl/DUSRSECJ.jcl:58-88] — any user created since the last load is
   silently gone. `○` Whether the unexcavated `user-administration` unit writes
   this same file is exactly the question that decides how destructive this is
   [app/csd/CARDDEMO.CSD:327-329]. Debt item **D-25**.
3. `●` **The security load has no CICS close/reopen around the delete and
   redefine**, unlike the transaction master's job which does
   [app/jcl/DUSRSECJ.jcl:58-88] versus [app/jcl/TRANFILE.jcl:22-28]. The online
   region's `USRSEC` file is pulled out from under it.
4. `●` **Credentials live in a source-controlled job stream in clear text**
   [app/jcl/DUSRSECJ.jcl:35-44] — the seeding mechanism *is* the credential
   store. Debt item **D-01**, and ADR-0002.
5. `●` **The consumer compensates for the missing row with a hard-coded
   literal.** When the rate lookup misses, the interest run retries under the
   reserved group `'DEFAULT'` written into the program
   [app/cbl/CBACT04C.cbl:437] — so a data gap becomes a silent pricing decision
   taken in COBOL, not in the table.
6. `●` **No `COND=` guards either job**, so the `REPRO` step runs whether or not
   the `DEFINE` succeeded [app/jcl/DISCGRP.jcl:22-61],
   [app/jcl/DUSRSECJ.jcl:23-88]. Debt item **D-14**.

## Alternatives

`○` Not recorded. `◐` The estate contains an online maintenance path for the
*other* reference pair — the DB2 transaction types have update programs and a
maintenance job [app/app-transaction-type-db2/jcl/MNTTRDB2.jcl:1-10] — so
row-level maintenance existed as a pattern here; nothing says why rates and
users do not use it.

## Related

`retrospec/system/architecture.md` §4.2, §3 (D-01, D-14, D-24, D-25);
`retrospec/system/bounded-contexts.md` §4 (Rate Reference and Security
Reference as conformist upstreams); ADR-0001, ADR-0002.
