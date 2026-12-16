# transaction-posting — open questions

Every `○` GAP here is one a human must resolve.

- [Q] Is debit-cycle balance stored as a signed negative in `ACCT-CURR-CYC-DEBIT` (2800 adds a negative `DALYTRAN-AMT` to it), and does the credit-limit formula `CYC-CREDIT - CYC-DEBIT + AMT` still intend subtraction of debits' magnitude? As written the two are inconsistent (subtraction of a negative adds). Intent must be confirmed before any remediation.  (context: [app/cbl/CBTRN02C.cbl:403-405, 547-552])

- [Q] CBTRN01C's job card, DD bindings and production role are not in this unit's JCL: which job runs it, and is it a pre-POSTTRAN validation sweep or an obsolete duplicate of CBTRN02C?  (context: [app/cbl/CBTRN01C.cbl:4-5] vs [app/jcl/POSTTRAN.jcl:23])

- [Q] In CBTRN01C, `CUSTOMER-FILE`, `CARD-FILE` and `TRANSACT-FILE` are opened but never read; confirm they are dead opens (safe to drop) before any cleanup.  (context: [app/cbl/CBTRN01C.cbl:34-62, 164-186])

- [Q] CBTRN02C opens `TRANSACT-FILE` with `OPEN OUTPUT`, which destroys the VSAM cluster contents at job start; is that intended (master rebuilt from scratch each run, relying on TRANFILE/COMBTRAN afterwards) or should it be `EXTEND`/`INPUT OUTPUT`?  (context: [app/cbl/CBTRN02C.cbl:256][app/jcl/POSTTRAN.jcl:28-29])

- [Q] `ACCT-EXPIRAION-DATE PIC X(10)` is compared to `DALYTRAN-ORIG-TS(1:10)` — which exact date format (YYYYMMDDHHMM? YYYY-MM-DD?) each side carries is not derivable from this unit; a format mismatch would make the check silent.  (context: [app/cbl/CBTRN02C.cbl:414][app/cpy/CVACT01Y.cpy:11][app/cpy/CVTRA06Y.cpy:16])

- [Q] The AIX key `KEYS(26 304)` is declared for a 350-byte record but 304+26 = 330, leaving 20 bytes unused — confirm `TRAN-PROC-TS` (offset 304, length 26) is the intended key field and the trailing `FILLER PIC X(20)` is never indexed.  (context: [app/jcl/TRANFILE.jcl:84][app/cpy/CVTRA05Y.cpy:17-18])
