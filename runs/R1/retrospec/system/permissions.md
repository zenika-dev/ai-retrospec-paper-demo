# CardDemo — permissions, roles and enforcement points

> ## ▲ COVERAGE — READ THIS FIRST
>
> **Derived from 3 of the 15 analysis units. Partial by construction — and this
> file is the one where that matters most.**
>
> | | Units |
> |---|---|
> | **Excavated** (`●` permitted) | `interest-calculation`, `transaction-posting`, `authentication-and-session` |
> | **NOT excavated** (12) | `user-administration`, `menu-navigation`, `card-management`, `account-management`, `transaction-inquiry`, `bill-payment`, `customer-data-management`, `transaction-type-reference`, `authorization-processing`, `statements`, `reporting`, `batch-orchestration` |
>
> **Exactly one of the three excavated units is online**, and it is the sign-on
> program alone — nine files, one program, no CSD, PCT, PPT or FCT definition
> [app/cbl/COSGN00C.cbl:23]. Two of the twelve unexcavated units,
> **`authorization-processing`** and **`user-administration`**, almost certainly
> carry enforcement this matrix cannot yet see.
>
> **A 9-file packet cannot prove a system-wide absence.** Every claim below is
> scoped to a named unit. "No check exists" in this file always means "no check
> exists **in these files**", never "the system has none". Any statement about
> later screens, other entry paths or the rest of the estate is `◐` or `○`,
> never `●`.
> **Regenerate when excavation completes.**

`●` CONFIRMED · `◐` INFERRED · `○` GAP. Field names, PIC clauses and literals are
verbatim. Rule ids are the `BR-NNN` of `retrospec/system/rules.md`.

---

## 1. The persisted role field

