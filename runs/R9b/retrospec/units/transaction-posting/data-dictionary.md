# transaction-posting — data dictionary

Every record/structure the packet's files own or write, verbatim, with native notation.
Structures whose declarations live outside this unit's packet (`CVCUS01Y` customer record,
`CVACT03Y` card-xref record, `CVACT02Y` card record, `CVACT01Y` account record, `CVTRA01Y`
transaction-category balance record) are documented at usage level only, with their ○ gaps marked.

---

## 1. `DALYTRAN-RECORD` — daily transaction input record (owned: app/cpy/CVTRA06Y.cpy)

- Role: "Data-structure for DALYTRANsaction record (RECLN = 350)" ● [app/cpy/CVTRA06Y.cpy:2]; COPY'd in `CBTRN01C` ● [app/cbl/CBTRN01C.cbl:99] and `CBTRN02C` ● [app/cbl/CBTRN02C.cbl:102]; READ target of `READ DALYTRAN-FILE INTO DALYTRAN-RECORD` ● [app/cbl/CBTRN01C.cbl:203] [app/cbl/CBTRN02C.cbl:346].
- Layout (verbatim ● [app/cpy/CVTRA06Y.cpy:4-18]; total 350 bytes ◐ arithmetic):
  - `DALYTRAN-ID PIC X(16)`
  - `DALYTRAN-TYPE-CD PIC X(02)`
  - `DALYTRAN-CAT-CD PIC 9(04)`
  - `DALYTRAN-SOURCE PIC X(10)`
  - `DALYTRAN-DESC PIC X(100)`
  - `DALYTRAN-AMT PIC S9(09)V99` — signed amount, 2 decimals; positive = purchase/credit-side, negative = refund/debit-side ◐ [app/cpy/CVTRA06Y.cpy:10] [app/cbl/CBTRN02C.cbl:548-552]
  - `DALYTRAN-MERCHANT-ID PIC 9(09)`
  - `DALYTRAN-MERCHANT-NAME PIC X(50)`
  - `DALYTRAN-MERCHANT-CITY PIC X(50)`
  - `DALYTRAN-MERCHANT-ZIP PIC X(10)`
  - `DALYTRAN-CARD-NUM PIC X(16)`
  - `DALYTRAN-ORIG-TS PIC X(26)` — compared on its first 10 bytes against the account expiration date ● [app/cbl/CBTRN02C.cbl:414]
  - `DALYTRAN-PROC-TS PIC X(26)` — declared but never referenced by either program ● (whole programs read; only `DALYTRAN-ORIG-TS` is moved) [app/cbl/CBTRN02C.cbl:436]
  - `FILLER PIC X(20)`
- Delivered as DD `DALYTRAN` → `AWS.M2.CARDDEMO.DALYTRAN.PS`, DISP=SHR ● [app/jcl/POSTTRAN.jcl:30-31]; the program's FD is `FD-TRAN-RECORD` (`FD-TRAN-ID PIC X(16)` + `FD-CUST-DATA PIC X(334)`) ● [app/cbl/CBTRN02C.cbl:66-69]. The file's DCB/LRECL is not stated in this packet's JCL ○ (dataset definition outside packet). Producer of the dataset outside packet ○.

## 2. `TRAN-RECORD` — transaction master record (owned: app/cpy/CVTRA05Y.cpy)

- Role: "Data-structure for TRANsaction record (RECLN = 350)" ● [app/cpy/CVTRA05Y.cpy:2]; COPY'd in `CBTRN01C` ● [app/cbl/CBTRN01C.cbl:124] and `CBTRN02C` ● [app/cbl/CBTRN02C.cbl:107]; WRITE source `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` ● [app/cbl/CBTRN02C.cbl:564].
- Layout (verbatim ● [app/cpy/CVTRA05Y.cpy:4-18]; total 350 bytes ◐ arithmetic):
  - `TRAN-ID PIC X(16)` — becomes the master KSDS prime key (`FD-TRANS-ID` RECORD KEY ● [app/cbl/CBTRN02C.cbl:37]; cluster `KEYS(16 0)` ● [app/jcl/TRANFILE.jcl:53])
  - `TRAN-TYPE-CD PIC X(02)`
  - `TRAN-CAT-CD PIC 9(04)`
  - `TRAN-SOURCE PIC X(10)`
  - `TRAN-DESC PIC X(100)`
  - `TRAN-AMT PIC S9(09)V99`
  - `TRAN-MERCHANT-ID PIC 9(09)`
  - `TRAN-MERCHANT-NAME PIC X(50)`
  - `TRAN-MERCHANT-CITY PIC X(50)`
  - `TRAN-MERCHANT-ZIP PIC X(10)`
  - `TRAN-CARD-NUM PIC X(16)`
  - `TRAN-ORIG-TS PIC X(26)` — copied from input ● [app/cbl/CBTRN02C.cbl:436]
  - `TRAN-PROC-TS PIC X(26)` — run-time 'YYYY-MM-DD-HH.MM.SS.mm0000' ● [app/cbl/CBTRN02C.cbl:437-438] [app/cbl/CBTRN02C.cbl:692-705]; alternate-index key position (bytes 305-330, `KEYS(26 304)`) ● [app/jcl/TRANFILE.jcl:84]
  - `FILLER PIC X(20)`
