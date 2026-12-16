"""Query lenses - what later phases use instead of re-reading source.

These replace the natural-language graph query the pipeline used to delegate
to an external tool. They are deliberately NOT natural language: a lens is a
named, deterministic traversal with a token budget, so the same question
always returns the same answer, and a small model gets a compact table instead
of a paraphrase it has to trust.

Every lens renders markdown and truncates to `--budget` tokens (estimated at
4 characters per token, the same estimator the packet planner uses), so a lens
can be dropped into a subagent brief without blowing its context.

    communities            candidate decomposition boundaries + god nodes
    god-nodes              highest fan-in components, system-wide
    neighbors <id>         what a component calls and is called by
    impact <id>            everything that breaks if <id> changes
    path <a> <b>           shortest dependency path between two components
    slice --files a,b      the subgraph a unit spans, for a packet brief
    find <pattern>         resolve a name or path fragment to node ids
"""
CHARS_PER_TOKEN = 4


def _truncate(lines, budget):
    """Budget is advisory for the caller and hard here: a lens never returns
    more than it promised, and says so when it cut."""
    if not budget:
        return "\n".join(lines)
    limit = budget * CHARS_PER_TOKEN
    out, size = [], 0
    for index, line in enumerate(lines):
        if size + len(line) + 1 > limit:
            out.append(f"\n_[truncated at ~{budget} tokens - "
                       f"{len(lines) - index} more line(s); "
                       "raise --budget or narrow the lens]_")
            break
        out.append(line)
        size += len(line) + 1
    return "\n".join(out)


def _label(graph, node):
    data = graph.nodes.get(node, {})
    location = data.get("source_location")
    where = data.get("source_file", "")
    if where and location:
        where = f"{where}:{location.lstrip('L').replace('-L', '-')}"
    return data.get("label", node), data.get("entity_type", "?"), where


def find(graph, pattern, limit=40, budget=0):
    needle = pattern.strip().lower()
    hits = []
    for node, data in graph.nodes(data=True):
        haystack = f"{node} {data.get('label', '')} {data.get('source_file', '')}".lower()
        if needle in haystack:
            hits.append(node)
    hits.sort(key=lambda n: (len(n), n))
    lines = [f"# find `{pattern}` - {len(hits)} match(es)", ""]
    if not hits:
        lines.append("_No node matches. Try a shorter fragment, or the file "
                     "path: every file is a node._")
    for node in hits[:limit]:
        label, kind, where = _label(graph, node)
        lines.append(f"- `{node}` — {kind} **{label}** {where}")
    if len(hits) > limit:
        lines.append(f"- _...{len(hits) - limit} more_")
    return _truncate(lines, budget)


def god_nodes(graph, top=20, budget=0):
    ranked = sorted(graph.nodes(), key=lambda n: -graph.in_degree(n))
    lines = ["# God nodes (highest fan-in)", "",
             "| Component | Type | Fan-in | Fan-out | Source |",
             "|---|---|---:|---:|---|"]
    for node in ranked[:top]:
        if graph.in_degree(node) == 0:
            break
        label, kind, where = _label(graph, node)
        lines.append(f"| **{label}** | {kind} | {graph.in_degree(node)} "
                     f"| {graph.out_degree(node)} | `{where}` |")
    lines += ["", "_Fan-in counts inbound edges of every relation. A high "
              "fan-in component is load-bearing: read it fully._"]
    return _truncate(lines, budget)


def community_view(graph, summary, top_files=12, budget=0):
    lines = [f"# Communities ({summary['count']}, {summary['algorithm']}"
             + (f", modularity {summary['modularity']}" if summary.get("modularity")
                else "") + ")", "",
             "Candidate decomposition boundaries: code that calls and includes "
             "together. Refine these into business capabilities - do not adopt "
             "them verbatim as units.", ""]
    for community in summary["communities"]:
        languages = ", ".join(f"{k} ×{v}" for k, v in
                              list(community["languages"].items())[:6])
        lines.append(f"## {community['label']} — {community['size']} node(s)"
                     + (f" — {languages}" if languages else ""))
        files = community["files"]
        shown = ", ".join(f"`{f}`" for f in files[:top_files])
        more = f" _(+{len(files) - top_files} file(s))_" if len(files) > top_files else ""
        lines.append(f"- Files: {shown}{more}" if files else "- Files: _none_")
        if community["god_nodes"]:
            tops = ", ".join(f"**{g['label']}** (fan-in {g['in_degree']})"
                             for g in community["god_nodes"][:5])
            lines.append(f"- Load-bearing: {tops}")
        lines.append("")
    return _truncate(lines, budget)


