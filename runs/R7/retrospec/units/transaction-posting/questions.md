# Questions — transaction-posting

- [Q] What JCL invokes CBTRN01C? No JCL in this unit's file set binds
  CBTRN01C's DD cards (CUSTOMER-FILE, CARD-FILE, etc.) or executes
  PGM=CBTRN01C. The program exists but has no identified execution
  trigger. (context: app/cbl/CBTRN01C.cbl:155, app/jcl/POSTTRAN.jcl:23)
- [Q] What DSN does `CUSTOMER-FILE` (ASSIGN `CUSTFILE`) bind to? No JCL
  DD card in this unit's file set assigns `CUSTFILE`. (context:
  app/cbl/CBTRN01C.cbl:34)
- [Q] What DSN does `CARD-FILE` (ASSIGN `CARDFILE`) bind to? No JCL DD
  card in this unit's file set assigns `CARDFILE`. (context:
  app/cbl/CBTRN01C.cbl:46)
- [Q] Is the `DALYTRAN-PROC-TS` field in the daily feed (CVTRA06Y)
  expected to be populated by the feed, or is it always overwritten by
  the program? CBTRN02C never moves it to `TRAN-PROC-TS` — it computes a
  fresh timestamp instead. (context: app/cpy/CVTRA06Y.cpy:17,
  app/cbl/CBTRN02C.cbl:437-438)
- [Q] When REWRITE of the account record fails (reason 109), the
  TCATBAL update has already been committed. Is this partial-post
  scenario handled by a downstream rollback or reconciliation step?
  (context: app/cbl/CBTRN02C.cbl:440, 554-559)
- [Q] Does COMBTRAN's REPRO into the transaction master KSDS replace
  existing records or add duplicates? The job has no DELETE of the
  existing master before REPRO. (context: app/jcl/COMBTRAN.jcl:41-49)
