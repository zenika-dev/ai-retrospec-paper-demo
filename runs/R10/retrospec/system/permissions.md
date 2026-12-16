# Permissions - role x action matrix (Lens 2)

## Scope and legend

- Scope: the excavated unit `authentication-and-session` (`COSGN00C`, `CC00`, `DUSRSECJ`) is the only in-scope owner of a security decision. The enforcement points in the menus (`COMEN01C`, unit menu-navigation; `COADM01C`, unit user-administration), in the target programs (`COACTUPC`, `COCRDLIC`, `COUSR01C/02C/03C`, ...) and in the CICS resource definitions (`app/csd/CARDDEMO.CSD`) belong to OUT-OF-SCOPE units: only the spans cited were read, and each such claim is graded ◐ unless the span itself proves it (a span read is ●; a program not read is ◐/○).
- Glyphs: `●` read in source · `◐` inferred / out-of-scope span · `○` gap. Anchors `[app/path:lines]`. `BR-NNN` refer to `retrospec/system/rules.md`.
- This artifact feeds anomaly class S2 (authorization). Section 4 states, per action, what is checked, where, and what is not.

---

## 1. Role data: persisted field vs runtime copy

| Item | Value | Confidence | Anchors |
|---|---|---|---|
| Persisted role field | `SEC-USR-TYPE PIC X(01)` in `SEC-USER-DATA` (80-byte `USRSEC` record, key `SEC-USR-ID PIC X(08)`) | ● | [app/cpy/CSUSR01Y.cpy:17-23] [app/cpy/CSUSR01Y.cpy:22] |
| Persisted domain | No level-88 on the record; seed values are exactly `A` (records `ADMIN001`..`ADMIN005`) and `U` (records `USER0001`..`USER0005`), loaded by `DUSRSECJ` STEP01/STEP03 | ● | [app/jcl/DUSRSECJ.jcl:35-44] [app/jcl/DUSRSECJ.jcl:80-87] |
| Runtime copy | `CDEMO-USER-TYPE PIC X(01)` in `CARDDEMO-COMMAREA`, `88 CDEMO-USRTYP-ADMIN VALUE 'A'`, `88 CDEMO-USRTYP-USER VALUE 'U'` | ● | [app/cpy/COCOM01Y.cpy:26-28] |
| Copy point | Once, on password match: `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` in `COSGN00C READ-USER-SEC-FILE` (BR-068) | ● | [app/cbl/COSGN00C.cbl:227] |
| Only decision on the role in the in-scope code | `IF CDEMO-USRTYP-ADMIN` -> `XCTL COADM01C` else `XCTL COMEN01C` (BR-069) | ● | [app/cbl/COSGN00C.cbl:230-240] |
| Re-derivation downstream | Commented out: `*              MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` (`COMEN01C`), `*    MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE` (`COUSR01C`) (BR-077) | ◐ | [app/cbl/COMEN01C.cbl:181-182] [app/cbl/COUSR01C.cbl:172-173] |
| CICS-level security | Every CardDemo transaction in the CSD is `RESSEC(NO) CMDSEC(NO)`; no `SIGNON`/`QUERY SECURITY` in `COSGN00C` (BR-081) | ● | [app/csd/CARDDEMO.CSD:378-385] [app/cbl/COSGN00C.cbl:72-257] |

Roles used in the matrix:

