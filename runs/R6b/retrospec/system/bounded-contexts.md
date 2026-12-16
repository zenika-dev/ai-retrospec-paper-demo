# Bounded contexts — CardDemo (AS-IS, Lens 3)

Basis: excavated units `authentication-and-session`, `interest-calculation`,
`transaction-posting` (`retrospec/units/<unit>/{analysis,entities,data-dictionary}.md`)
and the frozen decomposition `retrospec/ledger/units.json` (15 domain units).
Non-excavated units contribute their `units.json` purpose only; claims about
them that exceed that purpose are marked ○.

## 1. Context map

| Context | Units | Rationale | Status |
|---|---|---|---|
| Authentication & Authorization | `authentication-and-session`, `user-administration`, `menu-navigation` | Sign-on/credential check against the USRSEC KSDS plus the admin/user menu programs it XCTLs into; the commarea is their shared session object | ● excavated / ○ not |
| Customer & Card Administration | `customer-data-management`, `card-management` | Customer master, card master and card→account cross-reference, plus corpus import/export | ○ not |
| Account & Interest | `account-management`, `interest-calculation` | Account master (ACCTDATA KSDS) and monthly accrual against the disclosure-group rate table | ● excavated / ○ not |
| Transactions | `transaction-posting`, `transaction-inquiry`, `authorization-processing`, `bill-payment`, `statements` | Daily validation/posting to balances and the transaction master, and everything that reads or originates transactions | ● excavated / ○ not |
| Reference Data & Reporting | `transaction-type-reference`, `reporting` | Code-table data (DB2) consumed by the transaction flows, and read-only printing of transactions and category balances | ○ not |
| Batch Orchestration | `batch-orchestration` | Job scheduling, CSD/CICS resource definitions, wait-step utilities tying the batch units into a cycle | ○ not |

All 15 units of `retrospec/ledger/units.json` are assigned; three contexts
are fully or partially excavated (marked ●).

## 2. Shared kernel

Entities physically shared across contexts. Both sides of each touch are
anchored.

1. **Account record** (`ACCOUNT-RECORD` / `FD-ACCTFILE-REC`,
   `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`) — the account master, the single
   money-truth. Written (balance move + cycle-counter reset) by
   transaction-posting `CBTRN02C`
   [app/cbl/CBTRN02C.cbl:547-559] and by interest-calculation `CBACT04C`
   (interest accrual + cycle-counter reset, `REWRITE`)
   [app/cbl/CBACT04C.cbl:352-356]; read by both
   [app/cbl/CBTRN02C.cbl:395], [app/cbl/CBACT04C.cbl:373-376]. The owning
   context (account-management) is not excavated; the account fields used
   (`ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`,
   `ACCT-GROUP-ID`, `ACCT-CREDIT-LIMIT`, `ACCT-EXPIRAION-DATE`) live in
   `CVACT01Y`, outside the excavated packets ○. The Authentication context
   also carries account identity in the session: `CDEMO-ACCT-ID` /
   `CDEMO-ACCT-STATUS` in the commarea [app/cpy/COCOM01Y.cpy:37-39].
   Two independent writers with no visible concurrency or back-out control ●.
2. **Transaction master / `TRAN-ID`** (`TRAN-RECORD` / `FD-TRANFILE-REC`,
   `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`, key `TRAN-ID PIC X(16)`) — written
   by transaction-posting [app/cbl/CBTRN02C.cbl:564], [app/jcl/TRANFILE.jcl:49-62];
   receives interest-generated transactions because `COMBTRAN` (Transactions
   context) sorts and merges the SYSTRAN output of the interest run into the
   same master [app/jcl/COMBTRAN.jcl:24-31], [app/jcl/COMBTRAN.jcl:41-49].
   The 350-byte record shape the interest side writes
   [app/cbl/CBACT04C.cbl:89-92] is byte-compatible with the master's shape
   [app/cpy/CVTRA05Y.cpy:4-18] — a published-language coupling through a
   file, not an API ◐.
3. **Card→account XREF** (`CARD-XREF-RECORD` / `FD-XREFFILE-REC`,
   `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`) — the card number ↔ account id
   bridge. transaction-posting resolves card→account on the primary key
   `FD-XREF-CARD-NUM` [app/cbl/CBTRN02C.cbl:380-392]; interest-calculation
   resolves account→card on the alternate key `FD-XREF-ACCT-ID`
   [app/cbl/CBACT04C.cbl:394-395] to stamp the written transaction
   [app/cbl/CBACT04C.cbl:495]. Owning context card-management not excavated ○.
