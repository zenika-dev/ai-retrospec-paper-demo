# transaction-posting — entities

Verbatim entity/record/dataset names introduced or used by this packet (name + one-line role + defining anchor). `retrospec/ledger/canonical.md` lists no entities yet; names already emitted by unit interest-calculation (`TRAN-CAT-BAL-RECORD`, `TRAN-CAT-KEY`, `ACCOUNT-RECORD`, `CARD-XREF-RECORD`, `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`, `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`) are reused verbatim below, never renamed. The orchestrator merges.

## Owned by this unit (defined in packet files)

- `DALYTRAN-RECORD` — daily transaction input record (RECLN 350), driver of the posting run. ● [app/cpy/CVTRA06Y.cpy:4-18]
- `TRAN-RECORD` — transaction master record (RECLN 350), key `TRAN-ID`, AIX on `TRAN-PROC-TS`. ● [app/cpy/CVTRA05Y.cpy:4-18]
- `REJECT-RECORD` — 430-byte reject: `REJECT-TRAN-DATA` (input record) + `VALIDATION-TRAILER`. ● [app/cbl/CBTRN02C.cbl:176-178]
- `WS-VALIDATION-TRAILER` — `WS-VALIDATION-FAIL-REASON 9(04)` + `WS-VALIDATION-FAIL-REASON-DESC X(76)`; reason codes 100, 101, 102, 103, 109. ● [app/cbl/CBTRN02C.cbl:180-182,385,397,410,417,556]
- `FD-REJS-RECORD` — FD record of the rejects file (`FD-REJECT-RECORD X(350)` + `FD-VALIDATION-TRAILER X(80)`). ● [app/cbl/CBTRN02C.cbl:82-84]
- `FD-TRAN-CAT-BAL-RECORD` / `FD-TRAN-CAT-KEY` — program-local FD mirror of the category-balance key (`FD-TRANCAT-ACCT-ID`, `FD-TRANCAT-TYPE-CD`, `FD-TRANCAT-CD`). ● [app/cbl/CBTRN02C.cbl:92-97]
- `CBTRN02C` — batch daily transaction validation and posting program. ● [app/cbl/CBTRN02C.cbl:23]
- `CBTRN01C` — batch lookup-only predecessor (no writes, no JCL trigger found). ● [app/cbl/CBTRN01C.cbl:23]
- `POSTTRAN` — job running CBTRN02C. ● [app/jcl/POSTTRAN.jcl:1,23]
- `COMBTRAN` — job sorting `TRANSACT.BKUP(0)` + `SYSTRAN(0)` on `TRAN-ID` and REPRO-loading the transaction master. ● [app/jcl/COMBTRAN.jcl:1,22,41]
- `TRANFILE` (job) — CICS close, IDCAMS delete/define/REPRO of the transaction master, AIX/PATH/BLDINDEX, CICS open. ● [app/jcl/TRANFILE.jcl:1,22-121]
- `TRANIDX` — job rebuilding only the transaction-master alternate index and path. ● [app/jcl/TRANIDX.jcl:1,22-55]
- `DALYREJS` (job) — IDCAMS define of the rejects GDG base. ● [app/jcl/DALYREJS.jcl:1,21-28]

## Datasets named in the packet