| Property | Value | Anchor | Conf. |
|---|---|---|---|
| Field | `SEC-USR-TYPE` | [app/cpy/CSUSR01Y.cpy:22] | `●` |
| Declaration | **`PIC X(01)`** — a single unsigned byte | [app/cpy/CSUSR01Y.cpy:22] | `●` |
| Record | `SEC-USER-DATA`, 80 bytes fixed, offset 56 (9th-to-last byte before the 23-byte filler) | [app/cpy/CSUSR01Y.cpy:17-23] | `●` |
| Physical home | CICS file `'USRSEC  '`, inferred to be `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, `KEYS(8,0)`, `RECORDSIZE(80,80)` | [app/cbl/COSGN00C.cbl:39], [app/jcl/DUSRSECJ.jcl:64-66] | `◐` mapping (no FCT/CSD in the packet, Q-17) |
| Domain declared **on the field** | **none** — `SEC-USR-TYPE` carries no level-88 of its own; the only enumeration of its domain lives on the consumer side | [app/cpy/CSUSR01Y.cpy:22], [app/cpy/COCOM01Y.cpy:26-28] | `●` |
| Values in the seeded data | `'A'` on `ADMIN001`-`ADMIN005`; `'U'` on `USER0001`-`USER0005`. Exactly two distinct values, five records each | [app/jcl/DUSRSECJ.jcl:35-44] | `●` |
| Maintenance path | only the bulk reload of `DUSRSECJ`; no program in the packet writes a user record | [app/jcl/DUSRSECJ.jcl:80-88], [app/cbl/COSGN00C.cbl:211-219] | `●` |

`●` **There is no second permission dimension anywhere in the persisted data**:
no group, no entitlement list, no per-function flag, no scope — **one byte per
user is the whole persisted authorisation model** as excavated
[app/cpy/CSUSR01Y.cpy:17-23], [app/jcl/DUSRSECJ.jcl:35-44].
`○` Scoped to these nine files: `user-administration` (unexcavated) may maintain
further attributes on this same record or elsewhere.

`●` The seeded population is ten records, all sharing the clear-text password
`'PASSWORD'` held in a source-controlled job (BR-036)
[app/jcl/DUSRSECJ.jcl:34-45], and running `DUSRSECJ` replaces the **entire** user
population with exactly those ten (BR-035) [app/jcl/DUSRSECJ.jcl:80-88].

---

## 2. Enforcement points

### 2.1 The one authorisation decision

`●` Exactly **one** authorisation decision exists in the excavated set.

| # | Enforcement point | Anchor | What it gates | Conf. |
|---|---|---|---|---|
| **E1** | `IF CDEMO-USRTYP-ADMIN` … `XCTL 'COADM01C'` / `ELSE XCTL 'COMEN01C'` | [app/cbl/COSGN00C.cbl:230-240] | **which program receives control after a successful sign-on — nothing else** | `●` |

> ### ⚠ `●` E1's `ELSE` arm **grants**, it does not deny.
>
> The fork is binary and both arms are a transfer of control. The `ELSE` arm
> `XCTL`s to `'COMEN01C'` for **any** `SEC-USR-TYPE` byte that is not `'A'` —
> `'U'`, spaces, low-values, or an unrecognised code alike
> [app/cbl/COSGN00C.cbl:236-239]. The declared level-88
> `CDEMO-USRTYP-USER VALUE 'U'` is **never referenced**, so an unknown role is
> not detected [app/cpy/COCOM01Y.cpy:26-28], [app/cbl/COSGN00C.cbl:72-257].
>
> `●` **There is no path in this program on which an authenticated user is
> turned away for lack of a role.** The default is **fail-open**: a corrupted,
> blank or future role byte yields regular-user access rather than a refusal
> (BR-022). Every other failure in the unit denies and re-prompts (BR-026); the
> role fork is the one decision with no denial branch.

### 2.2 Authentication gates (not authorisation)

| # | Gate | Anchor | What it gates | Conf. |
|---|---|---|---|---|
| A1 | presence checks on user id / password | [app/cbl/COSGN00C.cbl:117-130] | whether the security file is read at all, via `WS-ERR-FLG` [app/cbl/COSGN00C.cbl:138-140] (BR-008, BR-009, BR-019) | `●` |
| A2 | keyed `READ` on `'USRSEC  '`, `RESP` evaluated | [app/cbl/COSGN00C.cbl:211-221] | existence of the identity; `WHEN OTHER` denies with one generic message — the unit fails **closed** here (BR-026) | `●` |
| A3 | `IF SEC-USR-PWD = WS-USER-PWD` | [app/cbl/COSGN00C.cbl:223] | the single credential decision, and **the only gateway to E1** (BR-014) | `●` |

`●` **No external security manager participates**: no `EXEC CICS QUERY SECURITY`,
`SIGNON`, `VERIFY PASSWORD` or any other ESM call appears anywhere in the program
[app/cbl/COSGN00C.cbl:72-257]. Authorisation is entirely application-implemented
over a VSAM record, and the credential itself is stored and compared as readable
text (BR-015) [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:223].

`●` A3 has no rate limit, no lockout and no threshold, and leaves no trace of
either success or failure (BR-024, BR-025) [app/cbl/COSGN00C.cbl:98-102],
[app/cbl/COSGN00C.cbl:72-257], [app/cpy/CSUSR01Y.cpy:17-23]. `●` It also reports
whether a user id exists, through two distinguishable messages (BR-023)
[app/cbl/COSGN00C.cbl:242], [app/cbl/COSGN00C.cbl:247-249].

### 2.3 Enforcement points in the two batch units: none

`●` **`interest-calculation` contains no role check, no authorisation gate and no
caller identity of any kind.** Scoped to `CBACT04C`, `INTCALC`, `DISCGRP`:
- `●` `CBACT04C` is a batch program entered only from JCL
  (`//STEP15 EXEC PGM=CBACT04C,PARM='2022071800'`), with
  `PROCEDURE DIVISION USING EXTERNAL-PARMS` as its only entry point
  [app/jcl/INTCALC.jcl:22], [app/cbl/CBACT04C.cbl:175-180];