| Role | Definition | Confidence | Anchors |
|---|---|---|---|
| Admin | `SEC-USR-TYPE = 'A'` at sign-on -> `CDEMO-USER-TYPE = 'A'` -> routed to `COADM01C` | ● | [app/cbl/COSGN00C.cbl:230-234] |
| User | `SEC-USR-TYPE = 'U'` -> routed to `COMEN01C` | ● | [app/cbl/COSGN00C.cbl:235-239] |
| Unknown type | `SEC-USR-TYPE` not `'A'` and not `'U'` (blank or any byte); accepted at sign-on, routed to `COMEN01C` like a User, but `CDEMO-USRTYP-USER` is FALSE for it | ● | [app/cbl/COSGN00C.cbl:230-240] [app/cpy/COCOM01Y.cpy:26-28] |
| Unauthenticated | A terminal task with `EIBCALEN = 0` (typed transaction id), or a task whose commarea was not produced by `COSGN00C` (crafted / stale) | ● for the `EIBCALEN = 0` case, ◐ for the crafted case | [app/cbl/COMEN01C.cbl:82-84] [app/cbl/COADM01C.cbl:86-88] |
| Batch / scheduler | JCL submitted by CA7 / Control-M or by hand; no application role at all | ● existence of the schedules, ○ who may submit | [app/scheduler/CardDemo.ca7:70-78] [app/scheduler/CardDemo.controlm:69] |

---

## 2. Enforcement points found

| # | Where | What it checks | What it does NOT check | Confidence | Anchors |
|---|---|---|---|---|---|
| EP-1 | `COSGN00C READ-USER-SEC-FILE` | `SEC-USR-PWD = WS-USER-PWD` (upper-cased, clear text), then `CDEMO-USRTYP-ADMIN` for routing (BR-063, BR-067, BR-069) | Value of `SEC-USR-TYPE` beyond `= 'A'`; no lockout, no audit (BR-073) | ● | [app/cbl/COSGN00C.cbl:221-240] |
| EP-2 | `COMEN01C MAIN-PARA` (menu-navigation, out of scope) | `EIBCALEN = 0` -> `XCTL COSGN00C`; otherwise copies the commarea and trusts it (BR-076) | `CDEMO-USER-ID`, `CDEMO-USER-TYPE` content; no `USRSEC` read | ● span | [app/cbl/COMEN01C.cbl:82-90] |
| EP-3 | `COMEN01C PROCESS-ENTER-KEY` | `IF CDEMO-USRTYP-USER AND CDEMO-MENU-OPT-USRTYPE(WS-OPTION) = 'A'` -> `'No access - Admin Only option... '` | Never fires: all 11 entries of `COMEN02Y` carry `'U'` (the `(Admin Only)` label on option 8 is commented out). Deny-list on `'U'`: an Unknown type would pass even if an option were `'A'`. | ● span + copybook | [app/cbl/COMEN01C.cbl:136-143] [app/cpy/COMEN02Y.cpy:25-90] [app/cpy/COMEN02Y.cpy:69-72] [app/cpy/COMEN02Y.cpy:93-98] |
| EP-4 | `COADM01C MAIN-PARA` / `PROCESS-ENTER-KEY` (user-administration, out of scope) | `EIBCALEN = 0` -> `XCTL COSGN00C`; option number in `1..CDEMO-ADMIN-OPT-COUNT` (6) | NO test of `CDEMO-USER-TYPE` anywhere in the spans read; `COADM02Y` options carry no user-type column at all | ● span | [app/cbl/COADM01C.cbl:86-94] [app/cbl/COADM01C.cbl:131-148] [app/cpy/COADM02Y.cpy:22] [app/cpy/COADM02Y.cpy:55-59] |
| EP-5 | CSD `DEFINE TRANSACTION(...)` for `CAUP CAVW CA00 CB00 CCDL CCLI CCUP CC00 CDV1 CM00 CR00 CT00 CT01 CT02 CU00 CU01 CU02 CU03` | Nothing: `RESSEC(NO) CMDSEC(NO)` on all 18 | Any ESM check on transaction or resource | ● | [app/csd/CARDDEMO.CSD:306-488] |
| EP-6 | Target programs entered with `EIBCALEN = 0` (`COACTUPC`, `COCRDLIC`; same statement found by search in `COACTVWC`, `COCRDSLC`, `COCRDUPC`) | Nothing: they `INITIALIZE`/fill the commarea themselves and `SET CDEMO-USRTYP-USER TO TRUE` | Sign-on entirely bypassed | ● spans for the two read, ◐ for the three grep hits | [app/cbl/COACTUPC.cbl:937-951] [app/cbl/COCRDLIC.cbl:315-321] [app/cbl/COACTVWC.cbl:344] [app/cbl/COCRDSLC.cbl:326] [app/cbl/COCRDUPC.cbl:464] |
| EP-7 | `COUSR00C/01C/02C/03C` (user-administration, out of scope) | ○ - a search over `app/cbl` finds no `CDEMO-USRTYP-*` / `CDEMO-USER-TYPE` test in these programs; they only move `SEC-USR-TYPE` to/from the screen | Role of the caller | ◐ (search-based absence; programs not read) | [app/cbl/COUSR01C.cbl:154-159] [app/cbl/COUSR02C.cbl:231-233] [app/cbl/COUSR01C.cbl:172-173] |
| EP-8 | Batch jobs (`INTCALC`, `POSTTRAN`, `DUSRSECJ`, `DISCGRP`, `TRANFILE`, `COMBTRAN`, `CLOSEFIL`/`OPENFIL`) | Nothing in the repo: no RACF/ESM definition, no `USER=` on the JOB cards read, no application role | Everything - authorization lives in the z/OS security manager outside `app/` | ○ | [app/jcl/INTCALC.jcl:22-41] [app/jcl/POSTTRAN.jcl:23-42] [app/jcl/DUSRSECJ.jcl:58-73] |

