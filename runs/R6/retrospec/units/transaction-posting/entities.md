# transaction-posting — entities

Verbatim entity/record/table names introduced by this unit's files
(name + role + defining anchor).

## COBOL records (level-01)

- `DALYTRAN-RECORD` — daily transaction feed record (input), RECLN 350.
  [app/cpy/CVTRA06Y.cpy:4]
- `TRAN-RECORD` — posted transaction master record, RECLN 350; written by
  CBTRN02C into the transaction master. [app/cpy/CVTRA05Y.cpy:4]
- `FD-TRAN-RECORD` — program-local FD wrapper for the daily feed
  (`FD-TRAN-ID` + `FD-CUST-DATA`). [app/cbl/CBTRN01C.cbl:67]
- `FD-CUSTFILE-REC` — program-local FD wrapper for the customer file
  (`FD-CUST-ID` + `FD-CUST-DATA`). [app/cbl/CBTRN01C.cbl:72]
- `FD-XREFFILE-REC` — program-local FD wrapper for the card cross-reference
  (`FD-XREF-CARD-NUM` + `FD-XREF-DATA`). [app/cbl/CBTRN01C.cbl:77]
- `FD-CARDFILE-REC` — program-local FD wrapper for the card master
  (`FD-CARD-NUM` + `FD-CARD-DATA`). [app/cbl/CBTRN01C.cbl:82]
- `FD-ACCTFILE-REC` — program-local FD wrapper for the account master
  (`FD-ACCT-ID` + `FD-ACCT-DATA`). [app/cbl/CBTRN01C.cbl:87]
- `FD-TRANFILE-REC` — program-local FD wrapper for the transaction master
  (`FD-TRANS-ID` + `FD-ACCT-DATA`). [app/cbl/CBTRN01C.cbl:92]
- `FD-REJS-RECORD` — program-local FD wrapper for the rejects record
  (`FD-REJECT-RECORD` X(350) + `FD-VALIDATION-TRAILER` X(80)).
  [app/cbl/CBTRN02C.cbl:82]
- `REJECT-RECORD` — work area holding one reject line
  (`REJECT-TRAN-DATA` + `VALIDATION-TRAILER`). [app/cbl/CBTRN02C.cbl:176]
- `WS-VALIDATION-TRAILER` — reject reason payload
  (`WS-VALIDATION-FAIL-REASON` 9(04) + `WS-VALIDATION-FAIL-REASON-DESC` X(76)).
  [app/cbl/CBTRN02C.cbl:180]
- `COBOL-TS` / `DB2-FORMAT-TS` — CURRENT-DATE staging and the 26-character
  `YYYY-MM-DD-UU.MM.SS.HH0000` timestamp format. [app/cbl/CBTRN02C.cbl:150, 159]
- `ACCOUNT-RECORD` — account master record (defined in non-packet copybook
  `CVACT01Y`, `COPY CVACT01Y` [app/cbl/CBTRN01C.cbl:119]); fields
  `ACCT-ID`, `ACCT-CURR-BAL`, `ACCT-CREDIT-LIMIT`,
  `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`, `ACCT-EXPIRAION-DATE` are
  read/computed/rewritten by CBTRN02C [app/cbl/CBTRN02C.cbl:403-420,
  547-559]; full layout in [app/cpy/CVACT01Y.cpy:4-17].
- `CARD-XREF-RECORD` — card cross-reference record (defined in non-packet
  copybook `CVACT03Y`, `COPY CVACT03Y` [app/cbl/CBTRN01C.cbl:109]); fields
  `XREF-CARD-NUM`, `XREF-ACCT-ID` used by both programs
  [app/cbl/CBTRN01C.cbl:228-239][app/cbl/CBTRN02C.cbl:382-394]; full layout
  in [app/cpy/CVACT03Y.cpy:4-8].
- `TRAN-CAT-BAL-RECORD` — per-category balance record (defined in non-packet
  copybook `CVTRA01Y`, `COPY CVTRA01Y` [app/cbl/CBTRN02C.cbl:126]); key
  `TRAN-CAT-KEY` (`TRANCAT-ACCT-ID`,`TRANCAT-TYPE-CD`,`TRANCAT-CD`) +
  `TRAN-CAT-BAL` upserted by CBTRN02C [app/cbl/CBTRN02C.cbl:469-528]; full
  layout in [app/cpy/CVTRA01Y.cpy:4-10].

## VSAM / files (SELECT + JCL)

