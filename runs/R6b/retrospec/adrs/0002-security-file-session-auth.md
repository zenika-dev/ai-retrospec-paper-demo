# ADR-0002 — Persisted security file + session token in the commarea at sign-on; no authorization in batch

- **Status**: retro-documented

## Context

Credentials live a write-once VSAM KSDS (`AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`,
DEFINE+REPRO in [app/jcl/DUSRSECJ.jcl:58-88]) seeded by a JCL stream whose 10
in-stream rows are all the literal password `PASSWORD`
[app/jcl/DUSRSECJ.jcl:35-44] ●. The sign-on program `COSGN00C` reads that KSDS
once per session and, on match, copies `CDEMO-USER-TYPE` into the commarea and
`XCTL`s the admin or user menu [app/cbl/COSGN00C.cbl:211-239]. Session
identity thereafter rides on `CARDDEMO-COMMAREA`
[app/cpy/COCOM01Y.cpy:19-44], with no re-verification anywhere in the
excavated flows.

## Decision

Enforce identity exactly once, at sign-on, by a plaintext string equality
against the security file and pass the resulting role as a commarea field
([app/cbl/COSGN00C.cbl:223], [app/cbl/COSGN00C.cbl:227]); batch programs
inherit no role check at all — the posting unit documents "No enforcement
point on the posting path ... none of it evaluates an identity, role, or
authorization" [retrospec/units/transaction-posting/knowledge-fragments.md:127]
●, and `POSTTRAN` carries no security step or user parameter
[app/jcl/POSTTRAN.jcl:23-43] ●.

## Consequences (as observed)

**Positive**

- Single sign-on gate per CICS session gives every online flow one
  identity/role decision point (ADMIN vs USER branch choosing `COADM01C` vs
  `COMEN01C`) [app/cbl/COSGN00C.cbl:230-239], and the credential file needs
  no online write path — the unit is read-only, "No files are written by this
  program" [retrospec/units/authentication-and-session/analysis.md:218].

**Negative**

- 10 hardcoded seed credentials ship in the BMS corpus, all the same word
  `PASSWORD`, plaintext, in a checked-in job stream — an S1 finding: "the 10
  seed credentials are literal in-stream JCL ... no hash, no transform, in a
  checked-in job stream" [retrospec/units/authentication-and-session/analysis.md:261-264]
  over [app/jcl/DUSRSECJ.jcl:35-44] ●.
- Dead linkage declared in the sign-on program: `WS-LK-COMMAREA` (the LINKAGE
  group) "is never referenced again in the source after its declaration — the
  LINKAGE section is a pure `EIBCALEN` size probe"
  [retrospec/units/authentication-and-session/analysis.md:186-188] ●.
- Batch performs NO role check: the posted/daily transaction layouts carry
  "no user, role, operator or authorization field" (verified against the full
  14-field lists) and the validation path is limited to XREF/account/limit/
  expiry [retrospec/units/transaction-posting/knowledge-fragments.md:126-127] ●
  — run authority for the nightly posting rests solely with whoever submits
  the job [retrospec/units/transaction-posting/knowledge-fragments.md:128] ◐.