- `●` the only external `CALL` in the program is the abend service `CEE3ABD`;
  there are no CICS commands, no SQL, no MQ verbs and no call to another
  application program [app/cbl/CBACT04C.cbl:628-632],
  [app/cbl/CBACT04C.cbl:180-648];
- `●` no user, role or security entity is read: the five files opened are the
  balance file, the cross-reference, the account master, the disclosure-group
  table and the transaction output — no security file, no `SEC-USR-TYPE`, no
  commarea [app/cbl/CBACT04C.cbl:28-56], [app/cbl/CBACT04C.cbl:182-186];
- `●` the only inputs that steer behaviour are the JCL PARM (`PARM-DATE`, and
  `PARM-LENGTH` which is never examined) and the contents of those five files
  [app/cbl/CBACT04C.cbl:176-178], [app/cbl/CBACT04C.cbl:476-479];
- `●` no eligibility or status gate stands in for authorisation either:
  `ACCT-ACTIVE-STATUS` and `ACCT-CREDIT-LIMIT` are never examined (BR-056)
  [app/cpy/CVACT01Y.cpy:6], [app/cpy/CVACT01Y.cpy:8].

`●` **`transaction-posting` likewise contains none.** Scoped to `CBTRN01C`,
`CBTRN02C` and the five jobs `COMBTRAN`, `DALYREJS`, `POSTTRAN`, `TRANFILE`,
`TRANIDX`:
- `●` both programs are pure batch: each is invoked only by `EXEC PGM=`, has no
  `LINKAGE SECTION` and no `PROCEDURE DIVISION USING`, so no identity, role or
  authority token is ever passed in [app/cbl/CBTRN02C.cbl:193],
  [app/cbl/CBTRN01C.cbl:154], [app/jcl/POSTTRAN.jcl:23];
- `●` neither issues a single CICS, DB2 or MQ verb; the only external call in
  either is `CALL 'CEE3ABD'` [app/cbl/CBTRN02C.cbl:711],
  [app/cbl/CBTRN01C.cbl:473];
- `●` no user-security copybook or record is included, and no user, role or
  entitlement dataset appears in any DD of any job [app/jcl/POSTTRAN.jcl:28-42],
  [app/cbl/CBTRN02C.cbl:29-61], [app/cbl/CBTRN01C.cbl:29-62];
- `●` the account's own status field, the closest thing to an authorisation flag
  on the data, is never referenced (BR-083) [app/cpy/CVACT01Y.cpy:6],
  [app/cbl/CBTRN02C.cbl:193-727].

**Both batch units mutate money with no application-level authorisation
whatsoever** — the interest run rewrites `ACCT-CURR-BAL` on every account
[app/cbl/CBACT04C.cbl:352], the poster moves three balances per transaction
[app/cbl/CBTRN02C.cbl:440-442]. `●` That absence is stated **for those two units
only**. `○` It says nothing about the online estate, where
`authorization-processing` is an unexcavated unit.

---

## 3. Runtime representation vs the persisted one

| | Persisted | Runtime |
|---|---|---|
| Name | `SEC-USR-TYPE` | `CDEMO-USER-TYPE` |
| Declaration | `PIC X(01)` [app/cpy/CSUSR01Y.cpy:22] | `PIC X(01)` [app/cpy/COCOM01Y.cpy:26] |
| Domain | none declared | `88 CDEMO-USRTYP-ADMIN VALUE 'A'`, `88 CDEMO-USRTYP-USER VALUE 'U'` [app/cpy/COCOM01Y.cpy:27-28] |
| Carrier | `SEC-USER-DATA` in the security file | `CARDDEMO-COMMAREA` / `CDEMO-GENERAL-INFO`, passed **by value** on `XCTL` [app/cbl/COSGN00C.cbl:233], [app/cbl/COSGN00C.cbl:238] |
| Set | by the batch reload only [app/jcl/DUSRSECJ.jcl:80-88] | `MOVE SEC-USR-TYPE TO CDEMO-USER-TYPE`, success path only [app/cbl/COSGN00C.cbl:227] |