- `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` — transaction master base cluster, `KEYS(16 0)`, `RECORDSIZE(350 350)`, `SHAREOPTIONS(2 3)` (DD `TRANFILE` in POSTTRAN). ● [app/jcl/TRANFILE.jcl:49-58] [app/jcl/POSTTRAN.jcl:28-29]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS.DATA`, `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS.INDEX` — its components. ● [app/jcl/TRANFILE.jcl:59-61]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` — alternate index on `TRAN-PROC-TS`, `KEYS(26 304) NONUNIQUEKEY UPGRADE`. ● [app/jcl/TRANFILE.jcl:82-86] [app/jcl/TRANIDX.jcl:25-29]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.DATA`, `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.INDEX` — AIX components. ● [app/jcl/TRANFILE.jcl:90-91]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` — path over the AIX. ● [app/jcl/TRANFILE.jcl:99-101] [app/jcl/TRANIDX.jcl:42-44]
- `AWS.M2.CARDDEMO.DALYTRAN.PS` — daily transaction input (DD `DALYTRAN`). ● [app/jcl/POSTTRAN.jcl:30-31]
- `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` — flat file REPRO'd into the transaction master by TRANFILE. ● [app/jcl/TRANFILE.jcl:69-70]
- `AWS.M2.CARDDEMO.DALYREJS` — GDG base for rejects, `LIMIT(5) SCRATCH`; `(+1)` written by POSTTRAN, `LRECL=430`. ● [app/jcl/DALYREJS.jcl:24-28] [app/jcl/POSTTRAN.jcl:34-38]
- `AWS.M2.CARDDEMO.TRANSACT.BKUP` (GDG, `(0)` read) — backed-up transaction master, SORTIN of COMBTRAN. ● [app/jcl/COMBTRAN.jcl:23-24]
- `AWS.M2.CARDDEMO.SYSTRAN` (GDG, `(0)` read) — system-generated transactions, SORTIN of COMBTRAN. ● [app/jcl/COMBTRAN.jcl:25-26]
- `AWS.M2.CARDDEMO.TRANSACT.COMBINED` (GDG, `(+1)` written) — sorted merge, REPRO source. ● [app/jcl/COMBTRAN.jcl:33-37,43-44]
- `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` — card cross-reference (DD `XREFFILE`). ● [app/jcl/POSTTRAN.jcl:32-33]
- `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` — account master (DD `ACCTFILE`, opened I-O). ● [app/jcl/POSTTRAN.jcl:39-40]
- `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` — transaction category balances (DD `TCATBALF`, opened I-O). ● [app/jcl/POSTTRAN.jcl:41-42]
- `AWS.M2.CARDDEMO.LOADLIB` — STEPLIB. ● [app/jcl/POSTTRAN.jcl:24-25]
- `TRANSACT`, `CXACAIX` — CICS file names closed/opened around the master rebuild, region `CICSAWSA`. ● [app/jcl/TRANFILE.jcl:26-27,120-121]

## Referenced, owned by other units (fields read/written here)

- `ACCOUNT-RECORD` — account entity (RECLN 300); `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT` updated; `ACCT-CREDIT-LIMIT`, `ACCT-EXPIRAION-DATE` read. ● [app/cpy/CVACT01Y.cpy:4-17] [app/cbl/CBTRN02C.cbl:403-414,547-554]
- `CARD-XREF-RECORD` — card cross-reference (RECLN 50); `XREF-ACCT-ID` read. ● [app/cpy/CVACT03Y.cpy:4-8] [app/cbl/CBTRN02C.cbl:383,394]
- `TRAN-CAT-BAL-RECORD` / `TRAN-CAT-KEY` — transaction category balance (RECLN 50); created or `TRAN-CAT-BAL` incremented here. ● [app/cpy/CVTRA01Y.cpy:4-10] [app/cbl/CBTRN02C.cbl:504-510,527-528]
- `CVCUS01Y`, `CVACT02Y` (customer and card record copybooks) — copied by CBTRN01C, no field referenced. ● [app/cbl/CBTRN01C.cbl:104,114]
- `CEE3ABD` — LE abend service, `ABCODE = 999`. ● [app/cbl/CBTRN02C.cbl:707-711] [app/cbl/CBTRN01C.cbl:469-473]
- `CLOSEFIL`, `CBPAUP0J`, `WAITSTEP`, `OPENFIL` — CA7 chain around POSTTRAN (`CLOSEFIL → CBPAUP0J → POSTTRAN → WAITSTEP → OPENFIL`). ● [app/scheduler/CardDemo.ca7:18,42-43,70,97,124]
- `CCXREF`, `ACCTDAT`, `USRSEC` — further CICS file names closed by CLOSEFIL / opened by OPENFIL alongside `TRANSACT`, `CXACAIX` (targeted span, JCL outside the packet). ● [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/OPENFIL.jcl:26-30]
- `TRANBKP` — daily job producing `TRANSACT.BKUP(+1)` (targeted span only). ◐ [app/jcl/TRANBKP.jcl:1,27,33]