---

## 3. Role x action matrix

Cell values: `allowed` = the action executes for that role; `routed` = the role reaches it by design through sign-on/menu routing; `no path` = no menu leads there but nothing refuses it; `bounced` = redirected to sign-on; `n/a` = not applicable. "Check" names the enforcement point(s) from section 2 that actually execute.

| # | Action (CICS tran / program or job) | Admin `A` | User `U` | Unknown type | Unauthenticated (`EIBCALEN = 0`) | Batch / scheduler | Check executed | Confidence | Anchors |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `CC00` sign-on (`COSGN00C`) | allowed | allowed | allowed | allowed - this IS the entry | n/a | EP-1 (credentials only) | ● | [app/csd/CARDDEMO.CSD:378-385] [app/cbl/COSGN00C.cbl:80-102] |
| 2 | `CC00` PF3 exit to native CICS | allowed | allowed | allowed | allowed | n/a | none (BR-060) | ● | [app/cbl/COSGN00C.cbl:88-90] |
| 3 | `CA00` admin menu (`COADM01C`) | routed | no path, allowed if reached with a commarea (no type test) | no path, allowed if reached | bounced when typed (`EIBCALEN = 0`); allowed with any non-empty commarea | n/a | EP-4 (`EIBCALEN` only), EP-5 | ● span (out of scope) | [app/cbl/COSGN00C.cbl:230-234] [app/cbl/COADM01C.cbl:86-94] [app/csd/CARDDEMO.CSD:327-334] |
| 4 | `CM00` main menu (`COMEN01C`) | no path (routing sends `A` to `CA00`), allowed if reached | routed | routed (treated as User) | bounced when typed; allowed with any non-empty commarea | n/a | EP-2, EP-5 | ● span (out of scope) | [app/cbl/COSGN00C.cbl:235-239] [app/cbl/COMEN01C.cbl:82-90] [app/csd/CARDDEMO.CSD:399-406] |
| 5 | Main-menu option 1 `CAVW` Account View (`COACTVWC`) | via `CM00` only, allowed | allowed (option type `'U'`) | allowed (EP-3 passes) | typed directly: program sets `CDEMO-USRTYP-USER` itself and proceeds | n/a | EP-3 (no effect), EP-5, EP-6 | ◐ (grep hit only) | [app/cpy/COMEN02Y.cpy:25-29] [app/cbl/COACTVWC.cbl:344] [app/csd/CARDDEMO.CSD:317-324] |
| 6 | Option 2 `CAUP` Account Update (`COACTUPC`) - writes `ACCOUNT-RECORD` incl. `ACCT-ACTIVE-STATUS`, limits, balance | via `CM00` only, allowed | allowed | allowed | typed directly: `SET CDEMO-USRTYP-USER TO TRUE`, `SET CDEMO-PGM-ENTER TO TRUE`, proceeds to the update screen | n/a | EP-3 (no effect), EP-5, EP-6 | ● span (out of scope) | [app/cpy/COMEN02Y.cpy:31-35] [app/cbl/COACTUPC.cbl:937-951] [app/cbl/COACTUPC.cbl:4066] [app/csd/CARDDEMO.CSD:306-314] |
| 7 | Option 3 `CCLI` Credit Card List (`COCRDLIC`) | via `CM00`, allowed | allowed | allowed | typed directly: `INITIALIZE CARDDEMO-COMMAREA`, `SET CDEMO-USRTYP-USER TO TRUE`, proceeds | n/a | EP-3 (no effect), EP-5, EP-6 | ● span (out of scope) | [app/cpy/COMEN02Y.cpy:37-41] [app/cbl/COCRDLIC.cbl:315-321] [app/csd/CARDDEMO.CSD:357-364] |
| 8 | Option 4 `CCDL` Credit Card View (`COCRDSLC`) | via `CM00`, allowed | allowed | allowed | typed directly: sets `CDEMO-USRTYP-USER` (grep) | n/a | EP-3 (no effect), EP-5, EP-6 | ◐ | [app/cpy/COMEN02Y.cpy:43-47] [app/cbl/COCRDSLC.cbl:326] [app/csd/CARDDEMO.CSD:347-354] |
| 9 | Option 5 `CCUP` Credit Card Update (`COCRDUPC`) - writes `CARD-RECORD` incl. `CARD-ACTIVE-STATUS` | via `CM00`, allowed | allowed | allowed | typed directly: sets `CDEMO-USRTYP-USER` (grep) | n/a | EP-3 (no effect), EP-5, EP-6 | ◐ | [app/cpy/COMEN02Y.cpy:49-53] [app/cbl/COCRDUPC.cbl:464] [app/cbl/COCRDUPC.cbl:1478] [app/csd/CARDDEMO.CSD:367-375] |
| 10 | Option 6 `CT00` Transaction List (`COTRN00C`) | via `CM00`, allowed | allowed | allowed | ○ program not read | n/a | EP-3 (no effect), EP-5 | ○ for direct entry | [app/cpy/COMEN02Y.cpy:55-59] [app/csd/CARDDEMO.CSD:419-426] |
| 11 | Option 7 `CT01` Transaction View (`COTRN01C`) | via `CM00`, allowed | allowed | allowed | ○ | n/a | EP-3 (no effect), EP-5 | ○ | [app/cpy/COMEN02Y.cpy:61-65] [app/csd/CARDDEMO.CSD:429-436] |
| 12 | Option 8 `CT02` Transaction Add (`COTRN02C`) - writes `TRAN-RECORD` online | via `CM00`, allowed | allowed - the `(Admin Only)` label is commented out and the type column is `'U'` | allowed | ○ | n/a | EP-3 (no effect), EP-5 | ● for the menu data, ○ for direct entry | [app/cpy/COMEN02Y.cpy:67-72] [app/csd/CARDDEMO.CSD:439-446] |
| 13 | Option 9 `CR00` Transaction Reports (`CORPT00C`) | via `CM00`, allowed | allowed | allowed | ○ | n/a | EP-3 (no effect), EP-5 | ○ | [app/cpy/COMEN02Y.cpy:74-78] [app/csd/CARDDEMO.CSD:409-416] |
| 14 | Option 10 `CB00` Bill Payment (`COBIL00C`) - mutates `ACCT-CURR-BAL` | via `CM00`, allowed | allowed | allowed | ○ | n/a | EP-3 (no effect), EP-5 | ○ | [app/cpy/COMEN02Y.cpy:80-84] [app/csd/CARDDEMO.CSD:337-344] |
| 15 | Option 11 Pending Authorization View (`COPAUS0C`) | via `CM00`, allowed if program installed | allowed if installed | allowed if installed | ○ | n/a | EP-3 (no effect); `EXEC CICS INQUIRE PROGRAM` installation check, `'is not installed...'` otherwise; no transaction for it in `CARDDEMO.CSD` | ● span for the check, ○ for the program | [app/cpy/COMEN02Y.cpy:86-90] [app/cbl/COMEN01C.cbl:147-168] |
| 16 | Admin option 1 `CU00` User List (`COUSR00C`) - reads `USRSEC` incl. types | routed via `CA00` | no path; allowed if reached (no role test found) | no path; allowed if reached | ○ (`EIBCALEN = 0` behaviour not read) | n/a | EP-4 (`EIBCALEN` only), EP-5, EP-7 | ◐ | [app/cpy/COADM02Y.cpy:26-29] [app/csd/CARDDEMO.CSD:449-456] |
| 17 | Admin option 2 `CU01` User Add (`COUSR01C`) - `EXEC CICS WRITE` to `USRSEC`, sets `SEC-USR-TYPE` from the screen | routed via `CA00` | no path; allowed if reached | no path; allowed if reached | ○ | n/a | EP-4, EP-5, EP-7; the type value is only checked non-blank (`SPACES OR LOW-VALUES`) | ◐ (spans) | [app/cpy/COADM02Y.cpy:31-34] [app/cbl/COUSR01C.cbl:142-147] [app/cbl/COUSR01C.cbl:154-159] [app/cbl/COUSR01C.cbl:240-247] [app/csd/CARDDEMO.CSD:459-466] |
| 18 | Admin option 3 `CU02` User Update (`COUSR02C`) - `EXEC CICS REWRITE`, can flip `SEC-USR-TYPE` `A`<->`U` and change `SEC-USR-PWD` | routed via `CA00` | no path; allowed if reached | no path; allowed if reached | ○ | n/a | EP-4, EP-5, EP-7 | ◐ (spans) | [app/cpy/COADM02Y.cpy:36-39] [app/cbl/COUSR02C.cbl:226-233] [app/cbl/COUSR02C.cbl:360-365] [app/csd/CARDDEMO.CSD:469-476] |
| 19 | Admin option 4 `CU03` User Delete (`COUSR03C`) - `EXEC CICS DELETE` on `USRSEC` | routed via `CA00` | no path; allowed if reached | no path; allowed if reached | ○ | n/a | EP-4, EP-5, EP-7 | ◐ (span) | [app/cpy/COADM02Y.cpy:41-44] [app/cbl/COUSR03C.cbl:307-310] [app/csd/CARDDEMO.CSD:479-486] |
| 20 | Admin options 5-6 Transaction Type List/Update, Maintenance (Db2) (`COTRTLIC`, `COTRTUPC`) | routed via `CA00`; `XCTL` to a program absent from `CARDDEMO.CSD` -> `HANDLE CONDITION PGMIDERR` | no path | no path | ○ | n/a | EP-4; CSD `DEFINE PROGRAM`/`TRANSACTION` for them not found in `app/csd/CARDDEMO.CSD` (◐ they may live in `app/app-transaction-type-db2/csd/CRDDEMOD.csd`, unassigned in the ledger) | ◐ | [app/cpy/COADM02Y.cpy:45-54] [app/cbl/COADM01C.cbl:77-79] [app/cbl/COADM01C.cbl:140-148] |
| 21 | `CDV1` "DEVELOPER TRANSACTION - 1" (`COCRDSEC`) | not in either menu | not in either menu | not in either menu | typed directly: `RESSEC(NO)`; program not read | n/a | EP-5 only | ● for the CSD, ○ for the program | [app/csd/CARDDEMO.CSD:388-396] [app/cpy/COMEN02Y.cpy:25-90] [app/cpy/COADM02Y.cpy:26-53] |
| 22 | Sign-off (PF3 on `CM00` / `CA00`) | allowed | allowed | allowed | n/a | n/a | none - drops the commarea (BR-075) | ● spans | [app/cbl/COMEN01C.cbl:96-98] [app/cbl/COADM01C.cbl:100-102] |
| 23 | `INTCALC` (`CBACT04C`): rewrites `ACCT-CURR-BAL`, zeroes cycle buckets, writes `SYSTRAN(+1)` | n/a | n/a | n/a | n/a | scheduled monthly (Control-M folder `MONTHLY-InterestCalculation`); no in-repo authorization | EP-8 (none) | ● schedule, ○ authorization | [app/scheduler/CardDemo.controlm:69] [app/jcl/INTCALC.jcl:22-41] |
| 24 | `POSTTRAN` (`CBTRN02C`): rewrites accounts, category balances, loads the transaction master | n/a | n/a | n/a | n/a | scheduled (CA7 job `POSTTRAN`, triggered after `CLOSEFIL`/`CBPAUP0J`); no in-repo authorization | EP-8 (none) | ● schedule, ○ authorization | [app/scheduler/CardDemo.ca7:70-78] [app/jcl/POSTTRAN.jcl:23-42] |
| 25 | `DUSRSECJ`: deletes and reseeds the whole credential store (ten users, password `PASSWORD`) | n/a | n/a | n/a | n/a | no scheduler entry found under `app/scheduler` (◐); no in-repo authorization | EP-8 (none) | ● effect, ○ who may run it | [app/jcl/DUSRSECJ.jcl:62-73] [app/jcl/DUSRSECJ.jcl:35-44] |
| 26 | `DISCGRP`: replaces the interest-rate table wholesale | n/a | n/a | n/a | n/a | Control-M folder `WEEKLY-DisclosureGroupsRefresh` wraps a `CLOSEFIL`/`OPENFIL` pair (◐ the `DISCGRP` job itself was not located in the export); no in-repo authorization | EP-8 (none) | ◐ schedule, ○ authorization | [app/scheduler/CardDemo.controlm:33] [app/jcl/DISCGRP.jcl:22-61] |
| 27 | `TRANFILE` / `TRANIDX` / `COMBTRAN` / `DALYREJS`: rebuild or reload the transaction master and its GDGs; `TRANFILE` issues `CEMT SET FIL(...) CLO/OPE` through SDSF | n/a | n/a | n/a | n/a | operator-level CICS commands from batch; no in-repo authorization | EP-8 (none) | ● JCL, ○ authorization | [app/jcl/TRANFILE.jcl:22-28] [app/jcl/TRANFILE.jcl:116-122] [app/jcl/COMBTRAN.jcl:41-49] |
| 28 | `CLOSEFIL` / `OPENFIL`: close and reopen CICS files (`TRANSACT`, `CCXREF`, `ACCTDAT`, `CXACAIX`, `USRSEC`) - while closed, every sign-on fails (BR-066) | n/a | n/a | n/a | affected: sign-on impossible during the window | scheduled daily / weekly / monthly | EP-8 (none) | ● | [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/OPENFIL.jcl:26-30] [app/scheduler/CardDemo.controlm:4] [app/scheduler/CardDemo.controlm:65] |

