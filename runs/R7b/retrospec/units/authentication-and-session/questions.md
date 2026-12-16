# Questions — authentication-and-session

- [Q-001] Is there any account lockout or failed-attempt throttling mechanism for repeated wrong-password attempts, or is the user allowed unlimited retries? COSGN00C shows no such logic. (context: app/cbl/COSGN00C.cbl:241-245)
- [Q-002] Are passwords in USRSEC intended to be stored in clear text, or is there a hashing/encryption layer outside this unit (e.g. at the VSAM dataset level or a CICS exit) that is not visible in the source? (context: app/cpy/CSUSR01Y.cpy:21, app/jcl/DUSRSECJ.jcl:35-44)
- [Q-003] Does the password comparison (`SEC-USR-PWD = WS-USER-PWD`) have any timing-attack or constant-time comparison concern in the CICS/COBOL runtime, or is this considered acceptable for this demo application? (context: app/cbl/COSGN00C.cbl:223)
- [Q-004] What CICS resource definition (FCT entry) maps the CICS file name `USRSEC` to the VSAM dataset `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`? This mapping is not present in the source files of this unit. (context: app/cbl/COSGN00C.cbl:39, app/jcl/DUSRSECJ.jcl:64)
- [Q-005] The `CDEMO-TO-TRANID` and `CDEMO-TO-PROGRAM` fields in the commarea are not set by COSGN00C — are they set by the downstream menu programs (COADM01C, COMEN01C), or are they legacy/unused? (context: app/cpy/COCOM01Y.cpy:23-24)
- [Q-006] `WS-TIMESTAMP` and its sub-fields are defined in CSDAT01Y.cpy but not referenced by COSGN00C — are they used by other programs that share this copybook, or are they dead code? (context: app/cpy/CSDAT01Y.cpy:42-55)
