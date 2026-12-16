# Decomposition rules

The decomposition axis is the single strongest lever on how actionable the
final specs are. It is decided ONCE in `/speckit.retrospec.survey`, recorded
in `retrospec/decomposition.md`, and never silently changed.

## Detecting structure (never presume it)

The analyzed folder may contain one application, several, or an application
plus extensions. Before choosing units, detect the real structure from:

1. **Build/deploy manifests**: whatever the stack uses - pom.xml/gradle,
   package.json, composer.json, *.sln/*.csproj, *.dpr/*.dproj (Delphi),
   WinDev/WebDev project files, Makefile/CMake, Progress .pf/propath, JCL
   PROCs, CICS CSD group definitions... Each manifest suggests a deployable.
2. **Substrate communities**: when `retrospec/ledger/graph.json` exists, Leiden
   communities and god nodes reveal cohesive clusters and shared kernels.
3. **Data paths**: which programs write what which programs read. A cluster
   of programs around a datastore is a component candidate even when the
   folder layout hides it.
4. **Directory conventions** last - they are a hint, not a truth.

Record the result in `retrospec/ledger/systems.json`: detected systems,
their dependency edges, and shared/common components.

## Choosing the axis (config `analysis.granularity`)

| Axis | Choose when | Effect (benchmarked) |
|---|---|---|
| `domain` (default) | Goal is a rewrite; business logic matters | Forces business flows, rules, and program-by-program analysis of each domain; most actionable. |
| `component` | The folder holds several apps/deployables | One unit per detected system + one per shared kernel. |
| `artifact` | Goal is an inventory or interface catalog | Cheap, but business logic gets shallow - mitigated only by per-unit subagents. |
| `custom` | The user listed units in config | As configured. |

Autonomous default: `domain`. Do not ask; record the decision and the
signals that support it in `retrospec/decomposition.md` so a human can
override it later (re-run survey after editing the config).

## Unit invariants (checked by the coverage lint)

1. **Total coverage**: every source file in the inventory is assigned to at
   least one unit, or explicitly to the `_unassigned` bucket with a reason.
2. **Core paths named**: each unit lists its `critical_paths` - the
   computations that move money, mutate identity/security data, or feed
   other units. These are the paths excavation must read fully.
3. **Capability layer**: business rules that cross units are listed in
   `retrospec/decomposition.md#capabilities` with the files that implement
   them, so no rule falls between two folders.
4. **Dependencies explicit**: units declare which units they consume
   (data or calls), forming the order for excavation and for the future
   rewrite.
