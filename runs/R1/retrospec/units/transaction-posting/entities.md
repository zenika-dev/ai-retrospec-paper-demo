# Unit `transaction-posting` — entities

VERBATIM names for merging into `retrospec/ledger/canonical.md`.
`[ALREADY IN LEDGER]` marks a name that already appears there (contributed by
`interest-calculation`); per the ledger's attribution convention the orchestrator
should append `transaction-posting` to the existing prefix rather than create a
second row. Nothing here is renamed.

`●` CONFIRMED · `◐` INFERRED · `○` GAP

---

## Records / structures

- `●` **`DALYTRAN-RECORD`** — the daily transaction feed record; the input
  entity of this unit and the source of every posted transaction.
  [app/cpy/CVTRA06Y.cpy:4-18], used at [app/cbl/CBTRN02C.cbl:346],
  [app/cbl/CBTRN01C.cbl:203]. NEW.
- `●` **`TRAN-RECORD`** — the transaction entity. **[ALREADY IN LEDGER]**
  (contributed by `interest-calculation`). This unit creates instances of it
  representing *posted daily transactions*, filling every field except the
  trailing `FILLER`. [app/cpy/CVTRA05Y.cpy:4-18],
  [app/cbl/CBTRN02C.cbl:425-438], [app/cbl/CBTRN02C.cbl:564].
- `●` **`REJECT-RECORD`** — a rejected daily transaction: the full input record
  plus the validation verdict. [app/cbl/CBTRN02C.cbl:176-178],
  [app/cbl/CBTRN02C.cbl:451]. NEW.
- `●` **`WS-VALIDATION-TRAILER`** — the verdict structure (reason code +
  description) appended to every reject. [app/cbl/CBTRN02C.cbl:180-182]. NEW.
- `●` **`TRAN-CAT-BAL-RECORD`** — transaction category balance.
  **[ALREADY IN LEDGER]**. This unit both CREATES rows of it (when the
  (account, type, category) triple is new) and accumulates into existing ones.
  [app/cpy/CVTRA01Y.cpy:4-10], [app/cbl/CBTRN02C.cbl:503-528].
- `●` **`TRAN-CAT-KEY`** — its composite key. **[ALREADY IN LEDGER]**.
  [app/cpy/CVTRA01Y.cpy:5-8], built here at [app/cbl/CBTRN02C.cbl:505-507].
- `●` **`FD-TRAN-CAT-KEY`** — the FD-side spelling of the same composite key,
  used as the VSAM `RECORD KEY`. [app/cbl/CBTRN02C.cbl:93-96],
  [app/cbl/CBTRN02C.cbl:60]. NEW (a second name for the ledger's
  `TRAN-CAT-KEY`; recorded, not merged).
- `●` **`ACCOUNT-RECORD`** — the account master entity. **[ALREADY IN LEDGER]**.
  Read and REWRITten by this unit too. [app/cpy/CVACT01Y.cpy:4-17],
  [app/cbl/CBTRN02C.cbl:395], [app/cbl/CBTRN02C.cbl:554].
- `●` **`CARD-XREF-RECORD`** — card / account / customer cross reference.
  **[ALREADY IN LEDGER]**. Used here in the opposite direction from the
  interest unit: card number → account id. [app/cpy/CVACT03Y.cpy:4-8],
  [app/cbl/CBTRN02C.cbl:383], [app/cbl/CBTRN01C.cbl:229].
- `●` **`FD-REJS-RECORD`** — the FD view of the rejects file record
  (`FD-REJECT-RECORD X(350)` + `FD-VALIDATION-TRAILER X(80)`).
  [app/cbl/CBTRN02C.cbl:82-84]. NEW.

## Key business identifiers

- `●` **`DALYTRAN-ID`** (`PIC X(16)`) — the identifier the feed supplies; it
  becomes `TRAN-ID` unchanged and is the transaction master's primary key.
  [app/cpy/CVTRA06Y.cpy:5], [app/cbl/CBTRN02C.cbl:425]. NEW.
