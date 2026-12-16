# Questions — authentication-and-session

Q-001: How is the CICS file name `USRSEC` bound to the VSAM DSN
`AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`? The CSD (CICS System Definition) entry
that maps the CICS file name to the physical VSAM cluster is not in this
unit's file set. (context: [app/cbl/COSGN00C.cbl:39, 212]
[app/jcl/DUSRSECJ.jcl:64])

Q-002: Is the `PASSWD` field's DRK (dark) attribute sufficient to prevent
password disclosure via terminal trace or CICS monitoring? The BMS map
hides typed characters on-screen, but the password travels in clear text
in the BMS input data stream and is upper-cased before comparison.
(context: [app/bms/COSGN00.bms:175-180] [app/cbl/COSGN00C.cbl:135-136, 223])

Q-003: Are there password complexity or expiration policies enforced
outside this program? The seed data shows all admins share `PASSWORDA`
and all users share `PASSWORDU`, with no visible complexity or rotation
mechanism in this unit. (context: [app/jcl/DUSRSECJ.jcl:35-44]
[app/cbl/COSGN00C.cbl:223])

Q-004: What happens if `SEC-USR-TYPE` contains a value other than `'A'` or
`'U'`? The `ELSE` branch at line 235 routes any non-`'A'` value to
`COMEN01C` (user menu) without validating it is `'U'`. Is there upstream
validation of `SEC-USR-TYPE` when user records are created or modified?
(context: [app/cbl/COSGN00C.cbl:230-239] [app/cpy/CSUSR01Y.cpy:22])

Q-005: Does the `CICS RECEIVE` at line 110-115 ever fail in practice, and
what would happen if it did? The RESP/RESP2 codes are captured but never
checked — a failed RECEIVE would proceed to validate potentially stale
`COSGN0AI` data. Is this a known limitation or is the RECEIVE guaranteed
to succeed in this context? (context: [app/cbl/COSGN00C.cbl:110-130])

Q-006: Why is `CDEMO-USER-ID` populated at line 134 (before credential
validation) rather than only after successful authentication at line 226?
Is there a downstream consumer that relies on `CDEMO-USER-ID` being
pre-populated in the commarea even on failed authentication paths?
(context: [app/cbl/COSGN00C.cbl:132-134, 226])

Q-007: Is there an account lockout or retry-limit mechanism elsewhere in
the system? This program allows unlimited retry attempts on failed
credentials. (context: [app/cbl/COSGN00C.cbl:241-257])

Q-008: The `COTTL01Y` copybook defines `CCDA-THANK-YOU` but `COSGN00C` uses
`CCDA-MSG-THANK-YOU` from `CSMSG01Y` instead. Is `CCDA-THANK-YOU` used by
any other program, or is it dead code? (context:
[app/cpy/COTTL01Y.cpy:23-24] [app/cpy/CSMSG01Y.cpy:18-19]
[app/cbl/COSGN00C.cbl:89])

Q-009: The `CDEMO-TO-TRANID` and `CDEMO-TO-PROGRAM` fields in the commarea
are not set by `COSGN00C`. Are they expected to be initialized (e.g., to
spaces) before the commarea is passed downstream, or do downstream
programs check whether they are populated? (context:
[app/cpy/COCOM01Y.cpy:23-24] [app/cbl/COSGN00C.cbl:224-228])

Q-010: The `WS-TIMESTAMP` structure in `CSDAT01Y` (full
`YYYY-MM-DD HH:MM:SS.SSSSSS` format) is not used by `COSGN00C`. Is it used
by other programs that include `CSDAT01Y`, or is it vestigial?
(context: [app/cpy/CSDAT01Y.cpy:42-55] [app/cbl/COSGN00C.cbl:179])