4. **Transaction-category balance** (`TRAN-CAT-BAL-RECORD` /
   `TCATBALF`, key `(ACCT-ID, TYPE-CD, CAT-CD)`) — produced by
   transaction-posting (`ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, then WRITE/REWRITE)
   [app/cbl/CBTRN02C.cbl:504-528] and consumed as the sequential input of
   interest-calculation [app/cbl/CBACT04C.cbl:325-347], [app/cpy/CVTRA01Y.cpy:4-10].
   This is the actual producer→consumer pipeline between the two excavated
   contexts ●.
5. **Security-user record** (`SEC-USER-DATA`, `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`)
   — read by Authentication for the credential check
   [app/cbl/COSGN00C.cbl:211-219], [app/cpy/CSUSR01Y.cpy:17-23];
   write-side lives in user-administration (purpose "Create, update, delete
   and list security users", `retrospec/ledger/units.json`) and is not
   excavated ○; seeding is JCL-side [app/jcl/DUSRSECJ.jcl:23-88].

## 3. Context relationships

| Pair | Type | Coupling in code |
|---|---|---|
| authentication-and-session → user-administration / menu-navigation (Admin auth context internally) | published language | Sign-on publishes the role and identity in `CARDDEMO-COMMAREA` (`CDEMO-USER-ID`, `CDEMO-USER-TYPE`, 88 `CDEMO-USRTYP-ADMIN`) which `XCTL COADM01C` / `COMEN01C` consume [app/cbl/COSGN00C.cbl:224-239]; consumer-side consumption ○ (programs not excavated) |
| authentication-and-session → Account & Interest, Transactions | none (structural) | The commarea carries selector fields `CDEMO-ACCT-ID`, `CDEMO-CUST-ID`, `CDEMO-CARD-NUM` for downstream screens [app/cpy/COCOM01Y.cpy:32-41]; no code-level call into those contexts from the excavated unit ○ |
| transaction-posting ↔ Account & Interest (`interest-calculation`) | shared kernel | Both rewrite the account record with no visibility into each other [app/cbl/CBTRN02C.cbl:547-559], [app/cbl/CBACT04C.cbl:352-356]; posting writes TCATBAL, interest reads it as its sole input [app/cbl/CBTRN02C.cbl:504-528], [app/cbl/CBACT04C.cbl:325-347, 462-467] |
| interest-calculation → transaction-posting | published language | Interest writes the 350-byte transaction shape to SYSTRAN [app/cbl/CBACT04C.cbl:473-514], [app/jcl/INTCALC.jcl:37-41]; posting's `COMBTRAN` ingests SYSTRAN and REPROs it into the TRANSACT master [app/jcl/COMBTRAN.jcl:24-31, 41-49] — a file-format contract, no shared program |
| transaction-posting ↔ card-management | conformist | Posting and interest both conform to the XREF card↔account direction without owning it [app/cbl/CBTRN02C.cbl:380-392], [app/cbl/CBACT04C.cbl:394-395]; owner not excavated ○ |
| {interest-calculation, transaction-posting} → transaction-type-reference | conformist (structural) | Both key on type/category codes (`DIS-TRAN-TYPE-CD`/`DIS-TRAN-CAT-CD` [app/cbl/CBACT04C.cbl:210-213]; `DALYTRAN-TYPE-CD`/`DALYTRAN-CAT-CD` [app/cbl/CBTRN02C.cbl:469-471]) that the reference context holds in DB2 (units.json) ○ — no excavated anchor to the DB2 tables |
| batch-orchestration → all batch contexts | conformist (structural) | INTCALC, POSTTRAN, COMBTRAN form an implied cycle (interest → SYSTRAN → master) [app/jcl/INTCALC.jcl:22], [app/jcl/POSTTRAN.jcl:23], [app/jcl/COMBTRAN.jcl:1] but the scheduling unit itself is not excavated ○ |
| statements / reporting (Transactions ∩ Reference) → transaction-posting | conformist (structural) | Units.json purposes say they print transactions and category balances over the master/TCATBAL; no excavated anchor ○ |

## 4. Ubiquitous language

Terms as they appear in the source, kept only where anchored.

| Term | Unit(s) | Meaning | Anchor |
|---|---|---|---|
| `SEC-USR-TYPE` | authentication-and-session | 1-byte role on the credential row; seed values `A`/`U` | [app/cpy/CSUSR01Y.cpy:22], [app/jcl/DUSRSECJ.jcl:35-44] |
| `CDEMO-USRTYP-ADMIN` / `CDEMO-USRTYP-USER` | authentication-and-session | 88-levels on the commarea role field; `ADMIN VALUE 'A'` / `USER VALUE 'U'`, the only role test in the excavated code | [app/cpy/COCOM01Y.cpy:26-28], [app/cbl/COSGN00C.cbl:230] |
| `CARDDEMO-COMMAREA` | authentication-and-session | the CICS session/commarea object carried across `XCTL`/`RETURN` | [app/cpy/COCOM01Y.cpy:19-44], [app/cbl/COSGN00C.cbl:98-102, 231-239] |
| `TRAN-ID` | interest-calculation, transaction-posting | 16-byte transaction identity, `PARM-DATE(10)+WS-TRANID-SUFFIX(6)` on the interest side; master primary key | [app/cbl/CBACT04C.cbl:476-480], [app/cpy/CVTRA05Y.cpy:5], [app/jcl/TRANFILE.jcl:53] |
| `PARM-DATE` | interest-calculation | 10-byte run-date stamp passed as JCL PARM, first half of `TRAN-ID` | [app/cbl/CBACT04C.cbl:178], [app/jcl/INTCALC.jcl:22] |
| `WS-TRANID-SUFFIX` | interest-calculation | 6-digit per-run sequence appended to `TRAN-ID`, no overflow guard | [app/cbl/CBACT04C.cbl:173, 474] |
| `DIS-INT-RATE` | interest-calculation | `S9(04)V99` rate from the disclosure-group table; `NOT = 0` gates the accrual | [app/cpy/CVTRA02Y.cpy:9], [app/cbl/CBACT04C.cbl:214, 464-465] |
| `DIS-ACCT-GROUP-ID` | interest-calculation | rate-table discriminator; seed groups `A000000000`, `DEFAULT`, `ZEROAPR` | [app/cpy/CVTRA02Y.cpy:5], [app/data/ASCII/discgrp.txt:1, 18, 35], [app/cbl/CBACT04C.cbl:437] |
| `TRAN-CAT-BAL` | interest-calculation, transaction-posting | signed per-(account,type,cat) running balance; the interest operand | [app/cpy/CVTRA01Y.cpy:9], [app/cbl/CBACT04C.cbl:465], [app/cbl/CBTRN02C.cbl:508, 527] |
| `XREF` (`FD-XREF-CARD-NUM` / `XREF-ACCT-ID`) | interest-calculation, transaction-posting | card→account cross-reference; both directions used across the two units | [app/cbl/CBTRN02C.cbl:380-392], [app/cbl/CBACT04C.cbl:394-395] |
| `DALYTRAN-AMT` / `TRAN-AMT` | transaction-posting (interest-calculation consumes the shape) | `S9(09)V99` signed amount; `>= 0` → `ACCT-CURR-CYC-CREDIT`, `< 0` → `ACCT-CURR-CYC-DEBIT` | [app/cpy/CVTRA06Y.cpy:10], [app/cbl/CBTRN02C.cbl:548-552] |
| `ACCT-CURR-CYC-CREDIT` / `ACCT-CURR-CYC-DEBIT` | transactions ∩ account-and-interest (both excavated writers) | current-cycle credit/debit accumulators, zeroed by the interest run | [app/cbl/CBTRN02C.cbl:548-552], [app/cbl/CBACT04C.cbl:353-354] |
| `VALIDATION-TRAILER` (+ fail-reason `100`-`103`) | transaction-posting | reject-trailer contract: 4-digit reason + 76-byte description on the 430-byte DALYREJS record | [app/cbl/CBTRN02C.cbl:176-182, 385-419] |

Excluded candidates: none of the listed candidates failed anchoring except
the "88-level ADMIN/USER on `SEC-USR-TYPE`" phrasing — the 88-levels are on
the commarea field `CDEMO-USER-TYPE`, not on `SEC-USR-TYPE`
[app/cpy/COCOM01Y.cpy:27-28].