**Five divergences, each a finding:**

1. `●` **The value is copied verbatim and unvalidated.** The `MOVE` at
   [app/cbl/COSGN00C.cbl:227] performs no domain check, so **any byte the
   security record happens to hold becomes the runtime role** — and by E1
   anything that is not `'A'` is regular-user access
   [app/cbl/COSGN00C.cbl:230-240] (BR-022).
2. `●` **The domain is asserted at the consumer, not at the source.** The only
   enumeration of the role's legal values is the pair of level-88s on the
   commarea [app/cpy/COCOM01Y.cpy:26-28]; the persisted field carries none
   [app/cpy/CSUSR01Y.cpy:22]. Half of that enumeration
   (`CDEMO-USRTYP-USER VALUE 'U'`) is declared and **never referenced** by this
   program [app/cpy/COCOM01Y.cpy:28], [app/cbl/COSGN00C.cbl:72-257].
3. `●` **The runtime identity is unprotected data.** `CDEMO-USER-ID` and
   `CDEMO-USER-TYPE` travel as plain fields in a commarea with no token, no
   signature, no timestamp and no expiry [app/cpy/COCOM01Y.cpy:19-31],
   [app/cbl/COSGN00C.cbl:226-227] (BR-038).
4. `●` **The identity field diverges from the role field in timing.**
   `CDEMO-USER-ID` is written from raw screen input *before* verification
   [app/cbl/COSGN00C.cbl:132-134] and re-written after it
   [app/cbl/COSGN00C.cbl:226], whereas `CDEMO-USER-TYPE` is written only on the
   success path [app/cbl/COSGN00C.cbl:227]. On every failure turn the commarea
   returned to CICS therefore carries an **attempted user id with no role**
   (BR-027).
5. `●` **Mitigation, on the inbound side only.** Because the commarea is declared
   in WORKING-STORAGE and the LINKAGE view is never referenced, no inbound value
   can pre-set either field **inside `COSGN00C`** [app/cbl/COSGN00C.cbl:48],
   [app/cbl/COSGN00C.cbl:64-67], [app/cbl/COSGN00C.cbl:80] (BR-028). `○` This
   says nothing about what a *downstream* program does with a commarea that did
   not come from here.

`◐` A further exposure sits between authentication and authorisation: if the
`XCTL` to the target program fails, the task abends **after** the session
identity has been built, leaving an authenticated identity in a dying task with
no audit trace of either event (BR-034) [app/cbl/COSGN00C.cbl:231-234],
[app/cbl/COSGN00C.cbl:236-239], [app/cbl/COSGN00C.cbl:224-228].

---

## 4. Role × action matrix

### 4.1 Online — unit `authentication-and-session`

| Action | Role required | Enforced at | Anchor | Conf. |
|---|---|---|---|---|
| Reach the sign-on screen `'CC00'` and read `APPLID` / `SYSID` off it | **none** (pre-authentication) | nowhere | [app/cbl/COSGN00C.cbl:80-83], [app/cbl/COSGN00C.cbl:198-204] | `●` |
| Submit credentials; probe whether a user id exists | **none** | nowhere | [app/cbl/COSGN00C.cbl:110-130], [app/cbl/COSGN00C.cbl:247-249] | `●` |
| Obtain a session context carrying an identity and a role | correct password for an existing id | A2 + A3 | [app/cbl/COSGN00C.cbl:222-223] | `●` |
| Enter `'COADM01C'` (administrator program) | `SEC-USR-TYPE = 'A'` | E1 | [app/cbl/COSGN00C.cbl:230-234] | `●` |
| Enter `'COMEN01C'` (main menu) | **any other byte**, including unknown, blank or low-values | E1 `ELSE` arm — a grant, not a refusal | [app/cbl/COSGN00C.cbl:236-239] | `●` |
| Retry after a failure, unlimited and unthrottled | none | nowhere | [app/cbl/COSGN00C.cbl:98-102] | `●` |
| Run `DUSRSECJ` and **rewrite the whole user population** | **not expressed in the artifact at all** — the JCL carries no authorisation construct, only `NOTIFY=&SYSUID` | nowhere in the packet | [app/jcl/DUSRSECJ.jcl:1-2], [app/jcl/DUSRSECJ.jcl:80-88] | `●` |

