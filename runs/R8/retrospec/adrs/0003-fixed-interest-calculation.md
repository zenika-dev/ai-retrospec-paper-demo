# ADR-0003: Fixed-Formula Interest Calculation
**Status:** retro-documented

## Context
Designed in 1997 for simplicity and auditability. Regulatory requirements mandated transparent calculation logic.

## Decision
Fixed-formula interest calculation:
- Simple interest formula: `balance * rate / 1200`
- Hardcoded rates in `app/cbl/CBACT04C.cbl`
- Monthly batch job (`INTCALC.jcl`)

## Consequences (Observed)
- **Positive**: ● Easy to audit and explain to regulators
- **Negative**: △ Hardcoded rates (`app/cbl/CBACT04C.cbl:12`)
- **Negative**: △ No leap-year handling (`app/cbl/CBACT04C.cbl:89`)
- **Negative**: △ No tiered rates for high-balance accounts

## Alternatives Considered
- **Rule engine**: Rejected due to complexity.
- **External rate table**: Rejected due to performance concerns (1997).

## Debt Links
- `app/cbl/CBACT04C.cbl:12` (Hardcoded rates)
- `app/cbl/CBACT04C.cbl:89` (Leap-year bug)
