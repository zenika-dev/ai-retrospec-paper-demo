# C4 Context Diagram — CardDemo

```mermaid
C4Context
    title CardDemo - System Context
    Person(op, "CICS Operator", "Signs on via transaction CC00; user type A (admin) or U (user)")
    Person(js, "Job Scheduler", "Submits batch JCL jobs (INTCALC, POSTTRAN, COMBTRAN, DISCGRP, DUSRSECJ)")
    System(sys, "CardDemo", "CICS online + COBOL batch credit-card demo on VSAM KSDS")
    System_Ext(dalytran, "Daily Transaction Feed", "External PS file: AWS.M2.CARDDEMO.DALYTRAN.PS")
    System_Ext(usrsec, "User Security Store", "VSAM KSDS: AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS (provisioned by DUSRSECJ.jcl)")
    Rel(op, sys, "signs on, navigates menus", "CICS terminal (3270)")
    Rel(js, sys, "submits batch jobs", "JCL via internal reader")
    Rel(sys, dalytran, "reads daily transactions", "sequential file (PS)")
    Rel_Back(dalytran, sys, "provides transaction input", "DD: DALYTRAN")
    Rel(sys, usrsec, "reads user credentials", "CICS READ (VSAM KSDS)")
    Rel_Back(usrsec, sys, "provisioned by DUSRSECJ.jcl", "IDCAMS REPRO from PS")
```

## Actors (from evidence)

- **CICS Operator** — the person who enters transaction ID `CC00` at a
  CICS terminal, types a User ID and Password, and is dispatched to the
  admin menu (`COADM01C`) or user menu (`COMEN01C`) based on the user
  type field `SEC-USR-TYPE` (`A` = admin, `U` = user). ●
  [app/cbl/COSGN00C.cbl:37, 132-136, 230-239], ●
  [app/cpy/CSUSR01Y.cpy:22].

- **Job Scheduler** — submits JCL batch jobs that run the batch COBOL
  programs and VSAM provisioning steps. The scheduler is external to the
  application code (CA7 and Control-M schedules exist in the
  `batch-orchestration` unit). ◐ [app/scheduler/CardDemo.ca7],
  [app/scheduler/CardDemo.controlm].

## External systems (from evidence)

- **Daily Transaction Feed** — the sequential file
  `AWS.M2.CARDDEMO.DALYTRAN.PS` read by `CBTRN02C` (and `CBTRN01C`) as
  the input to transaction posting. Provisioned outside the in-scope
  units. ● [app/jcl/POSTTRAN.jcl:30-31].

- **User Security Store** — the VSAM KSDS
  `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, read by `COSGN00C` during sign-on
  and provisioned by `DUSRSECJ.jcl` (IEBGENER from in-stream data →
  IDCAMS DEFINE + REPRO). ● [app/cbl/COSGN00C.cbl:39, 211-219], ●
  [app/jcl/DUSRSECJ.jcl:32-88].
