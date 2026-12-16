# System permissions (merged)

Merged from the permissions sections of the three in-scope unit fragments:
- authentication-and-session `knowledge-fragments.md` §3 (3.1–3.4)
- interest-calculation `knowledge-fragments.md` §3 (P facts, "P = 4")
- transaction-posting `knowledge-fragments.md` §3 (P-post-1 … P-post-4)

Glyphs: `●` confirmed · `◐` inferred · `○` gap
(`.specify/extensions/retrospec/references/confidence.md`).

---

## A. Persisted role field

There is exactly one persisted role field in the evidence set. The other two
units explicitly assert its absence on their records (see D below).

- **Field:** `SEC-USR-TYPE`, `PIC X(01)`, byte 49 of the 80-byte
  `SEC-USER-DATA` row. Declared [app/cpy/CSUSR01Y.cpy:22] ●.
- **Record / store:** `SEC-USER-DATA` in the KSDS
  `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` [app/cpy/CSUSR01Y.cpy:17-23],
  [app/jcl/DUSRSECJ.jcl:64-73] ●.
- **Domain values as stored:**

| value | meaning (per seed + 88-levels) | anchor |
|---|---|---|
| **`A`** | admin — 5 seed rows `ADMIN001`–`ADMIN005`; 88 `CDEMO-USRTYP-ADMIN VALUE 'A'` | [app/jcl/DUSRSECJ.jcl:35-44], [app/cpy/COCOM01Y.cpy:27] ● |
| **`U`** | user — 5 seed rows `USER0001`–`USER0005`; 88 `CDEMO-USRTYP-USER VALUE 'U'` | [app/jcl/DUSRSECJ.jcl:35-44], [app/cpy/COCOM01Y.cpy:28] ● |

Any other byte (blank, truncated seed row, unknown code) is **accepted as
USER** by the routing logic — fail-open, no rejection branch ●
(app/cbl/COSGN00C.cbl:230-240, only `'A'` discriminated); whether fail-open
was intended ○ (fragment RULE-auth-06, `questions.md`).

Runtime role data: `CDEMO-USER-TYPE` `PIC X(01)` in `CARDDEMO-COMMAREA`
[app/cpy/COCOM01Y.cpy:26], copied **verbatim** from the KSDS at
[app/cbl/COSGN00C.cbl:227] ● — see D (divergences) for the consequence.

### A.1 Absence on the other units' records (●, verified against full field lists)

- interest-calculation: "No persisted role/permission field on any record in
  this unit … No operator, user, role, or privilege field observed in any
  read/write layout ●" [app/cbl/CBACT04C.cbl:84-87, 112],
  [app/cpy/CVTRA02Y.cpy:4-10], [app/cbl/CBACT04C.cbl:34-39]; the rest of the
  289 data-byte account view is not in that packet ○.
- transaction-posting: "No persisted role/authority field exists on the
  posted or daily transaction record … absence verified against the full
  field lists ●" [app/cpy/CVTRA05Y.cpy:5-18], [app/cpy/CVTRA06Y.cpy:5-18].

---

## B. ROLE × ACTION matrix

Rows = actions evidenced in the fragments. Columns = the two persisted role
values. Cell legend: `A-allowed` = allowed (file:line) at the enforcement
point; `A-denied` = denied (file:line); `NO CHECK` = no enforcement point
found anywhere in the in-scope corpus (feeds anomaly class S2).