- `DALYTRAN-FILE` (ASSIGN `DALYTRAN`, DSN `AWS.M2.CARDDEMO.DALYTRAN.PS`) —
  the sequential daily transaction feed, input to both POSTTRAN programs.
  [app/cbl/CBTRN02C.cbl:29][app/jcl/POSTTRAN.jcl:31]
- `TRANSACT-FILE` (ASSIGN `TRANFILE`, DSN `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`) —
  the transaction master; opened OUTPUT by CBTRN02C, written
  [app/cbl/CBTRN02C.cbl:34, 256][app/jcl/POSTTRAN.jcl:29]; opened INPUT by
  CBTRN01C and never written [app/cbl/CBTRN01C.cbl:58, 345].
- `XREF-FILE` (ASSIGN `XREFFILE`, DSN `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`) —
  card↔account↔customer cross-reference, read by both programs
  [app/cbl/CBTRN01C.cbl:40][app/cbl/CBTRN02C.cbl:40][app/jcl/POSTTRAN.jcl:33].
- `CUSTOMER-FILE` (ASSIGN `CUSTFILE`) — customer master, opened INPUT by
  CBTRN01C and never read by the main loop
  [app/cbl/CBTRN01C.cbl:34, 273]. DSN ○ (no JCL DD in this unit binds it).
- `CARD-FILE` (ASSIGN `CARDFILE`) — card master, opened INPUT by CBTRN01C
  and never read by the main loop [app/cbl/CBTRN01C.cbl:46, 309]. DSN ○
  (no JCL DD in this unit binds it).
- `DALYREJS-FILE` (ASSIGN `DALYREJS`,
  DSN `AWS.M2.CARDDEMO.DALYREJS(+1)`, `LRECL=430`) — the produced rejects
  output file [app/cbl/CBTRN02C.cbl:46, 293][app/jcl/POSTTRAN.jcl:34-38];
  GDG defined `LIMIT(5) SCRATCH` [app/jcl/DALYREJS.jcl:24-28].
- `ACCOUNT-FILE` (ASSIGN `ACCTFILE`, DSN `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`) —
  the account master; opened I-O by CBTRN02C and REWRITTEN with the posted
  balances [app/cbl/CBTRN02C.cbl:51, 311, 554][app/jcl/POSTTRAN.jcl:40];
  opened INPUT (read-only) by CBTRN01C [app/cbl/CBTRN01C.cbl:52, 327].
- `TCATBAL-FILE` (ASSIGN `TCATBALF`, DSN `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`) —
  the per-category balance ledger; opened I-O by CBTRN02C, record created or
  REWRITTEN [app/cbl/CBTRN02C.cbl:57, 329, 474-528][app/jcl/POSTTRAN.jcl:42].
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` — the transaction-master base cluster,
  `KEYS(16 0)` `RECORDSIZE(350 350)` — defined/redefined by TRANFILE
  [app/jcl/TRANFILE.jcl:49-62].
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` — alternate index on the master keyed
  `KEYS(26 304)` (= `TRAN-PROC-TS`), `NONUNIQUEKEY` — built by TRANFILE and
  TRANIDX [app/jcl/TRANFILE.jcl:82-92][app/jcl/TRANIDX.jcl:25-34].
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` — the AIX path entry
  [app/jcl/TRANFILE.jcl:99-101][app/jcl/TRANIDX.jcl:42-44].
- `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` — the sorted-combined GDG output
  of COMBTRAN (backup feed + system-generated feed merged on `TRAN-ID`)
  [app/jcl/COMBTRAN.jcl:37].
- `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` — backup transaction feed, first SORTIN
  of COMBTRAN [app/jcl/COMBTRAN.jcl:24].
- `AWS.M2.CARDDEMO.SYSTRAN(0)` — system-generated transaction feed, second
  SORTIN of COMBTRAN [app/jcl/COMBTRAN.jcl:26].
- `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` — seed flat file REPRO'd into the new
  master by TRANFILE [app/jcl/TRANFILE.jcl:69-70].

## Routines called

- `CEE3ABD` — abend routine, called with `ABCODE`=999, `TIMING`=0 on file
  failures by both programs [app/cbl/CBTRN01C.cbl:473][app/cbl/CBTRN02C.cbl:711].
- `FUNCTION CURRENT-DATE` — intrinsic used to build the DB2-format
  `TRAN-PROC-TS` [app/cbl/CBTRN02C.cbl:693].