- Field-by-field identical to `DALYTRAN-RECORD` except 01-level name and prefixes ● [app/cpy/CVTRA05Y.cpy:4-18] [app/cpy/CVTRA06Y.cpy:4-18].

## 3. Transaction master file `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (defined by this unit's TRANFILE.jcl)

- Cluster: `CYLINDERS(1 5)`, `VOLUMES(AWSHJ1)`, `KEYS(16 0)`, `RECORDSIZE(350 350)`, `SHAREOPTIONS(2 3)`, `ERASE`, `INDEXED`, with `…KSDS.DATA` and `…KSDS.INDEX` components ● [app/jcl/TRANFILE.jcl:49-62].
- Prime key: bytes 0-15 = `TRAN-ID` ◐ arithmetic ● [app/cpy/CVTRA05Y.cpy:5] [app/jcl/TRANFILE.jcl:53].
- Alternate index `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX`: `RELATE` base cluster, `KEYS(26 304) NONUNIQUEKEY UPGRADE RECORDSIZE(350,350)`, DATA/INDEX components ● [app/jcl/TRANFILE.jcl:82-91] [app/jcl/TRANIDX.jcl:25-34]; key = processed timestamp ("CREATE ALTERNATE INDEX ON PROCESSED TIMESTAMP" ● [app/jcl/TRANFILE.jcl:77] [app/jcl/TRANIDX.jcl:20]).
- Path `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` → PATHENTRY the AIX ● [app/jcl/TRANFILE.jcl:99-101] [app/jcl/TRANIDX.jcl:42-44].
- Provisioning: delete (non-fatal, `IF MAXCC LE 08 THEN SET MAXCC = 0`) → define → REPRO seed `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` → AIX/path/BLDINDEX, bracketed by CICS `CEMT SET FIL(TRANSACT/CXACAIX) CLO/OPE` ● [app/jcl/TRANFILE.jcl:22-122].
- Program-side FD in `CBTRN02C`: `FD-TRANFILE-REC` = `FD-TRANS-ID PIC X(16)` + `FD-ACCT-DATA PIC X(334)` ● [app/cbl/CBTRN02C.cbl:71-74]; opened OUTPUT (existing records deleted under VSAM semantics ◐) ● [app/cbl/CBTRN02C.cbl:256]; DD `TRANFILE` DISP=SHR ● [app/jcl/POSTTRAN.jcl:28-29]. `CBTRN01C` declares the same FD and opens the file INPUT, never reading it ● [app/cbl/CBTRN01C.cbl:91-94] [app/cbl/CBTRN01C.cbl:345].

## 4. Reject record `FD-REJS-RECORD` / `REJECT-RECORD` (owned by CBTRN02C)

- FD `FD-REJS-RECORD`: `FD-REJECT-RECORD PIC X(350)` + `FD-VALIDATION-TRAILER PIC X(80)` — 430 bytes ● [app/cbl/CBTRN02C.cbl:81-84].
- Write source `REJECT-RECORD`: `REJECT-TRAN-DATA PIC X(350)` + `VALIDATION-TRAILER PIC X(80)` ● [app/cbl/CBTRN02C.cbl:176-178]; populated `MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA`, `MOVE WS-VALIDATION-TRAILER TO VALIDATION-TRAILER` ● [app/cbl/CBTRN02C.cbl:447-448].
- Trailer layout `WS-VALIDATION-TRAILER`: `WS-VALIDATION-FAIL-REASON PIC 9(04)` + `WS-VALIDATION-FAIL-REASON-DESC PIC X(76)` ● [app/cbl/CBTRN02C.cbl:180-182].
- Valid reason codes (all set in `CBTRN02C`):
  - `100` 'INVALID CARD NUMBER FOUND' ● [app/cbl/CBTRN02C.cbl:385-387]
  - `101` 'ACCOUNT RECORD NOT FOUND' (validation read) ● [app/cbl/CBTRN02C.cbl:397-399]
  - `102` 'OVERLIMIT TRANSACTION' ● [app/cbl/CBTRN02C.cbl:410-412]
  - `103` 'TRANSACTION RECEIVED AFTER ACCT EXPIRATION' ● [app/cbl/CBTRN02C.cbl:417-419]
  - `109` 'ACCOUNT RECORD NOT FOUND' (posting REWRITE INVALID KEY — set but never read) ● [app/cbl/CBTRN02C.cbl:555-558]