| action | `A` (admin) | `U` (user) |
|---|---|---|
| Sign-on (screen `CC00`, submit credentials) | NO CHECK — no gate; any terminal on `CC00` ◐ [app/cbl/COSGN00C.cbl:80-95] (absence read ● in the unit; CICS-side txn security for `CC00` ○, outside corpus) | NO CHECK — same cell; no role test before credential check ● [app/cbl/COSGN00C.cbl:80-95] |
| Menu dispatch (routing to `COADM01C` vs `COMEN01C`) | A-allowed by branch: `IF CDEMO-USRTYP-ADMIN` → `XCTL COADM01C` [app/cbl/COSGN00C.cbl:230-234] ● | A-allowed by branch: `ELSE` → `XCTL COMEN01C` [app/cbl/COSGN00C.cbl:235-239] ● (note: this is the **only** role decision in the corpus; unknown codes fall into this branch fail-open ● [app/cbl/COSGN00C.cbl:230-240]) |
| Admin user create | unobserved — admin-management unit not excavated (○) | unobserved — admin-management unit not excavated (○) |
| Admin user update | unobserved — admin-management unit not excavated (○) | unobserved — admin-management unit not excavated (○) |
| Admin user delete | unobserved — admin-management unit not excavated (○) | unobserved — admin-management unit not excavated (○) |
| Admin user list | unobserved — admin-management unit not excavated (○) | unobserved — admin-management unit not excavated (○) |

Note: the sign-on `XCTL` anchor [app/cbl/COSGN00C.cbl:231-234] only routes to `COADM01C`; the four admin-user operations above are not evidenced as distinct actions with a check/no-check state anywhere in the excavated corpus — `COADM01C`/`COUSR*` sit in the UN-excavated `user-administration` unit (no enforcement anchors are fabricated for them).
| Account update (online) | NO CHECK ○ — "downstream access to `COADM01C` … role byte is trusted, not verified" ● (the `XCTL`) / ○ (whether the menu re-checks, out of scope) [app/cbl/COSGN00C.cbl:231-234] | NO CHECK ○ — batch-path account REWRITE: "no check" [app/cbl/CBACT04C.cbl:356-368] ●; posting account update [app/cbl/CBTRN02C.cbl:547-552, 554-560] ● |
| Card update | NO CHECK ○ — not evidenced in any in-scope unit | NO CHECK ○ — not evidenced in any in-scope unit (XREF is read-only everywhere the corpus cites [app/cbl/CBACT04C.cbl:393-398], [app/cbl/CBTRN02C.cbl:380-392] ●) |
| Bill payment | NO CHECK ○ — not evidenced in any in-scope unit (actions on the daily-transaction pipeline carry zero checks, see D.2 ● [app/cbl/CBTRN02C.cbl:370-420]) | NO CHECK ○ — same |
| Batch interest run (`INTCALC` / `CBACT04C`) | NO CHECK — "no authorization/permission check anywhere in the batch path … no security/privilege logic appears in any I-O or mainline paragraph of [app/cbl/CBACT04C.cbl:180-648] (verified absence)" ●; JCL-only identity ○ [app/jcl/INTCALC.jcl:22] | NO CHECK — same (batch enforces nothing beyond dataset allocation) ● [app/jcl/INTCALC.jcl:22] |
| Batch posting run (`POSTTRAN` / `CBTRN02C`) | NO CHECK — "The batch layer enforces nothing beyond dataset allocation … no security step, no user/role parameter, no MAXCC gate" ● [app/jcl/POSTTRAN.jcl:23-43] | NO CHECK — same ● [app/jcl/POSTTRAN.jcl:23-43] |

---

## C. Enforcement points (everything the corpus contains)

Exactly **one** role enforcement point was found in the in-scope corpus, and
no enforcement point of any kind exists in either batch path:

1. `IF CDEMO-USRTYP-ADMIN` branch in `COSGN00C` — selects `XCTL COADM01C`
   (role `'A'`) vs `XCTL COMEN01C` (anything else). Enforces: menu routing at
   sign-on only. ● [app/cbl/COSGN00C.cbl:230-239]; 88-levels defined
   [app/cpy/COCOM01Y.cpy:27-28]; role loaded from the KSDS at
   [app/cbl/COSGN00C.cbl:227].
   - "Exactly one in this unit … No other role test, no per-screen gate, no
     per-function gate exists in the unit (evidence checked: the complete
     decision surface of `COSGN00C`)" ● (auth fragment 3.2).
2. Non-role gates in the posting path (data-domain, listed for completeness —
   they are **not** authorization): XREF lookup [app/cbl/CBTRN02C.cbl:380-392],
   account lookup [app/cbl/CBTRN02C.cbl:393-422], credit-limit test
   [app/cbl/CBTRN02C.cbl:403-413], expiry test [app/cbl/CBTRN02C.cbl:414-420];
   the validation paragraph ends with the comment `* ADD MORE VALIDATIONS
   HERE` [app/cbl/CBTRN02C.cbl:370-378] ●. "none of it evaluates an identity,
   role, or authorization … the four checks are data-domain (existence and
   limit) ●" (P-post-2).