- `●` **`TRAN-ID`** (`PIC X(16)`) — **[ALREADY IN LEDGER]**, but with a
  DIFFERENT minting rule here: the interest unit *mints* it as
  `PARM-DATE` + a 6-digit sequence [app/cbl/CBACT04C.cbl:476-480], whereas this
  unit COPIES it verbatim from the input feed [app/cbl/CBTRN02C.cbl:425]. The
  master therefore holds two id families with no shared format guarantee.
  `▲ Flag for the ledger: same entity, two incompatible generation rules.`
- `●` **`DALYTRAN-CARD-NUM`** / **`XREF-CARD-NUM`** / **`TRAN-CARD-NUM`** /
  **`FD-XREF-CARD-NUM`** (`PIC X(16)`) — the card number; the entry point of
  the whole posting chain. `XREF-CARD-NUM` and `TRAN-CARD-NUM` are
  **[ALREADY IN LEDGER]**; `DALYTRAN-CARD-NUM` and `FD-XREF-CARD-NUM` are NEW
  names for the same concept. [app/cpy/CVTRA06Y.cpy:15],
  [app/cpy/CVACT03Y.cpy:5], [app/cpy/CVTRA05Y.cpy:15],
  [app/cbl/CBTRN02C.cbl:43].
- `●` **`XREF-ACCT-ID`** / **`FD-ACCT-ID`** / **`ACCT-ID`** /
  **`TRANCAT-ACCT-ID`** / **`FD-TRANCAT-ACCT-ID`** (`9(11)`) — the account
  identifier. The first four are **[ALREADY IN LEDGER]**;
  `FD-TRANCAT-ACCT-ID` is NEW. [app/cpy/CVACT03Y.cpy:7],
  [app/cbl/CBTRN02C.cbl:88], [app/cpy/CVACT01Y.cpy:5],
  [app/cpy/CVTRA01Y.cpy:6], [app/cbl/CBTRN02C.cbl:94].
- `●` **`DALYTRAN-TYPE-CD`** / **`FD-TRANCAT-TYPE-CD`** (`PIC X(02)`) —
  transaction type code; two further names for the concept the ledger already
  holds as `TRANCAT-TYPE-CD` / `DIS-TRAN-TYPE-CD` / `TRAN-TYPE-CD`.
  [app/cpy/CVTRA06Y.cpy:6], [app/cbl/CBTRN02C.cbl:95]. NEW names.
- `●` **`DALYTRAN-CAT-CD`** / **`FD-TRANCAT-CD`** (`9(04)`) — transaction
  category code; two further names for the ledger's `TRANCAT-CD` /
  `DIS-TRAN-CAT-CD` / `TRAN-CAT-CD`. [app/cpy/CVTRA06Y.cpy:7],
  [app/cbl/CBTRN02C.cbl:96]. NEW names.
- `●` **`XREF-CUST-ID`** (`9(09)`) — the customer identifier; read and displayed
  by `CBTRN01C`, unused by the poster. **[ALREADY IN LEDGER]** (as one half of
  the recorded `FD-XREF-CUST-NUM` vs `XREF-CUST-ID` collision).
  [app/cpy/CVACT03Y.cpy:6], [app/cbl/CBTRN01C.cbl:238].

## Money and limit fields this unit moves

- `●` **`DALYTRAN-AMT`** (`PIC S9(09)V99`) — the signed transaction amount; the
  single money operand of every mutation in the unit.
  [app/cpy/CVTRA06Y.cpy:10], [app/cbl/CBTRN02C.cbl:547]. NEW.
- `●` **`ACCT-CURR-BAL`** (`PIC S9(10)V99`) — the account balance; increased by
  a positive amount. [app/cpy/CVACT01Y.cpy:7], [app/cbl/CBTRN02C.cbl:547]. NEW
  to the ledger (the interest unit contributed `ACCOUNT-RECORD` but not this
  field by name).
- `●` **`ACCT-CREDIT-LIMIT`** (`PIC S9(10)V99`) — the authorisation threshold;
  the comparison is `>=`, so landing exactly on the limit is allowed.
  [app/cpy/CVACT01Y.cpy:8], [app/cbl/CBTRN02C.cbl:407]. NEW.
- `●` **`ACCT-CURR-CYC-CREDIT`** (`PIC S9(10)V99`) — current-cycle bucket that
  receives amounts `>= 0`. [app/cpy/CVACT01Y.cpy:13],
  [app/cbl/CBTRN02C.cbl:549]. NEW.