def neighbors(graph, node_id, depth=1, budget=0):
    if node_id not in graph:
        return f"_Unknown node `{node_id}`. Use the `find` lens to resolve it._"
    label, kind, where = _label(graph, node_id)

    # A file node is a thin wrapper: it only `declares` its symbols, and every
    # interesting edge hangs off those. Asking about a file plainly means
    # asking about what the file does, so roll its symbols up rather than
    # returning a one-line answer that looks like the file depends on nothing.
    seed = {node_id}
    rolled = graph.nodes[node_id].get("source_file") == node_id
    if rolled:
        seed |= {n for n, d in graph.nodes(data=True)
                 if d.get("source_file") == node_id}

    lines = [f"# {label} ({kind})", f"`{node_id}` — `{where}`"]
    if rolled:
        lines.append(f"_Rolled up over the {len(seed) - 1} symbol(s) declared "
                     "in this file._")
    lines.append("")

    outbound, inbound = set(seed), set(seed)
    frontier = set(seed)
    for _ in range(max(1, depth)):
        frontier = {t for s in frontier for t in graph.successors(s)} - outbound
        outbound |= frontier
    frontier = set(seed)
    for _ in range(max(1, depth)):
        frontier = {s for t in frontier for s in graph.predecessors(t)} - inbound
        inbound |= frontier

    def outgoing_relation(target):
        """The relation that actually reaches `target` from inside the seed.
        Checked in that direction only: a roll-up seed is full of `declares`
        edges pointing at its own symbols, and matching either direction would
        report every dependency as `declares`."""
        for member in seed:
            if graph.has_edge(member, target):
                return graph.edges[member, target]["relation"]
        return "…"

    def incoming_relation(source):
        for member in seed:
            if graph.has_edge(source, member):
                return graph.edges[source, member]["relation"]
        return "…"

    lines.append(f"## Depends on ({len(outbound - seed)})")
    for target in sorted(outbound - seed):
        tl, tk, tw = _label(graph, target)
        lines.append(f"- {outgoing_relation(target)} → **{tl}** ({tk}) `{tw}`")
    lines += ["", f"## Depended on by ({len(inbound - seed)})"]
    for source in sorted(inbound - seed):
        sl, sk, sw = _label(graph, source)
        lines.append(f"- **{sl}** ({sk}) `{sw}` → {incoming_relation(source)}")
    return _truncate(lines, budget)


def impact(graph, node_id, budget=0):
    """Everything that can reach the node: the blast radius of changing it."""
    import networkx as nx

    if node_id not in graph:
        return f"_Unknown node `{node_id}`. Use the `find` lens to resolve it._"
    upstream = nx.ancestors(graph, node_id)
    label, kind, _ = _label(graph, node_id)
    lines = [f"# Impact radius of {label} ({kind})",
             f"{len(upstream)} component(s) transitively depend on it.", ""]
    by_file = {}
    for node in upstream:
        by_file.setdefault(graph.nodes[node].get("source_file", "?"), []).append(node)
    for source_file, members in sorted(by_file.items(), key=lambda kv: -len(kv[1])):
        names = ", ".join(sorted(graph.nodes[n].get("label", n) for n in members)[:10])
        extra = f" _(+{len(members) - 10})_" if len(members) > 10 else ""
        lines.append(f"- `{source_file}` — {names}{extra}")
    return _truncate(lines, budget)


def path(graph, source, target, budget=0):
    import networkx as nx

    for node in (source, target):
        if node not in graph:
            return f"_Unknown node `{node}`. Use the `find` lens to resolve it._"
    try:
        hops = nx.shortest_path(graph, source, target)
    except nx.NetworkXNoPath:
        return (f"_No directed path from `{source}` to `{target}`. They may "
                "belong to disconnected subsystems, or the link is a data path "
                "the AST cannot see (a shared file or table)._")
    lines = [f"# Path ({len(hops) - 1} hop(s))", ""]
    for index, node in enumerate(hops):
        label, kind, where = _label(graph, node)
        arrow = ""
        if index:
            arrow = f" —{graph.edges[hops[index - 1], node]['relation']}→ "
        lines.append(f"{index}.{arrow}**{label}** ({kind}) `{where}`")
    return _truncate(lines, budget)


def slice_files(graph, files, budget=0):
    """The subgraph a set of files spans, plus its boundary - what a packet
    brief needs to know before reading a single line of source."""
    wanted = {f.strip() for f in files if f.strip()}
    inside = [n for n, d in graph.nodes(data=True)
              if d.get("source_file") in wanted]
    inside_set = set(inside)
    lines = [f"# Slice over {len(wanted)} file(s) — {len(inside)} node(s)", ""]

    outbound, inbound = {}, {}
    for node in inside:
        for target in graph.successors(node):
            if target not in inside_set:
                outbound.setdefault(graph.nodes[target].get("source_file")
                                    or graph.nodes[target].get("label", target),
                                    set()).add(graph.edges[node, target]["relation"])
        for source in graph.predecessors(node):
            if source not in inside_set:
                inbound.setdefault(graph.nodes[source].get("source_file")
                                   or graph.nodes[source].get("label", source),
                                   set()).add(graph.edges[source, node]["relation"])

    by_file = {}
    for node in inside:
        by_file.setdefault(graph.nodes[node]["source_file"], []).append(node)
    for source_file, members in sorted(by_file.items()):
        lines.append(f"## `{source_file}`")
        for node in sorted(members, key=lambda n: -graph.in_degree(n))[:25]:
            label, kind, where = _label(graph, node)
            lines.append(f"- {kind} **{label}** `{where}` "
                         f"(in {graph.in_degree(node)} / out {graph.out_degree(node)})")
        if len(members) > 25:
            lines.append(f"- _+{len(members) - 25} more symbol(s)_")
        lines.append("")

    lines.append("## Outbound dependencies (leaves the slice)")
    for where, relations in sorted(outbound.items()):
        lines.append(f"- `{where}` — {', '.join(sorted(relations))}")
    lines.append("")
    lines.append("## Inbound dependencies (enters the slice)")
    for where, relations in sorted(inbound.items()):
        lines.append(f"- `{where}` — {', '.join(sorted(relations))}")
    return _truncate(lines, budget)
