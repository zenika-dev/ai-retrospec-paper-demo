# CardDemo — C4 Components (Lens 3)

Components are algorithm-level responsibilities inside the two money-moving
batch containers, plus the sign-on credential path. Only files in the three
in-scope units are depicted; each component is anchored to the paragraph(s)
that implement it.

```mermaid
C4Component
    title CardDemo - Components
    Container_Boundary(post, "CBTRN02C (batch COBOL)") {
        Component(val, "1500-VALIDATE-TRAN", "COBOL", "xref + account lookup, credit-limit and expiry checks, reasons 100-103 [app/cbl/CBTRN02C.cbl:371-422]")
        Component(tcat, "2700-UPDATE-TCATBAL", "COBOL", "create-or-rewrite per-category balance [app/cbl/CBTRN02C.cbl:467-542]")
        Component(acct, "2800-UPDATE-ACCOUNT-REC", "COBOL", "balance ADD plus cycle credit/debit split, REWRITE [app/cbl/CBTRN02C.cbl:545-560]")
        Component(master, "2900-WRITE-TRANSACTION-FILE", "COBOL", "append posted TRAN-RECORD to master [app/cbl/CBTRN02C.cbl:562-579]")
        Component(reject, "2500-WRITE-REJECT-REC", "COBOL", "430-byte reject line to DALYREJS(+1) [app/cbl/CBTRN02C.cbl:446-451]")
    }
    Container_Boundary(int, "CBACT04C (batch COBOL)") {
        Component(rate, "1200-GET-INTEREST-RATE", "COBOL", "DISCGRP lookup with DEFAULT fallback [app/cbl/CBACT04C.cbl:415-460]")
        Component(calc, "1300-COMPUTE-INTEREST", "COBOL", "(TRAN-CAT-BAL x DIS-INT-RATE)/1200 [app/cbl/CBACT04C.cbl:462-470]")
        Component(writetx, "1300-B-WRITE-TX", "COBOL", "settle per-category interest transaction to SYS-TRAN [app/cbl/CBACT04C.cbl:473-515]")
        Component(acctup, "1050-UPDATE-ACCOUNT", "COBOL", "ACCT-CURR-BAL += total, cycle fields zeroed, REWRITE [app/cbl/CBACT04C.cbl:350-370]")
    }
    Container_Boundary(signon, "COSGN00C (CICS COBOL)") {
        Component(verify, "PROCESS-ENTER-KEY", "CICS+BMS", "RECEIVE map, blank guards, UPPER-CASE credential [app/cbl/COSGN00C.cbl:110-140]")
        Component(auth, "READ-USER-SEC-FILE", "CICS+VSAM", "READ USRSEC by 8-char key, password equality, role dispatch [app/cbl/COSGN00C.cbl:211-256]")
    }
    Rel(val, tcat, "on pass: post", "sequential IF [app/cbl/CBTRN02C.cbl:210-212]")
    Rel(val, reject, "on fail: reason 100-103", "reason != 0 branch [app/cbl/CBTRN02C.cbl:214-215]")
    Rel(tcat, acct, "then", "2000-POST order [app/cbl/CBTRN02C.cbl:440-441]")
    Rel(acct, master, "then", "2000-POST order [app/cbl/CBTRN02C.cbl:441-442]")
    Rel(rate, calc, "only if rate not zero", "IF DIS-INT-RATE NOT = 0 [app/cbl/CBACT04C.cbl:214]")
    Rel(calc, writetx, "per category", "PERFORM 1300-B [app/cbl/CBACT04C.cbl:468]")
    Rel(writetx, acctup, "at account boundary and EOF", "1050 calls [app/cbl/CBACT04C.cbl:195-196, 219-220]")
    Rel(verify, auth, "on ENTER key", "PERFORM chain [app/cbl/COSGN00C.cbl:138-140, 211-256]")
```