- Output dataset: new generation of GDG `AWS.M2.CARDDEMO.DALYREJS`, `RECFM=F,LRECL=430,BLKSIZE=0`, `DISP=(NEW,CATLG,DELETE)` ● [app/jcl/POSTTRAN.jcl:34-38]; GDG base `LIMIT(5) SCRATCH` ● [app/jcl/DALYREJS.jcl:24-28].

## 5. Transaction-category balance file (FD owned by CBTRN02C; copybook outside packet)

- Program FD `FD-TRAN-CAT-BAL-RECORD` ● [app/cbl/CBTRN02C.cbl:91-97]:
  - `FD-TRAN-CAT-KEY` (RECORD KEY ● [app/cbl/CBTRN02C.cbl:60])
    - `FD-TRANCAT-ACCT-ID PIC 9(11)`
    - `FD-TRANCAT-TYPE-CD PIC X(02)`
    - `FD-TRANCAT-CD PIC 9(04)`
  - `FD-FD-TRAN-CAT-DATA PIC X(33)` — 17-byte key + 33 = 50 bytes ◐ arithmetic
- READ/WRITE/REWRITE target `TRAN-CAT-BAL-RECORD` is declared in `CVTRA01Y`, outside this packet ○ (canonical ledger: 50-byte record, `TRAN-CAT-BAL PIC S9(09)V99`); used here as: read ● [app/cbl/CBTRN02C.cbl:474], create (`ADD DALYTRAN-AMT TO TRAN-CAT-BAL` after `INITIALIZE`) ● [app/cbl/CBTRN02C.cbl:504-510], update (`ADD` + `REWRITE`) ● [app/cbl/CBTRN02C.cbl:527-528].
- Key semantics: one row per (account id, transaction type, category) ● [app/cbl/CBTRN02C.cbl:469-471]; statuses '00' (found) and '23' (absent → create) tolerated, others abend ● [app/cbl/CBTRN02C.cbl:481-493].
- Dataset: `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`, DD `TCATBALF`, DISP=SHR, opened I-O ● [app/jcl/POSTTRAN.jcl:41-42] [app/cbl/CBTRN02C.cbl:329]. The cluster definition is not in this packet ○ (TCATBALF.jcl belongs to another unit).

## 6. Account master file (usage only — record outside packet)

- Program FD `FD-ACCTFILE-REC` (both programs): `FD-ACCT-ID PIC 9(11)` (RECORD KEY ● [app/cbl/CBTRN02C.cbl:54] [app/cbl/CBTRN01C.cbl:55]) + `FD-ACCT-DATA PIC X(289)` — 300 bytes ◐ arithmetic ● [app/cbl/CBTRN02C.cbl:86-89] [app/cbl/CBTRN01C.cbl:86-89].
- `ACCOUNT-RECORD` declared in `CVACT01Y`, outside this packet ○. Fields used here (anchored at usage):
  - `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT` — read in the overlimit COMPUTE ● [app/cbl/CBTRN02C.cbl:403-405]
  - `ACCT-CREDIT-LIMIT` — compared to `WS-TEMP-BAL` ● [app/cbl/CBTRN02C.cbl:407]
  - `ACCT-EXPIRAION-DATE` (source spelling) — string-compared to `DALYTRAN-ORIG-TS (1:10)` ● [app/cbl/CBTRN02C.cbl:414]
  - `ACCT-CURR-BAL` — `ADD DALYTRAN-AMT` ● [app/cbl/CBTRN02C.cbl:547]
  - `ACCT-ID` — key carrier in `CBTRN01C` ● [app/cbl/CBTRN01C.cbl:175] [app/cbl/CBTRN01C.cbl:242]
  - REWRITE `FD-ACCTFILE-REC FROM ACCOUNT-RECORD` ● [app/cbl/CBTRN02C.cbl:554]
- Dataset: `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`, DD `ACCTFILE`, DISP=SHR, opened I-O by `CBTRN02C` ● [app/jcl/POSTTRAN.jcl:39-40] [app/cbl/CBTRN02C.cbl:311], INPUT by `CBTRN01C` ● [app/cbl/CBTRN01C.cbl:327]. Cluster definition outside packet ○.

