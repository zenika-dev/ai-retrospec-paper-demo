# CardDemo — architecture (Lens 3)

Scope: the three in-scope units — `authentication-and-session`,
`interest-calculation`, `transaction-posting` (`analysis.scope_units`).
Stack profile: COBOL + JCL + SQL; observed substance is CICS/BMS online
programs, COBOL batch programs, VSAM KSDS masters, IDCAMS/SORT jobs.
Every factual claim carries an anchor and a confidence glyph per
`references/confidence.md`.

## Overview

CardDemo is a card-banking application split across two execution planes that
share no API:

- **Online plane (CICS):** the sign-on program `COSGN00C` renders a BMS map,
  verifies user-id/password against the `USRSEC` KSDS by direct string
  comparison, and hands the authenticated identity to an admin or user menu via
  one-way `XCTL` + commarea
  [app/cbl/COSGN00C.cbl:110-115][app/cbl/COSGN00C.cbl:211-239]. ●
- **Batch plane (TSO/COBOL):** `CBACT04C` computes monthly interest from the
  per-category balance ledger and rewrites the account master
  [app/cbl/CBACT04C.cbl:180-309]; `CBTRN01C`/`CBTRN02C` validate and post the
  daily transaction feed, upserting the same category ledger and account
  master [app/cbl/CBTRN02C.cbl:194-234]. ●
- **Data plane:** VSAM KSDS clusters (`AWS.M2.CARDDEMO.*`) are the only
  contract between planes and between units; JCL jobs (re)build them with
  IDCAMS, including closing/reopening the CICS-region file
  [app/jcl/TRANFILE.jcl:26-27, 116-122]. ●

The batch pipeline is a file-shaped dataflow: daily feed → posting →
`TCATBAL` + `TRANSACT` → interest read-back of `TCATBAL` → `SYSTRAN` output →
`COMBTRAN` merge (SORT + REPRO) back into the `TRANSACT` master
[app/jcl/POSTTRAN.jcl:28-42][app/jcl/INTCALC.jcl:37-41][app/jcl/COMBTRAN.jcl:22-48]. ●

## Module map (units as modules)

| Unit / module | Programs | Datasets owned / read → written | In from | Out to | Anchors |
|---|---|---|---|---|---|
| `authentication-and-session` (online) | `COSGN00C` [app/cbl/COSGN00C.cbl:23]; seed `DUSRSECJ` [app/jcl/DUSRSECJ.jcl:32-88] | `USRSEC.VSAM.KSDS` read [app/cbl/COSGN00C.cbl:211-219]; `USRSEC.PS` + KSDS written by seed job [app/jcl/DUSRSECJ.jcl:46-73] | operator via BMS map `COSGN0A` [app/bms/COSGN00.bms:26-28] | `COADM01C` / `COMEN01C` via `XCTL` + commarea [app/cbl/COSGN00C.cbl:231-239] | ● |
| `interest-calculation` (batch) | `CBACT04C` [app/cbl/CBACT04C.cbl:180-309]; jobs `INTCALC`, `DISCGRP` [app/jcl/INTCALC.jcl:22][app/jcl/DISCGRP.jcl:36-62] | reads `TCATBALF`, `XREFFILE`, `DISCGRP`, `ACCTFILE` (I-O) [app/cbl/CBACT04C.cbl:28-56]; writes `SYSTRAN(+1)` [app/jcl/INTCALC.jcl:37-41] | `TCATBAL` upserts maintained by posting [app/cbl/CBTRN02C.cbl:467-542] ◐ | `SYSTRAN(+1)` consumed by `COMBTRAN` [app/jcl/COMBTRAN.jcl:26] | ● |
| `transaction-posting` (batch) | `CBTRN01C` (stub, read-only) [app/cbl/CBTRN01C.cbl:155-197] ◐; `CBTRN02C` (posts) [app/cbl/CBTRN02C.cbl:194-234]; jobs `POSTTRAN`, `COMBTRAN`, `TRANFILE`, `TRANIDX`, `DALYREJS` [app/jcl/POSTTRAN.jcl:22-42][app/jcl/COMBTRAN.jcl:22-48][app/jcl/TRANFILE.jcl:22-112][app/jcl/TRANIDX.jcl:25-54][app/jcl/DALYREJS.jcl:23-28] | reads `DALYTRAN.PS`, `XREFFILE`; I-O `ACCTFILE`, `TCATBALF`; writes `TRANSACT.VSAM.KSDS` (OUTPUT), `DALYREJS(+1)` [app/cbl/CBTRN02C.cbl:29-61][app/jcl/POSTTRAN.jcl:28-42] | daily feed `DALYTRAN.PS` (source ○ — outside the three units) | `TCATBAL` (read by interest calc ◐), `TRANSACT` master, rejects GDG | ● |

