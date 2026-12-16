# 0002 — MQ for cross-system request/response: hand-rolled call-level API with in-program queue names

- Status: retro-documented
- Date observed: 2026-09-19 (interpret phase, Lens 3)

## Context

Two subsystems needed to exchange data with parties outside the CICS region:

- the account/date extraction pair (`COACCT01`, `CODATE01`, transactions
  `CDRA`/`CDRD` [app/app-vsam-mq/csd/CRDDEMOM.csd:17-28]), demonstrating
  "integration between VSAM and IBM MQ" [app/app-vsam-mq/README.md:8];
- the authorization-processing extension, where a POS emulator sends
  authorization requests over MQ and the CICS listener replies
  [app/app-authorization-ims-db2-mq/README.md:69-75].

## Decision

Use the MQ call-level API directly from CICS COBOL, with per-program state
machines for queue open/close and queue names carried in program literals or
copied fields rather than externalized configuration:

- extraction pair: `MQOPEN`/`MQGET`/`MQPUT`/`MQCLOSE` with 88-level
  open-state flags ● [app/app-vsam-mq/cbl/COACCT01.cbl:16-23],
  [app/app-vsam-mq/cbl/COACCT01.cbl:182], [app/app-vsam-mq/cbl/COACCT01.cbl:352],
  [app/app-vsam-mq/cbl/COACCT01.cbl:479], [app/app-vsam-mq/cbl/COACCT01.cbl:557];
  input queue name taken from the CICS MQ trigger message
  (`MOVE MQTM-QNAME TO INPUT-QUEUE-NAME` [app/app-vsam-mq/cbl/COACCT01.cbl:197]),
  reply queue hardcoded (`MOVE 'CARD.DEMO.REPLY.ACCT' TO REPLY-QUEUE-NAME`
  [app/app-vsam-mq/cbl/COACCT01.cbl:198]);
- authorization listener: `MQOPEN`/`MQGET`/`MQPUT1`/`MQCLOSE` on the request
  queue ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262],
  [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:400],
  [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:758],
  [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:956].

## Consequences (as observed)

- **Positive:** no extra middleware product or bridge; the request/response
  pattern is fully visible in one program's source, which is its stated
  pedagogical purpose [app/app-vsam-mq/README.md:22-23].
- **Negative — two hand-rolled idioms:** the extraction pair manages three
  handles with 88-level flags and closes each in its own paragraph
  ● [app/app-vsam-mq/cbl/COACCT01.cbl:16-23], while the listener uses one-shot
  `MQPUT1` ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:758]; the two
  styles share no code, so every future MQ program re-implements open/close
  bookkeeping (same reuse failure mode as debt **D-01/D-02** in
  `retrospec/system/architecture.md`).
- **Negative — configuration in code:** the reply queue name is a program
  literal that does not match the README-documented queue topology
  (`CARDDEMO.RESPONSE.QUEUE` [app/app-vsam-mq/README.md:53-55]); renaming a
  queue requires recompilation and can silently strand replies (debt **D-09**).
- **Negative — error handling is message-string based:** MQ failures become
  `'INP MQOPEN ERR'`-style strings into a single message area
  ● [app/app-vsam-mq/cbl/COACCT01.cbl:250] rather than abends/rejects, which
  pushes diagnosis to eyeballing job logs (contrast the batch side's
  display-then-`CEE3ABD` convention [app/cbl/CBTRN02C.cbl:707-711]).
