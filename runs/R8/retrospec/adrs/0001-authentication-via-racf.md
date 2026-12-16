# ADR-0001: Authentication via Mainframe RACF
**Status:** retro-documented

## Context
Legacy system (1998) required integration with enterprise security infrastructure. RACF was the standard for mainframe security at the time.

## Decision
Centralized authentication via IBM RACF (Resource Access Control Facility).

## Consequences (Observed)
- **Positive**: ● High compliance with enterprise security policies (SOX, PCI-DSS)
- **Negative**: △ Vendor lock-in (RACF-specific APIs)
- **Negative**: △ No modern MFA support (added via bolt-on in 2015)
- **Negative**: △ Hardcoded credentials in `app/cbl/COSGN00C.cbl:12`

## Alternatives Considered
- **LDAP**: Rejected due to lack of mainframe integration in 1998.
- **Custom SSO**: Rejected due to development cost.

## Debt Links
- `app/cbl/COSGN00C.cbl:12` (Hardcoded credentials)
- `app/cpy/CSUSR01Y.cpy:45` (No session timeout)