- `●` **`ACCT-CURR-CYC-DEBIT`** (`PIC S9(10)V99`) — current-cycle bucket that
  receives amounts `< 0`, i.e. it accumulates NEGATIVE values, while the limit
  formula subtracts it. [app/cpy/CVACT01Y.cpy:14],
  [app/cbl/CBTRN02C.cbl:551], [app/cbl/CBTRN02C.cbl:404]. NEW.
  `○` The intended sign convention is an open question — Q-05.
- `●` **`ACCT-EXPIRAION-DATE`** (`PIC X(10)`, typo preserved) — the account
  expiry used as a posting cut-off. The typo is **[ALREADY IN LEDGER]** under
  recorded collisions; the field's use as a *validation* threshold is new here.
  [app/cpy/CVACT01Y.cpy:11], [app/cbl/CBTRN02C.cbl:414].
- `●` **`TRAN-CAT-BAL`** (`PIC S9(09)V99`) — the per-(account, type, category)
  running balance this unit accumulates. [app/cpy/CVTRA01Y.cpy:9],
  [app/cbl/CBTRN02C.cbl:508], [app/cbl/CBTRN02C.cbl:527]. NEW.
- `●` **`WS-TEMP-BAL`** (`PIC S9(09)V99`) — the computed projected exposure
  compared against the credit limit; not persisted anywhere.
  [app/cbl/CBTRN02C.cbl:187], [app/cbl/CBTRN02C.cbl:403-405]. NEW.

## Reserved / literal values observed

- `●` **`0100`** = `'INVALID CARD NUMBER FOUND'` — rejection reason: the card is
  not in the cross-reference. [app/cbl/CBTRN02C.cbl:385-387]. NEW.
- `●` **`0101`** = `'ACCOUNT RECORD NOT FOUND'` — rejection reason: the account
  the card points to does not exist. [app/cbl/CBTRN02C.cbl:397-399]. NEW.
- `●` **`0102`** = `'OVERLIMIT TRANSACTION'` — rejection reason: the projected
  cycle exposure exceeds the credit limit. [app/cbl/CBTRN02C.cbl:410-412]. NEW.
- `●` **`0103`** = `'TRANSACTION RECEIVED AFTER ACCT EXPIRATION'` — rejection
  reason: the origination date is past the account expiry.
  [app/cbl/CBTRN02C.cbl:417-419]. NEW.
- `●` **`0109`** = `'ACCOUNT RECORD NOT FOUND'` — set when the account REWRITE
  hits INVALID KEY; it never reaches the rejects file and shares its text with
  0101. [app/cbl/CBTRN02C.cbl:556-558]. NEW.
- `●` **`'Y'` / `'N'`** on `WS-CREATE-TRANCAT-REC` — create-vs-update decision
  for a category balance row. [app/cbl/CBTRN02C.cbl:190],
  [app/cbl/CBTRN02C.cbl:473], [app/cbl/CBTRN02C.cbl:478]. NEW.
- `●` **`'23'`** — the only non-success VSAM status the unit treats as normal
  (TCATBAL record not found). [app/cbl/CBTRN02C.cbl:481]. NEW.
- `●` **`999`** — the `CEE3ABD` abend code used by both programs.
  [app/cbl/CBTRN02C.cbl:710], [app/cbl/CBTRN01C.cbl:472]. NEW.
- `●` **`4`** — the step return code meaning "at least one transaction was
  rejected". [app/cbl/CBTRN02C.cbl:230]. NEW.

## Programs / jobs

- `●` **`CBTRN01C`** — batch program that reads the daily transaction file and
  verifies card and account existence, writing nothing.
  [app/cbl/CBTRN01C.cbl:23]. NEW.
- `●` **`CBTRN02C`** — the daily transaction poster: validates, posts to the
  category balances, the account master and the transaction master, or rejects.
  [app/cbl/CBTRN02C.cbl:23]. NEW.
- `●` **`POSTTRAN`** — the JCL job that runs `CBTRN02C` ('POSTTRAN').
  [app/jcl/POSTTRAN.jcl:1], [app/jcl/POSTTRAN.jcl:23]. NEW.
