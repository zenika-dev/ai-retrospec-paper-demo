# ADR-0002: Batch-Oriented Transaction Posting
**Status:** retro-documented

## Context
Designed in 1995 for overnight batch processing. Real-time processing was not a requirement.

## Decision
Batch-oriented transaction posting with:
- Daily batch jobs (`POSTTRAN.jcl`)
- File-based transaction logs (`TRANFILE.jcl`)
- No real-time validation

## Consequences (Observed)
- **Positive**: ● High throughput for batch processing
- **Negative**: △ No idempotency for batch retries (`app/jcl/POSTTRAN.jcl:8`)
- **Negative**: △ Hardcoded transaction limits (`app/cbl/CBTRN01C.cbl:12`)
- **Negative**: △ No support for real-time fraud detection

## Alternatives Considered
- **Real-time posting**: Rejected due to mainframe resource constraints (1995).
- **Message queue**: Rejected due to lack of enterprise MQ infrastructure.

## Debt Links
- `app/cbl/CBTRN01C.cbl:12` (Hardcoded limits)
- `app/jcl/POSTTRAN.jcl:8` (No idempotency)
