# CardDemo — C4 level 1: system context

> ## ▲ COVERAGE — READ THIS FIRST
>
> **Derived from 3 of the 15 analysis units. Partial by construction.**
>
> | | Units |
> |---|---|
> | **Excavated** (`●` permitted) | `interest-calculation`, `transaction-posting`, `authentication-and-session` |
> | **NOT excavated** (12) | `user-administration`, `menu-navigation`, `card-management`, `account-management`, `transaction-inquiry`, `bill-payment`, `customer-data-management`, `transaction-type-reference`, `authorization-processing`, `statements`, `reporting`, `batch-orchestration` |
>
> Unexcavated areas are drawn explicitly as known-but-unanalysed. Anything
> about them is `◐` or `○`, never `●`. **Regenerate when excavation completes.**

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

---

## 1. Actors — where each one comes from

**No persona is invented.** Every actor below is a role or an external party
that appears in the source.

| Actor | Evidence | Conf. |
|---|---|---|
| **Administrator** — a security record whose `SEC-USR-TYPE` is `'A'`; five such rows are seeded, and the byte is the only authorisation input of the sign-on | [app/jcl/DUSRSECJ.jcl:35-39], [app/cpy/COCOM01Y.cpy:27], [app/cbl/COSGN00C.cbl:230-234] | `●` |
| **Regular user** — a security record whose `SEC-USR-TYPE` is `'U'`; five such rows are seeded. Note that the code routes *every non-`'A'` value* here, not only `'U'` | [app/jcl/DUSRSECJ.jcl:40-44], [app/cpy/COCOM01Y.cpy:28], [app/cbl/COSGN00C.cbl:236-239] | `●` |
| **Batch operator / job scheduler** — submits the batch jobs. Two scheduler definitions exist for this estate, a CA-7 job listing and a Control-M folder | [app/scheduler/CardDemo.ca7:18-48], [app/scheduler/CardDemo.controlm:3-30] | `◐` unit not excavated |
| **Daily transaction feed source** — the producer of `AWS.M2.CARDDEMO.DALYTRAN.PS`. The posting job consumes it `DISP=SHR`; nothing in the repository creates it | [app/jcl/POSTTRAN.jcl:30-31] | `○` producer unknown |
| **Authorization requester (MQ)** — the authorization application opens a request queue and replies with `MQPUT1` | [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:255-262], [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:758] | `◐` unit not excavated |

`○` **No other external party is evidenced.** There is no HTTP endpoint, no web
service, no file-transfer partner and no print destination proven in the
excavated set. A `FTPJCL.JCL` and a `TXT2PDF1.JCL` member exist but are listed
as unassigned residue in `retrospec/ledger/units.json` and are unread.

---

## 2. Diagram

```mermaid
C4Context
    title CardDemo - System Context (3 of 15 units excavated)
    Person(admin, "Administrator", "SEC-USR-TYPE = 'A' [app/cpy/COCOM01Y.cpy:27]")
    Person(user, "Regular user", "any SEC-USR-TYPE other than 'A' [app/cbl/COSGN00C.cbl:236]")
    Person(operator, "Batch operator / scheduler", "CA-7 and Control-M definitions exist [app/scheduler/CardDemo.controlm:3-30]")
    System_Ext(feed, "Daily transaction feed source", "GAP: producer of DALYTRAN.PS is unknown [app/jcl/POSTTRAN.jcl:30-31]")
    System_Ext(mqreq, "Authorization requester", "INFERRED: MQ request/reply, unit not excavated [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262]")
    System(carddemo, "CardDemo", "Credit-card servicing: CICS online screens plus JCL batch over a shared VSAM estate")
    Rel(admin, carddemo, "Signs on, reaches the admin menu", "3270 / CICS transaction CC00 then XCTL COADM01C")
    Rel(user, carddemo, "Signs on, reaches the main menu", "3270 / CICS transaction CC00 then XCTL COMEN01C")
    Rel(operator, carddemo, "Submits and sequences the batch jobs", "JES2 / JCL")
    Rel(feed, carddemo, "Supplies the daily transaction file", "Sequential dataset DALYTRAN.PS")
    Rel(mqreq, carddemo, "Requests an authorization decision", "IBM MQ request queue, reply by MQPUT1")
```

---

## 3. What the diagram asserts, with anchors

1. `●` The only proven entry into the online half is transaction `CC00` driving
   `COSGN00C`; on success it hands control on by `XCTL`, never returning
   [app/cbl/COSGN00C.cbl:230-239], [app/csd/CARDDEMO.CSD:378-380].
2. `●` The role fork is a single-byte comparison against `'A'`; everything else
   falls to the regular-user path [app/cbl/COSGN00C.cbl:230-240].
3. `●` The batch half takes no interactive input at all: the posting program has
   no `LINKAGE SECTION` and no `PROCEDURE DIVISION USING`
   [app/cbl/CBTRN02C.cbl:193], and the interest program takes only a date
   string from the JCL `PARM` [app/cbl/CBACT04C.cbl:175-178],
   [app/jcl/INTCALC.jcl:22].
4. `○` The system has no proven outbound integration in the excavated set. The
   only external call in any excavated program is the Language Environment
   abend service [app/cbl/CBTRN02C.cbl:711], [app/cbl/CBACT04C.cbl:632].
5. `◐` The MQ edge is drawn from declaration-level evidence only
   [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:255-262]; its protocol,
   payload and error semantics are `○` until `authorization-processing` is
   excavated.