- `●` **`COMBTRAN`** — the JCL job 'COMBINE TRANSACTIONS': sorts the transaction
  backup with the system-generated transactions and reloads the master.
  [app/jcl/COMBTRAN.jcl:1], [app/jcl/COMBTRAN.jcl:22-48]. NEW.
- `●` **`DALYREJS`** — the JCL job 'DEF GDG FOR REJS' that defines the rejects
  generation data group. [app/jcl/DALYREJS.jcl:1],
  [app/jcl/DALYREJS.jcl:24-28]. NEW.
- `●` **`TRANFILE`** — the JCL job 'DEFINE TRANSACTION MASTER': closes the CICS
  files, redefines and seeds the transaction master, rebuilds the alternate
  index, reopens the CICS files. [app/jcl/TRANFILE.jcl:1],
  [app/jcl/TRANFILE.jcl:22-122]. NEW.
- `●` **`TRANIDX`** — the JCL job 'Define AIX on Transaction Master'.
  [app/jcl/TRANIDX.jcl:1], [app/jcl/TRANIDX.jcl:22-54]. NEW.
- `●` **`CICSAWSA`** — the CICS region whose files `TRANFILE` closes and
  reopens around the reload. [app/jcl/TRANFILE.jcl:26-27],
  [app/jcl/TRANFILE.jcl:120-121]. NEW.
- `●` **`TRANSACT`** / **`CXACAIX`** — the CICS file names for the transaction
  master and its alternate index. [app/jcl/TRANFILE.jcl:26-27]. NEW.

## Copybooks

- `●` **`CVTRA06Y`** — daily transaction layout (`RECLN = 350`).
  [app/cpy/CVTRA06Y.cpy:1-18], used at [app/cbl/CBTRN02C.cbl:102],
  [app/cbl/CBTRN01C.cbl:99]. NEW.
- `●` **`CVTRA05Y`** — transaction layout. **[ALREADY IN LEDGER]**; additional
  use anchors [app/cbl/CBTRN02C.cbl:107], [app/cbl/CBTRN01C.cbl:124].
- `●` **`CVTRA01Y`** — transaction category balance layout.
  **[ALREADY IN LEDGER]**; additional use anchor [app/cbl/CBTRN02C.cbl:126].
- `●` **`CVACT01Y`** — account layout. **[ALREADY IN LEDGER]**; additional use
  anchors [app/cbl/CBTRN02C.cbl:121], [app/cbl/CBTRN01C.cbl:119].
- `●` **`CVACT03Y`** — card xref layout. **[ALREADY IN LEDGER]**; additional use
  anchors [app/cbl/CBTRN02C.cbl:112], [app/cbl/CBTRN01C.cbl:109].
- `●` **`CVCUS01Y`** — customer layout; included by `CBTRN01C` but its record is
  never read. [app/cbl/CBTRN01C.cbl:104]. NEW (name only; the copybook is not
  in this packet).
- `●` **`CVACT02Y`** — card layout; included by `CBTRN01C` but its record is
  never read. [app/cbl/CBTRN01C.cbl:114]. NEW (name only).

## Datasets (physical entities)

- `●` `AWS.M2.CARDDEMO.DALYTRAN.PS` — the daily transaction input.
  [app/jcl/POSTTRAN.jcl:31]. NEW.
- `●` `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` — the seed file REPROed into the
  transaction master. [app/jcl/TRANFILE.jcl:70]. NEW.
- `●` `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` — the transaction master,
  `KEYS(16 0)`, `RECORDSIZE(350 350)`. [app/jcl/TRANFILE.jcl:49-54],
  [app/jcl/POSTTRAN.jcl:29]. NEW.
- `●` `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` (+ `.DATA`, `.INDEX`, `.PATH`) —
  alternate index on `TRAN-PROC-TS`, `KEYS(26 304)`, `NONUNIQUEKEY`,
  `UPGRADE`. [app/jcl/TRANIDX.jcl:25-34], [app/jcl/TRANIDX.jcl:42-44]. NEW.
- `●` `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS.DATA` /
  `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS.INDEX` — its components.
  [app/jcl/TRANFILE.jcl:59-62]. NEW.