---

## 4. Flags for the anomaly hunt (class S2)

### (i) Divergence between persisted and runtime role data

| Finding | Detail | Confidence | Anchors |
|---|---|---|---|
| Copied once, trusted forever | `CDEMO-USER-TYPE` is set from `SEC-USR-TYPE` at sign-on and never re-read; the re-derivation lines in `COMEN01C` and `COUSR01C` are comments (BR-077). A `CU02` type change or a `CU03` deletion takes effect only at the next sign-on; a signed-on Admin whose record is deleted keeps `CA00` until PF3. | ◐ | [app/cbl/COSGN00C.cbl:227] [app/cbl/COMEN01C.cbl:181-182] [app/cbl/COUSR01C.cbl:172-173] [app/cbl/COUSR02C.cbl:231-233] [app/cbl/COUSR03C.cbl:307-310] |
| Unknown type = User | Routing tests only `CDEMO-USRTYP-ADMIN`; blank or any non-`A` byte goes to `COMEN01C` and is never rejected (BR-069). `CU01` stores whatever non-blank byte the screen provides. | ● routing, ◐ storage | [app/cbl/COSGN00C.cbl:230-240] [app/cbl/COUSR01C.cbl:142-147] [app/cbl/COUSR01C.cbl:158] |
| Inverted default in the only option check | `COMEN01C` denies when `CDEMO-USRTYP-USER AND option = 'A'`: an Unknown type is not `'U'` and would pass an admin-only option. Moot today (no option is `'A'`) but a latent hole. | ● | [app/cbl/COMEN01C.cbl:136-143] [app/cpy/COMEN02Y.cpy:93-98] |
| Runtime role fabricated by target programs | With `EIBCALEN = 0`, `COACTUPC` and `COCRDLIC` (and by search `COACTVWC`, `COCRDSLC`, `COCRDUPC`) execute `SET CDEMO-USRTYP-USER TO TRUE` without any `USRSEC` read: a "User" session exists with no persisted counterpart. | ● two spans, ◐ three grep hits | [app/cbl/COACTUPC.cbl:947] [app/cbl/COCRDLIC.cbl:320] [app/cbl/COACTVWC.cbl:344] [app/cbl/COCRDSLC.cbl:326] [app/cbl/COCRDUPC.cbl:464] |
| Attempted id leaks into the commarea | `CDEMO-USER-ID` receives the typed id before authentication (BR-070); after a failed attempt the commarea returned with `TRANSID('CC00')` carries an unauthenticated id next to an undefined `CDEMO-USER-TYPE`. | ● | [app/cbl/COSGN00C.cbl:132-134] [app/cbl/COSGN00C.cbl:98-102] |
| Persisted domain is unconstrained | `SEC-USR-TYPE PIC X(01)` has no level-88, no edit in `COSGN00C`, and only a non-blank edit in `CU01`/`CU02` spans read; the `A`/`U` domain exists only on the commarea copybook (BR-079). | ● | [app/cpy/CSUSR01Y.cpy:22] [app/cpy/COCOM01Y.cpy:26-28] [app/cbl/COUSR02C.cbl:204] |