## 7. Card/account cross-reference file (usage only — record outside packet)

- Program FD `FD-XREFFILE-REC` (both programs): `FD-XREF-CARD-NUM PIC X(16)` (RECORD KEY ● [app/cbl/CBTRN02C.cbl:43] [app/cbl/CBTRN01C.cbl:43]) + `FD-XREF-DATA PIC X(34)` — 50 bytes ◐ arithmetic ● [app/cbl/CBTRN02C.cbl:76-79] [app/cbl/CBTRN01C.cbl:76-79].
- `CARD-XREF-RECORD` declared in `CVACT03Y`, outside this packet ○. Fields used here: `XREF-CARD-NUM` ● [app/cbl/CBTRN01C.cbl:171] [app/cbl/CBTRN01C.cbl:228] [app/cbl/CBTRN02C.cbl:382], `XREF-ACCT-ID` ● [app/cbl/CBTRN01C.cbl:175] [app/cbl/CBTRN01C.cbl:237] [app/cbl/CBTRN02C.cbl:394] [app/cbl/CBTRN02C.cbl:469] [app/cbl/CBTRN02C.cbl:505], `XREF-CUST-ID` (display only in `CBTRN01C`) ● [app/cbl/CBTRN01C.cbl:238].
- Dataset: `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`, DD `XREFFILE`, DISP=SHR, INPUT in both programs ● [app/jcl/POSTTRAN.jcl:32-33] [app/cbl/CBTRN02C.cbl:275] [app/cbl/CBTRN01C.cbl:291]. Reads are by prime key (card number) only in this unit ● [app/cbl/CBTRN02C.cbl:382-383] [app/cbl/CBTRN01C.cbl:228-230].

## 8. Customer and card master files (CBTRN01C only — usage level, records outside packet)

- `FD-CUSTFILE-REC`: `FD-CUST-ID PIC 9(09)` (RECORD KEY ● [app/cbl/CBTRN01C.cbl:37]) + `FD-CUST-DATA PIC X(491)` — 500 bytes ◐ arithmetic ● [app/cbl/CBTRN01C.cbl:71-74]; opened INPUT ● [app/cbl/CBTRN01C.cbl:273] and never read (whole program read) ● [app/cbl/CBTRN01C.cbl:154-489]; `CUSTOMER-RECORD` (copybook `CVCUS01Y`) copied ● [app/cbl/CBTRN01C.cbl:104] but no field referenced ○. DD `CUSTFILE`; dataset not allocated in any packet JCL ○.
- `FD-CARDFILE-REC`: `FD-CARD-NUM PIC X(16)` (RECORD KEY ● [app/cbl/CBTRN01C.cbl:49]) + `FD-CARD-DATA PIC X(134)` — 150 bytes ◐ arithmetic ● [app/cbl/CBTRN01C.cbl:81-84]; opened INPUT ● [app/cbl/CBTRN01C.cbl:309] and never read ● [app/cbl/CBTRN01C.cbl:154-489]; `CARD-RECORD` (copybook `CVACT02Y`) copied ● [app/cbl/CBTRN01C.cbl:114] but no field referenced ○. DD `CARDFILE`; dataset not allocated in any packet JCL ○.

## 9. Working structures owned by the two programs

