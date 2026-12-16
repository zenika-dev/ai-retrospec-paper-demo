# ADR-0002: A single shared VSAM master as the contract between the online and batch planes

- **Status:** retro-documented
- **Decided by:** observed in code (JCL and CICS file control coexist on-disk)
- **Date:** observed in code

## Context

Three families of actors touch the same money data: the CICS operator
programs (sign-on and the menus it dispatches), the batch posting pipeline
(`POSTTRAN`, `COMBTRAN`), and the batch interest run (`INTCALC`). There is no
message queue, no API, and no second copy of the data in scope; the only
artifact all three agree on is the set of `AWS.M2.CARDDEMO.*` VSAM clusters.

## Decision

- Make the VSAM clusters the single source of truth across planes:
  `ACCTDATA`, `CARDXREF`, `TCATBALF`, `TRANSACT`, `USRSEC`, `DISCGRP`
  [app/jcl/POSTTRAN.jcl:28-42][app/jcl/INTCALC.jcl:27-36][app/jcl/DUSRSECJ.jcl:64-73]. ●
- Keep the CICS region's view of the master in lock-step with the batch
  rebuild by issuing `CEMT SET FIL(TRANSACT|CXACAIX) CLO` before the IDCAMS
  `DELETE`/`DEFINE`/`REPRO` and reopening the files afterwards
  [app/jcl/TRANFILE.jcl:22-28, 116-122]. ●
- Pass all online program-to-program state (identity and the downstream
  customer/account/card context) through one fixed-layout commarea
  `CARDDEMO-COMMAREA`
  [app/cpy/COCOM01Y.cpy:19-44][app/cbl/COSGN00C.cbl:224-228]. ●

## Consequences (as observed)

Positive:

- One storage stack to operate; the batch side needs no CICS connection and
  the online side needs no file-copy semantics — each plane speaks only its
  own IO idiom [app/cbl/CBTRN02C.cbl:194-234][app/cbl/COSGN00C.cbl:211-219]. ●
- The `CEMT` close/open bracket is a visible, recoverable coordination point:
  a failed rebuild is an abending JCL step, not a silent divergence
  [app/jcl/TRANFILE.jcl:32-41]. ●

Negative:

- **Synchronization is a manual bracket, not a lock or protocol.** Any batch
  writer running while the CICS region holds the file open (i.e. the bracket
  is bypassed) has no failure mode visible in the code — the risk is purely
  operational [app/jcl/TRANFILE.jcl:26-27] ◐.
- The commarea is a positional ABI: the session writes only the identity
  fields and relies on downstream programs to fill the `CDEMO-CUSTOMER-INFO`
  and `CDEMO-ACCOUNT-INFO` blocks; nothing in scope validates that this
  happened (TD-3, TD-9)
  [app/cpy/COCOM01Y.cpy:33-44][app/cbl/COSGN00C.cbl:224-228]. ●
- Re-keying or resharding the master is an IDCAMS `DELETE ... ERASE` — the
  rebuild jobs carry the `ERASE` clause, so a wrong run is a data loss
  [app/jcl/TRANFILE.jcl:49-62][app/jcl/DISCGRP.jcl:36-49]. ●
- The same record contracts are re-asserted in three different JCL files
  (`KEYS(16 0)` appears in `TRANFILE` and `DISCGRP` independently)
  [app/jcl/TRANFILE.jcl:53][app/jcl/DISCGRP.jcl:40] — drift between them is
  only caught by a failed READ [app/cbl/CBACT04C.cbl:415-460] ●.

## Related

- Debt: TD-3, TD-4, TD-9, TD-19 (architecture.md)
- Anomaly class: D2 (non-atomic partial update) is a direct descendant of "no
  transaction boundary across planes"
- ADR-0001 (feeds the commarea), ADR-0004 (posting writes into the same
  masters)
