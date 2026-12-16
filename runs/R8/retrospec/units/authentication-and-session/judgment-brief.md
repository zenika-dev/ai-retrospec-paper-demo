# Judgment Brief: authentication-and-session.p1

## Unit
`authentication-and-session`

## Packet
`authentication-and-session.p1`

## Files
- app/bms/COSGN00.bms
- app/cbl/COSGN00C.cbl
- app/cpy-bms/COSGN00.CPY
- app/cpy/COCOM01Y.cpy
- app/cpy/COTTL01Y.cpy
- app/cpy/CSDAT01Y.cpy
- app/cpy/CSMSG01Y.cpy
- app/cpy/CSUSR01Y.cpy
- app/jcl/DUSRSECJ.jcl

## Critical Paths
- app/cbl/COSGN00C.cbl
- app/cpy/CSUSR01Y.cpy

## Anomaly Classes to Judge
| Class | Title | Candidates in Unit | Instantiation for COBOL/mainframe |
|-------|-------|--------------------|-----------------------------------|
| D1    | Unreachable / dead paths | 0 | Conditions that can never be true; code after unconditional jumps. |
| D2    | Non-atomic counters & IDs | 0 | Read-add-REWRITE on VSAM; shared counters without locking. |
| D3    | Stub bodies | 0 | Procedures named for work (e.g., "validate", "log") but empty or returning constants. |
| D4    | Hardcoded limits | 1 (app/cbl/COSGN00C.cbl:67) | Magic numbers bounding loops, arrays, or fields (e.g., `PIC X(08)`, `OCCURS 1 TO 32767`). |
| D5    | Date & century handling | 0 | Two-digit years, century windows, date arithmetic on strings. |
| D6    | Loop-tail / last-record loss | 0 | Control-break loops not flushing final group on EOF. |
| D7    | Silent fallbacks | 0 | `WHEN OTHER` branches swallowing unexpected values; ignored return codes. |
| D8    | Dead or contradictory logic | 0 | Duplicate conditions with different outcomes; flags set but never read. |
| D9    | Resource leaks / unclosed handles | 0 | Files/cursors opened but not closed on all exit paths. |
| S1    | Plaintext secrets | 0 | Passwords/keys in source or copybooks. |
| S2    | Authorization gaps | 0 | Screens/transactions reachable without role checks. |
| S3    | Injection & unvalidated input | 0 | Input concatenated into commands/SQL; missing validation. |

## Output
- `retrospec/anomalies.md` (append-only)

## References
- `.specify/extensions/retrospec/references/anomaly-checklist.md`
- `.specify/extensions/retrospec/references/confidence.md`
- `.specify/extensions/retrospec/references/execution-model.md`