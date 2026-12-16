# Parser coverage

Generated 2026-08-08T09:23:15+00:00 over 204 code file(s).
Universal Ctags: ABSENT

| Language | Files | Symbols | Tier(s) | Grammar |
|---|---:|---:|---|---|
| `cobol-copybook` | 62 | 7834 | ast-profile×59, heuristic×1, none×2 | `cobol` |
| `jcl` | 46 | 369 | native×46 | `jcl` |
| `cobol` | 44 | 3422 | ast-profile×44 | `cobol` |
| `bms-map` | 21 | 1229 | native×21 | `bms_map` |
| `sql-ddl` | 6 | 34 | ast-generic×3, heuristic×3 | `sql` |
| `cics-csd` | 4 | 81 | native×4 | `cics_csd` |
| `ims-dbd` | 4 | 0 | none×4 | `ims_dbd` |
| `ims-psb` | 4 | 0 | none×4 | `ims_psb` |
| `assembler` | 4 | 0 | none×4 | `assembler` |
| `db2-dclgen` | 3 | 74 | native×3 | `cobol` |
| `sql` | 3 | 6 | ast-generic×1, none×2 | `sql` |
| `jcl-proc` | 2 | 16 | native×2 | `jcl_proc` |
| `xml` | 1 | 0 | none×1 | `xml` |

## Degraded languages

No AST and no tagged symbols. Later phases MUST fall back to direct source reads for these - the graph does not cover them:
- `assembler` (4 file(s))
- `ims-dbd` (4 file(s))
- `ims-psb` (4 file(s))
- `xml` (1 file(s))

## Files with no symbols at all

17 file(s) produced nothing, in languages that are otherwise covered:
- `app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd`
- `app/app-authorization-ims-db2-mq/ims/DBPAUTX0.dbd`
- `app/app-authorization-ims-db2-mq/ims/DLIGSAMP.PSB`
- `app/app-authorization-ims-db2-mq/ims/PADFLDBD.DBD`
- `app/app-authorization-ims-db2-mq/ims/PASFLDBD.DBD`
- `app/app-authorization-ims-db2-mq/ims/PAUTBUNL.PSB`
- `app/app-authorization-ims-db2-mq/ims/PSBPAUTB.psb`
- `app/app-authorization-ims-db2-mq/ims/PSBPAUTL.psb`
- `app/app-transaction-type-db2/ctl/DB2LTCAT.ctl`
- `app/app-transaction-type-db2/ctl/DB2LTTYP.ctl`
- `app/asm/COBDATFT.asm`
- `app/asm/MVSWAIT.asm`
- `app/cpy/CSSETATY.cpy`
- `app/cpy/CSSTRPFY.cpy`
- `app/maclib/ASMWAIT.mac`
- `app/maclib/COCDATFT.mac`
- `app/scheduler/CardDemo.controlm`