Cross-unit coupling that is *data-level only* (no calls, no interface):

- `CVACT01Y` (`ACCOUNT-RECORD`) is COPY'd by both batch units — a shared record
  contract without a declared owner in scope
  [app/cbl/CBACT04C.cbl:112][app/cbl/CBTRN02C.cbl:119] ◐
- `CVTRA01Y` (`TRAN-CAT-BAL-RECORD`) written by posting, read by interest calc
  [app/cbl/CBTRN02C.cbl:126][app/cbl/CBACT04C.cbl:326] ●
- `CVTRA05Y` (`TRAN-RECORD`) written by both, into different datasets
  [app/cbl/CBACT04C.cbl:117, 500][app/cbl/CBTRN02C.cbl:562-579] ●
- `CZ-GET-DB2-FORMAT-TIMESTAMP`-equivalent helpers are **duplicated verbatim in
  two programs** [app/cbl/CBACT04C.cbl:613-626][app/cbl/CBTRN02C.cbl:692-705] ●
- `CSDAT01Y` date/time staging is COPY'd into the online program from the
  shared copybook layer [app/cbl/COSGN00C.cbl:179][app/cpy/CSDAT01Y.cpy:18-55] ●

## Technology debt (first-class output)

IDs `TD-n` are referenced by the ADRs. Glyph per confidence.md.