3. Rate/zero gate in the interest path (business, not security): `DIS-INT-RATE`
   zero skips computation [app/cbl/CBACT04C.cbl:214] ●.

Evidence checked for absence elsewhere: the batch program's mainline and I-O
paragraphs ● ([app/cbl/CBACT04C.cbl:180-648], interest fragment §3); the
posting program's complete validation set ● ([app/cbl/CBTRN02C.cbl:370-420],
P-post-2); the JCL layer ● ([app/jcl/POSTTRAN.jcl:23-43], P-post-3;
[app/jcl/INTCALC.jcl:20-41] cited only via DDs/PGM/PARM).

---

## D. Missing checks (actions unguarded; feed anomaly class S2)

Per-fragment S2 feeds, merged:

1. **Sign-on screen entry and credential submission** — no gate at all;
   reachable by any terminal on `CC00`. ◐ [app/cbl/COSGN00C.cbl:80-95]
   (auth RULE-auth-10; CICS-side `○`).
2. **Role selection at sign-on** — "not checked against anything independent
   — it is the role data itself driving a branch (self-justifying), and the
   only discriminator is `'A'` vs everything-else". ●
   [app/cbl/COSGN00C.cbl:230-240].
3. **Downstream access to the admin area** — "the admin menu is reached by
   `XCTL` with a commarea whose role byte is trusted, not verified". ● (the
   `XCTL`) / ○ (whether `COADM01C` re-checks — out of scope)
   [app/cbl/COSGN00C.cbl:231-234].
4. **Interest batch reads** (TCATBALF, XREFFILE, DISCGRP, ACCOUNT-FILE) —
   "no check". ● [app/cbl/CBACT04C.cbl:234-323].
5. **Interest `REWRITE` of account master** — "no check". ●
   [app/cbl/CBACT04C.cbl:356-368].
6. **Interest `WRITE` of SYSTRAN transaction output** — "no check". ●
   [app/cbl/CBACT04C.cbl:500-514].
7. **Interest `CALL 'CEE3ABD'` abend** — "no check". ●
   [app/cbl/CBACT04C.cbl:628-632].
8. **Posting accepts any record present in `DALYTRAN.PS`** —
   `DALYTRAN-SOURCE` moved verbatim to `TRAN-SOURCE` and never tested; the
   validation list contains no source/authenticity check. ●
   [app/cbl/CBTRN02C.cbl:425-436], [app/cbl/CBTRN02C.cbl:370-420].
9. **Re-posting / replay** — no uniqueness guard on `TRAN-ID`; a duplicate
   surfaces as abend 999, never as skip, and re-run re-adds amounts. ●
   (absence of guard) / ◐ (consequence) [app/cbl/CBTRN02C.cbl:562-579],
   [app/cbl/CBTRN02C.cbl:508], [app/cbl/CBTRN02C.cbl:527].
10. **Silent drop in `CBTRN01C`** — unverified cards skipped with no counter,
    no reject record, no persisted trace. ● [app/cbl/CBTRN01C.cbl:180-184].
11. **Bypass via bulk load** — `COMBTRAN` REPROs BKUP+SYSTRAN into the master
    with no per-record re-validation; records enter POSTED state without ever
    passing the four posting checks. ● [app/jcl/COMBTRAN.jcl:19-49].
12. **No lockout / attempt counter / failure audit on sign-on failure** —
    failed sign-ons only re-show the screen. ○ (CICS-side audit outside the
    unit cannot be excluded) [app/cbl/COSGN00C.cbl:241-256],
    [app/cbl/COSGN00C.cbl:211-257] (auth RULE-auth-07; absence read ● in the
    unit).
