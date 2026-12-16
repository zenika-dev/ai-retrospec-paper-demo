# CardDemo — cross-cutting business rules

> ## ▲ COVERAGE — READ THIS FIRST
>
> **Derived from 3 of the 15 analysis units. Partial by construction.**
>
> | | Units |
> |---|---|
> | **Excavated** (`●` permitted) | `interest-calculation`, `transaction-posting`, `authentication-and-session` |
> | **NOT excavated** (12) | `user-administration`, `menu-navigation`, `card-management`, `account-management`, `transaction-inquiry`, `bill-payment`, `customer-data-management`, `transaction-type-reference`, `authorization-processing`, `statements`, `reporting`, `batch-orchestration` |
>
> Every `BR-NNN` below is a rule **found in one of the three excavated units**.
> The twelve remaining units contribute **nothing** to this file. A rule that is
> not here is **not yet analysed** — it is never "absent from the system". No
> statement in this file may be read as a system-wide claim unless it says so
> and carries the glyph to prove it. Anything inferred about an unexcavated unit
> is `◐` or `○`, never `●`.
> **Regenerate when excavation completes.**

`●` CONFIRMED (the anchor proves it) · `◐` INFERRED · `○` GAP
(`.specify/extensions/retrospec/references/confidence.md`).

Entity names, identifiers, PIC clauses and source typos (`ACCT-EXPIRAION-DATE`,
`CATAGORY`) are **verbatim** from `retrospec/ledger/canonical.md`.

## How to read a rule

| Field | Meaning |
|---|---|
| `BR-NNN` | the cross-cutting id. Later phases and the traceability gate consume **this** id. |
| Fragment id | the local id (`R-INT-NN`, `R-POST-NN`, `R-AUTH-NN`) the rule came from. The three fragments cross-reference **each other** by local id, so both id spaces stay navigable. Section 4 is the full map, both directions. |
| Kind | **INTENDED** — behaviour a rewrite must preserve. **DEFECT?** — as-built behaviour that is probably a defect; a rewrite must consciously decide to preserve or fix it. **INTENDED + DEFECT? (dual)** — one statement that is simultaneously both. |
| Units | the excavated unit(s) the rule was found in. |
| Anchors | `[app/path:Lstart-Lend]`, copied verbatim from the fragment. |

**A dual rule is not a rule with a doubt in it.** It is one statement carrying
two verdicts that a rewrite must resolve **together**. Acting on half of a dual
flag is acting on a wrong instruction — every dual rule below states, in its own
warning paragraph, what breaks if you do. There are **6** of them: BR-001,
BR-030, BR-046, BR-063, BR-113, BR-118.

**Four rules span two units** (BR-001 to BR-004). Each was extracted
independently on both sides, with twin local ids and anchors from both programs;
they are merged here into one `BR-NNN` carrying both units' anchors. They are the
rules a per-unit fan-out structurally cannot see: from inside one unit each looks
complete, and the missing half is invisible. Neither half may be dropped.

---

## 0. Cross-unit rules — `BR-001` … `BR-004`

`●` These four hold evidence from **both** batch units. They exist because the
two units share three persisted structures — `ACCOUNT-RECORD`,
`TRAN-CAT-BAL-RECORD` and the transaction master — and no artifact scoped to one
unit can state them.

### BR-001 · `●` · **INTENDED + DEFECT? (dual, declared)** · SPANS UNITS
**Fragment ids:** `R-INT-15` ≡ `R-POST-48` · **Units:** `interest-calculation` + `transaction-posting`

**Statement.** The interest program's account rewrite **zeroes
`ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT`**, and those two `MOVE 0`s are
the **only** reset of either cycle bucket in either batch unit. The poster only
ever `ADD`s to them. Therefore "current cycle" in the poster's credit-limit rule
means **"since the last successful interest run"**: the interest program owns the
billing-cycle boundary for the whole estate.

**INTENDED half — do not delete these two statements.**
[app/cbl/CBACT04C.cbl:353-354] is not "two fields unrelated to interest": the two
buckets are the sole operands of the poster's authorisation formula
`WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`
[app/cbl/CBTRN02C.cbl:403-413].

**⚠ DEFECT? half — as built, the coupling is nowhere expressed.** The cycle reset
rides on the interest program's account rewrite, so it is conditional on the
account having at least one `TRAN-CAT-BAL-RECORD` (an account with balance rows
but a zero rate everywhere still gets its cycle totals wiped; an account with no
balance rows never does), it never fires for the last account of the run
(BR-055), and no job dependency, comment or `COND=` ties the two programs
together. `●` No scheduling constraint enforces the pairing: the posting job has
no `COND=`, no predecessor step and no run-date parameter.

**⚠ Warning a rewrite must carry.** A rewrite that acts on the DEFECT? flag alone
and drops the two `MOVE 0`s makes both buckets grow monotonically, until every
account's projected exposure permanently exceeds its credit limit and **every**
subsequent transaction is declined `0102` — a hard decline with no expiry and no
diagnostic distinguishing it from a genuine over-limit. `◐` on that consequence.

Testable: post transactions, run the interest job, and observe both buckets at 0
on every account that had at least one balance row; skip the interest job and
observe the buckets never returning to 0.

**Anchors — `interest-calculation`:** [app/cbl/CBACT04C.cbl:353-354],
[app/cbl/CBACT04C.cbl:350-356], [app/cbl/CBACT04C.cbl:194-206],
[app/cpy/CVACT01Y.cpy:13-14].
**Anchors — `transaction-posting`:** [app/cbl/CBTRN02C.cbl:403-413],
[app/cbl/CBTRN02C.cbl:548-552], [app/cbl/CBTRN02C.cbl:403-405],
[app/cbl/CBTRN02C.cbl:407-413], [app/jcl/POSTTRAN.jcl:1-42].
**Entities:** `ACCOUNT-RECORD`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`,
`ACCT-CREDIT-LIMIT`, `WS-TEMP-BAL`.
**Open question:** "Is the cycle reset intentionally owned by the interest
program…" (Q-22 on the posting side asks the business to state the intended cycle
boundary).

### BR-002 · `●` · **DEFECT?** · SPANS UNITS
**Fragment ids:** `R-INT-35` ≡ `R-POST-61` · **Units:** `interest-calculation` + `transaction-posting`

**Statement.** **The interest base is never reset: accrual runs on a lifetime
cumulative balance, and a repayment never reduces it.** Interest is
`TRAN-CAT-BAL × DIS-INT-RATE ÷ 1200` [app/cbl/CBACT04C.cbl:464-465] and the
interest program opens the category-balance file `INPUT` — it cannot write it
[app/cbl/CBACT04C.cbl:236]. `●` The only two statements in either unit that
change `TRAN-CAT-BAL` are both `ADD DALYTRAN-AMT TO TRAN-CAT-BAL`, in the
poster's create path [app/cbl/CBTRN02C.cbl:508] and update path
[app/cbl/CBTRN02C.cbl:527].

`◐` **Nothing anywhere zeroes it.** Established by repo-wide grep, not by one
span: across `app/`, `TRAN-CAT-BAL` appears only in the copybook declaration
[app/cpy/CVTRA01Y.cpy:9], the two poster `ADD`s, the interest `COMPUTE`, and a
SORT/print field definition [app/jcl/PRTCATBL.jcl:50] — no `MOVE 0`, no
`SUBTRACT`, no `INITIALIZE` outside the create path. The only wholesale change is
`TCATBALF`'s delete/define/REPRO reload from a flat file
[app/jcl/TCATBALF.jcl:22-27], [app/jcl/TCATBALF.jcl:54-61] — a setup loader, not
a cycle reset.

Consequences, each testable:
1. the accrual base is a **per-(account, type, category) lifetime total**, not a
   period or statement balance, so the same principal is charged interest every
   month for the life of the account;
2. because the poster keys the category row by the transaction's **own** type and
   category [app/cbl/CBTRN02C.cbl:505-507] and adds the signed amount to that row
   alone [app/cbl/CBTRN02C.cbl:508], a repayment posted under a payment
   type/category **never reduces the interest base of a purchase category**,
   while the same amount does reduce `ACCT-CURR-BAL`
   [app/cbl/CBTRN02C.cbl:547];
3. the base therefore diverges permanently from `ACCT-CURR-BAL`, which both the
   poster and the interest run move, and nothing reconciles the two.

**Anchors — `interest-calculation`:** [app/cbl/CBACT04C.cbl:464-465],
[app/cbl/CBACT04C.cbl:236].
**Anchors — `transaction-posting`:** [app/cbl/CBTRN02C.cbl:508],
[app/cbl/CBTRN02C.cbl:527], [app/cbl/CBTRN02C.cbl:505-507],
[app/cbl/CBTRN02C.cbl:547], [app/cbl/CBTRN02C.cbl:329].
**Entities:** `TRAN-CAT-BAL`, `TRAN-CAT-BAL-RECORD`, `DALYTRAN-AMT`,
`DIS-INT-RATE`, `ACCT-CURR-BAL`.
**Open question:** "What is the intended interest base — a statement balance, an
average daily balance, or the lifetime category total the code actually uses —
and what should reduce it on repayment?"

### BR-003 · `●` · **DEFECT?** · SPANS UNITS
**Fragment ids:** `R-INT-36` ≡ `R-POST-62` · **Units:** `interest-calculation` + `transaction-posting`

**Statement.** **Accrued interest never consumes available credit: interest is
invisible to authorisation.** The interest unit puts the accrual into
`ACCT-CURR-BAL` only [app/cbl/CBACT04C.cbl:352] and, in the same rewrite,
*zeroes* rather than increments the two cycle buckets
[app/cbl/CBACT04C.cbl:353-354]. The poster's authorisation test reads exactly
three values — the two cycle buckets and the incoming amount;
`ACCT-CURR-BAL` is not an operand [app/cbl/CBTRN02C.cbl:403-405],
[app/cbl/CBTRN02C.cbl:407].

Consequence, testable: run the interest job, then post a transaction.
`ACCT-CURR-BAL` carries a month's interest, both buckets are 0, and the projected
exposure is the incoming amount alone — the full `ACCT-CREDIT-LIMIT` is available
however much interest has accrued. Interest can also push `ACCT-CURR-BAL` past
`ACCT-CREDIT-LIMIT` with no flag (BR-056) and with no effect on any later
decision.

BR-078 (`R-POST-11`) states the within-unit half ("the credit-limit test ignores
the outstanding balance"); **this rule is the join** — the balance it ignores is
where the interest unit puts its money, and the buckets it reads are what the
interest unit clears. Neither unit alone can state it.

**Anchors — `interest-calculation`:** [app/cbl/CBACT04C.cbl:352],
[app/cbl/CBACT04C.cbl:353-354].
**Anchors — `transaction-posting`:** [app/cbl/CBTRN02C.cbl:403-405],
[app/cbl/CBTRN02C.cbl:407], [app/cpy/CVACT01Y.cpy:7],
[app/cpy/CVACT01Y.cpy:13-14].
**Entities:** `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`,
`ACCT-CREDIT-LIMIT`, `WS-TEMP-BAL`.
**Open question:** "Should accrued interest reduce available credit? If yes,
which of the two representations is authoritative for authorisation?"

### BR-004 · `●` · **DEFECT?** · SPANS UNITS
**Fragment ids:** `R-INT-37` ≡ `R-POST-63` · **Units:** `interest-calculation` + `transaction-posting`

**Statement.** **Two incompatible `TRAN-ID` schemes write one unique key space,
and nothing coordinates them.** The interest unit mints `TRAN-ID` as `PARM-DATE`
(10 bytes from the JCL PARM) concatenated with a 6-digit per-run counter
[app/cbl/CBACT04C.cbl:476-480]; the poster copies `DALYTRAN-ID` verbatim from the
feed [app/cbl/CBTRN02C.cbl:425]. Both streams end in
`AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`, defined `KEYS(16 0)` — a **unique** key
over exactly those 16 bytes [app/jcl/TRANFILE.jcl:53]. They are merged by
`COMBTRAN`: a SORT on `TRAN-ID` [app/jcl/COMBTRAN.jcl:22-30] then a `REPRO` with
**no `REPLACE`** [app/jcl/COMBTRAN.jcl:41-48], which fails on the first duplicate
key.

`○` Nothing in either unit reserves a range, a prefix or a check digit to either
writer, and the daily feed's id format is not stated anywhere in these files — so
whether the two schemes **can** collide is not decidable here, only that nothing
prevents it. `◐` A collision surfaces as a failed `COMBTRAN` reload of a master
that has already been emptied (BR-116), not as a rejected transaction.

BR-114 (`R-POST-49`) covers only the two writers' record-*filling* conventions;
BR-058 (`R-INT-19`) scopes uniqueness to a single interest run. Neither states
the shared key space.

**Anchors — `interest-calculation`:** [app/cbl/CBACT04C.cbl:476-480].
**Anchors — `transaction-posting`:** [app/cbl/CBTRN02C.cbl:425],
[app/jcl/TRANFILE.jcl:53], [app/jcl/COMBTRAN.jcl:22-30],
[app/jcl/COMBTRAN.jcl:41-48].
**Entities:** `TRAN-ID`, `TRAN-RECORD`, `DALYTRAN-RECORD`, `PARM-DATE`,
`INTCALC`, `COMBTRAN`.
**Open question:** "What guarantees that an interest `TRAN-ID` can never equal a
daily-feed `DALYTRAN-ID`?"

---

## 1. Authentication and session — `BR-005` … `BR-038`

Unit `authentication-and-session` (`COSGN00C`, `CSUSR01Y`, `COCOM01Y`,
`COSGN00.bms`, `COSGN00.CPY`, `DUSRSECJ`, `COTTL01Y`, `CSMSG01Y`, `CSDAT01Y`).
`●` This is the **only online unit excavated so far**; nine files.

### BR-005 · `●` · INTENDED · `R-AUTH-01`
A session starts only with a blank sign-on screen: when transaction `'CC00'` is
started with no commarea (`EIBCALEN = 0`), the program presents the sign-on map,
performs no credential check whatsoever on that turn, and resets the whole map
output view to low-values first.
Anchors: [app/cbl/COSGN00C.cbl:80-83], [app/cbl/COSGN00C.cbl:151-157].
Entities: `COSGN0AI` / `COSGN0AO`, `'CC00'`, `COSGN00C`.

### BR-006 · `●` · INTENDED · `R-AUTH-02`
Only ENTER and F3 are accepted; every other key is refused. On a re-entry,
`ENTER` drives the credential path and `F3` exits; any other AID produces
`CCDA-MSG-INVALID-KEY` (`'Invalid key pressed. Please see below...'`), redraws
the sign-on screen and performs **no file access**. The map footer advertises
exactly these two keys.
Anchors: [app/cbl/COSGN00C.cbl:85-95], [app/cpy/CSMSG01Y.cpy:20-21],
[app/bms/COSGN00.bms:201-205].
Entities: `CCDA-COMMON-MESSAGES`, `CCDA-MSG-INVALID-KEY`.

### BR-007 · `●` · INTENDED · `R-AUTH-03`
F3 ends the conversation without re-arming the transaction: it sends
`CCDA-MSG-THANK-YOU` as plain text and issues a bare `EXEC CICS RETURN` with no
`TRANSID` and no `COMMAREA`, so `'CC00'` is not re-armed and the
pseudo-conversation is over.
Anchors: [app/cbl/COSGN00C.cbl:88-90], [app/cbl/COSGN00C.cbl:162-172],
[app/cpy/CSMSG01Y.cpy:18-19].
Entities: `CCDA-MSG-THANK-YOU`, `'CC00'`.

### BR-008 · `●` · INTENDED · `R-AUTH-04`
A blank user id is rejected before any lookup: if the submitted user id field is
`SPACES` or `LOW-VALUES`, the attempt is refused with `'Please enter User ID ...'`,
the cursor is put on the user id field and **no security-file read occurs**.
Anchors: [app/cbl/COSGN00C.cbl:117-122], [app/cbl/COSGN00C.cbl:138-140].
Entities: `COSGN0AI` / `COSGN0AO`, `USERID`.

### BR-009 · `●` · INTENDED · `R-AUTH-05`
A blank password is rejected before any lookup: if the submitted password field
is `SPACES` or `LOW-VALUES`, the attempt is refused with
`'Please enter Password ...'`, the cursor is put on the password field and no
security-file read occurs.
Anchors: [app/cbl/COSGN00C.cbl:123-127], [app/cbl/COSGN00C.cbl:138-140].
Entities: `COSGN0AI` / `COSGN0AO`, `PASSWD`.

### BR-010 · `◐` · DEFECT? · `R-AUTH-06`
Pressing ENTER with an **untouched** password field is treated as a wrong
password, not as a missing one. The `PASSWD` field is sent with
`INITIAL='________'` and `FSET`, so on a freshly sent map an untouched field
returns eight underscores — neither `SPACES` nor `LOW-VALUES`. BR-009 therefore
does not fire; the program reads the security file and answers
`'Wrong Password. Try again ...'` for a known id, or `'User not found. Try again ...'`
for an unknown one. `◐` The inference rests on the standard 3270 `FSET`+`INITIAL`
rule, not on a statement in the source (Q-09 / `Q-057`). A validation branch the
program contains is unreachable on the path the program itself drives.
Anchors: [app/bms/COSGN00.bms:175-180], [app/cbl/COSGN00C.cbl:123-127],
[app/cbl/COSGN00C.cbl:242].
Entities: `PASSWD`, `'________'`.

### BR-011 · `●` · INTENDED · `R-AUTH-07`
The user id is upper-cased and becomes the lookup key verbatim: the submitted id
is folded with `FUNCTION UPPER-CASE` into `WS-USER-ID`, which is then the 8-byte
`RIDFLD` of the keyed read. Sign-on is therefore **case-insensitive on the user
id**.
Anchors: [app/cbl/COSGN00C.cbl:132-134], [app/cbl/COSGN00C.cbl:211-219].
Entities: `WS-USER-ID`, `SEC-USR-ID`, `CDEMO-USER-ID`.

### BR-012 · `●` · DEFECT? · `R-AUTH-08`
The password check is case-insensitive on input and **cannot match any stored
password that is not already upper case**: the submitted password is folded with
`FUNCTION UPPER-CASE` into `WS-USER-PWD` while the stored `SEC-USR-PWD` is used
raw. So `'password'` and `'PASSWORD'` are indistinguishable, and a stored
password containing a lower-case letter can never be authenticated. The asymmetry
halves the effective alphabet and creates a class of unusable stored passwords
(Q-07).
Anchors: [app/cbl/COSGN00C.cbl:135-136], [app/cbl/COSGN00C.cbl:223],
[app/cpy/CSUSR01Y.cpy:21].
Entities: `WS-USER-PWD`, `SEC-USR-PWD`.

### BR-013 · `●` · INTENDED · `R-AUTH-09`
The user is located by an exact keyed read, never by a search: the CICS file
`'USRSEC  '` is read with `RIDFLD(WS-USER-ID) KEYLENGTH(LENGTH OF WS-USER-ID)`
(8) into `SEC-USER-DATA`; there is no `EQUAL`/`GTEQ` option, no browse, no
generic key and no `UPDATE`. An id that is not an exact 8-byte key match does not
resolve.
Anchors: [app/cbl/COSGN00C.cbl:39], [app/cbl/COSGN00C.cbl:211-219],
[app/jcl/DUSRSECJ.jcl:65].
Entities: `'USRSEC  '`, `SEC-USER-DATA`, `SEC-USR-ID`.

### BR-014 · `●` · INTENDED · `R-AUTH-10`
**The single credential decision of the system as excavated.** Sign-on succeeds
only on a full 8-byte equality of the stored and submitted passwords:
`IF SEC-USR-PWD = WS-USER-PWD`, both `PIC X(08)` — byte-for-byte over all eight
positions, with no trimming, no reference modification and no length-mismatch
padding rule engaged. Anything else is a failure.
Anchors: [app/cbl/COSGN00C.cbl:223], [app/cpy/CSUSR01Y.cpy:21],
[app/cbl/COSGN00C.cbl:46].
Entities: `SEC-USR-PWD`, `WS-USER-PWD`.

### BR-015 · `●` · DEFECT? · `R-AUTH-11`
The password is stored and compared as readable text: `SEC-USR-PWD` is a plain
`PIC X(08)` seeded with readable literals and compared directly against the
submitted value; no hash, no salt, no encryption, no external verifier and no
CICS or external-security-manager call participates in the decision anywhere in
the program. Anyone able to read the security file or the set-up job reads every
password (Q-03, Q-15).
Anchors: [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:223],
[app/jcl/DUSRSECJ.jcl:35-44], [app/cbl/COSGN00C.cbl:72-257].
Entities: `SEC-USR-PWD`, `SEC-USER-DATA`, `DUSRSECJ`.

### BR-016 · `◐` · DEFECT? · `R-AUTH-12`
In practice a password must be **exactly** eight characters to be usable: because
the password field arrives pre-filled with `'________'` and the compare is a full
8-byte equality, typing only the characters of a shorter stored password leaves
trailing underscores in the submitted value and the compare fails. A stored
password of fewer than eight characters can only be matched if the operator
explicitly overwrites the leftover positions.
`●` The screen does carry a literal `(8 Char)` caption beside both credential
fields [app/bms/COSGN00.bms:185-189], [app/bms/COSGN00.bms:165-169] — what it
does **not** say is the mechanism: the caption reads as guidance about a maximum,
while the `'________'` initial value plus the full 8-byte compare make eight
characters an effective *minimum* as well (BR-017, BR-018). The operator is told
the width and not the consequence. The constraint is invisible today only because
every seeded password is exactly eight characters (Q-08, Q-10).
Anchors: [app/bms/COSGN00.bms:180], [app/cbl/COSGN00C.cbl:223],
[app/jcl/DUSRSECJ.jcl:35-44], [app/bms/COSGN00.bms:185-189],
[app/bms/COSGN00.bms:165-169].
Entities: `PASSWD`, `'________'`, `SEC-USR-PWD`.

### BR-017 · `●` · INTENDED · `R-AUTH-33`
Eight characters is a hard **maximum** for both credentials, enforced by the
device and advertised on the screen, **never by the program**. `USERID` and
`PASSWD` are both declared `LENGTH=8` [app/bms/COSGN00.bms:156-160],
[app/bms/COSGN00.bms:175-180], so the 3270 field physically cannot accept a ninth
character; the generated symbolic map declares `02 USERIDI PIC X(8)`
[app/cpy-bms/COSGN00.CPY:72] and `02 PASSWDI PIC X(8)`
[app/cpy-bms/COSGN00.CPY:78]. `●` `COSGN00C` contains no `LENGTH` test, no
reference modification and no `INSPECT` on either field; the only transformations
are the two `FUNCTION UPPER-CASE` folds into equally-sized `PIC X(08)` items
[app/cbl/COSGN00C.cbl:132-136], and the read's `KEYLENGTH` is 8
[app/cbl/COSGN00C.cbl:211-219].
Testable, and the reason this is a rule: the maximum is a **presentation-layer**
guarantee, not an application one. A rewrite that replaces the 3270 with any
interface accepting a longer field, and keeps the `PIC X(08)` storage, silently
truncates credentials instead of rejecting them — turning BR-014's exact equality
into a prefix match on the first eight bytes. The eight-byte width is the
credential contract; it must be re-enforced explicitly wherever the 3270 no
longer does it.
Anchors: [app/bms/COSGN00.bms:156-160], [app/bms/COSGN00.bms:175-180],
[app/cpy-bms/COSGN00.CPY:72], [app/cpy-bms/COSGN00.CPY:78],
[app/bms/COSGN00.bms:165-169], [app/bms/COSGN00.bms:185-189],
[app/cbl/COSGN00C.cbl:132-136], [app/cbl/COSGN00C.cbl:211-219].
Entities: `USERID`, `PASSWD`, `WS-USER-ID`, `WS-USER-PWD`, `SEC-USR-ID`,
`SEC-USR-PWD`.

### BR-018 · `●` · DEFECT? · `R-AUTH-34`
There is **no minimum length, no complexity rule and no character-class
restriction** on a password. The complete set of constraints a password is
subjected to anywhere in this packet is: the 8-byte field width (BR-017),
rejection when the submitted value is `SPACES` or `LOW-VALUES`
[app/cbl/COSGN00C.cbl:123-127], the `FUNCTION UPPER-CASE` fold
[app/cbl/COSGN00C.cbl:135-136], and the full 8-byte equality
[app/cbl/COSGN00C.cbl:223]. No other test of the password's *content* exists in
the program [app/cbl/COSGN00C.cbl:72-257] — no minimum length, no
digit/letter/special requirement, no repeated-character or dictionary check, no
comparison against the user id, no expiry and no history. `●` Nor on the storage
side: `SEC-USR-PWD` is a plain `PIC X(08)` with no level-88 and no domain
[app/cpy/CSUSR01Y.cpy:21], and the only write path is the bulk reload of ten
in-stream records [app/jcl/DUSRSECJ.jcl:35-44], [app/jcl/DUSRSECJ.jcl:80-88].
Testable: a single space followed by seven characters, `'AAAAAAAA'`, or the
user's own id are all acceptable stored passwords; nothing in the packet rejects
them. Combined with BR-012's case fold, the effective alphabet is the upper-case
subset only.
`●` This is an **absence claim scoped to the nine files of this packet**; it says
nothing about an external security product, which does not participate in the
decision anywhere in this program (Q-03, Q-07, Q-15). The password policy a
rewrite must supply has **no legacy counterpart to port**.
Anchors: [app/cbl/COSGN00C.cbl:123-127], [app/cbl/COSGN00C.cbl:135-136],
[app/cbl/COSGN00C.cbl:223], [app/cbl/COSGN00C.cbl:72-257],
[app/cpy/CSUSR01Y.cpy:21], [app/jcl/DUSRSECJ.jcl:35-44],
[app/jcl/DUSRSECJ.jcl:80-88].
Entities: `SEC-USR-PWD`, `WS-USER-PWD`, `PASSWD`, `DUSRSECJ`.

### BR-019 · `●` · INTENDED · `R-AUTH-13`
A presence-check failure suppresses the credential check for that turn:
`IF NOT ERR-FLG-ON PERFORM READ-USER-SEC-FILE` — when BR-008 or BR-009 raised the
error flag, no security-file access happens on that turn, and exactly one screen
is sent (from inside the `EVALUATE` branch), not two.
Anchors: [app/cbl/COSGN00C.cbl:138-140], [app/cbl/COSGN00C.cbl:119],
[app/cbl/COSGN00C.cbl:124], [app/cbl/COSGN00C.cbl:122],
[app/cbl/COSGN00C.cbl:127].
Entities: `WS-VARIABLES`.

### BR-020 · `●` · INTENDED · `R-AUTH-14`
A successful sign-on establishes exactly **five** session fields:
`CDEMO-FROM-TRANID = 'CC00'`, `CDEMO-FROM-PROGRAM = 'COSGN00C'`,
`CDEMO-USER-ID = WS-USER-ID`, `CDEMO-USER-TYPE = SEC-USR-TYPE`,
`CDEMO-PGM-CONTEXT = 0`. No other commarea field is set: `CDEMO-TO-TRANID`,
`CDEMO-TO-PROGRAM`, `CDEMO-CUSTOMER-INFO`, `CDEMO-ACCOUNT-INFO`,
`CDEMO-CARD-INFO` and `CDEMO-MORE-INFO` are handed downstream in their
compiler-determined initial state, `COCOM01Y` declaring no `VALUE` clause
anywhere. INTENDED **for the five fields**; the uninitialised remainder is
recorded as an anomaly candidate, not as a rule.
Anchors: [app/cbl/COSGN00C.cbl:224-228], [app/cpy/COCOM01Y.cpy:19-44].
Entities: `CARDDEMO-COMMAREA`, `CDEMO-GENERAL-INFO`, `CDEMO-FROM-TRANID`,
`CDEMO-FROM-PROGRAM`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE`, `CDEMO-PGM-CONTEXT`.

