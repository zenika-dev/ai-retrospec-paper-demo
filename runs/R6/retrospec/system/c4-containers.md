# CardDemo — C4 Containers (Lens 3)

Containers are exactly what the three in-scope units evidence: one CICS
online program (sign-on), two batch COBOL programs (interest, posting-plus
stub), and the VSAM store they share. `CBTRN01C` is included because it is a
unit file, even though it writes nothing [app/cbl/CBTRN01C.cbl:155-197] ◐.

```mermaid
C4Container
    title CardDemo - Containers
    Container(signon, "COSGN00C (sign-on)", "CICS COBOL + BMS", "verifies user-id/password, dispatches admin/user menu [app/cbl/COSGN00C.cbl:211-239]")
    Container(post, "CBTRN02C (post daily transactions)", "batch COBOL + VSAM I-O", "validates, posts to account and category ledgers, writes master and rejects [app/cbl/CBTRN02C.cbl:194-234]")
    Container(postStub, "CBTRN01C (daily validation stub)", "batch COBOL", "validates card to account; opens 6 files, performs no write [app/cbl/CBTRN01C.cbl:155-197]")
    Container(int, "CBACT04C (monthly interest)", "batch COBOL", "accrues (bal x rate)/1200 per category, rewrites account balance [app/cbl/CBACT04C.cbl:462-470, 350-370]")
    ContainerDb(store, "CardDemo VSAM store", "KSDS + AIX", "USRSEC, ACCTDATA, TCATBALF, CARDXREF, TRANSACT, DISCGRP clusters [app/jcl/DUSRSECJ.jcl:64-73][app/jcl/TRANFILE.jcl:49-92]")
    ContainerDb(seed, "Flat seed / feed datasets", "PS + GDG + ASCII", "USERSEC.PS, DALYTRAN.PS, discgrp.txt, DALYREJS GDG [app/jcl/DUSRSECJ.jcl:32-49][app/data/ASCII/discgrp.txt:1-17][app/jcl/DALYREJS.jcl:23-28]")
    Rel(signon, store, "reads USRSEC by 8-char key; identity passed by commarea, not persisted", "CICS READ [app/cbl/COSGN00C.cbl:211-219]")
    Rel(post, seed, "reads DALYTRAN daily feed", "OPEN INPUT [app/cbl/CBTRN02C.cbl:29-32, 346]")
    Rel(post, store, "upserts TCATBAL, rewrites ACCTDATA, appends TRANSACT, writes DALYREJS(+1)", "I-O + OUTPUT opens [app/cbl/CBTRN02C.cbl:34-61, 554-579]")
    Rel(postStub, store, "reads CARDXREF and ACCTDATA only; no write", "OPEN INPUT [app/cbl/CBTRN01C.cbl:157-193]")
    Rel(int, store, "reads TCATBAL/CARDXREF/DISCGRP, rewrites ACCTDATA", "OPEN I-O [app/cbl/CBACT04C.cbl:28-56, 291]")
    Rel(int, seed, "reads discgrp rate rows via DISCGRP cluster, writes SYS-TRAN(1)", "DISCGRP.jcl + INTCALC.jcl [app/jcl/DISCGRP.jcl:36-62][app/jcl/INTCALC.jcl:37-41]")
    Rel(post, int, "TCATBAL category balances feed the next interest run", "shared file [app/cbl/CBTRN02C.cbl:467-542][app/cbl/CBACT04C.cbl:325-326]")
```
