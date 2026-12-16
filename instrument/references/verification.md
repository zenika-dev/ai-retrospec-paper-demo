# Evidence-first verification protocol

Priority order: QUALITY > context window > tokens. Verification is what makes
small-model output trustworthy; never skip it to save tokens.

## Claim model

A claim is one atomic, checkable assertion extracted from a spec artifact.
`retrospec/claims/claims.json` schema:

```json
{
  "id": "C-0421",
  "text": "SEC-USR-PWD is stored in plain text",
  "source_artifact": "retrospec/system/permissions.md",
  "anchors": ["app/cpy/CSUSR01Y.cpy:10-14", "app/cbl/COSGN00C.cbl:153-157"],
  "type": "data|control-flow|interface|security|rule|count|architecture",
  "high_stakes": true,
  "status": "pending|confirmed|inferred|refuted|quarantined",
  "verdicts": []
}
```

- Every claim needs at least one anchor with a line span. No anchor ->
  quarantine immediately (do not verify prose that points nowhere).
- `high_stakes: true` for: data types/keys/cardinalities, control flow of
  core paths, anything monetary, security, data integrity, counts.

## Adversarial mode (default)

1. **Extract** claims from all artifacts in scope.
2. **Lint** anchors mechanically (lint script, `anchors` subcommand). Broken
   anchor -> `quarantined`.
3. **Verify**: dispatch one verifier subagent per batch of claims. The
   verifier gets ONLY the claim list and read access to the source - never
   the generator's prose. Mandate: *try to REFUTE each claim against the
   source; default verdict is "not proven"*. Verdicts: CONFIRMED (anchor
   proves it), INFERRED (plausible, not proven), REFUTED (source
   contradicts it).
4. **Consensus**: high-stakes claims get N independent verdicts (config
   `verification.consensus`, default 3). Any disagreement -> one arbiter
   subagent re-reads the exact anchors and decides at the source.
5. **Until dry, gated on the ledger**: repeat extract->verify on artifacts
   updated since the last pass, until `until_dry_passes` consecutive passes
   add no new CONFIRMED **and the coverage gate passes** (see below).
6. **Publish**: rewrite artifact glyphs to match verdicts. REFUTED and
   quarantined claims move to `retrospec/claims/disputed.md` with the reason;
   the artifact text is corrected or the statement removed.
   `retrospec/claims/verification-report.md` records rates per artifact.

## Coverage gate (deterministic) - what makes "done" real

Whether verify is finished is decided by a script over `claims.json`, never by
the orchestrator's recollection of how many batches it dispatched. `lint.py
verify-coverage` (wrapped in `lint.sh`/`lint.ps1`) FAILS while:

- any claim was **never judged** - no verdict recorded AND a non-terminal
  status. This is the "verify only sampled a tenth, left the rest ○ inferred"
  failure: the fleet must judge EVERY claim, not a sample;
- any **high-stakes** claim has not reached a **terminal** status
  (`confirmed` / `refuted` / `quarantined`) - `inferred` is not good enough
  for money/security/identity/counts; with `--consensus N`, a high-stakes
  claim also needs at least N verdicts.

Non-high-stakes claims may end at `inferred` (plausible, not proven) but only
with a recorded verdict - an untouched `pending` claim always fails the gate.

Two consequences by design:

- **Continuity is disk-anchored.** Because the gate reads only `claims.json`,
  a run interrupted mid-verify resumes and continues the loop from exactly the
  unresolved claims - the guarantee does not depend on the harness keeping the
  orchestrator's context alive. `status` derives verify as `in_progress` (not
  `completed`) whenever the gate fails, so resume re-drives.
- **Rubber-stamp smell.** The gate WARNs when many claims are verified with
  zero refutations. Zero refutations is not proof of a clean codebase; it is
  often a fleet that confirmed instead of trying to break the claim. Surface
  the warning in the report; never suppress it.

## Single-context mode (fallback)

For hosts without subagents. The fresh-context guarantee is impossible, so
approximate it:

- Verify in a NEW session/phase, after `/clear` if available, from
  `claims.json` only - never reopen the generator prose during verification.
- Work claim by claim: reopen the anchored source span, re-derive the fact,
  then compare with the claim text. Re-derivation before comparison is
  mandatory (it prevents anchoring bias).
- High-stakes claims: re-derive twice at different moments of the pass
  (start and end) and compare.

## What verification is NOT

- Not a completeness check (that is the coverage lint + `specify` gates).
- Not a style review. A verbose but correct claim passes.
- Not a substitute for human answers: a `○` GAP stays a GAP even if three
  verifiers agree it is unknowable.