### 4.2 Batch — units `interest-calculation` and `transaction-posting`

| Action | Role required | Enforced at | Anchor | Conf. |
|---|---|---|---|---|
| Run `INTCALC`: accrue interest on every account, rewrite `ACCT-CURR-BAL`, zero both cycle buckets | **none in the application** | nowhere in the unit | [app/jcl/INTCALC.jcl:22], [app/cbl/CBACT04C.cbl:352], [app/cbl/CBACT04C.cbl:353-354] | `●` |
| Run `DISCGRP`: replace the entire interest-rate table | **none in the application** | nowhere in the unit | [app/jcl/DISCGRP.jcl:22-28], [app/jcl/DISCGRP.jcl:54-61] | `●` |
| Run `POSTTRAN`: validate and post a day's transactions, moving three balances each | **none in the application** | nowhere in the unit | [app/jcl/POSTTRAN.jcl:23], [app/cbl/CBTRN02C.cbl:440-442] | `●` |
| Run `COMBTRAN`: reload the transaction master from a sort of backup + `SYSTRAN` | **none in the application** | nowhere in the unit | [app/jcl/COMBTRAN.jcl:22-37], [app/jcl/COMBTRAN.jcl:41-48] | `●` |
| Run `TRANFILE`: close the CICS files, delete, redefine and reseed the transaction master | **none in the application**; the submitter must additionally be entitled to issue CICS master-terminal commands against region `CICSAWSA` through `PGM=SDSF` — an **infrastructure** entitlement, not an application role check | nowhere in the unit | [app/jcl/TRANFILE.jcl:22-28], [app/jcl/TRANFILE.jcl:116-122] | `●` |
| Run `TRANIDX`: define and build the alternate index | **none in the application** | nowhere in the unit | [app/jcl/TRANIDX.jcl:22-54] | `●` |

`◐` For both batch units the only enforcement boundaries that exist are
**operational, not application-level**, and none of them is expressed in code the
units own: who may submit the jobs, and the dataset-level authority over
`AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`, `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` and the
transaction clusters.
`○` Neither job carries a scheduler definition, an approval step, a PROC, a run
book or a RACF/dataset-profile reference in these files, so the actual
enforcement point **is not determinable** from the excavated set
[app/jcl/INTCALC.jcl:22-41], [app/jcl/DISCGRP.jcl:22-61],
[app/jcl/POSTTRAN.jcl:1-42].
`●` Dataset-level allocation is the only serialisation present, and it is
permissive: every mutated VSAM cluster is allocated `DISP=SHR`, so the posting
job has no dataset-level exclusivity against a concurrently-open CICS region
[app/jcl/POSTTRAN.jcl:39-42]; `TRANFILE` shows the contrasting, stricter pattern
[app/jcl/TRANFILE.jcl:22-28], and `POSTTRAN` does not.
`◐` `SHAREOPTIONS(2 3)` on the cluster is what lets the posting job's load open
proceed while CICS may hold the file open [app/jcl/TRANFILE.jcl:55].

---

## 5. Actions lacking any check — honestly scoped

`●` **Inside the `authentication-and-session` packet**, the following have no
permission check of any kind:

- reaching the sign-on screen and reading the region identity off it (BR-032)
  [app/cbl/COSGN00C.cbl:198-204];
- making unlimited, unthrottled, unrecorded credential attempts (BR-024)
  [app/cbl/COSGN00C.cbl:98-102];
