# Entities — authentication-and-session

- **SEC-USER-DATA** — User-security record layout (user ID, name, password, type). Defining anchor: [app/cpy/CSUSR01Y.cpy:17]
- **CARDDEMO-COMMAREA** — Shared CICS communication area passed between CardDemo programs. Defining anchor: [app/cpy/COCOM01Y.cpy:19]
- **CCDA-SCREEN-TITLE** — Screen title constants (title01, title02, thank-you). Defining anchor: [app/cpy/COTTL01Y.cpy:17]
- **CCDA-COMMON-MESSAGES** — Common user-facing messages (thank-you, invalid-key). Defining anchor: [app/cpy/CSMSG01Y.cpy:17]
- **WS-DATE-TIME** — Date/time work area with current date, time, and timestamp sub-fields. Defining anchor: [app/cpy/CSDAT01Y.cpy:17]
- **COSGN0AI** — BMS symbolic map input structure for sign-on screen (map COSGN0A). Defining anchor: [app/cpy-bms/COSGN00.CPY:17]
- **COSGN0AO** — BMS symbolic map output structure for sign-on screen (REDEFINES COSGN0AI). Defining anchor: [app/cpy-bms/COSGN00.CPY:85]
- **WS-VARIABLES** — Working-storage variables for COSGN00C (program name, tranid, message, file name, error flag, response codes, user ID, password). Defining anchor: [app/cbl/COSGN00C.cbl:35]
- **USRSEC** — CICS file resource name for the user-security VSAM KSDS, accessed by COSGN00C for credential lookup. Defining anchor: [app/cbl/COSGN00C.cbl:39]
- **AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS** — VSAM KSDS dataset storing user-security records, defined and loaded by JCL DUSRSECJ. Defining anchor: [app/jcl/DUSRSECJ.jcl:64]
- **AWS.M2.CARDDEMO.USRSEC.PS** — Sequential flat file (LRECL=80, RECFM=FB) used as intermediate source for loading the VSAM KSDS. Defining anchor: [app/jcl/DUSRSECJ.jcl:25]
