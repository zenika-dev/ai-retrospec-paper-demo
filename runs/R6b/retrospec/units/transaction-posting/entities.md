# transaction-posting — entities

Verbatim entity/record names introduced/owned by this unit's 9 files
(name + role + defining anchor). Names already in the canonical ledger are
reused verbatim.

- `DALYTRAN-RECORD` — daily transaction input record (RECLN 350), source
  material for both COBOL programs — [app/cpy/CVTRA06Y.cpy:4]
- `TRAN-RECORD` — posted transaction / transaction master record (RECLN
  350), written by CBTRN02C — [app/cpy/CVTRA05Y.cpy:4]
- `REJECT-RECORD` (FD `FD-REJS-RECORD`) — daily reject record (350 + 80 =
  430 bytes) with validation trailer — [app/cbl/CBTRN02C.cbl:81-84],
  [app/cbl/CBTRN02C.cbl:176-178]
- `WS-VALIDATION-TRAILER` — reject trailer: 4-digit fail-reason + 76-byte
  description — [app/cbl/CBTRN02C.cbl:180-182]
- `TRAN-CAT-BAL-RECORD` (FD `FD-TRAN-CAT-BAL-RECORD`) — per-account,
  per-type, per-category running balance record; key
  (ACCT-ID, TYPE-CD, CAT-CD) — [app/cbl/CBTRN02C.cbl:91-97]
  *(name already canonical: `app/cpy/CVTRA01Y.cpy:4` — layout as declared
  here matches the key fields the interest-calculation unit consumes; the
  balance half of the record is `X(33)` opaque in this unit [app/cbl/CBTRN02C.cbl:97]
  and holds the computed `TRAN-CAT-BAL`)*
- `FD-TRAN-RECORD` — CBTRN01C's FD-level view of the daily-trans record
  (`FD-TRAN-ID` + `FD-CUST-DATA PIC X(334)`) — [app/cbl/CBTRN01C.cbl:67-69]
- `FD-TRANFILE-REC` — FD-level view of the transaction master
  (`FD-TRANS-ID` + `FD-ACCT-DATA PIC X(334)`) — [app/cbl/CBTRN02C.cbl:72-74]
- `FD-XREFFILE-REC` — card cross-reference record as declared here
  (`FD-XREF-CARD-NUM` + `FD-XREF-DATA PIC X(34)`) — [app/cbl/CBTRN02C.cbl:77-79]
  *(name canonical as `FD-XREFFILE-REC` / `CARD-XREF-RECORD`; no conflict)*
- `FD-ACCTFILE-REC` — account master record as declared here
  (`FD-ACCT-ID PIC 9(11)` + `FD-ACCT-DATA PIC X(289)`) —
  [app/cbl/CBTRN02C.cbl:87-89] (name canonical as
  `FD-ACCTFILE-REC` / `ACCOUNT-RECORD`; no conflict)
- `FD-CUSTFILE-REC` — customer record (`FD-CUST-ID PIC 9(09)` +
  `FD-CUST-DATA PIC X(491)`), declared and opened but never read
  — [app/cbl/CBTRN01C.cbl:72-74]
- `FD-CARDFILE-REC` — card record (`FD-CARD-NUM PIC X(16)` +
  `FD-CARD-DATA PIC X(134)`), declared and opened but never read
  — [app/cbl/CBTRN01C.cbl:82-84]
- `DALYTRAN-FILE` (`AWS.M2.CARDDEMO.DALYTRAN.PS` + `.PS.INIT` seed) —
  daily-transaction sequential file — [app/jcl/POSTTRAN.jcl:31]
- `TRANSACT-FILE` (`AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` + `.DATA` /
  `.INDEX`) — transaction master, primary key `TRAN-ID` (16 bytes)
  — [app/jcl/TRANFILE.jcl:49-62] *(name already canonical as
  `FD-TRANFILE-REC` / `TRAN-RECORD`; no conflict)*
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` (+ `.DATA`, `.INDEX`, `.PATH`) —
  non-unique alternate index on `TRAN-PROC-TS` (26 bytes, rel. offset 304)
  — [app/jcl/TRANFILE.jcl:82-92], [app/jcl/TRANIDX.jcl:25-45]
- `AWS.M2.CARDDEMO.DALYREJS` — rejects GDG, LIMIT(5) SCRATCH, LRECL 430
  — [app/jcl/DALYREJS.jcl:24-28]
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` — card XREF (read-only here)
  — [app/jcl/POSTTRAN.jcl:33] *(name already canonical; no conflict)*
- `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` — account master (read-rewrite
  here) — [app/jcl/POSTTRAN.jcl:40] *(name already canonical; no conflict)*
- `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` — transaction-category balance
  master (read-rewrite here) — [app/jcl/POSTTRAN.jcl:42]
  *(name already canonical as `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`; no
  conflict)*
- `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` — transaction-master backup GDG
  consumed by COMBTRAN — [app/jcl/COMBTRAN.jcl:24]
- `AWS.M2.CARDDEMO.SYSTRAN(0)` — system-generated transaction source
  consumed by COMBTRAN — [app/jcl/COMBTRAN.jcl:26]
  *(name already canonical per interest-calculation ledger; no conflict)*
- `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` — COMBTRAN sorted output,
  REPRO'd into the master — [app/jcl/COMBTRAN.jcl:37]
- CICS file `TRANSACT` — online file name closed/reopened by CEMT around
  master maintenance — [app/jcl/TRANFILE.jcl:26], [app/jcl/TRANFILE.jcl:120]
- CICS file `CXACAIX` — online file name closed/reopened by CEMT around
  master maintenance (verbatim, incl. trailing space inside parens in the
  CEMT string) — [app/jcl/TRANFILE.jcl:27], [app/jcl/TRANFILE.jcl:121]

### Name conflicts
None — all names either new or reused verbatim from the ledger.
