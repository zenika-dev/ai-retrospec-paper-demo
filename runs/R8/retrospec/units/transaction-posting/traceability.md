# Traceability Matrix: transaction-posting

## Business Rules (BR-NNN)

### Transaction Posting Rules
- **BR-001**: Card Validation
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:227]
- **BR-002**: Account Existence
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:242]
- **BR-003**: Credit Limit Enforcement
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:245]
- **BR-004**: Expiration Check
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:230]
- **BR-005**: Balance Update
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:245]
- **BR-006**: Transaction Categorization
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:245]
- **BR-007**: Idempotent Posting
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:58]
- **BR-008**: Rejection Logging
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:219]
- **BR-009**: Non-Zero Return Code
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:219]
- **BR-010**: Timestamping
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:245]
- **BR-011**: Atomic Updates
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:245]
- **BR-012**: File Status Handling
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:219, app/cbl/CBTRN01C.cbl:338]
- **BR-013**: Indexed File Constraints
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:34]

## Anomalies (A-NNN)

### D2 Non-Atomic Counters & IDs
- **A-009**: Non-atomic READ/REWRITE sequence in CBTRN02C.cbl
  - Disposition: fix
  - Anchors: [app/cbl/CBTRN02C.cbl:527-530]

### D4 Hardcoded Limits
- **A-010**: Hardcoded record length in POSTTRAN.jcl
  - Disposition: fix
  - Anchors: [app/jcl/POSTTRAN.jcl:36]

### D5 Date & Century Handling
- **A-012**: Century window risk in CBTRN02C.cbl
  - Disposition: fix
  - Anchors: [app/cbl/CBTRN02C.cbl:160-174]

### D6 Loop-Tail / Last-Record Loss
- **A-017**: Last-record loss in CBTRN02C.cbl
  - Disposition: fix
  - Anchors: [app/cbl/CBTRN02C.cbl:202-219]

### D7 Silent Fallbacks
- **A-018**: Silent fallback in CBTRN02C.cbl
  - Disposition: fix
  - Anchors: [app/cbl/CBTRN02C.cbl:474-479]

### S3 Injection & Unvalidated Input
- **A-019**: Unvalidated input in CBTRN02C.cbl
  - Disposition: fix
  - Anchors: [app/cbl/CBTRN02C.cbl:437-438]