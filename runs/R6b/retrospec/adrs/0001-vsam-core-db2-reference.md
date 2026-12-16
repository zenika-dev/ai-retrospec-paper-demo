# ADR-0001 — VSAM KSDS as the core data store; DB2 used only for TRAN TYPE / TRAN CAT reference data

- **Status**: retro-documented

## Context

CardDemo keeps the account, card, xref, transaction-master and category-balance
records as VSAM KSDS clusters built by IDCAMS (`KEYS(16 0)` /
`RECORDSIZE(350 350)` DEFINE at [app/jcl/TRANFILE.jcl:46-62], REPRO seed at
[app/jcl/TRANFILE.jcl:67-75]) and reads/writes them from batch COBOL via
indexed-file `READ`/`WRITE`/`REWRITE` [app/cbl/CBTRN02C.cbl:508, 528, 564].
The only DB2 presence in the corpus is the `transaction-type-reference`
domain, whose purpose is "Transaction type and category reference data, held
in DB2." [retrospec/ledger/units.json:206-208], with `TRNTYPE`/`TRNTYCAT` DDLs
and load jobs [retrospec/ledger/units.json:219-227]. Reference rows are
carried as flat seed files in both encodings: `app/data/ASCII/`
[retrospec/ledger/units.json:455-477] and `app/data/EBCDIC/AWS.M2.CARDDEMO.TRANTYPE.PS` /
`AWS.M2.CARDDEMO.TRANCATG.PS` [retrospec/ledger/units.json:523-529].

## Decision

Keep the hot path (posting, interest, balances) on VSAM indexed files and
allocate DB2 solely to the two slowly-changing reference tables TRAN TYPE and
TRAN CAT [retrospec/ledger/units.json:206-232]; the nightly interest and
posting jobs touch only VSAM DDs — `INTCALC` steps DD only `.VSAM.KSDS`
datasets [app/jcl/INTCALC.jcl:27-36], and `POSTTRAN` likewise
[app/jcl/POSTTRAN.jcl:28-42].

## Consequences (as observed)

**Positive**

- No DB2 dependency on the nightly interest/posting hot path: the interest
  run's five DDs are all VSAM KSDS [app/jcl/INTCALC.jcl:27-36], the posting
  run's six DDs are all VSAM/PS [app/jcl/POSTTRAN.jcl:28-42], so a DB2 outage
  does not gate the cycle (inferred from DD lists; ◐ no DB2 step present in
  either job — verified absence in [app/jcl/INTCALC.jcl:1-44],
  [app/jcl/POSTTRAN.jcl:1-45]).

**Negative**

- Reference data must be pre-staged in two encodings: the same
  TRANTYPE/TRANCATG rows ship as ASCII [retrospec/ledger/units.json:455-477]
  and as EBCDIC PS data sets [retrospec/ledger/units.json:523-529], doubling
  the seed artifacts that must stay in sync; the ASCII corpus shows the
  pattern (e.g. `app/data/ASCII/discgrp.txt` seeded verbatim into the KSDS at
  [app/jcl/DISCGRP.jcl:54-61]) ●.
- DB2 carries only two reference tables while the volume data stays on VSAM:
  the unit's entire surface is `TRNTYPE`/`TRNTYCAT` DDL, control and load
  scripts [retrospec/ledger/units.json:219-227], while the transaction
  records themselves (350-byte `TRAN-RECORD`) remain a VSAM KSDS keyed on
  `TRAN-ID` [app/cpy/CVTRA05Y.cpy:2, 5; app/jcl/TRANFILE.jcl:53] — two
  storage/SQL dialects must coexist for one application (the `CBTRN` posting
  hot path shows the VSAM side: [app/cbl/CBTRN02C.cbl:508, 528, 564]) ●.
