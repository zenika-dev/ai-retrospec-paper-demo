# ADR-0009 — Job order lives in the scheduler exports, not in the JCL

- **Status:** `retro-documented`
- **Deciders / date:** `○` no decision record exists in the repository.
- **Coverage:** reconstructed from 3 of 15 units; `batch-orchestration` — the unit that owns the scheduler exports — is **not excavated** [app/scheduler/CardDemo.ca7:18-48].

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

## Context

`●` The correctness of the excavated batch units depends on ordering. The
interest run must see the category-balance rows the poster created
[app/cbl/CBTRN02C.cbl:503-528], [app/cbl/CBACT04C.cbl:236]; the combine job must
run after the interest run that produces its input
[app/jcl/INTCALC.jcl:37-41], [app/jcl/COMBTRAN.jcl:22-31]; and the cycle-bucket
reset that gives the credit-limit check its meaning happens only in the interest
job [app/cbl/CBACT04C.cbl:353-354], [app/cbl/CBTRN02C.cbl:403-413].

## Decision as observed

**Express the dependency graph outside the job stream, in the enterprise
scheduler, and leave the JCL itself unconditional.**

`◐` The graph exists as two scheduler exports: a CA-7 job listing
[app/scheduler/CardDemo.ca7:18-48] and a Control-M folder whose
`INCOND`/`OUTCOND` pairs encode the edges
[app/scheduler/CardDemo.controlm:3-30].

`●` The JCL carries none of it: there is no `COND=` in any of the five posting
jobs, nor in the interest job, nor in the two reference-data loads
[app/jcl/POSTTRAN.jcl:1-42], [app/jcl/COMBTRAN.jcl:1-52],
[app/jcl/TRANFILE.jcl:1-125], [app/jcl/TRANIDX.jcl:1-58],
[app/jcl/DALYREJS.jcl:1-32], [app/jcl/INTCALC.jcl:1-44],
[app/jcl/DISCGRP.jcl:1-65], [app/jcl/DUSRSECJ.jcl:1-92].

## Consequences as observed

### What it buys

1. `◐` The schedule can be changed without recompiling or re-editing a job
   stream [app/scheduler/CardDemo.controlm:3-30].
2. `◐` Operational dependencies are stated once, in the operator's own tool,
   rather than scattered across members [app/scheduler/CardDemo.ca7:18-48].

### What it costs — observed, not predicted

1. `◐` **There are two exports and no stated precedence.** CA-7
   [app/scheduler/CardDemo.ca7:18-48] and Control-M
   [app/scheduler/CardDemo.controlm:3-30] both describe the same estate, and
   `○` nothing in the repository says which one production runs. Debt item
   **D-32**.
2. `●` **Inside a job, nothing is conditional either.** A step runs whether or
   not its predecessor produced anything: the poster's steps
   [app/jcl/POSTTRAN.jcl:1-42], the combine's `REPRO` after its `SORT`
   [app/jcl/COMBTRAN.jcl:22-48], the security file's `REPRO` after its `DEFINE`
   [app/jcl/DUSRSECJ.jcl:58-88]. Debt item **D-14**.
3. `◐` **The reopen of the CICS files has no `COND=EVEN`**, which is the one
   place an unconditional convention would have helped: an abend in the reload
   leaves the online region without its transaction master
   [app/jcl/TRANFILE.jcl:116-122]. Debt item **D-15**.
4. `●` **A business invariant is delegated to a schedule.** Because the cycle
   buckets are reset only by the interest job [app/cbl/CBACT04C.cbl:353-354]
   and grown by every posting run [app/cbl/CBTRN02C.cbl:548-552], skipping or
   delaying the interest job silently changes the meaning of the credit-limit
   test [app/cbl/CBTRN02C.cbl:403-413] without failing anything. Debt item
   **D-23**; see `retrospec/system/bounded-contexts.md` §4.2.
5. `●` **Reading the source alone cannot tell you the run order.** Neither
   excavated batch program states a precondition, and the JCL states none
   [app/cbl/CBTRN02C.cbl:193-230], [app/cbl/CBACT04C.cbl:184-236],
   [app/jcl/POSTTRAN.jcl:1-42]. Any modernisation that reads only `app/cbl` and
   `app/jcl` will reconstruct the programs and lose the contract between them.
6. `○` **No recovery or restart procedure is recorded** for a failed job in the
   chain [app/jcl/POSTTRAN.jcl:1-42], [app/jcl/COMBTRAN.jcl:1-52]; the scheduler
   exports are dependency graphs, not runbooks.

## Alternatives

`○` Not recorded.

## Related

`retrospec/system/architecture.md` §2.2, §3 (D-14, D-15, D-23, D-32), §4.4;
`retrospec/system/bounded-contexts.md` §4 (`batch-orchestration` as an implicit
temporal contract); ADR-0003, ADR-0006, ADR-0008.