- `CBTRN01C` ● [app/cbl/CBTRN01C.cbl:100-151]: file-status areas `DALYTRAN-STATUS`, `CUSTFILE-STATUS`, `XREFFILE-STATUS`, `CARDFILE-STATUS`, `ACCTFILE-STATUS`, `TRANFILE-STATUS` (each `STAT1`/`STAT2 PIC X`); `IO-STATUS` (+ `TWO-BYTES-BINARY PIC 9(4) BINARY` / `TWO-BYTES-ALPHA REDEFINES`); `IO-STATUS-04` (`IO-STATUS-0401 PIC 9`, `IO-STATUS-0403 PIC 999`); `APPL-RESULT PIC S9(9) COMP` (88 `APPL-AOK` 0, `APPL-EOF` 16); `END-OF-DAILY-TRANS-FILE PIC X(01) VALUE 'N'`; `ABCODE`, `TIMING PIC S9(9) BINARY`; `WS-MISC-VARIABLES` = `WS-XREF-READ-STATUS PIC 9(04)`, `WS-ACCT-READ-STATUS PIC 9(04)`.
- `CBTRN02C` ● [app/cbl/CBTRN02C.cbl:103-190]: file-status areas `DALYTRAN-STATUS`, `TRANFILE-STATUS`, `XREFFILE-STATUS`, `DALYREJS-STATUS`, `ACCTFILE-STATUS`, `TCATBALF-STATUS`; `IO-STATUS`/`TWO-BYTES-*`/`IO-STATUS-04` as above; `APPL-RESULT` (88s as above); `END-OF-FILE PIC X(01) VALUE 'N'`; `ABCODE`, `TIMING`; `COBOL-TS` (`COB-YYYY PIC X(04)`, `COB-MM/DD/HH/MIN/SS/MIL PIC X(02)` each, `COB-REST PIC X(05)`); `DB2-FORMAT-TS PIC X(26)` with `FILLER REDEFINES` (`DB2-YYYY PIC X(004)`, `DB2-STREEP-1/-2/-3 PIC X`, `DB2-MM/DD PIC X(002)`, `DB2-HH/MIN/SS`, `DB2-DOT-1/-2/-3 PIC X`, `DB2-MIL PIC 9(002)`, `DB2-REST PIC X(04)`); `REJECT-RECORD` (§4); `WS-VALIDATION-TRAILER` (§4); `WS-COUNTERS` = `WS-TRANSACTION-COUNT PIC 9(09) VALUE 0`, `WS-REJECT-COUNT PIC 9(09) VALUE 0`, `WS-TEMP-BAL PIC S9(09)V99`; `WS-FLAGS` = `WS-CREATE-TRANCAT-REC PIC X(01) VALUE 'N'`.
- `RETURN-CODE` set to 4 when `WS-REJECT-COUNT > 0` ● [app/cbl/CBTRN02C.cbl:229-231].

## 10. Datasets touched by this unit's JCL (all verbatim DSNs)

| Dataset | Role | Anchor |
|---|---|---|
| `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (+ `.DATA`/`.INDEX`) | transaction master KSDS: defined by TRANFILE.jcl, wiped-and-written by CBTRN02C, reloaded by COMBTRAN.jcl | ● [app/jcl/TRANFILE.jcl:49-62] [app/jcl/POSTTRAN.jcl:28-29] [app/jcl/COMBTRAN.jcl:45-48] |
| `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` (+ `.DATA`/`.INDEX`) | alternate index on processed timestamp; allocated `CYLINDERS(5,1)` — primary/secondary quantities inverted vs the base cluster's `(1 5)` ● [app/jcl/TRANFILE.jcl:50] | ● [app/jcl/TRANFILE.jcl:82-91] [app/jcl/TRANIDX.jcl:25-34] |
| `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` | AIX path | ● [app/jcl/TRANFILE.jcl:99-101] [app/jcl/TRANIDX.jcl:42-44] |
| `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` | SORT input (backup generation; producer outside packet ○) | ● [app/jcl/COMBTRAN.jcl:23-24] |
| `AWS.M2.CARDDEMO.SYSTRAN(0)` | SORT input (interest unit's system transactions) | ● [app/jcl/COMBTRAN.jcl:25-26] |
| `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` | SORT output, REPRO source; allocated `SPACE=(CYL,(1,1),RLSE)` — one primary cylinder for the merged history | ● [app/jcl/COMBTRAN.jcl:33-37] [app/jcl/COMBTRAN.jcl:43-44] |
| `AWS.M2.CARDDEMO.DALYTRAN.PS` | daily transaction input of POSTTRAN | ● [app/jcl/POSTTRAN.jcl:30-31] |
| `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` | initial seed REPRO'd into the master | ● [app/jcl/TRANFILE.jcl:69-70] |
| `AWS.M2.CARDDEMO.DALYREJS` (GDG, `LIMIT(5) SCRATCH`) + `(+1)` run generations | daily rejects, LRECL 430; `(+1)` generations allocated `SPACE=(CYL,(1,1),RLSE)` — one primary cylinder for a full day's rejects; exhausting it fails the reject `WRITE` (performed per record in the posting loop) and abends the posting run mid-file ● [app/cbl/CBTRN02C.cbl:211-216] [app/cbl/CBTRN02C.cbl:446-465], ◐ exhaustion→WRITE-failure mechanism | ● [app/jcl/DALYREJS.jcl:24-28] [app/jcl/POSTTRAN.jcl:34-38] |
| `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | card/account xref (read by both programs) | ● [app/jcl/POSTTRAN.jcl:32-33] |
| `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | account master (read; read+REWRITE in CBTRN02C) | ● [app/jcl/POSTTRAN.jcl:39-40] |
| `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | transaction-category balances (read+WRITE/REWRITE) | ● [app/jcl/POSTTRAN.jcl:41-42] |
| `AWS.M2.CARDDEMO.LOADLIB` | STEPLIB for `PGM=CBTRN02C` | ● [app/jcl/POSTTRAN.jcl:24-25] |