- running the job that replaces every user record (BR-035)
  [app/jcl/DUSRSECJ.jcl:80-88] — dataset-level protection, if any, would live in
  an external security product **not represented here**.

`●` **Inside `interest-calculation`**, no check gates accruing interest on every
account in the file, rewriting each `ACCT-CURR-BAL`, or zeroing every account's
cycle buckets [app/cbl/CBACT04C.cbl:352], [app/cbl/CBACT04C.cbl:353-354]; and no
eligibility gate stands in for one — closed and inactive accounts accrue
identically (BR-056) [app/cpy/CVACT01Y.cpy:6].

`●` **Inside `transaction-posting`**, no check gates posting a day's
transactions, and every business rule in that unit is enforced **against data
only, never against an actor** [app/cbl/CBTRN02C.cbl:440-442],
[app/cbl/CBTRN02C.cbl:193-727]. Its matrix row is therefore *"batch,
unauthenticated, no application-level authorisation"*. `◐` Any rewrite that
exposes this posting logic through a service interface introduces an
authorisation surface that has **no legacy counterpart to port**.

### 5.1 Rate-change governance — audit-sensitive and ungated in the application

`▲` Rate changes are the audit-sensitive action of the interest unit and are
equally ungated inside the application. `DISCGRP` replaces the whole table with
`SET MAXCC = 0` swallowing the delete's return code (BR-067)
[app/jcl/DISCGRP.jcl:22-28], [app/jcl/DISCGRP.jcl:54-61], and `●` the
`DIS-GROUP-RECORD` layout carries **no effective date, no expiry date and no
version field** — key is group + type + category, payload is the rate plus filler
— so a rate change leaves no audit trail and a past period cannot be recomputed
[app/cpy/CVTRA02Y.cpy:4-10]. (This paragraph owns the reference-data governance
gap formerly filed as fragment rule `R-INT-31`; see Appendix A.1 of
`retrospec/system/rules.md`. The open question "How are rate changes dated,
approved and audited…" is unchanged.)

`●` A second ungated consequence sits beside it: because every seeded account is
priced through `DEFAULT` (BR-047), **whoever edits the seventeen `DEFAULT` rows of
the flat file reprices the entire portfolio**, and the seventeen `A000000000`
rows are inert [app/data/ASCII/discgrp.txt:1-17],
[app/data/ASCII/discgrp.txt:18-34], [app/data/ASCII/acctdata.txt:1-50].

### 5.2 Data exposure with no gate in front of it

| Exposure | Anchor | Conf. |
|---|---|---|
| Every password is readable by anyone who can read the security file or the set-up job — plain `PIC X(08)`, no hash, no salt (BR-015, BR-036) | [app/cpy/CSUSR01Y.cpy:21], [app/jcl/DUSRSECJ.jcl:35-44] | `●` |
| The CICS region and system names are shown pre-authentication (BR-032) | [app/cbl/COSGN00C.cbl:198-204] | `●` |
| The full unmasked card number is echoed to SYSOUT by the verification pass (BR-123) | [app/cbl/CBTRN01C.cbl:168], [app/cbl/CBTRN01C.cbl:181], [app/cbl/CBTRN01C.cbl:236] | `●` |
| Credentials are re-transmitted in the outbound data stream on every error redraw — not displayed, but present in the device buffer (BR-029) | [app/cbl/COSGN00C.cbl:151-157], [app/cpy-bms/COSGN00.CPY:85] | `◐` |
| No sign-on, successful or failed, is recorded anywhere (BR-025) | [app/cbl/COSGN00C.cbl:72-257], [app/cpy/CSUSR01Y.cpy:17-23] | `●` |

These are stated as facts about the as-built system, for the anomaly class S2
enforcement-point inventory. No exploitation procedure is given or implied.

---

## 6. Scope discipline — what this matrix cannot establish

`○` The excavated set holds **one** online program and **no** CSD, PCT, PPT or
FCT definition [app/cbl/COSGN00C.cbl:23]. Therefore:

- `○` **Whether `'COADM01C'`, `'COMEN01C'` or any later screen re-validates
  `CDEMO-USER-TYPE` is unknown** — neither program is in the excavated files
  [app/cbl/COSGN00C.cbl:232], [app/cbl/COSGN00C.cbl:237]. E1 may be the only
  check in the application, or the first of many; **nothing here decides it**
  (Q-13 / `Q-061`).
- `○` **Whether a protected function can be reached without passing through
  `COSGN00C`** — by typing another transaction id at the terminal, or by an
  `XCTL`/`LINK` from elsewhere — is likewise undetermined: that depends on CICS
  transaction definitions and on the target programs' own entry checks, none of
  which are in the excavated set.
- `◐` What **is** anchored is the *shape* of the exposure if no downstream check
  exists: the entire authorisation state is **one byte in a by-value commarea**
  that no later program is obliged to re-derive [app/cpy/COCOM01Y.cpy:26-28],
  [app/cbl/COSGN00C.cbl:227], [app/cbl/COSGN00C.cbl:233],
  [app/cbl/COSGN00C.cbl:238]; and `COSGN00C` itself ignores any commarea handed
  to it [app/cbl/COSGN00C.cbl:64-67], [app/cbl/COSGN00C.cbl:80], so a caller that
  re-drove the sign-on screen with an identity already in its commarea would get
  that commarea back only in its own storage, not through this program.
- `◐` **Claims of the form "the application has no authorisation checks beyond
  the sign-on fork" are `◐` at best and must never be stated as `●`** until the
  remaining online programs are excavated. Two of the twelve unexcavated units —
  **`authorization-processing`** and **`user-administration`** — are named
  precisely for functions that would carry enforcement, and a third,
  `menu-navigation`, sits directly behind E1's two targets. Every `●` in this
  file is bounded by the named unit it cites.
- `○` Whether any program outside the nine authentication files **writes**
  `USRSEC` (for instance a user-maintenance screen reached through `'COADM01C'`)
  cannot be determined here [app/jcl/DUSRSECJ.jcl:80-88],
  [app/cbl/COSGN00C.cbl:211-219].

---

## 7. Consequences a rewrite must decide

`●` **Preserve:** BR-014 (exact 8-byte credential equality), BR-021 (admin
routing on `'A'`), BR-026 (deny on any security-file error), BR-028 (no inbound
trust), BR-017 (the eight-byte credential width — but re-enforced **in the
application**, because the 3270 is what enforces it today and a longer input
field over `PIC X(08)` storage silently truncates instead of rejecting).

`●` **Fix rather than inherit:** BR-022 (**fail-open on an unknown role** — the
single most consequential line in this file), BR-015 (clear-text storage and
comparison), BR-023 (enumeration oracle), BR-024 (no lockout or throttle), BR-025
(no audit), BR-029 (credentials re-transmitted on error), BR-032
(pre-authentication disclosure), BR-036 (shared clear-text seeded credentials),
BR-038 (no session lifetime or integrity), BR-018 (no password policy of any kind
— **no legacy counterpart to port**, the rewrite must supply one), BR-034 (the
post-authentication transfer failure that abends with an identity already built).

`●` **Decide explicitly, in either direction:** BR-010 and BR-016 (the
eight-underscore `INITIAL` and the effective exactly-8 password length), BR-012
(case folding), BR-031 (the pre-filled retry).

`●` **Dual — resolve both halves together, never one:** BR-030 (the 160-byte
commarea on every `RETURN`). Keep the pseudo-conversation as it is, and fix
BR-029 by clearing the credential fields before each resend — **not** by
shortening or dropping the commarea, which would invert BR-029 and BR-031 without
contradicting any rule.

`◐` **Supply, with no legacy counterpart to port:** any authorisation check on
the batch money paths. Both batch units move money with no actor, no identity and
no entitlement anywhere in the code they own; a rewrite that exposes either
through an API is creating that surface from nothing.