13. **Batch identity** — interest: JCL-level only, no operator-ID field
    citable, never consulted by the program ○ [app/jcl/INTCALC.jcl:22],
    [app/cbl/CBACT04C.cbl:178]; posting: "run authority therefore rests solely
    with the submitting batch operator, outside the corpus" ◐
    [app/jcl/POSTTRAN.jcl:23-43].

---

## E. Divergences (persisted role data vs enforced role data)

1. **Runtime role copy trusted forever — the S2 marker.** Persisted:
   `SEC-USR-TYPE` (KSDS, re-readable on every sign-on)
   [app/cpy/CSUSR01Y.cpy:22]. Runtime: `CDEMO-USER-TYPE` (commarea byte),
   copied **verbatim** at [app/cbl/COSGN00C.cbl:227]. Once copied, this unit
   performs **no signature, no re-read, no re-check** of the KSDS value for
   the life of the commarea; a later client can overwrite `CDEMO-USER-TYPE`
   before the next `XCTL`/`RETURN` round-trip and nothing detects it.
   ● (the copy and the absence of any check are read in source) ○ (whether
   the CICS task environment prevents commarea tampering — not
   source-determinable). S2 required evidence, verbatim: *"CDEMO-USER-TYPE
   is copied verbatim from the KSDS into the commarea … this unit provides
   no signature or re-read to detect that."* (auth fragment 3.3, analysis.md
   line 312) ● [app/cbl/COSGN00C.cbl:227].
2. **Fail-open role domain.** Persisted field's effective domain is any
   `X(01)` byte; enforcement only distinguishes `'A'` from everything-else,
   so an unauthorized byte value is silently **upgraded to the default
   (USER) role rather than rejected** — the persisted data and the enforced
   semantics diverge on every non-`A`/non-`U` value. ●
   [app/cbl/COSGN00C.cbl:230-240]; intent ○ (auth RULE-auth-06, `questions.md`).
3. **Batch paths carry no role data at all yet mutate the same records the
   persisted role field governs.** The only persisted role field is
   `SEC-USR-TYPE` (KSDS, online sign-on path) [app/cpy/CSUSR01Y.cpy:22] ●,
   while the interest batch REWRITEs the account master with no check
   [app/cbl/CBACT04C.cbl:356-368] ● and the posting batch REWRITEs it with no
   check [app/cbl/CBTRN02C.cbl:547-552, 554-560] ●, both batch identities
   being JCL-level only, never consulted by the programs ○
   [app/jcl/INTCALC.jcl:22], [app/jcl/POSTTRAN.jcl:23-43]. Consequence: the
   persisted role field has **no effect on batch mutations at all**. ●
   (assembled from the ●-anchored absences above; the cross-unit
   consequence is inferred ◐).
4. **Header/behavior divergence (evidenced in the posting unit, noted here
   because it removes a claimed enforcement surface).** `CBTRN01C` header at
   [app/cbl/CBTRN01C.cbl:5] claims it posts daily transactions (which would
   be a fourth enforcement surface); the code refutes this — all six files
   `OPEN INPUT` [app/cbl/CBTRN01C.cbl:254, 273, 291, 309, 327, 345], no
   WRITE/REWRITE [app/cbl/CBTRN01C.cbl:22-494]. ● (divergence confirmed);
   operational role ○ (no JCL in the corpus invokes it).

---

## Gaps carried (○, for interpret/verify)

- Fine-grained enforcement inside `COADM01C` / `COMEN01C`: ○ not in the
  in-scope corpus. [app/cbl/COSGN00C.cbl:231-239]
- CICS transaction security / audit for `CC00`: ○ outside the corpus.
  [app/cbl/COSGN00C.cbl:80-95]
- Whether batch run authority (submitting operator) is controlled upstream:
  ○ outside the corpus. [app/jcl/INTCALC.jcl:20-41], [app/jcl/POSTTRAN.jcl:23-43]
- CICS file binding `'USRSEC  '` → KSDS: ○. [app/cbl/COSGN00C.cbl:39],
  [app/jcl/DUSRSECJ.jcl:64]
- Shared plaintext password `PASSWORD` across all seeded accounts (S1 feed):
  ● [app/jcl/DUSRSECJ.jcl:35-44].