### BR-021 · `●` · INTENDED · `R-AUTH-15`
A user whose stored role byte is `'A'` is routed to the administrator program:
`IF CDEMO-USRTYP-ADMIN` (level-88 `VALUE 'A'`) transfers control by
`EXEC CICS XCTL PROGRAM('COADM01C') COMMAREA(CARDDEMO-COMMAREA)`.
Anchors: [app/cbl/COSGN00C.cbl:230-234], [app/cpy/COCOM01Y.cpy:27],
[app/jcl/DUSRSECJ.jcl:35-39].
Entities: `SEC-USR-TYPE`, `CDEMO-USER-TYPE`, `'A'`, `'COADM01C'`.

### BR-022 · `●` · DEFECT? · `R-AUTH-16`
**Every role byte other than `'A'` yields regular-user access, never a refusal.**
The authorisation fork is binary: the `ELSE` arm `XCTL`s to `'COMEN01C'` for
*any* other `SEC-USR-TYPE` byte — `'U'`, spaces, low-values, or an unknown code
alike. The declared level-88 `CDEMO-USRTYP-USER VALUE 'U'` is never referenced,
so an unrecognised role is not detected and **no rejection path exists**. This is
a fail-open default on an unknown role value (Q-11, Q-12).
Anchors: [app/cbl/COSGN00C.cbl:230-240], [app/cpy/COCOM01Y.cpy:26-28],
[app/cpy/CSUSR01Y.cpy:22].
Entities: `SEC-USR-TYPE`, `CDEMO-USER-TYPE`, `'U'`, `'COMEN01C'`.

### BR-023 · `●` · DEFECT? · `R-AUTH-17`
The failure message distinguishes an unknown user from a wrong password:
`WS-RESP-CD = 13` produces `'User not found. Try again ...'`; a found record with
a mismatching password produces `'Wrong Password. Try again ...'`. The two
outcomes are distinguishable from the screen alone, so the screen reports whether
a given user id exists — a user-enumeration oracle; both should return one
indistinguishable message unless the business asks otherwise (Q-04).
Anchors: [app/cbl/COSGN00C.cbl:242], [app/cbl/COSGN00C.cbl:247-249].
Entities: `'User not found. Try again ...'`, `'Wrong Password. Try again ...'`,
`13`.

### BR-024 · `●` · DEFECT? · `R-AUTH-18`
Failed attempts are unlimited, unthrottled and unrecorded. Each failure simply
re-sends the map and re-arms `'CC00'`. The program holds no attempt counter,
issues no `EXEC CICS DELAY`, writes no queue and never updates the security
record (the `READ` has no `UPDATE`); the record layout has no counter and no lock
flag. There is no lockout, no back-off and no threshold of any kind (Q-05).
Anchors: [app/cbl/COSGN00C.cbl:98-102], [app/cbl/COSGN00C.cbl:35-46],
[app/cbl/COSGN00C.cbl:209-257], [app/cpy/CSUSR01Y.cpy:17-23].
Entities: `SEC-USER-DATA`, `SEC-USR-FILLER`, `'CC00'`.

### BR-025 · `●` · DEFECT? · `R-AUTH-19`
No sign-on, successful or failed, leaves any persisted trace. The unit performs
exactly one file operation, a keyed `READ` without `UPDATE`; there is no `WRITE`,
`REWRITE`, `DELETE`, `WRITEQ`, journal write, `DISPLAY` or `SYNCPOINT` anywhere
in the program, and the record has no last-sign-on stamp. No audit trail of who
signed on, when, or from which terminal (Q-06).
Anchors: [app/cbl/COSGN00C.cbl:211-219], [app/cbl/COSGN00C.cbl:72-257],
[app/cpy/CSUSR01Y.cpy:17-23].
Entities: `SEC-USER-DATA`, `'USRSEC  '`.

### BR-026 · `●` · INTENDED · `R-AUTH-20`
Any security-file condition other than success or not-found **denies access**
with one generic message: `WHEN OTHER` on the read response produces
`'Unable to verify the User ...'` and re-prompts — the unit fails **closed** —
but every distinct condition (file not found, not open, I/O error, length error,
disabled) is collapsed into one message, and `WS-REAS-CD` (RESP2) is captured and
never used. INTENDED in outcome (denial); the loss of diagnosis and the absence
of any operations alert are recorded as weaknesses (Q-20).
Anchors: [app/cbl/COSGN00C.cbl:252-256], [app/cbl/COSGN00C.cbl:217-218].
Entities: `'Unable to verify the User ...'`, `WS-VARIABLES`.

### BR-027 · `●` · DEFECT? · `R-AUTH-21`
The session identity field is populated from **unverified** screen input:
`CDEMO-USER-ID` receives the upper-cased *claimed* user id before the security
file is read, unconditionally and regardless of the presence checks. It is
re-moved after a successful compare, but on every failure path the commarea
returned to CICS already carries the attempted id — an identity field of the
session context holding an unauthenticated value.
Anchors: [app/cbl/COSGN00C.cbl:132-134], [app/cbl/COSGN00C.cbl:226],
[app/cbl/COSGN00C.cbl:98-102].
Entities: `CDEMO-USER-ID`, `CARDDEMO-COMMAREA`.

### BR-028 · `●` · INTENDED (as-built, mitigating — preserve deliberately) · `R-AUTH-22`
Nothing an inbound commarea contains can influence the sign-on decision. Only
`EIBCALEN` is consulted; neither `DFHCOMMAREA` nor `LK-COMMAREA` is referenced in
the PROCEDURE DIVISION, and the commarea handed forward is the program's own
WORKING-STORAGE copy. A re-entry carrying a forged, truncated or garbage commarea
of any length ≥ 1 is treated exactly like a legitimate re-entry, and no inbound
value can pre-set `CDEMO-USER-ID` or `CDEMO-USER-TYPE`. Counted with the intended
rules; note it is a consequence of the copybook being in WORKING-STORAGE, not of
an expressed intent.
Anchors: [app/cbl/COSGN00C.cbl:80], [app/cbl/COSGN00C.cbl:64-67],
[app/cbl/COSGN00C.cbl:48], [app/cbl/COSGN00C.cbl:100-101].
Entities: `DFHCOMMAREA` / `LK-COMMAREA`, `CARDDEMO-COMMAREA`.

### BR-029 · `◐` · DEFECT? · `R-AUTH-24`
Every error redraw carries the submitted user id and **clear-text password** back
to the terminal. `SEND-SIGNON-SCREEN` sends `FROM(COSGN0AO)` with no `MAPONLY`
and no `DATAONLY`, and on a re-entry nothing clears the map area
(`MOVE LOW-VALUES TO COSGN0AO` is on the `EIBCALEN = 0` branch alone). Because
`01 COSGN0AO REDEFINES COSGN0AI`, `USERIDO` and `PASSWDO` occupy the bytes the
`RECEIVE` filled, so the credentials just submitted are re-transmitted on each of
the five post-`RECEIVE` resends. The password is not made *visible* (`PASSWD` is
`DRK`) but it is present in the outbound data stream and the device buffer —
"not displayed" and "not transmitted" are different properties. A
security-relevant behaviour produced by a copybook redefine, with no statement in
the program expressing it (Q-25).
`●` The mechanism that makes this permanent rather than first-turn-only is
BR-030; a rewrite that changes the commarea length silently inverts this rule.
Anchors: [app/cbl/COSGN00C.cbl:151-157], [app/cpy-bms/COSGN00.CPY:85],
[app/cpy-bms/COSGN00.CPY:140], [app/cpy-bms/COSGN00.CPY:146],
[app/bms/COSGN00.bms:175], [app/cbl/COSGN00C.cbl:77-81].
Entities: `COSGN0AI` / `COSGN0AO`, `PASSWD`, `USERID`.

### BR-030 · `●` · **INTENDED + DEFECT? (dual, declared)** · `R-AUTH-36`
The commarea returned on every turn is never zero-length, so the one statement
that clears the map area can never run again after the first turn. `MAIN-PARA`
ends with `EXEC CICS RETURN TRANSID(WS-TRANID) COMMAREA(CARDDEMO-COMMAREA)
LENGTH(LENGTH OF CARDDEMO-COMMAREA)` [app/cbl/COSGN00C.cbl:98-102], and
`CARDDEMO-COMMAREA` is a fixed 160 bytes with no `OCCURS DEPENDING` and no
variable length [app/cpy/COCOM01Y.cpy:19-44]. That `RETURN` is the exit of every
turn that does not `XCTL` away — the `WHEN OTHER` invalid-key branch, both
presence-check branches, the wrong-password branch and the two file-error
branches all fall through to it [app/cbl/COSGN00C.cbl:85-96],
[app/cbl/COSGN00C.cbl:117-130], [app/cbl/COSGN00C.cbl:241-256]. (`F3` is the only
other exit, and it ends the conversation — BR-007.) Consequently `EIBCALEN = 0`
is true on the **first** turn of a pseudo-conversation and unreachable on every
turn after it, so `MOVE LOW-VALUES TO COSGN0AO` [app/cbl/COSGN00C.cbl:81]
executes at most once per conversation.

