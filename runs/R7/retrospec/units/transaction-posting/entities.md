# Entities — transaction-posting

Verbatim entity/record/table names introduced or owned by this unit's
files:

- `DALYTRAN-RECORD` — daily transaction feed record (input, RECLN 350).
  [app/cpy/CVTRA06Y.cpy:4]
- `TRAN-RECORD` — posted transaction master record (RECLN 350, written
  by CBTRN02C). [app/cpy/CVTRA05Y.cpy:4]
- `TRAN-CAT-BAL-RECORD` — per-category balance ledger record (RECLN 50,
  upserted by CBTRN02C). [app/cpy/CVTRA01Y.cpy:4]
- `FD-TRAN-RECORD` — program-local FD wrapper for the daily feed
  (`FD-TRAN-ID` + `FD-CUST-DATA`). [app/cbl/CBTRN01C.cbl:67][app/cbl/CBTRN02C.cbl:67]
- `FD-CUSTFILE-REC` — program-local FD wrapper for the customer file
  (`FD-CUST-ID` + `FD-CUST-DATA`). [app/cbl/CBTRN01C.cbl:72]
- `FD-XREFFILE-REC` — program-local FD wrapper for the card
  cross-reference (`FD-XREF-CARD-NUM` + `FD-XREF-DATA`).
  [app/cbl/CBTRN01C.cbl:77][app/cbl/CBTRN02C.cbl:77]
- `FD-CARDFILE-REC` — program-local FD wrapper for the card master
  (`FD-CARD-NUM` + `FD-CARD-DATA`). [app/cbl/CBTRN01C.cbl:82]
- `FD-ACCTFILE-REC` — program-local FD wrapper for the account master
  (`FD-ACCT-ID` + `FD-ACCT-DATA`).
  [app/cbl/CBTRN01C.cbl:87][app/cbl/CBTRN02C.cbl:87]
- `FD-TRANFILE-REC` — program-local FD wrapper for the transaction
  master (`FD-TRANS-ID` + `FD-ACCT-DATA`).
  [app/cbl/CBTRN01C.cbl:92][app/cbl/CBTRN02C.cbl:72]
- `FD-TRAN-CAT-BAL-RECORD` — program-local FD wrapper for the
  per-category balance ledger (composite key `FD-TRAN-CAT-KEY` +
  `FD-FD-TRAN-CAT-DATA`). [app/cbl/CBTRN02C.cbl:92]
- `FD-REJS-RECORD` — program-local FD wrapper for the rejects output
  (`FD-REJECT-RECORD` X(350) + `FD-VALIDATION-TRAILER` X(80)).
  [app/cbl/CBTRN02C.cbl:82]
- `REJECT-RECORD` — work area for a single reject line
  (`REJECT-TRAN-DATA` + `VALIDATION-TRAILER`). [app/cbl/CBTRN02C.cbl:176]
- `WS-VALIDATION-TRAILER` — reject reason payload
  (`WS-VALIDATION-FAIL-REASON` 9(04) +
  `WS-VALIDATION-FAIL-REASON-DESC` X(76)). [app/cbl/CBTRN02C.cbl:180]
- `COBOL-TS` — CURRENT-DATE staging area (21 chars). [app/cbl/CBTRN02C.cbl:150]
- `DB2-FORMAT-TS` — DB2-format timestamp (26 chars:
  `YYYY-MM-DD-HH.MM.SS.mmmm0000`). [app/cbl/CBTRN02C.cbl:159]
- `WS-COUNTERS` — transaction/reject counters + temp balance. [app/cbl/CBTRN02C.cbl:184]
- `WS-FLAGS` — TCATBAL create/update flag. [app/cbl/CBTRN02C.cbl:189]
- `WS-MISC-VARIABLES` — CBTRN01C read-status flags. [app/cbl/CBTRN01C.cbl:149]

## VSAM files / datasets owned or written by this unit