- `●` `AWS.M2.CARDDEMO.DALYREJS` — GDG base for rejects, `LIMIT(5) SCRATCH`;
  written as `(+1)`. [app/jcl/DALYREJS.jcl:25-27], [app/jcl/POSTTRAN.jcl:38].
  NEW.
- `●` `AWS.M2.CARDDEMO.TRANSACT.BKUP` — GDG read as `(0)` by the combine job.
  [app/jcl/COMBTRAN.jcl:24]. NEW.
- `●` `AWS.M2.CARDDEMO.TRANSACT.COMBINED` — GDG holding the sorted union,
  written as `(+1)`. [app/jcl/COMBTRAN.jcl:37]. NEW.
- `●` `AWS.M2.CARDDEMO.SYSTRAN` — GDG read as `(0)`; the interest run's output.
  **[ALREADY IN LEDGER]** (contributed as the `(+1)` written there).
  [app/jcl/COMBTRAN.jcl:26].
- `●` `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` — **[ALREADY IN LEDGER]**;
  additional anchor [app/jcl/POSTTRAN.jcl:33].
- `●` `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` — **[ALREADY IN LEDGER]**;
  additional anchor [app/jcl/POSTTRAN.jcl:40].
- `●` `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` — **[ALREADY IN LEDGER]**;
  additional anchor [app/jcl/POSTTRAN.jcl:42].
- `●` `AWS.M2.CARDDEMO.LOADLIB` — **[ALREADY IN LEDGER]**; additional anchor
  [app/jcl/POSTTRAN.jcl:25].
- `●` `AWSHJ1` — the volume serial every cluster of this unit is placed on.
  [app/jcl/TRANFILE.jcl:51], [app/jcl/TRANIDX.jcl:31]. NEW.

## Name collisions this unit records (never resolved by renaming)

- `●` `FD-CUST-DATA` is declared twice in `CBTRN01C` with different lengths and
  different meanings: `PIC X(334)` as the body of the DAILY TRANSACTION record
  [app/cbl/CBTRN01C.cbl:69] and `PIC X(491)` as the body of the CUSTOMER record
  [app/cbl/CBTRN01C.cbl:74]. The first is also a misnomer — it holds
  transaction data, not customer data; the same misnomer recurs in `CBTRN02C`
  [app/cbl/CBTRN02C.cbl:69].
- `●` `FD-ACCT-DATA` is declared twice with two different lengths in BOTH
  programs: `PIC X(289)` in the account FD and `PIC X(334)` in the transaction
  FD. [app/cbl/CBTRN01C.cbl:89], [app/cbl/CBTRN01C.cbl:94],
  [app/cbl/CBTRN02C.cbl:74], [app/cbl/CBTRN02C.cbl:89]. The ledger already
  records this exact collision for `CBACT04C`.
- `●` `FD-FD-TRAN-CAT-DATA` — doubled `FD-` prefix, preserved
  [app/cbl/CBTRN02C.cbl:97]. The ledger already records the same typo from
  `CBACT04C`.
- `●` `ACCT-EXPIRAION-DATE` — missing `T`, preserved; already recorded in the
  ledger. [app/cpy/CVACT01Y.cpy:11].
- `●` `REJECT-RECORD` (WORKING-STORAGE) vs `FD-REJS-RECORD` (FD) vs
  `FD-REJECT-RECORD` (the FD's first field) — three similar names for two
  different things in the same program. [app/cbl/CBTRN02C.cbl:176],
  [app/cbl/CBTRN02C.cbl:82-83].
- `●` `DB2-STREEP-1` / `-2` / `-3` — Dutch `streep` ("dash") in an English code
  base. [app/cbl/CBTRN02C.cbl:162-166].
- `●` Source typo to preserve in the JCL comments: `TRANSACATION`
  [app/jcl/DALYREJS.jcl:19], [app/jcl/TRANFILE.jcl:30].
- `●` `TRAN-ID` carries two incompatible generation rules across units — copied
  from the feed here [app/cbl/CBTRN02C.cbl:425], minted from a run date and
  sequence by the interest unit [app/cbl/CBACT04C.cbl:476-480]. Recorded as a
  semantic conflict on an existing ledger entry, not as a rename.
