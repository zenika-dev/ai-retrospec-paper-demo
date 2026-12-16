# Traceability Matrix: authentication-and-session

## Business Rules (BR-NNN)

### Authentication and Session Management Rules
- **BR-014**: User Authentication
  - Disposition: captured
  - Anchors: [app/cbl/COSGN00C.cbl:211-219]
- **BR-015**: Session Initialization
  - Disposition: captured
  - Anchors: [app/cbl/COSGN00C.cbl:224-228]
- **BR-016**: User Type Routing
  - Disposition: captured
  - Anchors: [app/cbl/COSGN00C.cbl:230-239]
- **BR-017**: Input Validation
  - Disposition: captured
  - Anchors: [app/cbl/COSGN00C.cbl:118-130]
- **BR-018**: Error Handling
  - Disposition: captured
  - Anchors: [app/cbl/COSGN00C.cbl:211-257]

## Anomalies (A-NNN)

### D2 Non-Atomic Counters & IDs
- **A-001**: Non-atomic counter in CBSTM03A.CBL
  - Disposition: fix
  - Anchors: [app/cbl/CBSTM03A.CBL:76-80]
- **A-002**: Non-atomic counter in CBSTM03B.CBL
  - Disposition: fix
  - Anchors: [app/cbl/CBSTM03B.CBL:105-109]

### D4 Hardcoded Limits
- **A-005**: Hardcoded record length and block size in CREASTMT.JCL
  - Disposition: fix
  - Anchors: [app/jcl/CREASTMT.JCL:50]
- **A-006**: Hardcoded OCCURS limits in CBSTM03A.CBL
  - Disposition: fix
  - Anchors: [app/cbl/CBSTM03A.CBL:226-232]
- **A-007**: Hardcoded PIC clauses for balances and IDs
  - Disposition: defer
  - Reason: Requires architectural review for PIC clause adjustments.
  - Question: [Q] What are the expected maximum values for balances and IDs? (context: [app/cbl/CBSTM03A.CBL:113])
  - Q-NNN: Q-001
- **A-016**: Hardcoded commarea limit in COSGN00C.cbl
  - Disposition: fix
  - Anchors: [app/cbl/COSGN00C.cbl:67]