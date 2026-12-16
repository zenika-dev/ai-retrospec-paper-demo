# CardDemo — C4 Context (Lens 3)

Actors are taken only from evidence: the operator roles `ADMIN001`-`ADMIN005`
(type `A`) vs `USER0001`-`USER0005` (type `U`) in the credential seed
[app/jcl/DUSRSECJ.jcl:35-44] and the role dispatch on `SEC-USR-TYPE`
[app/cbl/COSGN00C.cbl:230-239]; the batch plane is invoked by JCL `EXEC PGM=`
steps [app/jcl/INTCALC.jcl:22][app/jcl/POSTTRAN.jcl:22-31]; CICS is the
runtime for the online programs [app/cbl/COSGN00C.cbl:98-102, 231-239].
No personas are invented; where the evidence is indirect the claim is `◐`.

```mermaid
C4Context
    title CardDemo - System Context
    Person(admin, "Administrator operator", "seeded type A: ADMIN001-ADMIN005 [app/jcl/DUSRSECJ.jcl:35-44]")
    Person(user, "User operator", "seeded type U: USER0001-USER0005 [app/jcl/DUSRSECJ.jcl:35-44]")
    Person(batch, "Batch scheduler (JCL)", "runs EXEC PGM= steps [app/jcl/INTCALC.jcl:22][app/jcl/POSTTRAN.jcl:22]")
    System_Ext(cics, "CICS", "online runtime: SEND/RECEIVE/XCTL/READ [app/cbl/COSGN00C.cbl:98-102, 231-239]")
    System_Ext(vsam, "VSAM (KSDS + AIX)", "USERSEC / ACCTDATA / TCATBALF / TRANSACT / CARDXREF clusters [app/jcl/DUSRSECJ.jcl:64-73][app/jcl/TRANFILE.jcl:49-92]")
    System(sys, "CardDemo", "card banking: sign-on, transaction posting, monthly interest on the shared account master")
    Rel(admin, cics, "signs on (type A, dispatched to admin menu)", "BMS map + XCTL [app/cbl/COSGN00C.cbl:231-234]")
    Rel(user, cics, "signs on (type U, dispatched to user menu)", "BMS map + XCTL [app/cbl/COSGN00C.cbl:235-239]")
    Rel(batch, sys, "submits interest and posting jobs", "JCL PARM + DDs [app/jcl/INTCALC.jcl:22-41]")
    Rel(sys, vsam, "reads/writes account, transaction and rate masters", "COBOL OPEN/READ/REWRITE [app/cbl/CBTRN02C.cbl:51-61][app/cbl/CBACT04C.cbl:28-56]")
    Rel(cics, vsam, "serves the USRSEC credential read", "CICS READ DATASET [app/cbl/COSGN00C.cbl:211-219]")
```
