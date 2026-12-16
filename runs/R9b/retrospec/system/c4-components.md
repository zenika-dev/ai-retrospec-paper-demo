# CardDemo — C4 components (Lens 3)

Scope: only 3 of the 15 units carry excavated behavioral evidence (Protocol A: authentication-and-session, transaction-posting, interest-calculation — `retrospec/units/*/analysis.md`); the structural placement of the other 12 units comes from the substrate (`retrospec/ledger/units.json`, `retrospec/ledger/inventory.json`) only.

## Evidence note

- The only excavated in-region behavior is the sign-on routing and its commarea contract: on credential match `COSGN00C` populates the shared `CARDDEMO-COMMAREA` (160 bytes ◐; groups ● [app/cpy/COCOM01Y.cpy:19-44]) with `CDEMO-FROM-TRANID='CC00'`, `CDEMO-FROM-PROGRAM='COSGN00C'`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE` and `CDEMO-PGM-CONTEXT=0` ● [app/cbl/COSGN00C.cbl:224-228], then `XCTL`s to `COADM01C` when the user type is `'A'`, else to `COMEN01C`, passing that commarea ● [app/cbl/COSGN00C.cbl:230-240]. Sign-on serves transaction `CC00` ● [app/csd/CARDDEMO.CSD:378-379] and authenticates by a keyed `USRSEC` read and plaintext password compare ● [app/cbl/COSGN00C.cbl:211-223].
- Every other component below (the menus' dispatch behavior and the card/account/transaction/user-administration/bill-payment/report screen programs) is structural placement from the substrate (`retrospec/ledger/units.json`): those 12 units are not excavated, so no behavioral edge is drawn for them. `COADM01C` and `COMEN01C` are evidenced as XCTL targets ● [app/cbl/COSGN00C.cbl:230-240]; the batch side is presented at container granularity in `c4-containers.md`.

## Diagram

```mermaid
C4Component
    title CardDemo - Components
    Container_Boundary(app, "CICS online region") {
        Component(signon, "Sign-on COSGN00C", "CICS COBOL + BMS mapset COSGN00", "Pseudo-conversational sign-on for transaction CC00; keyed USRSEC read, password compare, routes by user type")
        Component(admmenu, "Admin menu COADM01C", "CICS COBOL + BMS", "Admin menu; XCTL target for user type A")
        Component(usrmenu, "User menu COMEN01C", "CICS COBOL + BMS", "Main menu and dispatch to the transaction programs; XCTL target for non-admin users")
        Component(usradm, "User administration screens", "CICS COBOL + BMS", "COUSR00C, COUSR01C, COUSR02C, COUSR03C: create, update, delete and list security users")
        Component(cards, "Card screens", "CICS COBOL + BMS", "COCRDLIC, COCRDSLC, COCRDUPC: card list, detail view and update")
        Component(accts, "Account screens", "CICS COBOL + BMS", "COACTVWC, COACTUPC: account inquiry and update")
        Component(trans, "Transaction screens", "CICS COBOL + BMS", "COTRN00C, COTRN01C, COTRN02C: transaction list, add and view")
        Component(billpay, "Bill payment screen", "CICS COBOL + BMS", "COBIL00C: online bill payment against the account balance")
        Component(report, "Reporting screen", "CICS COBOL + BMS", "CORPT00C: transaction reports")
    }
    Rel(signon, admmenu, "XCTL", "CARDDEMO-COMMAREA")
    Rel(signon, usrmenu, "XCTL", "CARDDEMO-COMMAREA")
```