| id | Debt | Evidence anchor(s) | Glyph | Consequence as observed |
|---|---|---|---|---|
| TD-1 | Clear-text 8-char password compared by equality; all 10 seeded users (5 admin, 5 user) share one password `PASSWORD` | [app/cpy/CSUSR01Y.cpy:21][app/cbl/COSGN00C.cbl:223][app/jcl/DUSRSECJ.jcl:35-44] | ● | credential in open in JCL; no rotation path in scope; any seeded user is every other user |
| TD-2 | User-id hard-capped at 8 chars by `KEYLENGTH`, key `KEYS(8,0)` | [app/cbl/COSGN00C.cbl:45, 216][app/jcl/DUSRSECJ.jcl:65] | ● | no identifier growth possible without re-keying the cluster |
| TD-3 | Identity propagated by one-way `XCTL` + commarea; whether `COADM01C`/`COMEN01C` re-check the role is not provable in scope | [app/cbl/COSGN00C.cbl:231-239][app/cpy/COCOM01Y.cpy:25-31] | ◐ | authz decision depends on downstream programs that do not re-read `USRSEC` in-scope |
| TD-4 | Posting order TCATBAL → ACCOUNT → MASTER with no rollback; REWRITE status 109 set after the mutations | [app/cbl/CBTRN02C.cbl:440-442][app/cbl/CBTRN02C.cbl:554-559] | ◐ | a mid-post failure leaves the category ledger ahead of the account master |
| TD-5 | Interest run is not idempotent: balance is ADDed, cycle fields zeroed, `TRAN-ID = PARM-DATE ∥ suffix` | [app/cbl/CBACT04C.cbl:352-356][app/cbl/CBACT04C.cbl:173, 476-480] | ◐ | re-running with the same `PARM` re-accrues and collides on transaction id |
| TD-6 | Malformed predicate `IF DISCGRP-STATUS = '00' OR '23'` (bare literal, not `= '23'`) | [app/cbl/CBACT04C.cbl:422] | ● | abend branch reachability is not what the code appears to express; correct `= '23'` handled separately at [app/cbl/CBACT04C.cbl:436-438] |
| TD-7 | Empty TCATBAL input REWRITES an account record that was never READ | [app/cbl/CBACT04C.cbl:219-220][app/cbl/CBACT04C.cbl:356] | ● | possible write of a stale/uninitialized 300-byte account record |
| TD-8 | `1400-COMPUTE-FEES` is a `* To be implemented` stub while JCL promises "interest and fees" | [app/cbl/CBACT04C.cbl:518-520][app/jcl/INTCALC.jcl:20] | ● | fees are never computed or written |
| TD-9 | Record copies shared across units without an owner, plus duplicated timestamp helper | [app/cbl/CBACT04C.cbl:102, 112, 117][app/cbl/CBTRN02C.cbl:102-126][app/cbl/CBACT04C.cbl:613-626][app/cbl/CBTRN02C.cbl:692-705] | ● | a layout change must be made in every program's copy chain; the two helpers can drift |
| TD-10 | `CBTRN01C` opens 6 files but performs no WRITE/REWRITE; `CUSTFILE`/`CARDFILE` opened and never read by the main loop | [app/cbl/CBTRN01C.cbl:155-197][app/cbl/CBTRN01C.cbl:271-323] | ◐ | dead I/O; header advertises "Post the records" for both 01C and 02C [app/cbl/CBTRN01C.cbl:5][app/cbl/CBTRN02C.cbl:5] |
| TD-11 | Misleading JCL/program text: DISCGRP open error says `DALY REJECTS`; DALYREJS step comment says "DELETE TRANSACTION MASTER" while DEFINE runs | [app/cbl/CBACT04C.cbl:281][app/jcl/DALYREJS.jcl:19-28] | ● | operator diagnostics lead to the wrong job |
| TD-12 | Full record `DISPLAY` per input row, including the balance, to SYSOUT | [app/cbl/CBACT04C.cbl:193][app/cpy/CVTRA01Y.cpy:9] | ● | balance-bearing log volume and exposure on every run |
| TD-13 | Validation reason masking: 102 and 103 are independent IFs, last write wins | [app/cbl/CBTRN02C.cbl:407-420] | ◐ | a both-failing transaction reports only 103 |
| TD-14 | Debit accumulator stored signed-negative, then the limit check *subtracts* it (`CYC-CREDIT - CYC-DEBIT + AMT`) | [app/cbl/CBTRN02C.cbl:547-552][app/cbl/CBTRN02C.cbl:403-405] | ◐ | `WS-TEMP-BAL` overstates the balance vs the limit unless sign convention is deliberate |
| TD-15 | Two-digit year in the online header date | [app/cbl/COSGN00C.cbl:188] | ● | display truncation of `CURRENT-DATE` |
| TD-16 | DB2-format timestamp truncates to 2 millisecond digits + hard `0000` | [app/cbl/CBTRN02C.cbl:173-174][app/cbl/CBACT04C.cbl:164-165] | ◐ | sub-centisecond precision lost in every posted transaction timestamp |
| TD-17 | Account-boundary flush in interest calc relies on TCATBAL arriving sorted by account id | [app/cbl/CBACT04C.cbl:194-220] | ◐ | unsorted input silently mis-groups accruals |
| TD-18 | Rate fallback is a hard-coded `'DEFAULT'` group id; `'ZEROAPR'` rows exist in data only, never built by code | [app/cbl/CBACT04C.cbl:437][app/data/ASCII/discgrp.txt:35-51] | ● / ○ | pricing policy is embedded in data + literal, not config |
| TD-19 | CICS-to-physical binding of file `USRSEC` (CSD entry) not present in scope | [app/cbl/COSGN00C.cbl:39, 212] | ○ | the online→KSDS link is asserted, not evidenced |
| TD-20 | Interest run zeroes `ACCT-CURR-CYC-CREDIT` / `ACCT-CURR-CYC-DEBIT` after accruing; semantics of those fields live in an out-of-scope copybook | [app/cbl/CBACT04C.cbl:353-354][app/cpy/CVACT01Y.cpy:13-14] | ○ | posting's limit check consumes fields whose reset policy is owned by the other unit |

Gaps (○, not debt): source of `DALYTRAN.PS` feed; `ACCT-CURR-CYC-*` field
semantics; CSD binding of `USRSEC`; whether `ZEROAPR` is intended.