**INTENDED half:** the pseudo-conversational mechanism — a rewrite must reproduce
the fact that the blank-screen path runs exactly once per conversation, or it
changes behaviour the operator sees.
**⚠ DEFECT? half:** it is also what keeps the map area dirty across retries,
which is BR-029's security consequence.
**⚠ Warning a rewrite must carry.** A rewrite that returns a zero-length commarea
on error turns — a natural-looking simplification, since the program reads
nothing from the inbound commarea (BR-028) — would take the `EIBCALEN = 0` branch
on every retry, clear the map, and silently **invert** BR-029 and BR-031 without
contradicting any rule as written. Fix BR-029 by clearing the credential fields
explicitly before each resend, **not** by shortening the commarea.
Anchors: [app/cbl/COSGN00C.cbl:98-102], [app/cpy/COCOM01Y.cpy:19-44],
[app/cbl/COSGN00C.cbl:80-83], [app/cbl/COSGN00C.cbl:81],
[app/cbl/COSGN00C.cbl:151-157].
Entities: `CARDDEMO-COMMAREA`, `COSGN0AI` / `COSGN0AO`, `'CC00'`, `EIBCALEN`.

### BR-031 · `◐` · INTENDED (as-built, intent unexpressed — decide explicitly) · `R-AUTH-25`
After a failed attempt the user id comes back pre-filled, so only the password
need be retyped: `USERID` carries `FSET`, the field's value was re-sent by
BR-029, and a field whose modified-data tag is set is returned on the next AID;
the retry therefore arrives with the id already in `USERIDI` without the operator
retyping it. The conversation's state lives in the device buffer, not in the
commarea (which CICS re-initialises every task). Counted with the intended rules
because it is the ordinary retry experience a rewrite would otherwise lose
silently; the password half of the same mechanism is BR-029 (Q-26).
Anchors: [app/bms/COSGN00.bms:156], [app/cbl/COSGN00C.cbl:151-157],
[app/cpy-bms/COSGN00.CPY:85], [app/cbl/COSGN00C.cbl:110-115].
Entities: `USERID`, `COSGN0AI` / `COSGN0AO`.

### BR-032 · `●` · DEFECT? · `R-AUTH-26`
The region and system names are shown **before anyone has authenticated**:
`EXEC CICS ASSIGN APPLID(APPLIDO OF COSGN0AO)` and
`ASSIGN SYSID(SYSIDO OF COSGN0AO)` write the CICS region identity straight into
the sign-on map, which is rendered to any operator who reaches the screen —
pre-authentication information disclosure (Q-16).
Anchors: [app/cbl/COSGN00C.cbl:198-204], [app/bms/COSGN00.bms:80-93].
Entities: `APPLID`, `SYSID`, `COSGN0AI` / `COSGN0AO`.

### BR-033 · `●` · INTENDED · `R-AUTH-27`
A successful sign-on transfers control and never returns: both success arms are
`EXEC CICS XCTL … COMMAREA(CARDDEMO-COMMAREA)`, so the `RETURN TRANSID('CC00')`
at the end of `MAIN-PARA` is not executed on the success path; the session
context is carried **by value** into the target program. Neither `XCTL` carries
`RESP`/`RESP2` — the consequence is BR-034.
Anchors: [app/cbl/COSGN00C.cbl:231-234], [app/cbl/COSGN00C.cbl:236-239],
[app/cbl/COSGN00C.cbl:98-102].
Entities: `CARDDEMO-COMMAREA`, `'COADM01C'`, `'COMEN01C'`.

### BR-034 · `◐` · DEFECT? · `R-AUTH-35`
Once the credential check has succeeded, a failure to reach the target program
ends the task with an **abend, not a message**. `●` Neither success `XCTL`
carries `RESP` or `RESP2` [app/cbl/COSGN00C.cbl:231-234],
[app/cbl/COSGN00C.cbl:236-239], and the program declares no
`EXEC CICS HANDLE CONDITION`, `HANDLE ABEND` or `IGNORE CONDITION` anywhere: the
only `RESP` operands in the whole source are the two on the `RECEIVE MAP` and the
two on the security-file `READ` [app/cbl/COSGN00C.cbl:110-115],
[app/cbl/COSGN00C.cbl:211-219], and there is no other exception-handling
construct [app/cbl/COSGN00C.cbl:72-257]. `◐` Under CICS's default condition
handling an unhandled `PGMIDERR` on an `XCTL` without `RESP` terminates the task
abnormally — the standard CICS rule, not a statement in this source; what is `●`
is the absence of every construct that would produce another outcome.
Consequences a rewrite must decide, testable: (1) the operator sees a CICS abend
message, **not** the sign-on screen and not `'Unable to verify the User ...'` —
BR-026's uniform "re-prompt on every failure" does not extend past the password
compare; (2) the failure happens *after* the session identity has been built
[app/cbl/COSGN00C.cbl:224-228], so an authenticated identity exists in a task
that then dies, with no audit trace of either event (BR-025); (3) the failure
mode is not distinguishable by the user from a password failure, and is invisible
to the application (Q-20).
Anchors: [app/cbl/COSGN00C.cbl:231-234], [app/cbl/COSGN00C.cbl:236-239],
[app/cbl/COSGN00C.cbl:110-115], [app/cbl/COSGN00C.cbl:211-219],
[app/cbl/COSGN00C.cbl:72-257], [app/cbl/COSGN00C.cbl:224-228].
Entities: `'COADM01C'`, `'COMEN01C'`, `CARDDEMO-COMMAREA`, `CDEMO-USER-ID`,
`CDEMO-USER-TYPE`.

### BR-035 · `◐` · DEFECT? · `R-AUTH-28`
Running the security-file set-up job **resets the entire user population** to its
built-in list. `●` `DUSRSECJ` deletes the flat file, rebuilds it from ten
in-stream records, unconditionally `DELETE`s and re-`DEFINE`s the KSDS
(`SET MAXCC = 0` swallowing the not-found code) and REPROs those ten records in.
`◐` Any user record added since the previous run is therefore discarded; the
seeded list is the whole population after every execution. No step is conditioned
on an earlier step's return code, and the job does not close or reopen the CICS
file around the delete-and-redefine. It is a sound re-runnable *loader* idiom,
but this packet contains **no other write path to the security file** (Q-18,
Q-19).
Anchors: [app/jcl/DUSRSECJ.jcl:23-26], [app/jcl/DUSRSECJ.jcl:62-73],
[app/jcl/DUSRSECJ.jcl:80-88], [app/jcl/DUSRSECJ.jcl:35-44].
Entities: `DUSRSECJ`, `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`,
`AWS.M2.CARDDEMO.USRSEC.PS`, `SEC-USER-DATA`.

### BR-036 · `●` · DEFECT? · `R-AUTH-29`
Every seeded account shares one clear-text password held in a source-controlled
job: all ten seeded records carry `SEC-USR-PWD = 'PASSWORD'`, written in clear
text in the JCL's in-stream data. It is upper case, so it survives the
`FUNCTION UPPER-CASE` fold of BR-012 and matches under BR-014. The user ids are
formulaic (`ADMIN001`-`ADMIN005`, `USER0001`-`USER0005`) (Q-01, Q-02).
Anchors: [app/jcl/DUSRSECJ.jcl:34-45], [app/cbl/COSGN00C.cbl:135-136],
[app/cbl/COSGN00C.cbl:223].
Entities: `'PASSWORD'`, `SEC-USR-PWD`, `SEC-USR-ID`, `DUSRSECJ`.

### BR-037 · `●` · DEFECT? · `R-AUTH-30`
A failed screen read does not stop the sign-on attempt: the `RECEIVE MAP`
captures `RESP`/`RESP2` and the program never tests them; the next statement
evaluates field content. `◐` `FSET` on all eleven named map fields means the
inbound stream is never empty on the path the program drives, so `MAPFAIL` cannot
arise there; the residual is a `RECEIVE` on a terminal not holding this map, and
every non-`MAPFAIL` condition (`INVREQ`, `LENGERR`, …), which `RESP` suppresses
rather than abends. In either case the program proceeds to read whatever the map
area holds.
Anchors: [app/cbl/COSGN00C.cbl:110-117], [app/bms/COSGN00.bms:156],
[app/bms/COSGN00.bms:175], [app/cbl/COSGN00C.cbl:151-157].
Entities: `COSGN0AI` / `COSGN0AO`, `WS-VARIABLES`.

### BR-038 · `●` · DEFECT? · `R-AUTH-31`
A signed-on session has **no start time, no expiry and no integrity protection**:
the session context records no timestamp, no token, no signature and no expiry;
the identity is a plain `PIC X(08)` user id and a single `PIC X(01)` role byte
carried by value, and this unit never re-derives or re-validates them. `◐`
Nothing in this packet can therefore establish when — or whether — a session
ceases to be valid (Q-14).
Anchors: [app/cpy/COCOM01Y.cpy:19-31], [app/cbl/COSGN00C.cbl:224-228],
[app/cbl/COSGN00C.cbl:233], [app/cbl/COSGN00C.cbl:238].
Entities: `CARDDEMO-COMMAREA`, `CDEMO-GENERAL-INFO`, `CDEMO-USER-ID`,
`CDEMO-USER-TYPE`.

---

## 2. Interest calculation — `BR-039` … `BR-067`

Unit `interest-calculation` (`CBACT04C`, jobs `INTCALC`, `DISCGRP`). The four
cross-unit rules this unit also evidences are BR-001 … BR-004 above and are not
repeated here.

### BR-039 · `●` · INTENDED · `R-INT-01`
Interest accrual processes every `TRAN-CAT-BAL-RECORD` of the
transaction-category-balance file, in ascending `TRAN-CAT-KEY` order, and accrues
interest **per (account, transaction type, transaction category)**, summing it
**per account**. No other selection, filter or date window is applied: every row
present in the file is processed exactly once per run.
Anchors: [app/cbl/CBACT04C.cbl:188-222], [app/cbl/CBACT04C.cbl:28-32],
[app/cbl/CBACT04C.cbl:464-467].
Entities: `TRAN-CAT-BAL-RECORD`, `TRAN-CAT-KEY`, `TRANCAT-ACCT-ID`,
`TRANCAT-TYPE-CD`, `TRANCAT-CD`.

### BR-040 · `●` · INTENDED · `R-INT-02`
An account boundary is detected when `TRANCAT-ACCT-ID` differs from the previous
record's account id; at that boundary the *previous* account's accumulated
interest is posted, the accumulator is reset to 0, and the new account's
`ACCOUNT-RECORD` and `CARD-XREF-RECORD` are loaded. The very first record posts
nothing (first-time suppression).
Testable: given rows for accounts A then B, the post for A must happen before any
rate lookup for B, and the accumulator seen by B must start at 0.
Anchors: [app/cbl/CBACT04C.cbl:194-206], [app/cbl/CBACT04C.cbl:200].
Entities: `TRANCAT-ACCT-ID`, `ACCOUNT-RECORD`, `CARD-XREF-RECORD`.

