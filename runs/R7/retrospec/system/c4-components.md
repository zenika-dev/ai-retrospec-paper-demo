# C4 Component Diagram — CardDemo

```mermaid
C4Component
    title CardDemo - Components
    Container_Boundary(cics_app, "CICS Online Application") {
        Component(signon, "Sign-On", "COBOL/CICS", "Credential check and session commarea init (COSGN00C, txn CC00)")
        Component(admin_menu, "Admin Menu", "COBOL/CICS", "Admin dispatch menu (COADM01C)")
        Component(user_menu, "User Menu", "COBOL/CICS", "User dispatch menu (COMEN01C)")
        Component(card_mgmt, "Card Management", "COBOL/CICS", "Card list, detail, update (COCRDLIC/COCRDSLC/COCRDUPC)")
        Component(acct_mgmt, "Account Management", "COBOL/CICS", "Account view and update (COACTVWC/COACTUPC)")
        Component(tran_inq, "Transaction Inquiry", "COBOL/CICS", "Transaction list, add, view (COTRN00C/COTRN01C/COTRN02C)")
        Component(bill_pay, "Bill Payment", "COBOL/CICS", "Online bill payment (COBIL00C)")
        Component(user_admin, "User Administration", "COBOL/CICS", "User CRUD (COUSR00C-COUSR03C)")
        Component(reporting, "Reporting", "COBOL/CICS", "Transaction reports (CORPT00C)")
        Component(auth_proc, "Authorization Processing", "COBOL/CICS/IMS/DB2/MQ", "Authorization capture, enquiry, purge (CBPAUP0C/COPAUS0C)")
        Component(tran_type_ref, "Transaction Type Reference", "COBOL/CICS/DB2", "Transaction type and category maintenance (COTRTUPC)")
    }
    Container_Boundary(batch_app, "Batch Programs") {
        Component(int_calc, "Interest Calculation", "COBOL/JCL", "Monthly interest accrual (CBACT04C)")
        Component(tran_post, "Transaction Posting", "COBOL/JCL", "Daily transaction validation and posting (CBTRN02C)")
        Component(tran_val, "Transaction Validation", "COBOL/JCL", "Read-only validation pass (CBTRN01C)")
        Component(stmt_gen, "Statement Generation", "COBOL/JCL", "Customer statements text and HTML (CBSTM03A/CBSTM03B)")
        Component(batch_report, "Batch Reporting", "COBOL/JCL", "Transaction reports and category-balance printing (CBTRN03C)")
        Component(cust_data, "Customer Data Export/Import", "COBOL/JCL", "Card corpus export and import (CBEXPORT/CBIMPORT)")
    }
    Rel(signon, admin_menu, "XCTL to", "CICS COMMAREA")
    Rel(signon, user_menu, "XCTL to", "CICS COMMAREA")
    Rel(admin_menu, user_admin, "dispatches to", "CICS XCTL")
    Rel(user_menu, card_mgmt, "dispatches to", "CICS XCTL")
    Rel(user_menu, acct_mgmt, "dispatches to", "CICS XCTL")
    Rel(user_menu, tran_inq, "dispatches to", "CICS XCTL")
    Rel(user_menu, bill_pay, "dispatches to", "CICS XCTL")
    Rel(user_menu, reporting, "dispatches to", "CICS XCTL")
    Rel(user_menu, auth_proc, "dispatches to", "CICS XCTL")
    Rel(tran_post, tran_type_ref, "uses reference data from", "DB2 SQL")
```

## Evidence

- **Sign-On** — `COSGN00C`, transaction `CC00`, credential check against
  `USRSEC` VSAM. ● [app/cbl/COSGN00C.cbl:36-37] [app/csd/CARDDEMO.CSD:378-387]
- **Admin Menu** — `COADM01C`, XCTL target when `CDEMO-USRTYP-ADMIN`.
  ● [app/cbl/COSGN00C.cbl:230-234] [app/csd/CARDDEMO.CSD:327-336]
  (transaction `CA00` → `COADM01C`)
- **User Menu** — `COMEN01C`, XCTL target for non-admin. ●
  [app/cbl/COSGN00C.cbl:235-239] [app/csd/CARDDEMO.CSD:399-408]
  (transaction `CM00` → `COMEN01C`)
- **Card Management** — `COCRDLIC`, `COCRDSLC`, `COCRDUPC`. ●
  [app/csd/CARDDEMO.CSD:357-366, 347-356, 367-377]
- **Account Management** — `COACTVWC`, `COACTUPC`. ●
  [app/csd/CARDDEMO.CSD:317-326, 306-316]
- **Transaction Inquiry** — `COTRN00C`, `COTRN01C`, `COTRN02C`. ●
  [app/csd/CARDDEMO.CSD:419-448]
- **Bill Payment** — `COBIL00C`, transaction `CB00`. ●
  [app/csd/CARDDEMO.CSD:337-346]
- **User Administration** — `COUSR00C`-`COUSR03C`, transactions `CU00`-`CU03`.
  ● [app/csd/CARDDEMO.CSD:449-488]
- **Reporting** — `CORPT00C`, transaction `CR00`. ●
  [app/csd/CARDDEMO.CSD:409-418]
- **Authorization Processing** — `CBPAUP0C`, `COPAUS0C` with IMS/DB2/MQ.
  ● [app/app-authorization-ims-db2-mq/README.md:1-7]
  [app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:1]
- **Transaction Type Reference** — `COTRTUPC` with DB2. ●
  [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1]
  [app/app-transaction-type-db2/dcl/DCLTRTYP.dcl:1]
- **Interest Calculation** — `CBACT04C`, JCL `INTCALC`. ●
  [app/cbl/CBACT04C.cbl:23] [app/jcl/INTCALC.jcl:22]
- **Transaction Posting** — `CBTRN02C`, JCL `POSTTRAN`. ●
  [app/cbl/CBTRN02C.cbl:5] [app/jcl/POSTTRAN.jcl:23]
- **Transaction Validation** — `CBTRN01C`, read-only pass. ●
  [app/cbl/CBTRN01C.cbl:5]
- **Statement Generation** — `CBSTM03A`, `CBSTM03B`. ●
  [app/cbl/CBSTM03A.CBL:1] [app/cbl/CBSTM03B.CBL:1]
- **Batch Reporting** — `CBTRN03C`. ● [app/cbl/CBTRN03C.cbl:1]
- **Customer Data Export/Import** — `CBEXPORT`, `CBIMPORT`. ●
  [app/cbl/CBEXPORT.cbl:1] [app/cbl/CBIMPORT.cbl:1]
- **COMMAREA passing** — `CARDDEMO-COMMAREA` structure shared via `CICS XCTL`
  and `CICS RETURN COMMAREA`. ● [app/cpy/COCOM01Y.cpy:19-44]
