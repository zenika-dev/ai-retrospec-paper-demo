# CardDemo — C4 containers (Lens 3)

Scope: only 3 of the 15 units carry excavated behavioral evidence (Protocol A: authentication-and-session, transaction-posting, interest-calculation — `retrospec/units/*/analysis.md`); the structural placement of the other 12 units comes from the substrate (`retrospec/ledger/units.json`, `retrospec/ledger/inventory.json`) only.

## Evidence note

- CICS online region: the sign-on program `COSGN00C` serves transaction `CC00` ● [app/csd/CARDDEMO.CSD:378-379] and reads the user-security master through CICS FILE `USRSEC`, bound to `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` ● [app/cbl/COSGN00C.cbl:211-219] [app/csd/CARDDEMO.CSD:88-89]. The region name `CICSAWSA` is evidenced by the batch commands that close and reopen its files ● [app/jcl/TRANFILE.jcl:26-27] [app/jcl/TRANFILE.jcl:120-121]. The only excavated online dataset access is that keyed `USRSEC` read ● [app/cbl/COSGN00C.cbl:211-219]; that the region also holds FILE resources for the transaction master (`TRANSACT`, `CXACAIX`) is evidenced by the same CEMT commands ● [app/jcl/TRANFILE.jcl:26-27]; the screen programs' master updates are substrate placement ◐ (their 12 units are not excavated).
- VSAM KSDS masters: `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (KEYS(8,0), RECORDSIZE(80,80)) ● [app/jcl/DUSRSECJ.jcl:64-71]; transaction master `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (KEYS(16 0), RECORDSIZE(350 350), SHAREOPTIONS(2 3)) with its alternate index on the processed timestamp ● [app/jcl/TRANFILE.jcl:49-62] [app/jcl/TRANFILE.jcl:79-91]; `ACCTDATA`, `CARDXREF`, `TCATBALF` and the rejects GDG allocated to the posting run ● [app/jcl/POSTTRAN.jcl:32-42]; disclosure groups ● [app/jcl/DISCGRP.jcl:36-41]; the xref alternate-index path ● [app/jcl/INTCALC.jcl:31-32].
- Batch jobs: `POSTTRAN` executes `CBTRN02C` ● [app/jcl/POSTTRAN.jcl:23] — reads the daily file and the xref, rewrites the account master (I-O ● [app/cbl/CBTRN02C.cbl:311]) and the category balances (I-O ● [app/cbl/CBTRN02C.cbl:329]), writes the transaction master (OUTPUT ● [app/cbl/CBTRN02C.cbl:256]) and a new rejects generation ● [app/jcl/POSTTRAN.jcl:34-38]; `INTCALC` executes `CBACT04C` ● [app/jcl/INTCALC.jcl:22] — reads the category balances, xref and disclosure groups, rewrites the account master ● [app/cbl/CBACT04C.cbl:352-356] and writes a new system-transaction generation ● [app/jcl/INTCALC.jcl:37-41]; `COMBTRAN` sorts `TRANSACT.BKUP(0)` + `SYSTRAN(0)` and REPROs the merge into the transaction master ● [app/jcl/COMBTRAN.jcl:22-48]. The masters are therefore shared between the online region and batch (SHAREOPTIONS(2 3) ● [app/jcl/TRANFILE.jcl:55]; CEMT close/open around cluster redefinition ● [app/jcl/TRANFILE.jcl:26-27] [app/jcl/TRANFILE.jcl:120-121]). The verification program `CBTRN01C` opens all six of its files INPUT and persists nothing ● [app/cbl/CBTRN01C.cbl:252-359].

## Diagram

```mermaid
C4Container
    title CardDemo - Containers
    Container(app, "CICS online region (CICSAWSA)", "CICS COBOL + BMS", "Pseudo-conversational screen programs: sign-on COSGN00C (transaction CC00), admin and user menus, card/account/transaction/user/bill-payment/report screens")
    ContainerDb(db, "VSAM KSDS masters", "VSAM", "USRSEC user security, ACCTDATA accounts, CARDXREF card xref plus AIX, TRANSACT transaction master plus AIX on processed timestamp, TCATBALF category balances, DISCGRP disclosure groups")
    Container(batch, "Batch jobs", "JCL + COBOL", "Posting run POSTTRAN (CBTRN02C), interest run INTCALC (CBACT04C), history merge COMBTRAN (SORT + IDCAMS REPRO), verification CBTRN01C, master provisioning jobs (TRANFILE, TRANIDX, DUSRSECJ, DISCGRP, DALYREJS)")
    Container(seq, "Sequential and GDG datasets", "z/OS PS + GDG", "DALYTRAN.PS daily input, SYSTRAN system-transaction GDG, DALYREJS rejects GDG, TRANSACT.COMBINED and TRANSACT.BKUP GDGs")
    Rel(app, db, "reads/writes", "CICS-managed VSAM I/O (keyed USRSEC read at sign-on)")
    Rel(batch, db, "reads/writes", "COBOL VSAM I/O via DD names; posting rewrites ACCTDATA and TCATBALF and writes TRANSACT; interest rewrites ACCTDATA")
    Rel(batch, seq, "reads/writes", "reads DALYTRAN.PS, TRANSACT.BKUP(0), SYSTRAN(0); writes SYSTRAN(+1), DALYREJS(+1), TRANSACT.COMBINED(+1)")
    Rel(batch, app, "closes/opens CICS files", "CEMT SET FIL via SDSF command to region CICSAWSA")
```