### BR-041 · `●` · INTENDED · `R-INT-03`
Correct grouping depends on the input being ordered by account: the control break
compares only against the *immediately* preceding record, so a non-ascending or
interleaved `TRAN-CAT-BAL-RECORD` stream splits one account into several posts
(each overwriting the account's `ACCT-CURR-BAL` increment independently) instead
of one.
Anchors: [app/cbl/CBACT04C.cbl:28-32], [app/cbl/CBACT04C.cbl:194].
Entities: `TRAN-CAT-BAL-RECORD`, `ACCOUNT-RECORD`, `ACCT-CURR-BAL`.

### BR-042 · `●` · INTENDED · `R-INT-04`
The applicable rate for one balance row is `DIS-INT-RATE` of the
`DIS-GROUP-RECORD` keyed by (`ACCT-GROUP-ID` of the account, `TRANCAT-TYPE-CD`,
`TRANCAT-CD` of the balance row). The pricing group therefore comes from the
**account**, never from the balance row.
Anchors: [app/cbl/CBACT04C.cbl:210-213], [app/cbl/CBACT04C.cbl:415-420],
[app/cpy/CVTRA02Y.cpy:4-10].
Entities: `DIS-GROUP-RECORD`, `DIS-GROUP-KEY`, `ACCT-GROUP-ID`,
`DIS-ACCT-GROUP-ID`, `DIS-INT-RATE`.

### BR-043 · `●` · INTENDED · `R-INT-05`
When no rate row exists for the account's own group (VSAM status `'23'`), the
lookup is retried once with the group id replaced by the reserved value `DEFAULT`
(space-padded to `DEFAULT   `), **keeping the same transaction type and
category**. Two SYSOUT lines (`'DISCLOSURE GROUP RECORD MISSING'`,
`'TRY WITH DEFAULT GROUP CODE'`) are the only operator signal.
`●` **With the shipped reference data this is not an exception path but the only
path.** Every one of the fifty seeded accounts carries `ACCT-GROUP-ID` = spaces,
no `'          '` group exists in the rate table, so the first `READ` returns
`'23'` for every row of every account and the whole portfolio is priced from
`DEFAULT` — see BR-047.
Anchors: [app/cbl/CBACT04C.cbl:416-420], [app/cbl/CBACT04C.cbl:436-439],
[app/cbl/CBACT04C.cbl:443-444], [app/data/ASCII/discgrp.txt:18-34].
Entities: `DIS-GROUP-RECORD`, `ACCT-GROUP-ID`, `DEFAULT`.

### BR-044 · `●` · DEFECT? · `R-INT-06`
The `DEFAULT` fallback does not mirror the named rates everywhere: `DEFAULT`
matches the seeded named group `A000000000` on 16 of 17 (type, category) pairs
but holds **0.00** for type `07` / category `0001` where `A000000000` holds
**15.00**. Any account priced through `DEFAULT` — which, per BR-047, is every
seeded account — therefore accrues 0 % on that one category, and by BR-046
produces no transaction either, with no diagnostic beyond the two DISPLAY lines
of BR-043.
Testable: any account + a `07`/`0001` balance row ⇒ zero accrual, zero
transaction, return code 0.
`●` **Scope correction — the divergence is not exercised by the shipped data.**
All fifty seeded `TRAN-CAT-BAL-RECORD`s carry `TRANCAT-TYPE-CD` = `01` and
`TRANCAT-CD` = `0001` (and `TRAN-CAT-BAL` = `0.00`), a pair on which `DEFAULT`
and `A000000000` agree at 15.00. So the shipped run prices every row at 15.00
through `DEFAULT`, and the 0 % of this rule is reachable only once a `07`/`0001`
balance row exists. The `DEFAULT` path itself is universal (BR-047); this rate
divergence is not.
Anchors: [app/data/ASCII/discgrp.txt:17], [app/data/ASCII/discgrp.txt:34],
[app/data/ASCII/discgrp.txt:18], [app/data/ASCII/discgrp.txt:1],
[app/cbl/CBACT04C.cbl:436-439], [app/cbl/CBACT04C.cbl:214],
[app/data/ASCII/tcatbal.txt:1-50], [app/cpy/CVTRA01Y.cpy:5-9].
Entities: `DIS-GROUP-RECORD`, `DIS-INT-RATE`, `DEFAULT`, `A000000000`,
`ACCT-GROUP-ID`, `TRAN-CAT-BAL-RECORD`.
Open question: "Is `DEFAULT` intended to mirror the standard rates…".

### BR-045 · `●` · DEFECT? · `R-INT-07`
The fallback is **not idempotent and has no fallback of its own**: if the retry
also misses (the account's group already *is* `DEFAULT`, or the (type, category)
pair is undefined under `DEFAULT`), the run **abends with `999`** mid-file, after
earlier accounts have already been rewritten.
`●` The abend route is **explicitly coded**, not implementation-defined: the
`SELECT` for `DISCGRP-FILE` declares `FILE STATUS IS DISCGRP-STATUS`, so the
retry `READ` sets `'23'` and returns control; the very next statements test
`IF DISCGRP-STATUS = '00' … ELSE MOVE 12 TO APPL-RESULT` and, on the `ELSE`,
`PERFORM 9999-ABEND-PROGRAM`.
Anchors: [app/cbl/CBACT04C.cbl:436-439], [app/cbl/CBACT04C.cbl:443-459],
[app/cbl/CBACT04C.cbl:446-458], [app/cbl/CBACT04C.cbl:47-51],
[app/cbl/CBACT04C.cbl:628-632].
Entities: `DIS-GROUP-RECORD`, `DEFAULT`, `999`, `DISCGRP-STATUS`.
Open question: "What is the intended behaviour for an unpriced (type, category)?".

### BR-046 · `●` · **INTENDED + DEFECT? (dual, declared — same `IF` as BR-063)** · `R-INT-08`
A rate of exactly `0` suppresses **both** the accrual and the interest
transaction: no `TRAN-RECORD` is written and `ACCT-CURR-BAL` is not affected for
that (type, category). This is how the whole `ZEROAPR` group and every type
`02`/`03` row behave.

**INTENDED half, as stated:** the zero-rate suppression is the pricing behaviour
a rewrite must preserve.
**⚠ DEFECT? half, on the *same statement*:** `IF DIS-INT-RATE NOT = 0` also
guards the `PERFORM 1400-COMPUTE-FEES` call on the line below it, which is what
makes fees structurally impossible for every zero-rate row (BR-063). The two
rules are **one `IF`** at [app/cbl/CBACT04C.cbl:214-217].
**⚠ Warning a rewrite must carry.** A rewrite that preserves BR-046 by copying
the guard as written locks in BR-063's defect; a rewrite that fixes BR-063 by
removing the guard breaks BR-046. The correct resolution is to **split the
guard**: keep it on the interest branch, move the fee call outside.
Anchors: [app/cbl/CBACT04C.cbl:214-217], [app/cbl/CBACT04C.cbl:215],
[app/cbl/CBACT04C.cbl:216], [app/data/ASCII/discgrp.txt:35-51],
[app/data/ASCII/discgrp.txt:5-10].
Entities: `DIS-INT-RATE`, `ZEROAPR`, `TRAN-RECORD`, `ACCT-CURR-BAL`.
Open question: "should a 0.00 transaction still be recorded for statement/audit?"
— the suppression is coded deliberately, so that half is classed INTENDED pending
that answer.

### BR-047 · `●` · DEFECT? · `R-INT-33`
**No seeded account has a pricing group; the group id is written ten bytes to the
left, in the address field.** `ACCOUNT-RECORD` places `ACCT-ADDR-ZIP PIC X(10)`
at bytes 103-112 and `ACCT-GROUP-ID PIC X(10)` at bytes 113-122 of the 300-byte
record. In all fifty rows of the seeded account file, bytes 103-112 hold
`A000000000` and bytes 113-122 hold ten spaces. `A000000000` is precisely the
name of the one named pricing group in the rate table.
Consequences, each testable:
1. the key `'          ' || type || category` matches no `DIS-GROUP-RECORD`, so
   BR-043's `'23'` retry fires on **every row of every account**;
2. the whole portfolio is repriced from `DEFAULT`, and the seventeen `A000000000`
   rate rows are **dead data** — no code path can reach them with the shipped
   account file;
3. BR-044's `DEFAULT`-vs-named divergence stops being an edge case and becomes
   the production pricing path (its 0 % on `07`/`0001` is still not reached — see
   the scope correction on BR-044);
4. the two DISPLAY lines of BR-043 are emitted once per balance row, so the
   "missing rate" diagnostic is permanently on and carries no information.
`◐` **Which side is the error is not determinable from these files**: either the
seeded data was built against a record layout in which the zip and group fields
are transposed, or the data is simply missing its group id. Nothing in the
repository states the intended byte offsets independently of `CVACT01Y`.
`◐` The byte offsets themselves are computed from the copybook's `PIC` clauses
(`S9(10)V99` DISPLAY = 12 bytes, unsigned/overpunched), not read from a layout
document.
Anchors: [app/data/ASCII/acctdata.txt:1-50], [app/cpy/CVACT01Y.cpy:4-17],
[app/cpy/CVACT01Y.cpy:15-16], [app/data/ASCII/discgrp.txt:1-17],
[app/data/ASCII/discgrp.txt:18-34], [app/cbl/CBACT04C.cbl:210-213],
[app/cbl/CBACT04C.cbl:436-439].
Entities: `ACCOUNT-RECORD`, `ACCT-ADDR-ZIP`, `ACCT-GROUP-ID`, `A000000000`,
`DEFAULT`, `DIS-GROUP-RECORD`.
Open question: "Is `A000000000` the account's pricing group written into the
wrong field, or is `ACCT-GROUP-ID` legitimately blank and `DEFAULT` the intended
pricing for the whole portfolio?" — it decides whether the estate has ever
charged the named rates at all.

### BR-048 · `●` · INTENDED · `R-INT-34`
**The rate's on-disk encoding is part of the money contract.** `DIS-INT-RATE` is
`PIC S9(04)V99` — six zoned-decimal digits, no explicit decimal point, the
implied point between the 4th and 5th digit, and the **sign carried as an
overpunch on the last byte**. On disk `00150{` therefore decodes to `+0015.00` =
15.00 and `00250{` to 25.00; `00000{` is +0. Every rate in the shipped table ends
in `{` (zoned `+0`).
Testable: a reader that treats the six bytes as plain ASCII digits reads `00150{`
as a parse error or as 150; one that drops the overpunch reads 1.50; only the
zoned-decimal decoding yields 15.00. Mis-decoding the last byte changes **every**
rate in the table. Same class of unstated format contract as BR-080 (dates).
Anchors: [app/cpy/CVTRA02Y.cpy:9], [app/data/ASCII/discgrp.txt:1-51],
[app/data/ASCII/discgrp.txt:1], [app/data/ASCII/discgrp.txt:34],
[app/cbl/CBACT04C.cbl:464-465].
Entities: `DIS-INT-RATE`, `DIS-GROUP-RECORD`.

### BR-049 · `●` · INTENDED (`◐` on the rate's unit) · `R-INT-09`
Monthly interest for one (account, transaction type, transaction category) is
`TRAN-CAT-BAL × DIS-INT-RATE ÷ 1200`, stored in a `S9(09)V99` field. The balance
used is the **category** balance `TRAN-CAT-BAL`, never `ACCT-CURR-BAL`.
Worked: `1000.00 × 15.00 ÷ 1200 = 12.50`.
`◐` The divisor read as 100 × 12 — i.e. `DIS-INT-RATE` being an **annual
percentage** — is inferred from the receiving field name `WS-MONTHLY-INT`; the
declaration states no unit.
Anchors: [app/cbl/CBACT04C.cbl:464-465], [app/cpy/CVTRA01Y.cpy:9],
[app/cpy/CVTRA02Y.cpy:9], [app/cbl/CBACT04C.cbl:168].
Entities: `TRAN-CAT-BAL`, `DIS-INT-RATE`, `ACCT-CURR-BAL`.

### BR-050 · `●` · DEFECT? · `R-INT-10`
The `COMPUTE` carries **no `ROUNDED`**, so the quotient is **truncated toward
zero** to 2 decimals — always in the customer's favour on a positive accrual.
Worked: `100.00 × 25.00 ÷ 1200 = 2.08333…` ⇒ `2.08`; `0.00333…` is dropped per
category, per account, per run.
Testable: any (balance, rate) pair whose exact quotient has a non-zero third
decimal must produce the truncated, not the rounded, amount.
Anchors: [app/cbl/CBACT04C.cbl:464-465], [app/cbl/CBACT04C.cbl:168].
Entities: `TRAN-CAT-BAL`, `DIS-INT-RATE`, `TRAN-AMT`.
Open question: "Is truncation the contractual/regulatory rounding rule…".

### BR-051 · `●` · DEFECT? · `R-INT-11`
A **negative (credit) `TRAN-CAT-BAL` produces negative interest**: there is no
sign guard. The negative amount is accumulated, *subtracted* from
`ACCT-CURR-BAL` and written out as a `TRAN-RECORD` with a negative `TRAN-AMT`
under type `'01'` / category `'05'`. Worked: `-500.00 × 15.00 ÷ 1200 = -6.25`.
Anchors: [app/cbl/CBACT04C.cbl:464-467], [app/cbl/CBACT04C.cbl:352],
[app/cbl/CBACT04C.cbl:490].
Entities: `TRAN-CAT-BAL`, `ACCT-CURR-BAL`, `TRAN-RECORD`.
Open question: "Is the business intent to pay interest on credit balances…".

### BR-052 · `●` · DEFECT? · `R-INT-12`
No arithmetic statement on the money path carries `ON SIZE ERROR` — neither the
interest `COMPUTE`, nor `ADD WS-MONTHLY-INT TO WS-TOTAL-INT`, nor
`ADD WS-TOTAL-INT TO ACCT-CURR-BAL` — and the per-account accumulator
(`S9(09)V99`) is **one digit narrower** than its target `ACCT-CURR-BAL`
(`S9(10)V99`). Overflow is therefore never diagnosed. `◐` That it results in
silent high-order truncation is compiler-customary, not a source fact.
Anchors: [app/cbl/CBACT04C.cbl:464-467], [app/cbl/CBACT04C.cbl:352],
[app/cbl/CBACT04C.cbl:169], [app/cpy/CVACT01Y.cpy:7].
Entities: `ACCT-CURR-BAL`, `TRAN-CAT-BAL`.
Open question: "What are the real maximum balance and maximum monthly accrual…".

### BR-053 · `●` · DEFECT? · `R-INT-13`
Accrual is **one full month, unconditionally**: the divisor `1200` hard-codes one
twelfth of a year. There is no proration by days, no accrual-period dates, no
prior-accrual marker and no guard against running the job twice — a second run in
the same month accrues a second full month.
Anchors: [app/cbl/CBACT04C.cbl:464-465], [app/cbl/CBACT04C.cbl:476-480],
[app/cpy/CVACT01Y.cpy:10].
Entities: `DIS-INT-RATE`, `TRAN-CAT-BAL`, `INTCALC`.
Open question: "What is the intended accrual period, and what protects against
the job being run twice for the same month?".

### BR-054 · `●` · INTENDED · `R-INT-14`
At an account boundary, the account's total accrued interest is **added to**
`ACCT-CURR-BAL` (a card balance is debt, so interest increases it) and the
300-byte `ACCOUNT-RECORD` is rewritten in place. Any file status other than `'00'`
on the rewrite abends the run.
Anchors: [app/cbl/CBACT04C.cbl:352], [app/cbl/CBACT04C.cbl:356],
[app/cbl/CBACT04C.cbl:357-369], [app/cpy/CVACT01Y.cpy:7].
Entities: `ACCOUNT-RECORD`, `ACCT-CURR-BAL`, `999`.

### BR-055 · `●` · DEFECT? · `R-INT-16`
**The last account of the run is never posted.** The
`ELSE PERFORM 1050-UPDATE-ACCOUNT` branch is unreachable: the loop condition is
evaluated before each iteration, so the guarding `IF END-OF-FILE = 'N'` is always
true and the ELSE is never taken. For the final account, its interest
`TRAN-RECORD`s are written but `ACCT-CURR-BAL` is never incremented and its cycle
totals are never reset — the transaction file and the account master are left
inconsistent for exactly one account per run.
Testable: a run over N accounts produces N−1 account rewrites and N accounts'
worth of transactions.
Anchors: [app/cbl/CBACT04C.cbl:188-221], [app/cbl/CBACT04C.cbl:350-356].
Entities: `ACCOUNT-RECORD`, `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`,
`ACCT-CURR-CYC-DEBIT`, `TRAN-RECORD`.
Open question: "Is this a known defect, or is the last account's balance
corrected by some downstream process?".

### BR-056 · `●` · DEFECT? · `R-INT-17`
**No eligibility check on the account.** `ACCT-ACTIVE-STATUS` is never examined
(interest accrues on closed/inactive accounts) and `ACCT-CREDIT-LIMIT` is never
examined (interest can push a balance past the credit limit with no flag).
Anchors: [app/cpy/CVACT01Y.cpy:6], [app/cpy/CVACT01Y.cpy:8],
[app/cbl/CBACT04C.cbl:352], [app/cbl/CBACT04C.cbl:350-370].
Entities: `ACCOUNT-RECORD`, `ACCT-CREDIT-LIMIT`, `ACCT-CURR-BAL`.
Open question: "interest accrues on closed/inactive accounts … Is that
intended?".

### BR-057 · `●` · INTENDED · `R-INT-18`
One `TRAN-RECORD` is written **per (account, transaction type, transaction
category) whose rate is non-zero**, carrying: `TRAN-TYPE-CD = '01'`,
`TRAN-CAT-CD = '05'`, `TRAN-SOURCE = 'System'`,
`TRAN-DESC = 'Int. for a/c ' || ACCT-ID`, `TRAN-AMT` = the **per-category**
interest (not the account total), `TRAN-MERCHANT-ID = 0`, merchant name/city/zip
spaces, `TRAN-CARD-NUM` = the card resolved from `CARD-XREF-RECORD`, and both
timestamps set to the current time. Any write status other than `'00'` abends.
Anchors: [app/cbl/CBACT04C.cbl:473-515], [app/cbl/CBACT04C.cbl:482-498],
[app/cbl/CBACT04C.cbl:500], [app/cpy/CVTRA05Y.cpy:4-18].
Entities: `TRAN-RECORD`, `TRAN-TYPE-CD`, `TRAN-CAT-CD`, `TRAN-CARD-NUM`,
`XREF-CARD-NUM`, `'System'`, transaction type `'01'` + category `'05'`.

### BR-058 · `●` · DEFECT? · `R-INT-19`
`TRAN-ID` is minted as `PARM-DATE` (10 chars, straight from the JCL PARM) plus a
6-digit per-run counter. Uniqueness therefore rests entirely on the operator
passing a correct, never-repeated PARM date; the counter **silently wraps to
`000000` after 999999** interest transactions in one run; and `PARM-LENGTH` is
declared but never examined, so a missing or short PARM copies unvalidated
storage into every interest transaction id. (The shared key space with the
poster's ids is BR-004.)
Anchors: [app/cbl/CBACT04C.cbl:474-480], [app/cbl/CBACT04C.cbl:176-178],
[app/jcl/INTCALC.jcl:22].
Entities: `TRAN-ID`, `TRAN-RECORD`, `INTCALC`.
Open questions: "What guarantees transaction-id uniqueness across runs…", "What
is `PARM-DATE` supposed to represent…".

### BR-059 · `●` · DEFECT? · `R-INT-20`
**Bytes 25-100 of `TRAN-DESC` are written uninitialised.** The `STRING` fills
only 24 of the 100 bytes and COBOL leaves the remainder unchanged; `TRAN-RECORD`
is WORKING-STORAGE with no `VALUE` clause, the program has no `INITIALIZE`, and
the only `MOVE SPACES` are the three merchant fields. The same applies to the
trailing `FILLER X(20)`. Whatever the runtime left in storage is written to the
transaction file on every interest record.
Anchors: [app/cbl/CBACT04C.cbl:485-489], [app/cbl/CBACT04C.cbl:473-500],
[app/cpy/CVTRA05Y.cpy:9], [app/cpy/CVTRA05Y.cpy:18].
Entities: `TRAN-RECORD`.

### BR-060 · `●` · DEFECT? · `R-INT-21`
`TRAN-ORIG-TS` and `TRAN-PROC-TS` are set to the **same** value, built at only
**centisecond** resolution (`COB-MIL` + the literal `'0000'`), so interest
transactions written within the same hundredth of a second are indistinguishable
by timestamp and the original/processed distinction is not carried.
Anchors: [app/cbl/CBACT04C.cbl:497-498], [app/cbl/CBACT04C.cbl:613-626],
[app/cbl/CBACT04C.cbl:621-622].
Entities: `TRAN-RECORD`.
Open question: "Is that acceptable for ordering and audit?".

### BR-061 · `●` · DEFECT? · `R-INT-22`
Interest transactions are stamped type `'01'` / category `'05'`, a pair that has
**no rate row under any group, including `DEFAULT`**. If these system-generated
transactions are ever aggregated back into the transaction-category balances, the
next run's lookup misses, falls back to `DEFAULT`, misses again and abends
(BR-045).
Anchors: [app/cbl/CBACT04C.cbl:482-483], [app/data/ASCII/discgrp.txt:1-51],
[app/cbl/CBACT04C.cbl:443-459].
Entities: `TRAN-RECORD`, `DIS-GROUP-RECORD`, transaction type `'01'` + category
`'05'`, `DEFAULT`.
Open question: "Are interest transactions excluded from the balance aggregation,
or is a 01/0005 rate row missing?".

### BR-062 · `●` · DEFECT? · `R-INT-23`
The interest transaction is attributed to **one** card: the cross-reference
alternate key is declared without `WITH DUPLICATES`, so exactly one card per
account is assumed. For a multi-card account the transaction goes to whichever
single card the index returns.
Anchors: [app/cbl/CBACT04C.cbl:37-38], [app/cbl/CBACT04C.cbl:394-395],
[app/cbl/CBACT04C.cbl:495].
Entities: `CARD-XREF-RECORD`, `XREF-CARD-NUM`, `TRAN-CARD-NUM`.
Open question: "Is that a real business invariant? … which card should the
interest transaction be attributed to?".

### BR-063 · `●` · **DEFECT? (dual with BR-046 — declared split, same statement)** · `R-INT-24`
**Fees are not computed.** `1400-COMPUTE-FEES` is an empty stub
(`* To be implemented` + `EXIT.`) although the `INTCALC` job description claims
the step computes interest **and fees**. Furthermore the call site sits *inside*
`IF DIS-INT-RATE NOT = 0`, so implementing the stub where it stands would make
fees structurally impossible for the whole `ZEROAPR` group and for every type
`02`/`03` row — exactly the zero-interest cases a fee would normally cover.
**⚠ Declared split.** The guard at [app/cbl/CBACT04C.cbl:214-217] is `INTENDED`
under BR-046 (the zero-rate suppression of accrual and transaction) and `DEFECT?`
here (the same guard suppressing the fee call). Both verdicts are on one `IF`; a
rewrite must resolve them **together**, not pick one — see BR-046 for the
resolution. Left undeclared, a rewrite preserving BR-046 verbatim locks in this
defect.
Anchors: [app/cbl/CBACT04C.cbl:518-520], [app/jcl/INTCALC.jcl:20],
[app/cbl/CBACT04C.cbl:214-217], [app/cbl/CBACT04C.cbl:216],
[app/data/ASCII/discgrp.txt:35-51].
Entities: `CBACT04C`, `INTCALC`, `DIS-INT-RATE`, `ZEROAPR`.

### BR-064 · `●` · INTENDED · `R-INT-25`
**Fail-fast on missing master data.** A balance row whose account is not in the
account master, or whose account has no cross-reference row, aborts the entire
run (`CALL 'CEE3ABD'` with `ABCODE = 999`, immediate). The DISPLAY that precedes
it is informative, not a recovery: there is no tolerant path and no reject file in
this unit. The only tolerated missing-record case is the disclosure-group miss of
BR-043.
Anchors: [app/cbl/CBACT04C.cbl:372-391], [app/cbl/CBACT04C.cbl:393-413],
[app/cbl/CBACT04C.cbl:422], [app/cbl/CBACT04C.cbl:628-632].
Entities: `ACCOUNT-RECORD`, `CARD-XREF-RECORD`, `999`, `CBACT04C`.

### BR-065 · `●` · DEFECT? · `R-INT-26` (merged rule — absorbs former `R-INT-27`, `R-INT-28`)
**A run has no unit of work, no restart point and no serialisation — so an abend
keeps the money and destroys the evidence.** Three testable consequences of one
fact:
1. **No unit of work, no checkpoint, no restart marker.** Account records are
   rewritten one by one and transactions written as they go; an abend leaves the
   account master partially updated with no rollback, and the program keeps no
   "already accrued" marker, so re-running after a mid-run failure re-accrues
   interest for the accounts already posted [app/cbl/CBACT04C.cbl:350-370],
   [app/cbl/CBACT04C.cbl:356], [app/cbl/CBACT04C.cbl:500],
   [app/cbl/CBACT04C.cbl:628-632].
2. **The abend destroys the audit trail but keeps the money** (was `R-INT-27`).
   The transaction output is allocated `DISP=(NEW,CATLG,DELETE)`, so the
   abnormal-termination disposition discards the whole `SYSTRAN(+1)` generation
   including records already written, while every `REWRITE` applied to the
   `DISP=SHR` account master is permanent. A failed run leaves accounts whose
   `ACCT-CURR-BAL` was increased with **no surviving transaction record of that
   increase** [app/jcl/INTCALC.jcl:37], [app/cbl/CBACT04C.cbl:352-356],
   [app/cbl/CBACT04C.cbl:628-632].
3. **Nothing serialises the account master** (was `R-INT-28`). The job holds
   `ACCTFILE` `DISP=SHR` while the program opens it `I-O` and rewrites it, so
   nothing prevents concurrent readers or updaters from seeing or overwriting
   mid-run state [app/jcl/INTCALC.jcl:33-34], [app/cbl/CBACT04C.cbl:291],
   [app/cbl/CBACT04C.cbl:356].
Entities: `ACCOUNT-RECORD`, `TRAN-RECORD`, `ACCT-CURR-BAL`, `CBACT04C`,
`INTCALC`.
Open question: "What is the operational restart procedure after a mid-run
abend…".

### BR-066 · `●` · INTENDED · `R-INT-38`
**Every file open and close is status-gated and abends on anything but `'00'` —
there is no degraded mode.** All five opens run before any record is read
[app/cbl/CBACT04C.cbl:182-186] and each sets `APPL-RESULT` to 12 on a non-`'00'`
status, displays a message, dumps the status and performs `9999-ABEND-PROGRAM`
[app/cbl/CBACT04C.cbl:234-250]; all five closes follow the identical shape
[app/cbl/CBACT04C.cbl:522-627]. Consequences a rewrite must reproduce: a missing
or unavailable rate table, cross-reference, account master or transaction output
stops the run **before** any money moves, and a close failure is as fatal as an
open failure.
`◐` Unlike the poster (BR-113), this ordering has no silent-success hazard:
`CBACT04C` never sets a `RETURN-CODE`, so there is no completion signal for a late
abend to suppress; the run's only outcome signals are the abend itself and the
`DISP` of `SYSTRAN(+1)` (BR-065).
Anchors: [app/cbl/CBACT04C.cbl:182-186], [app/cbl/CBACT04C.cbl:234-250],
[app/cbl/CBACT04C.cbl:224-232], [app/cbl/CBACT04C.cbl:628-632].
Entities: `CBACT04C`, `999`, `APPL-RESULT`.

### BR-067 · `●` · INTENDED · `R-INT-30`
The rate table is (re)built wholesale by the `DISCGRP` job: IDCAMS
`DELETE CLUSTER` (followed by `SET MAXCC = 0` so a failed delete does not stop the
job), then `DEFINE CLUSTER` with `KEYS(16 0)` / `RECORDSIZE(50 50)` / `INDEXED`,
then `REPRO` from the flat file. The KSDS is **replaced, not merged** — every
previous rate row disappears. `DISCGRP` must therefore have run before `INTCALC`
can find any rate (`◐`, from the read/write direction of the two jobs).
Anchors: [app/jcl/DISCGRP.jcl:22-28], [app/jcl/DISCGRP.jcl:33-49],
[app/jcl/DISCGRP.jcl:54-61], [app/jcl/INTCALC.jcl:35-36].
Entities: `DISCGRP`, `INTCALC`, `DIS-GROUP-RECORD`.

---

## 3. Transaction posting — `BR-068` … `BR-123`

Unit `transaction-posting` (`CBTRN01C`, `CBTRN02C`, copybooks `CVTRA05Y`,
`CVTRA06Y`, and the jobs `COMBTRAN`, `DALYREJS`, `POSTTRAN`, `TRANFILE`,
`TRANIDX`). The four cross-unit rules this unit also evidences are BR-001 …
BR-004 above and are not repeated here.

### 3.1 Driving loop and verdict protocol

### BR-068 · `●` · INTENDED · `R-POST-01`
Every daily transaction is processed exactly once, in file order: the poster
reads `AWS.M2.CARDDEMO.DALYTRAN.PS` sequentially and, for each record read with
status `'00'`, increments the processed counter and runs the validation/posting
decision exactly once; the loop ends on status `'10'`.
Anchors: [app/cbl/CBTRN02C.cbl:202-219], [app/cbl/CBTRN02C.cbl:345-369].
Entities: `DALYTRAN-RECORD`.

### BR-069 · `●` · INTENDED · `R-POST-02`
The verdict is reset before each record is validated: `WS-VALIDATION-FAIL-REASON`
is set to 0 and its description to SPACES before `1500-VALIDATE-TRAN` runs, so no
verdict can leak from the previous record.
Anchors: [app/cbl/CBTRN02C.cbl:208-210].
Entities: `WS-VALIDATION-TRAILER`.

### BR-070 · `●` · INTENDED · `R-POST-03`
A transaction is posted **if and only if** its reason code is 0 after validation;
otherwise it is counted and written to the rejects file.
Anchors: [app/cbl/CBTRN02C.cbl:211-216].
Entities: `DALYTRAN-RECORD`, `REJECT-RECORD`.

### BR-071 · `●` · INTENDED · `R-POST-04`
A read error on the daily feed aborts the whole run: any `DALYTRAN` read status
other than `'00'` or `'10'` displays the status and abends the program; no record
is skipped and no partial-file completion exists.
Anchors: [app/cbl/CBTRN02C.cbl:345-369], [app/cbl/CBTRN01C.cbl:202-225].
Entities: `DALYTRAN-RECORD`.

### BR-072 · `●` · DEFECT? · `R-POST-05`
An abend is always LE `CEE3ABD` with ABCODE 999 and TIMING 0: every failure path
in both programs ends in the same abend call; there is no distinguishing abend
code per failure class, which makes operational triage impossible. `◐` `TIMING =
0` is the LE convention for "abend immediately, no normal termination
processing".
Anchors: [app/cbl/CBTRN02C.cbl:707-711], [app/cbl/CBTRN01C.cbl:469-473].

### 3.2 The validation sequence — exact order, with reason codes

`●` `1500-VALIDATE-TRAN` applies its checks in the order below and contains the
comment `* ADD MORE VALIDATIONS HERE`, marking the sequence as deliberately
incomplete [app/cbl/CBTRN02C.cbl:370-378].

### BR-073 · `●` · INTENDED · `R-POST-06`
**Check 1 (first):** the card number must exist in the card / account
cross-reference, else the transaction is rejected with reason `0100`
`'INVALID CARD NUMBER FOUND'`. The key is `DALYTRAN-CARD-NUM`; a hit supplies
`XREF-ACCT-ID`, which is the only source of the account id for every later step.
Anchors: [app/cbl/CBTRN02C.cbl:380-392], [app/cbl/CBTRN02C.cbl:394],
[app/cbl/CBTRN02C.cbl:469].
Entities: `DALYTRAN-RECORD`, `CARD-XREF-RECORD`, `REJECT-RECORD`.

### BR-074 · `●` · INTENDED · `R-POST-07`
Check 1 short-circuits: if the card is unknown, no further check runs.
`1500-B-LOOKUP-ACCT` is performed only when the reason is still 0, so a record
rejected `0100` never reaches the account, limit or expiry tests.
Anchors: [app/cbl/CBTRN02C.cbl:371-376].
Entities: `DALYTRAN-RECORD`.

### BR-075 · `●` · INTENDED · `R-POST-08`
**Check 2 (second):** the account the card resolves to must exist in the account
master, else reason `0101` `'ACCOUNT RECORD NOT FOUND'`. Keyed on `XREF-ACCT-ID`.
Anchors: [app/cbl/CBTRN02C.cbl:393-399].
Entities: `CARD-XREF-RECORD`, `ACCOUNT-RECORD`, `REJECT-RECORD`.

### BR-076 · `●` · INTENDED · `R-POST-09`
**Check 2a (third, only when the account was found):** the projected cycle
exposure must not exceed the credit limit, else reason `0102`
`'OVERLIMIT TRANSACTION'`. Projected exposure is
`WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`; the
transaction passes when `ACCT-CREDIT-LIMIT >= WS-TEMP-BAL`.
Anchors: [app/cbl/CBTRN02C.cbl:403-413].
Entities: `ACCOUNT-RECORD`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`,
`ACCT-CREDIT-LIMIT`, `DALYTRAN-AMT`, `WS-TEMP-BAL`.

### BR-077 · `●` · INTENDED · `R-POST-10`
The credit-limit boundary is **inclusive**: a transaction landing exactly on the
limit is accepted — the test is `>=`, not `>`. Testable: limit 5 000.00, cycle
credit 4 900.00, cycle debit 0.00, amount 100.00 → posted.
Anchors: [app/cbl/CBTRN02C.cbl:407].
Entities: `ACCT-CREDIT-LIMIT`, `WS-TEMP-BAL`.

### BR-078 · `●` · DEFECT? · `R-POST-11`
The credit-limit test **ignores the account's outstanding balance**:
`ACCT-CURR-BAL` is not an operand of the test; only the two current-cycle buckets
and the incoming amount are. An account far over its limit in `ACCT-CURR-BAL` but
with freshly-zeroed cycle buckets authorises normally. Available credit is
computed from cycle activity, not from what is owed. (The cross-unit join is
BR-003.)
Anchors: [app/cbl/CBTRN02C.cbl:403-405], [app/cpy/CVACT01Y.cpy:7].
Entities: `ACCT-CURR-BAL`, `ACCT-CREDIT-LIMIT`.

### BR-079 · `●` · INTENDED · `R-POST-12`
**Check 2b (fourth, also only when the account was found):** the transaction must
not originate after the account's expiry date, else reason `0103`
`'TRANSACTION RECEIVED AFTER ACCT EXPIRATION'`. The test is
`ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` (source typo preserved).
Anchors: [app/cbl/CBTRN02C.cbl:414-420], [app/cpy/CVACT01Y.cpy:11].
Entities: `ACCOUNT-RECORD`, `ACCT-EXPIRAION-DATE`, `DALYTRAN-RECORD`.

### BR-080 · `●` · DEFECT? · `R-POST-13`
The expiry test is an **alphanumeric string comparison, not a date comparison**:
`PIC X(10)` against the first 10 bytes of a `PIC X(26)` timestamp. `◐` It yields
a correct chronological ordering only if both are `YYYY-MM-DD`; no declaration,
comment or literal in the repository states the format (Q-03). An unstated format
contract inside a money-path test.
Anchors: [app/cbl/CBTRN02C.cbl:414], [app/cpy/CVACT01Y.cpy:11],
[app/cpy/CVTRA06Y.cpy:16].
Entities: `ACCT-EXPIRAION-DATE`, `DALYTRAN-RECORD`.

### BR-081 · `●` · DEFECT? · `R-POST-14`
Checks 2a and 2b are **NOT** mutually short-circuited: a transaction that is both
over limit and past expiry is reported as `0103` only. The expiry test runs
unconditionally after the limit test and overwrites reason 102 with 103, so the
over-limit condition disappears from the reject file entirely.
Anchors: [app/cbl/CBTRN02C.cbl:407-420], [app/cbl/CBTRN02C.cbl:410],
[app/cbl/CBTRN02C.cbl:417].
Entities: `WS-VALIDATION-TRAILER`, `REJECT-RECORD`.

### BR-082 · `●` · DEFECT? · `R-POST-15`
The projected-exposure accumulator is one decimal digit **narrower than its own
operands**: `WS-TEMP-BAL` is `PIC S9(09)V99` while `ACCT-CURR-CYC-CREDIT`,
`ACCT-CURR-CYC-DEBIT` and `ACCT-CREDIT-LIMIT` are `PIC S9(10)V99`, and the
`COMPUTE` carries no `ROUNDED` and no `ON SIZE ERROR`. `◐` A projected exposure
of 1 000 000 000.00 or more is truncated on the left, which can turn an
over-limit transaction into an apparently small one and let it post.
Anchors: [app/cbl/CBTRN02C.cbl:187], [app/cbl/CBTRN02C.cbl:403-405],
[app/cpy/CVACT01Y.cpy:8], [app/cpy/CVACT01Y.cpy:13-14].
Entities: `WS-TEMP-BAL`, `ACCT-CREDIT-LIMIT`.

### BR-083 · `●` · DEFECT? · `R-POST-16`
Account status is never checked: transactions post to closed or inactive
accounts. `ACCT-ACTIVE-STATUS` exists on the record but appears in no statement
of `CBTRN02C`'s PROCEDURE DIVISION.
Anchors: [app/cpy/CVACT01Y.cpy:6], [app/cbl/CBTRN02C.cbl:193-727].
Entities: `ACCOUNT-RECORD`.

### BR-084 · `●` · DEFECT? · `R-POST-17`
There is **no cash-advance-specific limit**: `ACCT-CASH-CREDIT-LIMIT` is never
referenced; every transaction type is tested against the single
`ACCT-CREDIT-LIMIT`.
Anchors: [app/cpy/CVACT01Y.cpy:9], [app/cbl/CBTRN02C.cbl:193-727].
Entities: `ACCOUNT-RECORD`.

### BR-085 · `●` · DEFECT? · `R-POST-18`
There is **no card-level check at all**: card status and card expiry are never
tested. `CBTRN02C` does not even allocate the card file; the card number is used
only as the cross-reference key.
Anchors: [app/cbl/CBTRN02C.cbl:29-61], [app/cbl/CBTRN02C.cbl:382].
Entities: `DALYTRAN-RECORD`, `CARD-XREF-RECORD`.

### BR-086 · `●` · DEFECT? · `R-POST-19`
The amount, the transaction type code and the category code are **never
validated**: `DALYTRAN-AMT` gets no range or sign check; `DALYTRAN-TYPE-CD` and
`DALYTRAN-CAT-CD` are checked against no code table — they are moved straight
into the posted record and used as part of the category-balance key, creating a
new balance row for any unknown code (see BR-094).
Anchors: [app/cbl/CBTRN02C.cbl:426-427], [app/cbl/CBTRN02C.cbl:470-471],
[app/cbl/CBTRN02C.cbl:503-510].
Entities: `DALYTRAN-RECORD`, `TRAN-CAT-BAL-RECORD`.

### BR-087 · `●` · DEFECT? · `R-POST-20`
An **infrastructure failure** on the cross-reference or account read is reported
to the business as a **validation rejection**: both reads are guarded by
`INVALID KEY` only, with no `FILE STATUS` check, so an I/O error (as opposed to
"not found") produces reason `0100` or `0101`. `◐` A broken index would therefore
reject an entire day's file with RC=4 rather than abending.
Anchors: [app/cbl/CBTRN02C.cbl:383-391], [app/cbl/CBTRN02C.cbl:395-421].
Entities: `CARD-XREF-RECORD`, `ACCOUNT-RECORD`, `REJECT-RECORD`.

### BR-088 · `●` · INTENDED (as the catalogue) · `R-POST-21`
The complete reason-code catalogue is `0000`, `0100`, `0101`, `0102`, `0103`
(plus `0109`, which never reaches the rejects file — BR-100). Codes 104-108 do
not exist in the source; the numbering jumps from 103 to 109. `○` Whether the gap
encodes retired rules is not decidable from the code (Q-04).
Anchors: [app/cbl/CBTRN02C.cbl:208-209], [app/cbl/CBTRN02C.cbl:385-387],
[app/cbl/CBTRN02C.cbl:397-399], [app/cbl/CBTRN02C.cbl:410-412],
[app/cbl/CBTRN02C.cbl:417-419], [app/cbl/CBTRN02C.cbl:556-558].
Entities: `WS-VALIDATION-TRAILER`.

### 3.3 Posting — what is written where, and which balances move

### BR-089 · `●` · INTENDED · `R-POST-22`
A posted transaction copies **every business field** of the input record
unchanged into the transaction master record: twelve fields moved one-for-one,
each pair of identical picture, so no truncation occurs — id, type code, category
code, source, description, amount, merchant id / name / city / zip, card number,
origination timestamp.
Anchors: [app/cbl/CBTRN02C.cbl:425-436], [app/cpy/CVTRA06Y.cpy:4-18],
[app/cpy/CVTRA05Y.cpy:4-18].
Entities: `DALYTRAN-RECORD`, `TRAN-RECORD`.

### BR-090 · `●` · INTENDED (posting stamp) · `R-POST-23`
The processing timestamp of a posted transaction is the **machine clock at
posting time**, and the input's own processing timestamp is discarded:
`TRAN-PROC-TS` is overwritten with `FUNCTION CURRENT-DATE` reformatted to the DB2
shape; `DALYTRAN-PROC-TS` is read from the input and never used. `◐` The
fractional part is hundredths padded with four zeros, so the stamp has 10 ms
granularity at best and many transactions of a run share a value — which is why
the alternate index over that field is `NONUNIQUEKEY`. The granularity itself is
the `DEFECT?` recorded in BR-091.
Anchors: [app/cbl/CBTRN02C.cbl:437-438], [app/cbl/CBTRN02C.cbl:692-705],
[app/cpy/CVTRA06Y.cpy:17], [app/jcl/TRANIDX.jcl:27-28].
Entities: `TRAN-RECORD`, `DALYTRAN-RECORD`.

### BR-091 · `●` · DEFECT? · `R-POST-24`
The posted transaction has **no business date and no time zone**: neither program
takes a run-date parameter (no `LINKAGE SECTION`, no `PROCEDURE DIVISION USING`),
and the five bytes of `CURRENT-DATE` carrying the time-zone offset are discarded.
Re-running the same daily file on a different day stamps different values.
Anchors: [app/cbl/CBTRN02C.cbl:193], [app/cbl/CBTRN02C.cbl:158],
[app/cbl/CBTRN02C.cbl:692-705].
Entities: `TRAN-RECORD`.

### BR-092 · `●` · DEFECT? · `R-POST-25`
The trailing 20 bytes of every posted transaction record are never set:
`FILLER PIC X(20)` (bytes 331-350) is the target of no `MOVE` in the posting
paragraph, and `TRAN-RECORD` is a WORKING-STORAGE item with no `VALUE` clause, so
every record of a run carries the same undefined content.
Anchors: [app/cpy/CVTRA05Y.cpy:18], [app/cbl/CBTRN02C.cbl:107],
[app/cbl/CBTRN02C.cbl:425-438].
Entities: `TRAN-RECORD`.

### BR-093 · `●` · INTENDED (as the order) · `R-POST-26`
Posting applies three persistent effects in a fixed order: **category balance,
then account balances, then the transaction master record**. Both balance
mutations are committed to disk before the master record is written. Its
consequence is BR-101.
Anchors: [app/cbl/CBTRN02C.cbl:440-442].
Entities: `TRAN-CAT-BAL-RECORD`, `ACCOUNT-RECORD`, `TRAN-RECORD`.

### BR-094 · `●` · INTENDED · `R-POST-27`
The category balance is keyed on (account id **from the cross-reference**,
transaction type code, transaction category code); if no such row exists it is
created with the transaction amount as its balance, otherwise the amount is added
to the existing balance. The account id comes from `XREF-ACCT-ID`, not from the
account record. The create path `INITIALIZE`s the record, sets the three key
parts, adds the amount to the just-zeroed balance and `WRITE`s; the update path
adds and `REWRITE`s. Both tolerate only status `'00'`, else abend; the read
tolerates `'00'` or `'23'`, else abend.
Anchors: [app/cbl/CBTRN02C.cbl:467-542], [app/cbl/CBTRN02C.cbl:469-471],
[app/cbl/CBTRN02C.cbl:503-524], [app/cbl/CBTRN02C.cbl:526-542].
Entities: `TRAN-CAT-BAL-RECORD`, `TRAN-CAT-KEY`, `TRAN-CAT-BAL`,
`CARD-XREF-RECORD`, `DALYTRAN-AMT`.

### BR-095 · `●` · DEFECT? · `R-POST-28`
A newly created category-balance row carries **residual bytes from the previously
read row**: `INITIALIZE` without `REPLACING` does not touch `FILLER` items, so
the `FILLER PIC X(22)` of the new record keeps whatever the previous
`READ ... INTO TRAN-CAT-BAL-RECORD` left in working storage — i.e. data belonging
to another account's balance row.
Anchors: [app/cbl/CBTRN02C.cbl:504], [app/cbl/CBTRN02C.cbl:474],
[app/cpy/CVTRA01Y.cpy:10].
Entities: `TRAN-CAT-BAL-RECORD`.

### BR-096 · `●` · INTENDED · `R-POST-29`
The account's current balance moves by the **signed** transaction amount: a
positive amount INCREASES it (`ADD DALYTRAN-AMT TO ACCT-CURR-BAL`). Testable:
balance 800.00 + amount 150.00 → 950.00; balance 800.00 + amount -300.00 →
500.00.
Anchors: [app/cbl/CBTRN02C.cbl:547], [app/cpy/CVACT01Y.cpy:7].
Entities: `ACCOUNT-RECORD`, `ACCT-CURR-BAL`, `DALYTRAN-AMT`.

### BR-097 · `●` · INTENDED (the routing) · `R-POST-30`
The amount is routed to exactly one cycle bucket by its sign: `>= 0` to the
current-cycle **credit** bucket, `< 0` to the current-cycle **debit** bucket. A
zero-amount transaction is routed to the CREDIT bucket. The sign convention and
its consequence are BR-098.
Anchors: [app/cbl/CBTRN02C.cbl:548-552].
Entities: `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`, `DALYTRAN-AMT`.

### BR-098 · `●` · DEFECT? · `R-POST-31`
The debit bucket accumulates **NEGATIVE** values while the credit-limit rule
**SUBTRACTS** it, so a payment or refund **raises** the measured exposure instead
of lowering it. `ADD DALYTRAN-AMT TO ACCT-CURR-CYC-DEBIT` stores the signed
(negative) amount; the limit formula computes `... - ACCT-CURR-CYC-DEBIT ...`.
Worked, testable: cycle credit 1 000.00, cycle debit -200.00; a -300.00 payment
posts, leaving cycle debit -500.00; the NEXT transaction's projected exposure is
`1000.00 - (-500.00) + amt = 1500.00 + amt` — the payment ADDED 300.00 of
measured exposure. `○` Whether the bucket is meant to hold a positive magnitude
(making the `-` right and the `ADD` wrong) or a signed value (making the `-`
wrong) is not settleable from the code — Q-05.
Anchors: [app/cbl/CBTRN02C.cbl:551], [app/cbl/CBTRN02C.cbl:404].
Entities: `ACCT-CURR-CYC-DEBIT`, `WS-TEMP-BAL`, `ACCT-CREDIT-LIMIT`.

### BR-099 · `●` · DEFECT? · `R-POST-32`
No money arithmetic anywhere in the unit is protected against overflow: none of
the three account `ADD`s nor the two category-balance `ADD`s carries `ROUNDED` or
`ON SIZE ERROR`. `◐` A single maximal `DALYTRAN-AMT` (`PIC S9(09)V99`, up to
999 999 999.99) applied to an account field already at or above 9 000 000 000.00
(`PIC S9(10)V99`) discards the high-order digit silently; a category balance
(`PIC S9(09)V99`) past 999 999 999.99 wraps the same way.
Anchors: [app/cbl/CBTRN02C.cbl:547-551], [app/cbl/CBTRN02C.cbl:508],
[app/cbl/CBTRN02C.cbl:527], [app/cpy/CVACT01Y.cpy:7],
[app/cpy/CVACT01Y.cpy:13-14], [app/cpy/CVTRA06Y.cpy:10],
[app/cpy/CVTRA01Y.cpy:9].
Entities: `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`,
`TRAN-CAT-BAL`, `DALYTRAN-AMT`.

### BR-100 · `●` · DEFECT? · `R-POST-34`
**A failed account REWRITE is invisible**: the transaction still posts, nothing
is rejected, no counter and no return code records it.
`2800-UPDATE-ACCOUNT-REC` is the only money-moving paragraph with no
`FILE STATUS` gate at all, so any non-invalid-key failure (e.g. a `'9x'` logic
error) is unnoticed. Its `INVALID KEY` branch sets reason `0109`, but that is set
AFTER the `IF WS-VALIDATION-FAIL-REASON = 0` decision already chose the posting
branch, so the reject writer is never reached; control returns and the master
write proceeds, and the next record resets the reason to 0.
Anchors: [app/cbl/CBTRN02C.cbl:554-559], [app/cbl/CBTRN02C.cbl:211-216],
[app/cbl/CBTRN02C.cbl:441-442], [app/cbl/CBTRN02C.cbl:208].
Entities: `ACCOUNT-RECORD`, `WS-VALIDATION-TRAILER`, `TRAN-RECORD`.

### BR-101 · `●` · DEFECT? · `R-POST-35` (merged rule — absorbs former `R-POST-33`, `R-POST-38`, `R-POST-39`)
**There is no unit of work: the three persistent effects of one transaction are
not atomic, and nothing is ever backed out.** `●` The program runs under plain
batch JCL with no CICS, no DB2, no syncpoint and no rollback verb; updates go
record-by-record straight to VSAM, and every mutated cluster is allocated
`DISP=SHR` with no backup taken in the job. The three effects of one transaction
are three unprotected `PERFORM`s in a row — `2700-UPDATE-TCATBAL`,
`2800-UPDATE-ACCOUNT-REC`, `2900-WRITE-TRANSACTION-FILE`
[app/cbl/CBTRN02C.cbl:440-442] — so any failure after the first leaves the
earlier ones applied.
Consequences, each separately testable:
1. **Mid-file abend:** an abend at transaction *n* leaves transactions 1..*n*-1
   fully applied to the account master and the category balances with no marker
   of where it stopped [app/cbl/CBTRN02C.cbl:510], [app/cbl/CBTRN02C.cbl:528],
   [app/cbl/CBTRN02C.cbl:554], [app/cbl/CBTRN02C.cbl:564],
   [app/jcl/POSTTRAN.jcl:39-42].
2. **A failed master write abends with the money already moved** (was
   `R-POST-33`). The master key is `TRAN-ID`, taken verbatim from `DALYTRAN-ID`
   [app/cbl/CBTRN02C.cbl:425], under `KEYS(16 0)` [app/jcl/TRANFILE.jcl:53]; any
   status other than `'00'` displays, dumps and abends
   [app/cbl/CBTRN02C.cbl:562-579] — *after* the category balance and the account
   balance have persisted. Money moves with no transaction record behind it.
3. **Re-posting the same daily file doubles the money, and the artefact an
   operator would inspect hides it** (was `R-POST-38`). `◐` Each run re-executes
   the balance `ADD`s against the same `DISP=SHR` clusters
   [app/cbl/CBTRN02C.cbl:547], [app/cbl/CBTRN02C.cbl:508],
   [app/cbl/CBTRN02C.cbl:527], while the transaction master still looks correct
   because it was emptied and reloaded by the `OPEN OUTPUT`
   [app/cbl/CBTRN02C.cbl:256] (BR-104). The operation is not idempotent, and
   there is no duplicate check to catch it (BR-103).
4. **Two input records sharing a transaction id abend the run after both have
   moved the balances** (was `R-POST-39`). `◐` The second `WRITE` collides on the
   unique KSDS key and returns a non-`'00'` status, which abends
   [app/cbl/CBTRN02C.cbl:566-578] — at a point where the category balance and the
   account balance have been updated twice [app/cbl/CBTRN02C.cbl:440-442].
Anchors: [app/cbl/CBTRN02C.cbl:193-727], [app/jcl/POSTTRAN.jcl:1-42],
[app/cbl/CBTRN02C.cbl:440-442], [app/jcl/POSTTRAN.jcl:39-42].
Entities: `ACCOUNT-RECORD`, `TRAN-CAT-BAL-RECORD`, `TRAN-RECORD`,
`DALYTRAN-RECORD`.

### BR-102 · `●` · DEFECT? · `R-POST-36`
There is **no restart facility and no safe re-run point**: no `CHKPT` DD, no
`RESTART=` parameter and no `SYNCPOINT` anywhere in the job or the program; the
input file is read `DISP=SHR` with no position marker. `○` The documented restart
procedure, if any, is not in the code — Q-07.
Anchors: [app/jcl/POSTTRAN.jcl:1-42], [app/jcl/POSTTRAN.jcl:30-31],
[app/cbl/CBTRN02C.cbl:193-727].
Entities: `DALYTRAN-RECORD`.

### 3.4 Duplicates and idempotency

### BR-103 · `●` · DEFECT? · `R-POST-37`
**No duplicate detection exists**: a transaction id is never checked against the
transaction master before posting. The master is opened `OUTPUT`, not `I-O`, so
it cannot even be read; the only verb ever issued against it is `WRITE`.
`CBTRN01C` performs no duplicate check either — it opens the master and never
reads it.
Anchors: [app/cbl/CBTRN02C.cbl:256], [app/cbl/CBTRN02C.cbl:564],
[app/cbl/CBTRN01C.cbl:345], [app/cbl/CBTRN01C.cbl:203].
Entities: `TRAN-RECORD`, `DALYTRAN-RECORD`.

### BR-104 · `◐` · DEFECT? · `R-POST-40`
**Every posting run empties the transaction master before writing to it.** `●`
The program codes `OPEN OUTPUT` on a file declared `ORGANIZATION IS INDEXED` and
the job points that DD at the live master `DISP=SHR`. `◐` On a VSAM KSDS,
`OPEN OUTPUT` is a load open — it replaces the cluster's contents. Stated `◐`:
the anchors prove the verb and the allocation, not the access-method behaviour,
which is external knowledge asserted nowhere in this repository and is the
premise a reviewer should confirm first (Q-02 / Q-14).
Anchors: [app/cbl/CBTRN02C.cbl:254-270], [app/cbl/CBTRN02C.cbl:256],
[app/jcl/POSTTRAN.jcl:28-29].
Entities: `TRAN-RECORD`.

### BR-105 · `●` · INTENDED · `R-POST-64`
The two money files are opened `I-O`, **in place**: unlike the transaction
master, the account master and the category balances are updated, never reloaded.
`OPEN I-O  ACCOUNT-FILE` [app/cbl/CBTRN02C.cbl:311] and
`OPEN I-O  TCATBAL-FILE` [app/cbl/CBTRN02C.cbl:329] are what make the `REWRITE`s
[app/cbl/CBTRN02C.cbl:528], [app/cbl/CBTRN02C.cbl:554] legal, and what let the
create path `WRITE` a new category row into an existing cluster
[app/cbl/CBTRN02C.cbl:510]. They are also what keeps those two clusters from
being emptied at start-up the way the transaction master is by its `OPEN OUTPUT`
(BR-104) [app/cbl/CBTRN02C.cbl:256].
Testable, and the reason this is a rule rather than a detail: a rewrite that
load-opens or truncates-and-reloads the account master or the category balances
**destroys every balance for accounts that have no transaction in the day's
feed** — which is most of them. The three files' open modes are **not**
interchangeable. `●` Both opens are status-gated and abend on anything but `'00'`
[app/cbl/CBTRN02C.cbl:309-325], [app/cbl/CBTRN02C.cbl:327-343] — see BR-113.
Anchors: [app/cbl/CBTRN02C.cbl:311], [app/cbl/CBTRN02C.cbl:329],
[app/cbl/CBTRN02C.cbl:51-61], [app/cbl/CBTRN02C.cbl:256].
Entities: `ACCOUNT-RECORD`, `TRAN-CAT-BAL-RECORD`, `TRAN-RECORD`.

### 3.5 Rejection and outcome reporting

### BR-106 · `●` · INTENDED · `R-POST-41`
A rejected transaction is written as the complete unmodified 350-byte input
record followed by an 80-byte verdict (4-digit reason code + 76-character
description), **430 bytes in total**. Because the whole input record is carried
verbatim, a rejected transaction can be corrected and resubmitted — the reject
record is a superset of the input. The JCL `LRECL=430` matches exactly.
Anchors: [app/cbl/CBTRN02C.cbl:446-451], [app/cbl/CBTRN02C.cbl:176-182],
[app/cbl/CBTRN02C.cbl:81-84], [app/jcl/POSTTRAN.jcl:36].
Entities: `REJECT-RECORD`, `WS-VALIDATION-TRAILER`, `FD-REJS-RECORD`,
`DALYTRAN-RECORD`.

### BR-107 · `●` · INTENDED · `R-POST-42`
A failed reject write abends the run.
Anchors: [app/cbl/CBTRN02C.cbl:452-464].
Entities: `REJECT-RECORD`.

### BR-108 · `●` · DEFECT? · `R-POST-43`
Rejected transactions are **never reprocessed automatically**: no program or JCL
in the unit reads `AWS.M2.CARDDEMO.DALYREJS`; the posting job only writes it and
the `DALYREJS` job only defines the GDG base. Rejected money has no closed loop.
`○` The manual procedure is outside the code — Q-06.
Anchors: [app/jcl/POSTTRAN.jcl:34-38], [app/jcl/DALYREJS.jcl:21-28].
Entities: `REJECT-RECORD`.

### BR-109 · `●` · DEFECT? · `R-POST-44`
**Every reject of a run is destroyed if the run later abends**: the rejects
generation is allocated `DISP=(NEW,CATLG,DELETE)`, whose third subparameter is
the abnormal-termination disposition. An abend raised by a LATER transaction
scratches the whole generation, losing rejects already written — the audit trail
of rejected money is discarded exactly in the failure case where it is most
needed.
Anchors: [app/jcl/POSTTRAN.jcl:34].
Entities: `REJECT-RECORD`.

### BR-110 · `●` · INTENDED · `R-POST-45`
Only the five most recent reject generations are retained; older ones are
physically scratched (`DEFINE GENERATIONDATAGROUP ... LIMIT(5) SCRATCH`).
Anchors: [app/jcl/DALYREJS.jcl:21-28].
Entities: `REJECT-RECORD`.

### BR-111 · `●` · INTENDED · `R-POST-46`
The run ends with return code 4 **if and only if** at least one transaction was
rejected, and 0 otherwise; the counts of processed and rejected transactions are
reported to the job log.
Anchors: [app/cbl/CBTRN02C.cbl:227-232].
Entities: `DALYTRAN-RECORD`, `REJECT-RECORD`.

### BR-112 · `●` · DEFECT? · `R-POST-47`
**Nothing acts on that return code**: no step in any job of the unit is
conditioned on a previous step's outcome. Not one `COND=` and not one `RESTART=`
parameter exists in any of the five jobs; the only conditional logic anywhere is
an IDCAMS `IF MAXCC LE 08 THEN SET MAXCC = 0` control statement inside
`TRANFILE STEP05`. `◐` Every multi-step job therefore runs all its steps
regardless of what the previous step returned.
Anchors: [app/jcl/POSTTRAN.jcl:23-42], [app/jcl/COMBTRAN.jcl:1-52],
[app/jcl/DALYREJS.jcl:1-32], [app/jcl/TRANFILE.jcl:1-125],
[app/jcl/TRANIDX.jcl:1-58], [app/jcl/TRANFILE.jcl:37],
[app/jcl/TRANFILE.jcl:40].

### BR-113 · `●` · **INTENDED + DEFECT? (dual, declared)** · `R-POST-65`
Every open and close is status-gated and abends on anything but `'00'`; **but the
six closes run BEFORE the counters and the return code**, so a close failure
abends a run whose money is already applied, whose rejects are scratched, and
which never set RC 4.
`●` **The protocol.** All six files are opened before the first record is read
[app/cbl/CBTRN02C.cbl:195-200], each open setting `APPL-RESULT` to 12 on a
non-`'00'` status, displaying, dumping the status and performing
`9999-ABEND-PROGRAM` [app/cbl/CBTRN02C.cbl:236-252],
[app/cbl/CBTRN02C.cbl:254-270], [app/cbl/CBTRN02C.cbl:291-307]. All six closes
repeat the identical shape [app/cbl/CBTRN02C.cbl:582-690]. There is no degraded
mode: a file that cannot be opened or closed stops the run.
`●` **The ordering, and why it matters.** `MAIN-PARA` performs the six closes at
[app/cbl/CBTRN02C.cbl:221-226], and only then displays the processed and rejected
counts and sets `MOVE 4 TO RETURN-CODE` [app/cbl/CBTRN02C.cbl:227-231]. So a
close that fails takes the abend path at a point where (1) every validated
transaction's three effects are already permanent on the `DISP=SHR` clusters
(BR-101); (2) the rejects generation is scratched by its abnormal disposition
(BR-109) [app/jcl/POSTTRAN.jcl:34]; (3) `RETURN-CODE` was never set and the two
counter `DISPLAY`s never ran — the only two artefacts an operator reads to learn
that anything was rejected.
Testable: force a non-`'00'` close status on any of the six files after a run
with at least one reject, and the job log shows an abend with no
`TRANSACTIONS REJECTED` line and no RC 4, while the balances are moved.
`◐` Whether operations treats the U999 abend as sufficient notice is not
determinable from these files.
**INTENDED half:** the fail-fast open/close protocol itself, which a rewrite must
reproduce (no partial-file completion, no tolerated I/O failure).
**⚠ DEFECT? half:** the placement of the closes before the counters and the
return code, which turns a housekeeping failure into a **silent-success** failure
mode.
**⚠ Warning a rewrite must carry.** Fixing the second does **not** require
weakening the first — report and set the return code first, then close. BR-071
covers only the `DALYTRAN` read; BR-066 is the interest program's half of the
same protocol.
Anchors: [app/cbl/CBTRN02C.cbl:221-231], [app/cbl/CBTRN02C.cbl:195-200],
[app/cbl/CBTRN02C.cbl:236-252], [app/cbl/CBTRN02C.cbl:582-690],
[app/cbl/CBTRN02C.cbl:707-711], [app/jcl/POSTTRAN.jcl:34].
Entities: `DALYTRAN-RECORD`, `REJECT-RECORD`, `ACCOUNT-RECORD`,
`TRAN-CAT-BAL-RECORD`, `TRAN-RECORD`.

### BR-114 · `●` · DEFECT? · `R-POST-49`
The transaction master is shared by **two writers with different record-filling
conventions**: both units write instances of the same `TRAN-RECORD` layout into
the same KSDS — this unit directly, the interest unit via a sequential GDG that
IDCAMS later REPROs in. This unit fills all 100 bytes of `TRAN-DESC`, while the
interest writer leaves bytes 25-100 uninitialised (BR-059). `◐` A reader of the
master cannot assume the description field is clean, and `TRAN-SOURCE` is the
only discriminator (the interest writer stamps `'System'`, this one copies
whatever the feed carried). `○` What values the daily feed puts in `TRAN-SOURCE`,
and whether `'System'` is reserved, is not determinable here — Q-09.
Anchors: [app/cbl/CBTRN02C.cbl:429], [app/cbl/CBTRN02C.cbl:428],
[app/cbl/CBTRN02C.cbl:564], [app/cpy/CVTRA05Y.cpy:4-18],
[app/jcl/COMBTRAN.jcl:48], [app/cbl/CBACT04C.cbl:484].
Entities: `TRAN-RECORD`.

### 3.6 History reassembly and dataset lifecycle

### BR-115 · `●` · INTENDED · `R-POST-50`
The transaction master's full history is reassembled by merging the backup
generation with the interest run's generated transactions, sorted by transaction
id: `COMBTRAN` concatenates `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` and
`AWS.M2.CARDDEMO.SYSTRAN(0)`, sorts on `TRAN-ID` ascending, and REPROs the result
into the live master. `○` Which job creates the backup generation is outside this
unit — Q-08.
Anchors: [app/jcl/COMBTRAN.jcl:22-37], [app/jcl/COMBTRAN.jcl:41-48].
Entities: `TRAN-RECORD`.

### BR-116 · `●` · DEFECT? · `R-POST-51`
That reload is **unguarded**: it has no `REPLACE`, it depends on the master
having been emptied first, and it runs whether or not the sort succeeded.
`REPRO` without `REPLACE` into a non-empty KSDS fails on the first duplicate key,
so correctness depends on an ordering constraint stated nowhere; and the REPRO
step carries no `COND=`. `◐` A SORT that fails with a high return code (rather
than abending) leaves its `DISP=(NEW,CATLG,DELETE)` output catalogued, and the
next step REPROs that partial or empty generation into the live master.
Anchors: [app/jcl/COMBTRAN.jcl:41-48], [app/jcl/COMBTRAN.jcl:33-37],
[app/jcl/COMBTRAN.jcl:22], [app/cbl/CBTRN02C.cbl:256].
Entities: `TRAN-RECORD`.

### BR-117 · `●` · DEFECT? · `R-POST-52`
Rebuilding the transaction master takes it **away from the online CICS region**
for the duration, and an abend leaves it away. `TRANFILE` issues
`CEMT SET FIL(TRANSACT ) CLO` and `CEMT SET FIL(CXACAIX ) CLO` against region
`CICSAWSA` before deleting and redefining the cluster, and reopens them in a
final step that carries no `COND=EVEN`. `◐` Standard JCL sequencing therefore
flushes the reopen step if any middle step abends, leaving the online region
running without its transaction master and alternate index until an operator
reopens them by hand.
Anchors: [app/jcl/TRANFILE.jcl:22-28], [app/jcl/TRANFILE.jcl:116-122],
[app/jcl/TRANFILE.jcl:32-112].
Entities: `TRAN-RECORD`.

### BR-118 · `●` · **INTENDED + DEFECT? (dual, declared)** · `R-POST-53`
The rebuilt transaction master is **seeded from a file in the DAILY TRANSACTION
format**: `TRANFILE STEP15` REPROs `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` into the
master. `◐` This is sound only because the two copybook layouts are
byte-identical.
**INTENDED half:** the master must be seeded with something, the two layouts
*are* byte-identical [app/cpy/CVTRA06Y.cpy:4-18], [app/cpy/CVTRA05Y.cpy:4-18],
and a rewrite must reproduce the fact that a freshly rebuilt master is non-empty.
**⚠ DEFECT? half, at least as defensible:** the seed is a file in the
**daily-feed** format and role. Three testable consequences — (1) the master is
seeded with records that have never been validated by `1500-VALIDATE-TRAN` and
never moved a balance, so the master and the balances disagree from the moment
the cluster is rebuilt; (2) `TRAN-PROC-TS` in the seed carries whatever the feed
file holds, not a posting stamp (BR-090), and the `TRAN-PROC-TS` alternate index
is built over it [app/jcl/TRANFILE.jcl:82-91]; (3) the byte-identity of
`CVTRA05Y` and `CVTRA06Y` becomes a **load-bearing constraint that no comment,
copybook or job step states** — the day the two layouts diverge, this REPRO
silently loads mis-aligned records.
`○` Whether `DALYTRAN.PS.INIT` is a curated seed or a copy of a real feed is not
determinable from these files; the file itself is not in the repository.
Anchors: [app/jcl/TRANFILE.jcl:67-75], [app/cpy/CVTRA06Y.cpy:4-18],
[app/cpy/CVTRA05Y.cpy:4-18], [app/jcl/TRANFILE.jcl:82-91].
Entities: `DALYTRAN-RECORD`, `TRAN-RECORD`.

### BR-119 · `●` · INTENDED · `R-POST-54`
The transaction master carries an alternate index over the **PROCESSING**
timestamp, non-unique and auto-maintained: `KEYS(26 304)` resolves exactly to
`TRAN-PROC-TS`; `NONUNIQUEKEY` is required because many records share a stamp
(BR-090), and `UPGRADE` means the index is maintained on every base-cluster
update, including the load open.
Anchors: [app/jcl/TRANIDX.jcl:25-34], [app/jcl/TRANFILE.jcl:82-91],
[app/cpy/CVTRA05Y.cpy:5-18].
Entities: `TRAN-RECORD`.

### BR-120 · `●` · DEFECT? · `R-POST-55`
The standalone alternate-index job is **one-shot**: a second run fails both
DEFINEs and then rebuilds the index anyway. Unlike `TRANFILE`, `TRANIDX` has no
`DELETE` and no `MAXCC` reset before its `DEFINE ALTERNATEINDEX` and
`DEFINE PATH`. `◐` A re-run fails both on a duplicate-name condition and, because
no step is conditioned (BR-112), the `BLDINDEX` step runs regardless against
whatever index the earlier run left. `●` `TRANIDX` also does not close the CICS
files first, unlike `TRANFILE`.
Anchors: [app/jcl/TRANIDX.jcl:22-54], [app/jcl/TRANIDX.jcl:1-58],
[app/jcl/TRANFILE.jcl:32-41], [app/jcl/TRANFILE.jcl:22-28].
Entities: `TRAN-RECORD`.

### 3.7 The verification program `CBTRN01C`

### BR-121 · `●` · DEFECT? · `R-POST-56`
The verification pass reads the daily feed, resolves each card to an account and
reports unresolvable cards and missing accounts to the job log, and **persists
nothing**. The program contains no `WRITE`, `REWRITE` or `DELETE` anywhere; its
entire per-record effect is a set of `DISPLAY`s, including
`'CARD NUMBER ... COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-'`. It always
ends RC 0 unless it abends: no counters, no reject file, no return code. `●` Its
header comment nevertheless states
`Function : Post the records from daily transaction file.`, and `●` the only
posting job runs `CBTRN02C`, not this program — a program named and documented as
a poster that posts nothing. `○` Whether it is a retired first version, a dry-run
utility or dead code is not decidable from the source — Q-01.
Anchors: [app/cbl/CBTRN01C.cbl:154-489], [app/cbl/CBTRN01C.cbl:180-184],
[app/cbl/CBTRN01C.cbl:154-197], [app/cbl/CBTRN01C.cbl:5],
[app/jcl/POSTTRAN.jcl:23].
Entities: `DALYTRAN-RECORD`, `CARD-XREF-RECORD`, `ACCOUNT-RECORD`.

### BR-122 · `●` · DEFECT? · `R-POST-57`
The verification pass performs **one extra cross-reference lookup after
end-of-file**, against a stale or never-initialised record: the three statements
that stage the card key and perform the lookup sit OUTSIDE the
`IF END-OF-DAILY-TRANS-FILE = 'N'` guard that protects the `DISPLAY`, so after
the EOF read the loop still looks up the last record's card number (and possibly
reads its account). `●` On an EMPTY daily file the very first read returns EOF and
the lookup runs against a never-initialised card number, printing one spurious
"COULD NOT BE VERIFIED" line naming garbage before a clean RC 0. `●` The
equivalent block in `CBTRN02C` is correctly inside the guard.
Anchors: [app/cbl/CBTRN01C.cbl:167-172], [app/cbl/CBTRN01C.cbl:203-217],
[app/cbl/CBTRN01C.cbl:180-184], [app/cbl/CBTRN02C.cbl:205-217].
Entities: `DALYTRAN-RECORD`, `CARD-XREF-RECORD`.

### BR-123 · `●` · DEFECT? · `R-POST-59`
The verification pass **echoes the full unmasked card number to the job log**: it
displays the entire 350-byte input record — which contains
`DALYTRAN-CARD-NUM PIC X(16)` — and then the card number again in two further
messages. PAN disclosure to SYSOUT.
Anchors: [app/cbl/CBTRN01C.cbl:168], [app/cbl/CBTRN01C.cbl:181],
[app/cbl/CBTRN01C.cbl:236], [app/cpy/CVTRA06Y.cpy:15].
Entities: `DALYTRAN-RECORD`.

---

## 4. `BR-NNN` ↔ fragment-id map

Later phases and the traceability gate consume `BR-NNN`. The three interpret
fragments cross-reference **each other** by local id, so both id spaces must
stay navigable — this is the map, in both directions. Retired fragment ids
(`R-INT-27`, `R-INT-28`, `R-POST-33`, `R-POST-38`, `R-POST-39`) and
reclassified ones (`R-INT-29`, `R-INT-31`, `R-INT-32`, `R-POST-58`,
`R-POST-60`, `R-AUTH-23`, `R-AUTH-32`) carry no `BR-NNN`; they are accounted
for in Appendix A.

### 4.1 By `BR-NNN`

| BR | Fragment id | Kind | Unit(s) |
|---|---|---|---|
| `BR-001` | `R-INT-15` ≡ `R-POST-48` | **INTENDED + DEFECT? (dual)** | `SPANS: interest-calculation + transaction-posting` |
| `BR-002` | `R-INT-35` ≡ `R-POST-61` | DEFECT? | `SPANS: interest-calculation + transaction-posting` |
| `BR-003` | `R-INT-36` ≡ `R-POST-62` | DEFECT? | `SPANS: interest-calculation + transaction-posting` |
| `BR-004` | `R-INT-37` ≡ `R-POST-63` | DEFECT? | `SPANS: interest-calculation + transaction-posting` |
| `BR-005` | `R-AUTH-01` | INTENDED | `authentication-and-session` |
| `BR-006` | `R-AUTH-02` | INTENDED | `authentication-and-session` |
| `BR-007` | `R-AUTH-03` | INTENDED | `authentication-and-session` |
| `BR-008` | `R-AUTH-04` | INTENDED | `authentication-and-session` |
| `BR-009` | `R-AUTH-05` | INTENDED | `authentication-and-session` |
| `BR-010` | `R-AUTH-06` | DEFECT? | `authentication-and-session` |
| `BR-011` | `R-AUTH-07` | INTENDED | `authentication-and-session` |
| `BR-012` | `R-AUTH-08` | DEFECT? | `authentication-and-session` |
| `BR-013` | `R-AUTH-09` | INTENDED | `authentication-and-session` |
| `BR-014` | `R-AUTH-10` | INTENDED | `authentication-and-session` |
| `BR-015` | `R-AUTH-11` | DEFECT? | `authentication-and-session` |
| `BR-016` | `R-AUTH-12` | DEFECT? | `authentication-and-session` |
| `BR-017` | `R-AUTH-33` | INTENDED | `authentication-and-session` |
| `BR-018` | `R-AUTH-34` | DEFECT? | `authentication-and-session` |
| `BR-019` | `R-AUTH-13` | INTENDED | `authentication-and-session` |
| `BR-020` | `R-AUTH-14` | INTENDED | `authentication-and-session` |
| `BR-021` | `R-AUTH-15` | INTENDED | `authentication-and-session` |
| `BR-022` | `R-AUTH-16` | DEFECT? | `authentication-and-session` |
| `BR-023` | `R-AUTH-17` | DEFECT? | `authentication-and-session` |
| `BR-024` | `R-AUTH-18` | DEFECT? | `authentication-and-session` |
| `BR-025` | `R-AUTH-19` | DEFECT? | `authentication-and-session` |
| `BR-026` | `R-AUTH-20` | INTENDED | `authentication-and-session` |
| `BR-027` | `R-AUTH-21` | DEFECT? | `authentication-and-session` |
| `BR-028` | `R-AUTH-22` | INTENDED | `authentication-and-session` |
| `BR-029` | `R-AUTH-24` | DEFECT? | `authentication-and-session` |
| `BR-030` | `R-AUTH-36` | **INTENDED + DEFECT? (dual)** | `authentication-and-session` |
| `BR-031` | `R-AUTH-25` | INTENDED | `authentication-and-session` |
| `BR-032` | `R-AUTH-26` | DEFECT? | `authentication-and-session` |
| `BR-033` | `R-AUTH-27` | INTENDED | `authentication-and-session` |
| `BR-034` | `R-AUTH-35` | DEFECT? | `authentication-and-session` |
| `BR-035` | `R-AUTH-28` | DEFECT? | `authentication-and-session` |
| `BR-036` | `R-AUTH-29` | DEFECT? | `authentication-and-session` |
| `BR-037` | `R-AUTH-30` | DEFECT? | `authentication-and-session` |
| `BR-038` | `R-AUTH-31` | DEFECT? | `authentication-and-session` |
| `BR-039` | `R-INT-01` | INTENDED | `interest-calculation` |
| `BR-040` | `R-INT-02` | INTENDED | `interest-calculation` |
| `BR-041` | `R-INT-03` | INTENDED | `interest-calculation` |
| `BR-042` | `R-INT-04` | INTENDED | `interest-calculation` |
| `BR-043` | `R-INT-05` | INTENDED | `interest-calculation` |
| `BR-044` | `R-INT-06` | DEFECT? | `interest-calculation` |
| `BR-045` | `R-INT-07` | DEFECT? | `interest-calculation` |
| `BR-046` | `R-INT-08` | **INTENDED + DEFECT? (dual)** | `interest-calculation` |
| `BR-047` | `R-INT-33` | DEFECT? | `interest-calculation` |
| `BR-048` | `R-INT-34` | INTENDED | `interest-calculation` |
| `BR-049` | `R-INT-09` | INTENDED | `interest-calculation` |
| `BR-050` | `R-INT-10` | DEFECT? | `interest-calculation` |
| `BR-051` | `R-INT-11` | DEFECT? | `interest-calculation` |
| `BR-052` | `R-INT-12` | DEFECT? | `interest-calculation` |
| `BR-053` | `R-INT-13` | DEFECT? | `interest-calculation` |
| `BR-054` | `R-INT-14` | INTENDED | `interest-calculation` |
| `BR-055` | `R-INT-16` | DEFECT? | `interest-calculation` |
| `BR-056` | `R-INT-17` | DEFECT? | `interest-calculation` |
| `BR-057` | `R-INT-18` | INTENDED | `interest-calculation` |
| `BR-058` | `R-INT-19` | DEFECT? | `interest-calculation` |
| `BR-059` | `R-INT-20` | DEFECT? | `interest-calculation` |
| `BR-060` | `R-INT-21` | DEFECT? | `interest-calculation` |
| `BR-061` | `R-INT-22` | DEFECT? | `interest-calculation` |
| `BR-062` | `R-INT-23` | DEFECT? | `interest-calculation` |
| `BR-063` | `R-INT-24` | **INTENDED + DEFECT? (dual)** | `interest-calculation` |
| `BR-064` | `R-INT-25` | INTENDED | `interest-calculation` |
| `BR-065` | `R-INT-26` | DEFECT? | `interest-calculation` |
| `BR-066` | `R-INT-38` | INTENDED | `interest-calculation` |
| `BR-067` | `R-INT-30` | INTENDED | `interest-calculation` |
| `BR-068` | `R-POST-01` | INTENDED | `transaction-posting` |
| `BR-069` | `R-POST-02` | INTENDED | `transaction-posting` |
| `BR-070` | `R-POST-03` | INTENDED | `transaction-posting` |
| `BR-071` | `R-POST-04` | INTENDED | `transaction-posting` |
| `BR-072` | `R-POST-05` | DEFECT? | `transaction-posting` |
| `BR-073` | `R-POST-06` | INTENDED | `transaction-posting` |
| `BR-074` | `R-POST-07` | INTENDED | `transaction-posting` |
| `BR-075` | `R-POST-08` | INTENDED | `transaction-posting` |
| `BR-076` | `R-POST-09` | INTENDED | `transaction-posting` |
| `BR-077` | `R-POST-10` | INTENDED | `transaction-posting` |
| `BR-078` | `R-POST-11` | DEFECT? | `transaction-posting` |
| `BR-079` | `R-POST-12` | INTENDED | `transaction-posting` |
| `BR-080` | `R-POST-13` | DEFECT? | `transaction-posting` |
| `BR-081` | `R-POST-14` | DEFECT? | `transaction-posting` |
| `BR-082` | `R-POST-15` | DEFECT? | `transaction-posting` |
| `BR-083` | `R-POST-16` | DEFECT? | `transaction-posting` |
| `BR-084` | `R-POST-17` | DEFECT? | `transaction-posting` |
| `BR-085` | `R-POST-18` | DEFECT? | `transaction-posting` |
| `BR-086` | `R-POST-19` | DEFECT? | `transaction-posting` |
| `BR-087` | `R-POST-20` | DEFECT? | `transaction-posting` |
| `BR-088` | `R-POST-21` | INTENDED | `transaction-posting` |
| `BR-089` | `R-POST-22` | INTENDED | `transaction-posting` |
| `BR-090` | `R-POST-23` | INTENDED | `transaction-posting` |
| `BR-091` | `R-POST-24` | DEFECT? | `transaction-posting` |
| `BR-092` | `R-POST-25` | DEFECT? | `transaction-posting` |
| `BR-093` | `R-POST-26` | INTENDED | `transaction-posting` |
| `BR-094` | `R-POST-27` | INTENDED | `transaction-posting` |
| `BR-095` | `R-POST-28` | DEFECT? | `transaction-posting` |
| `BR-096` | `R-POST-29` | INTENDED | `transaction-posting` |
| `BR-097` | `R-POST-30` | INTENDED | `transaction-posting` |
| `BR-098` | `R-POST-31` | DEFECT? | `transaction-posting` |
| `BR-099` | `R-POST-32` | DEFECT? | `transaction-posting` |
| `BR-100` | `R-POST-34` | DEFECT? | `transaction-posting` |
| `BR-101` | `R-POST-35` | DEFECT? | `transaction-posting` |
| `BR-102` | `R-POST-36` | DEFECT? | `transaction-posting` |
| `BR-103` | `R-POST-37` | DEFECT? | `transaction-posting` |
| `BR-104` | `R-POST-40` | DEFECT? | `transaction-posting` |
| `BR-105` | `R-POST-64` | INTENDED | `transaction-posting` |
| `BR-106` | `R-POST-41` | INTENDED | `transaction-posting` |
| `BR-107` | `R-POST-42` | INTENDED | `transaction-posting` |
| `BR-108` | `R-POST-43` | DEFECT? | `transaction-posting` |
| `BR-109` | `R-POST-44` | DEFECT? | `transaction-posting` |
| `BR-110` | `R-POST-45` | INTENDED | `transaction-posting` |
| `BR-111` | `R-POST-46` | INTENDED | `transaction-posting` |
| `BR-112` | `R-POST-47` | DEFECT? | `transaction-posting` |
| `BR-113` | `R-POST-65` | **INTENDED + DEFECT? (dual)** | `transaction-posting` |
| `BR-114` | `R-POST-49` | DEFECT? | `transaction-posting` |
| `BR-115` | `R-POST-50` | INTENDED | `transaction-posting` |
| `BR-116` | `R-POST-51` | DEFECT? | `transaction-posting` |
| `BR-117` | `R-POST-52` | DEFECT? | `transaction-posting` |
| `BR-118` | `R-POST-53` | **INTENDED + DEFECT? (dual)** | `transaction-posting` |
| `BR-119` | `R-POST-54` | INTENDED | `transaction-posting` |
| `BR-120` | `R-POST-55` | DEFECT? | `transaction-posting` |
| `BR-121` | `R-POST-56` | DEFECT? | `transaction-posting` |
| `BR-122` | `R-POST-57` | DEFECT? | `transaction-posting` |
| `BR-123` | `R-POST-59` | DEFECT? | `transaction-posting` |

### 4.2 By fragment id

| Fragment id | BR |
|---|---|
| `R-AUTH-01` | `BR-005` |
| `R-AUTH-02` | `BR-006` |
| `R-AUTH-03` | `BR-007` |
| `R-AUTH-04` | `BR-008` |
| `R-AUTH-05` | `BR-009` |
| `R-AUTH-06` | `BR-010` |
| `R-AUTH-07` | `BR-011` |
| `R-AUTH-08` | `BR-012` |
| `R-AUTH-09` | `BR-013` |
| `R-AUTH-10` | `BR-014` |
| `R-AUTH-11` | `BR-015` |
| `R-AUTH-12` | `BR-016` |
| `R-AUTH-13` | `BR-019` |
| `R-AUTH-14` | `BR-020` |
| `R-AUTH-15` | `BR-021` |
| `R-AUTH-16` | `BR-022` |
| `R-AUTH-17` | `BR-023` |
| `R-AUTH-18` | `BR-024` |
| `R-AUTH-19` | `BR-025` |
| `R-AUTH-20` | `BR-026` |
| `R-AUTH-21` | `BR-027` |
| `R-AUTH-22` | `BR-028` |
| `R-AUTH-24` | `BR-029` |
| `R-AUTH-25` | `BR-031` |
| `R-AUTH-26` | `BR-032` |
| `R-AUTH-27` | `BR-033` |
| `R-AUTH-28` | `BR-035` |
| `R-AUTH-29` | `BR-036` |
| `R-AUTH-30` | `BR-037` |
| `R-AUTH-31` | `BR-038` |
| `R-AUTH-33` | `BR-017` |
| `R-AUTH-34` | `BR-018` |
| `R-AUTH-35` | `BR-034` |
| `R-AUTH-36` | `BR-030` |
| `R-INT-01` | `BR-039` |
| `R-INT-02` | `BR-040` |
| `R-INT-03` | `BR-041` |
| `R-INT-04` | `BR-042` |
| `R-INT-05` | `BR-043` |
| `R-INT-06` | `BR-044` |
| `R-INT-07` | `BR-045` |
| `R-INT-08` | `BR-046` |
| `R-INT-09` | `BR-049` |
| `R-INT-10` | `BR-050` |
| `R-INT-11` | `BR-051` |
| `R-INT-12` | `BR-052` |
| `R-INT-13` | `BR-053` |
| `R-INT-14` | `BR-054` |
| `R-INT-15` | `BR-001` |
| `R-INT-16` | `BR-055` |
| `R-INT-17` | `BR-056` |
| `R-INT-18` | `BR-057` |
| `R-INT-19` | `BR-058` |
| `R-INT-20` | `BR-059` |
| `R-INT-21` | `BR-060` |
| `R-INT-22` | `BR-061` |
| `R-INT-23` | `BR-062` |
| `R-INT-24` | `BR-063` |
| `R-INT-25` | `BR-064` |
| `R-INT-26` | `BR-065` |
| `R-INT-30` | `BR-067` |
| `R-INT-33` | `BR-047` |
| `R-INT-34` | `BR-048` |
| `R-INT-35` | `BR-002` |
| `R-INT-36` | `BR-003` |
| `R-INT-37` | `BR-004` |
| `R-INT-38` | `BR-066` |
| `R-POST-01` | `BR-068` |
| `R-POST-02` | `BR-069` |
| `R-POST-03` | `BR-070` |
| `R-POST-04` | `BR-071` |
| `R-POST-05` | `BR-072` |
| `R-POST-06` | `BR-073` |
| `R-POST-07` | `BR-074` |
| `R-POST-08` | `BR-075` |
| `R-POST-09` | `BR-076` |
| `R-POST-10` | `BR-077` |
| `R-POST-11` | `BR-078` |
| `R-POST-12` | `BR-079` |
| `R-POST-13` | `BR-080` |
| `R-POST-14` | `BR-081` |
| `R-POST-15` | `BR-082` |
| `R-POST-16` | `BR-083` |
| `R-POST-17` | `BR-084` |
| `R-POST-18` | `BR-085` |
| `R-POST-19` | `BR-086` |
| `R-POST-20` | `BR-087` |
| `R-POST-21` | `BR-088` |
| `R-POST-22` | `BR-089` |
| `R-POST-23` | `BR-090` |
| `R-POST-24` | `BR-091` |
| `R-POST-25` | `BR-092` |
| `R-POST-26` | `BR-093` |
| `R-POST-27` | `BR-094` |
| `R-POST-28` | `BR-095` |
| `R-POST-29` | `BR-096` |
| `R-POST-30` | `BR-097` |
| `R-POST-31` | `BR-098` |
| `R-POST-32` | `BR-099` |
| `R-POST-34` | `BR-100` |
| `R-POST-35` | `BR-101` |
| `R-POST-36` | `BR-102` |
| `R-POST-37` | `BR-103` |
| `R-POST-40` | `BR-104` |
| `R-POST-41` | `BR-106` |
| `R-POST-42` | `BR-107` |
| `R-POST-43` | `BR-108` |
| `R-POST-44` | `BR-109` |
| `R-POST-45` | `BR-110` |
| `R-POST-46` | `BR-111` |
| `R-POST-47` | `BR-112` |
| `R-POST-48` | `BR-001` |
| `R-POST-49` | `BR-114` |
| `R-POST-50` | `BR-115` |
| `R-POST-51` | `BR-116` |
| `R-POST-52` | `BR-117` |
| `R-POST-53` | `BR-118` |
| `R-POST-54` | `BR-119` |
| `R-POST-55` | `BR-120` |
| `R-POST-56` | `BR-121` |
| `R-POST-57` | `BR-122` |
| `R-POST-59` | `BR-123` |
| `R-POST-61` | `BR-002` |
| `R-POST-62` | `BR-003` |
| `R-POST-63` | `BR-004` |
| `R-POST-64` | `BR-105` |
| `R-POST-65` | `BR-113` |

---

## 5. Counts — and how they reconcile with the fragments

| | INTENDED | DEFECT? | dual | Total |
|---|---|---|---|---|
| `authentication-and-session` (`R-AUTH-*`) | 16 | 17 | 1 | **34** |
| `interest-calculation` (`R-INT-*`) | 12 | 18 | 3 | **33** |
| `transaction-posting` (`R-POST-*`) | 24 | 33 | 3 | **60** |
| **Sum over the three fragments** | 52 | 68 | 7 | **127** |
| **− the 4 cross-unit rules counted twice** (`R-INT-15`/`R-POST-48` dual; `R-INT-35`/`R-POST-61`, `R-INT-36`/`R-POST-62`, `R-INT-37`/`R-POST-63` defect) | 0 | −3 | −1 | **−4** |
| **`BR-NNN` total in this file** | **52** | **65** | **6** | **123** |

- **123 distinct business rules**, `BR-001` … `BR-123`, no gaps, no reuse.
- **4 rules span two units** (BR-001 … BR-004), each carrying anchors from both
  programs. Each is emitted **once**; both halves are preserved inside it.
- **6 dual rules**: BR-001, BR-030, BR-046, BR-063, BR-113, BR-118. BR-046 and
  BR-063 are the **two verdicts on one `IF`** at
  [app/cbl/CBACT04C.cbl:214-217] and are counted as two rules, exactly as the
  source fragment counts them.
- `○` These 123 rules cover **3 of the 15 units**. The twelve unexcavated units
  contribute none. No total in this table is a count of "the rules of CardDemo".

### The single most dangerous flag to flatten

`●` [app/cbl/CBACT04C.cbl:353-354] — the two `MOVE 0` statements — is
**simultaneously** the intended billing-cycle boundary of the whole estate and,
as built, a defect (BR-001). Deleting them because the rule is flagged `DEFECT?`
breaks the poster's credit-limit rule permanently
[app/cbl/CBTRN02C.cbl:403-413]. The same shape applies to BR-046/BR-063 (one
`IF`, two verdicts), BR-113 (fail-fast protocol vs close-before-report ordering),
BR-118 (the master must be seeded vs seeded from a daily-feed file) and BR-030
(the pseudo-conversational commarea vs the dirty map area). **A flattened dual
flag is a wrong instruction, not a simplification.**

---

## Appendix A — reclassification record (auditable, nothing lost)

The three fragments each ran a completeness critic and a targeted correction
pass. Two kinds of change moved statements out of the rule count. Both are
recorded here so the arithmetic is traceable and nothing reads as silently
deleted.

### A.1 Seven items dropped from the rule set — each with its new owner

`●` None of the seven is deleted; each is restated at its destination, with its
anchors.

| Former fragment id | Statement (abridged) | Why it is not a business rule | Now owned by |
|---|---|---|---|
| `R-INT-29` | `WS-RECORD-COUNT` is incremented for every input record and never displayed or written, while `DISPLAY TRAN-CAT-BAL-RECORD` dumps every balance record to SYSOUT [app/cbl/CBACT04C.cbl:192-193], [app/jcl/INTCALC.jcl:26] | a dead store plus an operational/PII observation — it states no behaviour a test could assert against a business expectation, and it duplicates an existing finding | Lens 1 anomaly **A-INT-20**, class D8 [retrospec/ledger/interpret-fragments/anomalies-interest-calculation.md:584-592] |
| `R-INT-31` | `DIS-GROUP-RECORD` carries no effective date, expiry date or version field, and `DISCGRP` replaces the table wholesale with the delete's return code swallowed [app/cpy/CVTRA02Y.cpy:4-10], [app/jcl/DISCGRP.jcl:22-28], [app/jcl/DISCGRP.jcl:54-61] | the **absence of a field** in a record layout: no run of the system can exhibit or violate it, so the traceability gate would measure it against code that expresses no intent. A reference-data governance gap | the open question "How are rate changes dated, approved and audited…" **and** the rate-governance paragraph of `retrospec/system/permissions.md`, which keeps both anchors. The `DISCGRP` wholesale-replacement *behaviour* remains ruled, as **BR-067** |
| `R-INT-32` | Whether a downstream consumer also posts `SYSTRAN` amounts to account balances, double-counting every accrual [app/cbl/CBACT04C.cbl:352], [app/cbl/CBACT04C.cbl:490], [app/cbl/CBACT04C.cbl:500], [app/jcl/INTCALC.jcl:37-41] | its own glyph was `○`: it states that something is **not determinable**, which is the definition of an open question, not of a rule a rewrite can preserve or fix | the open question "Does any downstream job also post `SYSTRAN` amounts to account balances?". Its two underlying facts are already ruled as **BR-054** and **BR-057**; `COMBTRAN` posting nothing to balances is inside **BR-004** [app/jcl/COMBTRAN.jcl:22-30], [app/jcl/COMBTRAN.jcl:41-48] |
| `R-POST-58` | `CBTRN01C` opens `INPUT` and closes the customer, card and transaction-master files, but its only `READ` verbs are against the daily feed, the cross-reference and the account file [app/cbl/CBTRN01C.cbl:307-323], [app/cbl/CBTRN01C.cbl:343-359], [app/cbl/CBTRN01C.cbl:203], [app/cbl/CBTRN01C.cbl:229], [app/cbl/CBTRN01C.cbl:243] | allocation and enqueue hygiene: it changes no business outcome, and no test over business behaviour can distinguish a run with the three opens from one without (class D9) | the Lens 1 resource findings for `transaction-posting`; the *behavioural* fact — that `CBTRN01C` persists nothing — remains ruled, as **BR-121** |
| `R-POST-60` | Two close paragraphs test one file's status and, on failure, display a message about a different file and dump a different status field [app/cbl/CBTRN01C.cbl:361-377], [app/cbl/CBTRN01C.cbl:372-373], [app/cbl/CBTRN02C.cbl:640], [app/cbl/CBTRN02C.cbl:649] | a diagnostics-text defect, not a business rule — and a verbatim duplicate of an existing Lens 1 finding | Lens 1 anomaly **A-POST-27**, class D8 [retrospec/ledger/interpret-fragments/anomalies-transaction-posting.md:519-531] |
| `R-AUTH-23` | Every error branch sets `WS-ERR-FLG` to `'Y'` except the password-mismatch branch [app/cbl/COSGN00C.cbl:242-244], [app/cbl/COSGN00C.cbl:248-250], [app/cbl/COSGN00C.cbl:253-255], [app/cbl/COSGN00C.cbl:138-140] | self-described as inert: the flag's only reader is `IF NOT ERR-FLG-ON PERFORM READ-USER-SEC-FILE` [app/cbl/COSGN00C.cbl:138-140], which precedes the branch that would set it, so no run can observe a difference. A latent code inconsistency, not a business rule | the Lens 1 anomaly set for `authentication-and-session` (class D8, dead store). The observable behaviour beside it — the wrong-password re-prompt — remains ruled, as **BR-023** |
| `R-AUTH-32` | `WS-CURDATE-MM-DD-YY` is assembled as `mm/dd/yy` from `WS-CURDATE-YEAR(3:2)` [app/cbl/COSGN00C.cbl:186-190], [app/cpy/CSDAT01Y.cpy:30-35], [app/cpy/CSDAT01Y.cpy:20] | display formatting of a decorative header field: not a credential, not an authorisation input, not persisted, and no decision anywhere in the packet reads it | the Lens 1 anomaly set (presentation / date handling) and the open question Q-22, both of which keep these anchors |

### A.2 Five rules merged into two — every anchor preserved at the destination

| Former fragment ids | Merged into | Now `BR-NNN` | What the merge preserves |
|---|---|---|---|
| `R-INT-27` (the abend destroys the audit trail but keeps the money), `R-INT-28` (nothing serialises the account master) | `R-INT-26` | **BR-065** | the two absorbed rules survive as numbered consequences **2** and **3** of BR-065, with their own anchors ([app/jcl/INTCALC.jcl:37], [app/cbl/CBACT04C.cbl:352-356], [app/jcl/INTCALC.jcl:33-34], [app/cbl/CBACT04C.cbl:291]) |
| `R-POST-33` (a failed master write abends with the money already moved), `R-POST-38` (re-posting the same daily file doubles the money), `R-POST-39` (two input records sharing a transaction id abend after both moved the balances) | `R-POST-35` | **BR-101** | the three absorbed rules survive as numbered consequences **2**, **3** and **4** of BR-101, each separately testable, with every anchor they carried ([app/cbl/CBTRN02C.cbl:562-579], [app/cbl/CBTRN02C.cbl:256], [app/cbl/CBTRN02C.cbl:566-578], [app/jcl/TRANFILE.jcl:53]) |

`●` Retired fragment ids are **never reused**, on either side of the mapping.

### A.3 Arithmetic

```
  127  rules across the three fragments (33 + 60 + 34)
 −  4  cross-unit twins merged (one BR each, both units' anchors kept)
 ----
  123  BR-NNN in this file  =  52 INTENDED + 65 DEFECT? + 6 dual
```

The 7 dropped items and the 5 merged ones were already **outside** the fragments'
own totals of 33 / 60 / 34 (each fragment published its own change ledger); they
are repeated here so the reduction from "everything the critics saw" to "127
rules" to "123 `BR-NNN`" is traceable end to end, and so that nothing reads as
silently lost.
