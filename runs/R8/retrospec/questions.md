## Q-001 - What is the business process for creating a new `USRSEC` file record (user account initialization)?
- Status: OPEN
- Context: 
  - retrospec/units/authentication-and-session/state-machines.md:11 (USRSEC file creation)
  - retrospec/system/state-machines.md:20 (USRSEC file creation)
  - specs/001-authentication-and-session/data-model.md:45 (USRSEC file creation)
- Affects:
  - retrospec/units/authentication-and-session/state-machines.md
  - retrospec/system/state-machines.md
  - specs/001-authentication-and-session/data-model.md
- Impact if unanswered: Unclear how user accounts are provisioned, leading to potential gaps in onboarding workflows.
- Answer: 
- Answered by: 

---

## Q-002 - What is the business logic for account lockout and admin unlock in the authentication flow?
- Status: OPEN
- Context:
  - retrospec/units/authentication-and-session/state-machines.md:12-13 (account lockout logic, admin unlock)
  - retrospec/system/state-machines.md:21-22 (account lockout logic, admin unlock)
  - specs/001-authentication-and-session/data-model.md:14 (SEC-USR-STATUS field)
  - specs/001-authentication-and-session/research.md:49 (LOCKED status not checked)
- Affects:
  - retrospec/units/authentication-and-session/state-machines.md
  - retrospec/system/state-machines.md
  - specs/001-authentication-and-session/data-model.md
  - specs/001-authentication-and-session/research.md
- Impact if unanswered: Unclear security policies for account lockout, risking inconsistent enforcement.
- Answer: 
- Answered by: 

---

## Q-003 - What is the business process for initiating a transaction in the `transaction-posting` unit?
- Status: OPEN
- Context:
  - retrospec/units/transaction-posting/state-machines.md:10 (transaction initiated)
  - retrospec/units/transaction-posting/state-machines.md:21 (transaction initiated)
  - retrospec/system/state-machines.md:37 (transaction initiated)
- Affects:
  - retrospec/units/transaction-posting/state-machines.md
  - retrospec/system/state-machines.md
- Impact if unanswered: Unclear how transactions enter the system, leading to gaps in transaction lifecycle understanding.
- Answer: 
- Answered by: 

---

## Q-004 - What is the business process for opening a new account in the `transaction-posting` unit?
- Status: OPEN
- Context:
  - retrospec/units/transaction-posting/state-machines.md:37 (account opened)
  - retrospec/units/transaction-posting/state-machines.md:45 (account opened)
  - retrospec/system/state-machines.md:50 (account opened)
  - retrospec/units/interest-calculation/state-machines.md:10 (account opened)
  - retrospec/system/state-machines.md:75 (account opened)
  - specs/003-interest-calculation/data-model.md:41 (account opened)
- Affects:
  - retrospec/units/transaction-posting/state-machines.md
  - retrospec/system/state-machines.md
  - retrospec/units/interest-calculation/state-machines.md
  - specs/003-interest-calculation/data-model.md
- Impact if unanswered: Unclear how accounts are provisioned, leading to gaps in account lifecycle understanding.
- Answer: 
- Answered by: 

---

## Q-005 - What is the business process for initializing a `TCATBAL-FILE` record (transaction category balance)?
- Status: OPEN
- Context:
  - retrospec/units/transaction-posting/state-machines.md:58 (no record)
  - retrospec/units/transaction-posting/state-machines.md:67 (no record)
  - retrospec/system/state-machines.md:60 (no record)
- Affects:
  - retrospec/units/transaction-posting/state-machines.md
  - retrospec/system/state-machines.md
- Impact if unanswered: Unclear how transaction category balances are initialized, leading to gaps in financial tracking.
- Answer: 
- Answered by: 

---

## Q-006 - What is the business process for initiating a transaction in the `interest-calculation` unit?
- Status: OPEN
- Context:
  - retrospec/units/interest-calculation/state-machines.md:33 (transaction initiated)
  - retrospec/units/interest-calculation/state-machines.md:41 (transaction initiated)
  - retrospec/system/state-machines.md:86 (transaction initiated)
- Affects:
  - retrospec/units/interest-calculation/state-machines.md
  - retrospec/system/state-machines.md
- Impact if unanswered: Unclear how interest transactions are triggered, leading to gaps in interest calculation workflows.
- Answer: 
- Answered by: 