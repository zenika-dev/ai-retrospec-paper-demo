# C4 Components — CardDemo (AS-IS)

Components are only what the three in-scope units evidence: `COSGN00C`
(authentication-and-session), `CBTRN02C`/`CBTRN01C` + the TRANFILE/COMBTRAN
maintenance steps (transaction-posting), `CBACT04C` + the DISCGRP/INTCALC JCL
(interest-calculation). Menu programs `COADM01C`/`COMEN01C` are out of scope —
kept as `○` boundary nodes, not drawn as components.

```mermaid
C4Component
    title CardDemo - Components
    Container_Boundary(cics, "CICS Region") {
        Component(signon, "COSGN00C", "COBOL/CICS BMS", "sign-on CC00: credential check, session commarea, menu XCTL")
        Component(usrsec, "USRSEC file", "CICS file over VSAM KSDS", "SEC-USER-DATA credential rows, key SEC-USR-ID")
    }
    Container_Boundary(batch, "Batch Plane") {
        Component(post, "CBTRN02C", "COBOL batch (JOB POSTTRAN)", "validate + post DALYTRAN records: XREF -> ACCT -> TCATBALF -> TRANFILE, rejects to DALYREJS")
        Component(verify, "CBTRN01C", "COBOL batch", "read-only card->account verification of the daily feed")
        Component(accrue, "CBACT04C", "COBOL batch (JOB INTCALC)", "monthly interest: TCATBALF x DISCGRP -> account REWRITE + SYSTRAN interest transaction")
        Component(maint, "TRANFILE/TRANIDX/COMBTRAN", "IDCAMS/SORT JCL", "(re)build TRANSACT KSDS + AIX; fold BKUP + SYSTRAN into the master")
    }
    Rel(signon, usrsec, "CICS READ by SEC-USR-ID", "CICS")
    Rel(post, verify, "both read the DALYTRAN.PS daily feed; verify is the no-post mirror", "DALYTRAN.PS")
    Rel(post, maint, "posted master is folded and reindexed by maintenance jobs", "VSAM REPRO")
    Rel(accrue, post, "writes SYSTRAN interest transactions that COMBtran folds into the master", "SYSTRAN(+1)")
```

Evidence per component:

- `COSGN00C`: keyed `CICS READ` of `USRSEC`, plaintext equality
  `IF SEC-USR-PWD = WS-USER-PWD`, admin/user `XCTL` dispatch
  [app/cbl/COSGN00C.cbl:211-239]; commarea fields
  [app/cpy/COCOM01Y.cpy:19-44].
- `USRSEC`: `SEC-USER-DATA` 80 B, `KEYS(8 0)` KSDS
  [app/cpy/CSUSR01Y.cpy:17-23], [app/jcl/DUSRSECJ.jcl:58-73]; seed rows
  [app/jcl/DUSRSECJ.jcl:35-44].
- `CBTRN02C`: FILE-CONTROL binds `DALYTRAN`/`TRANFILE`/`XREFFILE`/`DALYREJS`/
  `ACCTFILE`/`TCATBALF` [app/cbl/CBTRN02C.cbl:29-61]; per-record persist order
  (TCATBALF -> ACCTDATA -> TRANSACT) [app/jcl/POSTTRAN.jcl],
  [app/cbl/CBTRN02C.cbl:467-579]; reject codes 100/101/102/103
  [app/cbl/CBTRN02C.cbl:385-419].
- `CBTRN01C`: all six files `INPUT`, display-only
  [app/cbl/CBTRN01C.cbl:164-186]; customer/card FDs declared, never read
  [app/cbl/CBTRN01C.cbl:71-84].
- `CBACT04C`: sequential run over `TCATBALF`, keyed `DISCGRP` rate lookup,
  account `REWRITE`, `SYSTRAN` write
  [app/cbl/CBACT04C.cbl:28-41], [app/jcl/INTCALC.jcl:27-41]; `DISCGRP` rate
  table build [app/jcl/DISCGRP.jcl:36-61].
- Maintenance: CEMT close, `DEFINE CLUSTER KEYS(16 0)`, `REPRO` seed,
  `DEFINE ALTERNATEINDEX KEYS(26 304) NONUNIQUEKEY`, SORT + REPRO fold
  [app/jcl/TRANFILE.jcl:22-122], [app/jcl/TRANIDX.jcl:22-55],
  [app/jcl/COMBTRAN.jcl:22-49].

- ○ `COADM01C` / `COMEN01C` (admin/user menus): destinations of the sign-on
  `XCTL` [app/cbl/COSGN00C.cbl:231-239] but not in scope; drawn as `○`, not
  as components.
