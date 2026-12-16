# State Machines: authentication-and-session

## **Entity: `SEC-USER-DATA`**
- **File:** `app/cpy/CSUSR01Y.cpy:17-23` ●
- **Persistence:** `USRSEC` file (`app/cbl/COSGN00C.cbl:211-219` ●).

### **State Diagram**
```mermaid
stateDiagram-v2
    [*] --> uninitialized
    uninitialized --> active: ○ (USRSEC file creation)
    active --> locked: ○ (account lockout logic)
    locked --> active: ○ (admin unlock)
    active --> authenticated: COSGN00C.cbl:223 (password validation) ●
    authenticated --> [*]: COSGN00C.cbl:231-239 (XCTL to menu) ●
    active --> error: COSGN00C.cbl:247-256 (invalid user/password) ●
```

### **Transitions**
| Source State      | Target State      | Triggering Program          | Anchor               | Confidence |
|-------------------|-------------------|------------------------------|----------------------|------------|
| uninitialized     | active            | ○ (USRSEC file creation)     | -                    | ○          |
| active            | locked            | ○ (account lockout logic)    | -                    | ○          |
| locked            | active            | ○ (admin unlock)             | -                    | ○          |
| active            | authenticated     | `COSGN00C.cbl`               | `223`                | ●          |
| authenticated     | [*]               | `COSGN00C.cbl`               | `231-239`            | ●          |
| active            | error             | `COSGN00C.cbl`               | `247-256`            | ●          |

---

**Confidence Key:**
- `●`: Confirmed (directly observed in source).
- `○`: Gap (unobserved transition).