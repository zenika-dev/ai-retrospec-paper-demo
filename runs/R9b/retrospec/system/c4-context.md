# CardDemo — C4 context (Lens 3)

Scope: only 3 of the 15 units carry excavated behavioral evidence (Protocol A: authentication-and-session, transaction-posting, interest-calculation — `retrospec/units/*/analysis.md`); the structural placement of the other 12 units comes from the substrate (`retrospec/ledger/units.json`, `retrospec/ledger/inventory.json`) only.

## Evidence note

- Actors are the roles persisted in the security-user record: `SEC-USR-TYPE PIC X(01)` distinguishes the admin (`'A'`) from the regular user (`'U'`) ● [app/cpy/CSUSR01Y.cpy:22], seeded as `ADMIN001`-`ADMIN005` and `USER0001`-`USER0005` ● [app/jcl/DUSRSECJ.jcl:35-44]; at sign-on the admin routes to the admin menu `COADM01C` and everyone else to the user menu `COMEN01C` ● [app/cbl/COSGN00C.cbl:230-240]. The terminal is a 24x80 BMS screen ● [app/bms/COSGN00.bms:26-28]; entry transaction `CC00` is bound to program `COSGN00C` ● [app/csd/CARDDEMO.CSD:378-379].
- The batch side is driven by an operator/scheduler: CA7 and Control-M scheduler definitions exist in the substrate (`app/scheduler/CardDemo.ca7`, `app/scheduler/CardDemo.controlm`, batch-orchestration unit) ◐; the jobs themselves are anchored — `POSTTRAN` executes the posting program `CBTRN02C` ● [app/jcl/POSTTRAN.jcl:23], `INTCALC` executes the interest program `CBACT04C` ● [app/jcl/INTCALC.jcl:22], `COMBTRAN` merges transaction history ● [app/jcl/COMBTRAN.jcl:22-48].
- No external system is evidenced: the only external calls in the three excavated units are CICS API commands and the Language Environment abend service `CEE3ABD` ● [app/cbl/COSGN00C.cbl:110-115] [app/cbl/CBTRN02C.cbl:707-711] [app/cbl/CBACT04C.cbl:628-632]. None is drawn.

## Diagram

```mermaid
C4Context
    title CardDemo - System Context
    Person(admin, "Admin user", "Signs on at transaction CC00; user type A routes to the admin menu")
    Person(user, "Regular user", "Signs on at transaction CC00; user type U routes to the user menu")
    Person(bops, "Batch operator / scheduler", "Submits the batch jobs over the masters")
    System(sys, "CardDemo", "CICS COBOL credit-card application: online sign-on and screens over VSAM masters, plus batch posting, interest accrual and history merge")
    Rel(admin, sys, "signs on via", "3270 terminal (BMS 24x80) via CICS, transaction CC00")
    Rel(user, sys, "signs on via", "3270 terminal (BMS 24x80) via CICS, transaction CC00")
    Rel(bops, sys, "runs batch jobs", "JCL: POSTTRAN, INTCALC, COMBTRAN")
```