### (ii) Actions with no check at all

| Finding | Detail | Confidence | Anchors |
|---|---|---|---|
| Menus accept any non-empty commarea | `COMEN01C` and `COADM01C` test `EIBCALEN = 0` only, then `MOVE DFHCOMMAREA(1:EIBCALEN) TO CARDDEMO-COMMAREA` (BR-076). A task reaching `CA00` with any commarea (from any program's `XCTL`, or a stale one) is treated as an authenticated administrator. | ● spans; ◐ exploitability | [app/cbl/COMEN01C.cbl:82-90] [app/cbl/COADM01C.cbl:86-94] |
| Admin menu never tests the role | Nothing in `COADM01C` compares `CDEMO-USER-TYPE`; the only protection of `CU00`-`CU03` is that `COSGN00C` routes non-`A` users to the other menu. | ● span (out of scope) | [app/cbl/COADM01C.cbl:86-94] [app/cbl/COADM01C.cbl:119-158] |
| Business-update transactions callable without sign-on | `CAUP` (account status, limits, balance) and `CCLI` handle `EIBCALEN = 0` by fabricating a User session (EP-6); `CCUP` (card status) by search. `RESSEC(NO)` means CICS does not compensate. | ● spans, ◐ grep | [app/cbl/COACTUPC.cbl:937-951] [app/cbl/COCRDLIC.cbl:315-321] [app/cbl/COCRDUPC.cbl:464] [app/csd/CARDDEMO.CSD:306-314] |
| User-administration programs have no role test | No `CDEMO-USRTYP-*` reference in `COUSR00C`-`COUSR03C` (search over `app/cbl`); `CU01` typed directly is ○ (entry path not read). | ◐ / ○ | [app/cbl/COUSR01C.cbl:172-173] [app/csd/CARDDEMO.CSD:459-466] |
| Developer transaction left installed | `CDV1` "DEVELOPER TRANSACTION - 1" -> `COCRDSEC`, `RESSEC(NO)`, `STATUS(ENABLED)`, reachable only by typing. | ● CSD, ○ program | [app/csd/CARDDEMO.CSD:388-396] |
| All 18 transactions `RESSEC(NO) CMDSEC(NO)` | No ESM resource or command security for any CardDemo transaction; `CONFDATA(NO)` on `CC00` exposes the clear-text password to trace/dump (BR-081). | ● | [app/csd/CARDDEMO.CSD:306-488] [app/csd/CARDDEMO.CSD:378-385] |
| Batch jobs: authorization outside the repo | `INTCALC`, `POSTTRAN`, `DUSRSECJ`, `DISCGRP`, `TRANFILE` (which issues CICS `CEMT` commands), `CLOSEFIL`/`OPENFIL` carry no authorization artefact under `app/`; who may submit them, and whether `DUSRSECJ` (credential reset with a shared default password) is restricted, is unknown. | ○ | [app/jcl/DUSRSECJ.jcl:35-44] [app/jcl/TRANFILE.jcl:22-28] [app/scheduler/CardDemo.ca7:70-78] |
| No authentication audit or lockout | Sign-on writes nothing (BR-073); unlimited attempts; distinct messages for unknown user vs wrong password allow enumeration (BR-065). | ● | [app/cbl/COSGN00C.cbl:72-257] [app/cbl/COSGN00C.cbl:247-251] |

### (iii) Menu option filtering is UI-side

| Finding | Detail | Confidence | Anchors |
|---|---|---|---|
| Two menu programs, two option tables | Admin vs User separation is achieved by routing to a different menu PROGRAM (`COADM01C` with `COADM02Y`, `COMEN01C` with `COMEN02Y`), i.e. by which list of options the screen shows. It is not a per-action authorization. | ● | [app/cbl/COSGN00C.cbl:230-240] [app/cpy/COADM02Y.cpy:24-53] [app/cpy/COMEN02Y.cpy:23-90] |
| The per-option type column exists but is all `'U'` | `CDEMO-MENU-OPT-USRTYPE PIC X(01)` is `'U'` for all 11 options; option 8's `'Transaction Add (Admin Only)'` label was replaced by `'Transaction Add'` (old label kept as comment). The server-side message `'No access - Admin Only option... '` is therefore unreachable. | ● | [app/cpy/COMEN02Y.cpy:29] [app/cpy/COMEN02Y.cpy:67-72] [app/cbl/COMEN01C.cbl:136-143] |
| Admin option table has no type column | `CDEMO-ADMIN-OPT` = number, name, program only; `COADM01C` dispatches any option `1..6` to its program. | ● | [app/cpy/COADM02Y.cpy:55-59] [app/cbl/COADM01C.cbl:140-148] |
| Option-range check does not stop dispatch | In `COMEN01C`, an invalid option number sets `WS-ERR-FLG` but the next `IF` still indexes `CDEMO-MENU-OPT-USRTYPE(WS-OPTION)` with the invalid value before `IF NOT ERR-FLG-ON` blocks the `XCTL`; `OCCURS 12` with 11 initialised entries. | ◐ | [app/cbl/COMEN01C.cbl:127-145] [app/cpy/COMEN02Y.cpy:93-98] |

---

## 5. Summary for the rewrite

- Persisted role: `SEC-USR-TYPE PIC X(01)` (`A`/`U` by seed only). Runtime role: `CDEMO-USER-TYPE` copied once at `CC00`. The single real authorization decision in the whole online path is the routing `IF CDEMO-USRTYP-ADMIN` in `COSGN00C` ● [app/cbl/COSGN00C.cbl:230-240]; everything after it trusts the commarea, and several business transactions can be entered with no commarea at all.
- 28 actions enumerated above: 22 online (18 CSD transactions + 2 Db2 admin options + `COPAUS0C` + sign-off), 6 batch families. Every online action is `RESSEC(NO) CMDSEC(NO)`; every batch action's authorization is ○.
