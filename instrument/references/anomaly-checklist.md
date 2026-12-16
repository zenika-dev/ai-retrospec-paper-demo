# Anomaly checklist

Implicit judgment is what a mid-tier model gets wrong; an explicit checklist
turns judgment into an inspection any model can run reliably. Inspect EVERY
class below for EVERY unit. Report format at the bottom.

The classes are **language-agnostic**; what changes per stack is how each
class manifests. Before hunting, read the stack profile in
`retrospec/survey.md#stack-profile` and instantiate each class with the
idioms of the detected languages. Examples of instantiation:

| Class | COBOL/mainframe | Java/C#/web | PHP/scripting | Delphi/WinDev/4GL | Fortran/C |
|---|---|---|---|---|---|
| D2 counters/IDs | read-add-REWRITE on VSAM | non-synchronized `++` on shared field, SELECT MAX+1 | file/DB counter without lock | global variable sequence | static int in shared code |
| D5 dates | century windows, 2-digit years | `SimpleDateFormat` misuse, TZ-naive math | `strtotime` on user strings | date-as-string arithmetic | 2-digit year arithmetic |
| D6 loop tails | control-break without EOF flush | last batch page not flushed | last chunk outside loop | grid/report last-group loss | array tail off-by-one |
| D7 silent fallbacks | WHEN OTHER continue | empty `catch`, swallowed exceptions | `@`-suppressed errors | empty except/ON ERROR RESUME | ignored return codes |
| S1 secrets | passwords in JCL/copybooks | credentials in properties/code | secrets in config.php | connection strings in source | keys in headers |
| S3 injection | JCL/command build via string concat | SQL/LDAP concat, unsafe deserialization | superglobals into queries | dynamic SQL in UI events | sprintf into system() |

The table is illustrative, not exhaustive: derive the concrete inspection
(grep patterns, variable writers to trace) from the actual stack, and record
which instantiation you used in the coverage table.

## Defect classes

| ID | Class | What to inspect |
|---|---|---|
| D1 | Unreachable / dead paths | Conditions that can never be true; WHEN/case branches with no producer of the matched value; code after unconditional jumps. Verify by finding every writer of the discriminating variable. |
| D2 | Non-atomic counters & IDs | Read-increment-write sequences on shared counters/ID generators without locking/serialization; collision risk under concurrency. |
| D3 | Stub bodies | Procedures whose name promises work (fee, tax, notify...) but whose body is empty, hardcoded, or returns a constant. |
| D4 | Hardcoded limits | Magic numbers bounding loops, arrays, amounts, pagination; document the limit and what overflows when it is exceeded. |
| D5 | Date & century handling | Two-digit years, century windows (19/20 pivots), leap-year shortcuts, date arithmetic on strings. |
| D6 | Loop-tail / last-record loss | Control-break and aggregation loops: is the final group flushed after EOF? Off-by-one on first/last iteration. |
| D7 | Silent fallbacks | DEFAULT/ELSE branches that swallow unexpected values and continue with a guess; empty error handlers; ignored return codes. |
| D8 | Dead or contradictory logic | Duplicate conditions with different outcomes; flags set but never read; double conditions that make one branch impossible. |
| D9 | Resource leaks / unclosed handles | Files/cursors/queues opened on paths that can exit without closing. |

## Security classes

| ID | Class | What to inspect |
|---|---|---|
| S1 | Plaintext secrets | Passwords/keys in source, includes, job/config files; credentials compared or stored unencrypted. |
| S2 | Authorization gaps | Screens/transactions/endpoints reachable without the role check applied elsewhere; role checks on the client/UI side only; persisted vs runtime role fields diverging. |
| S3 | Injection & unvalidated input | Input concatenated into commands/SQL/scripts; missing length/format validation before use in decisions. |

## Method

1. Work from the unit's `analysis.md` anchors, then reopen the source spans.
2. For each class, actively search (grep patterns, read the writers of each
   discriminating variable). Absence of findings is a result: record
   `checked, none found` per class - never silently skip a class.
3. Every finding must be verifiable by a reader in one jump: exact anchor,
   what the code does, why it is wrong, what a fix changes.

## Report format (`retrospec/anomalies.md`)

```markdown
## A-007 - Last account never flushed on EOF
- Severity: HIGH            (CRITICAL | HIGH | MEDIUM | LOW)
- Class: D6 loop-tail
- Location: [app/cbl/CBACT04C.cbl:212-240]
- What: the control-break total for the final account is written only when
  the account id changes; EOF exits the loop before the last write.
- Impact: last account of every batch run is missing from the output file.
- Remediation hint: flush the pending group in the AT END branch.
- Confidence: ●
```

Close the report with the per-class coverage table (class -> findings or
`checked, none found`).
