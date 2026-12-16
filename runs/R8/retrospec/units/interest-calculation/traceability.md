# Traceability Matrix: interest-calculation

## Business Rules (BR-NNN)
- **BR-005**: Balance Update
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:245]
- **BR-010**: Timestamping
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:245]
- **BR-011**: Atomic Updates
  - Disposition: captured
  - Anchors: [app/cbl/CBTRN01C.cbl:245]

## Anomalies (A-NNN)

### D2 Non-Atomic Counters & IDs
- **A-003**: Non-atomic counter in CBACT04C.cbl
  - Disposition: fix
  - Anchors: [app/cbl/CBACT04C.cbl:356-369]

### D3 Stub Bodies
- **A-004**: Stub procedure in CBACT04C.cbl
  - Disposition: fix
  - Anchors: [app/cbl/CBACT04C.cbl:518-520]

### D4 Hardcoded Limits
- **A-011**: Hardcoded Transaction ID Suffix Limit
  - Disposition: fix
  - Anchors: [app/cbl/CBACT04C.cbl:173]

### D5 Date & Century Handling
- **A-008**: Century window risk in CBACT04C.cbl
  - Disposition: fix
  - Anchors: [app/cbl/CBACT04C.cbl:141-165]

### D6 Loop-Tail / Last-Record Loss
- **A-013**: Last-record loss in CBACT04C.cbl
  - Disposition: fix
  - Anchors: [app/cbl/CBACT04C.cbl:188-222]

### D7 Silent Fallbacks
- **A-014**: Silent fallback in CBACT04C.cbl
  - Disposition: fix
  - Anchors: [app/cbl/CBACT04C.cbl:416-439]

### S3 Injection & Unvalidated Input
- **A-015**: Unvalidated input in CBACT04C.cbl
  - Disposition: fix
  - Anchors: [app/cbl/CBACT04C.cbl:476-479]