- `DALYTRAN-FILE` (ASSIGN `DALYTRAN`, DSN `AWS.M2.CARDDEMO.DALYTRAN.PS`)
  — sequential daily transaction feed, input to both programs.
  [app/cbl/CBTRN02C.cbl:29][app/jcl/POSTTRAN.jcl:31]
- `TRANSACT-FILE` (ASSIGN `TRANFILE`, DSN
  `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`) — transaction master KSDS;
  opened OUTPUT by CBTRN02C and written; opened INPUT by CBTRN01C.
  [app/cbl/CBTRN02C.cbl:34, 256][app/jcl/POSTTRAN.jcl:29][app/cbl/CBTRN01C.cbl:58, 345]
- `XREF-FILE` (ASSIGN `XREFFILE`, DSN
  `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`) — card cross-reference, read by
  both programs. [app/cbl/CBTRN01C.cbl:40][app/cbl/CBTRN02C.cbl:40][app/jcl/POSTTRAN.jcl:33]
- `CUSTOMER-FILE` (ASSIGN `CUSTFILE`) — customer master, opened INPUT by
  CBTRN01C only, never read by main loop. [app/cbl/CBTRN01C.cbl:34, 273]
- `CARD-FILE` (ASSIGN `CARDFILE`) — card master, opened INPUT by
  CBTRN01C only, never read by main loop. [app/cbl/CBTRN01C.cbl:46, 309]
- `DALYREJS-FILE` (ASSIGN `DALYREJS`, DSN
  `AWS.M2.CARDDEMO.DALYREJS(+1)`, LRECL=430) — rejects output.
  [app/cbl/CBTRN02C.cbl:46, 293][app/jcl/POSTTRAN.jcl:34-38]
- `ACCOUNT-FILE` (ASSIGN `ACCTFILE`, DSN
  `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`) — account master; opened I-O by
  CBTRN02C and REWRITTEN; opened INPUT by CBTRN01C.
  [app/cbl/CBTRN02C.cbl:51, 311, 554][app/jcl/POSTTRAN.jcl:40][app/cbl/CBTRN01C.cbl:52, 327]
- `TCATBAL-FILE` (ASSIGN `TCATBALF`, DSN
  `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`) — per-category balance ledger;
  opened I-O by CBTRN02C, record created or REWRITTEN.
  [app/cbl/CBTRN02C.cbl:57, 329, 510, 528][app/jcl/POSTTRAN.jcl:42]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` — base cluster, `KEYS(16 0)`,
  `RECORDSIZE(350 350)`. [app/jcl/TRANFILE.jcl:49-62]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` — alternate index on
  `TRAN-PROC-TS` (`KEYS(26 304)`, `NONUNIQUEKEY`).
  [app/jcl/TRANFILE.jcl:82-92][app/jcl/TRANIDX.jcl:25-34]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` — AIX path entry.
  [app/jcl/TRANFILE.jcl:99-101][app/jcl/TRANIDX.jcl:42-44]
- `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` — sorted-combined GDG output of
  COMBTRAN. [app/jcl/COMBTRAN.jcl:37]
- `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` — backup transaction feed, first
  SORTIN of COMBTRAN. [app/jcl/COMBTRAN.jcl:24]
- `AWS.M2.CARDDEMO.SYSTRAN(0)` — system-generated transaction feed,
  second SORTIN of COMBTRAN. [app/jcl/COMBTRAN.jcl:26]
- `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` — seed flat file REPRO'd into the
  new master by TRANFILE. [app/jcl/TRANFILE.jcl:69-70]
- `AWS.M2.CARDDEMO.DALYREJS` — GDG base for rejects, `LIMIT(5) SCRATCH`.
  [app/jcl/DALYREJS.jcl:24-28]

## Routines / external calls

- `CEE3ABD` — abend routine, called with `ABCODE=999`, `TIMING=0` on
  file failures by both programs. [app/cbl/CBTRN01C.cbl:473][app/cbl/CBTRN02C.cbl:711]
- `FUNCTION CURRENT-DATE` — intrinsic used to build `TRAN-PROC-TS`.
  [app/cbl/CBTRN02C.cbl:693]
